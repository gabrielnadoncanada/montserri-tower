#!/usr/bin/env node
/**
 * generate_images.mjs — rendus Blender multi-angles -> images produit OpenAI.
 *
 * Zero dependance : fetch / FormData / Blob natifs (Node >= 18).
 *
 *   node generate_images.mjs --lock product-lock.json --brand petit-eveil \
 *        --refs references_3d --shot master-product --out visuals [--live]
 *
 * Par defaut : DRY-RUN. Ecrit prompt.md + request.json, aucun appel payant.
 * --live declenche l'appel a /v1/images/edits avec TOUTES les references.
 *
 * La cle n'est jamais affichee ni ecrite dans les artefacts.
 */

import { readFile, writeFile, mkdir, readdir } from "node:fs/promises";
import { createHash } from "node:crypto";
import path from "node:path";
import process from "node:process";

// =====================================================================
// Angles, alignes sur les shot_id de physical-product-studio
// =====================================================================
const SHOTS = {
  "master-product": {
    angle: "front three-quarter hero angle, camera slightly above mid-height",
    camera: "realistic premium ecommerce perspective, level verticals, restrained lens behaviour, no wide-angle distortion",
    scene: "neutral premium studio set, seamless soft background, product standing on a clean surface",
    aspect: "1:1 square ecommerce master"
  },
  "neutral-packshot": {
    angle: "front three-quarter ecommerce packshot",
    camera: "even product-photography perspective, level verticals, no distortion",
    scene: "seamless neutral background, minimal contact shadow, no props",
    aspect: "1:1 square ecommerce packshot"
  },
  "front-view": {
    angle: "straight front view, orthographic-looking, no perspective convergence",
    camera: "long focal length, camera at product mid-height, perfectly level",
    scene: "seamless neutral background, minimal contact shadow",
    aspect: "1:1 square"
  },
  "rear-view": {
    angle: "straight rear view, orthographic-looking",
    camera: "long focal length, camera at product mid-height, perfectly level",
    scene: "seamless neutral background, minimal contact shadow",
    aspect: "1:1 square"
  },
  "left-view": {
    angle: "straight left side view, orthographic-looking",
    camera: "long focal length, camera at product mid-height, perfectly level",
    scene: "seamless neutral background, minimal contact shadow",
    aspect: "1:1 square",
    occlusion: "This is a true side elevation. Show only what is actually visible from the exact left side: the outer face of the near side panel and its silhouette. Anything mounted between the panels is hidden behind that panel and must NOT protrude, float or appear in front of it. Do not borrow visible elements from the three-quarter reference images."
  },
  "right-view": {
    angle: "straight right side view, orthographic-looking",
    camera: "long focal length, camera at product mid-height, perfectly level",
    scene: "seamless neutral background, minimal contact shadow",
    aspect: "1:1 square",
    occlusion: "This is a true side elevation. Show only what is actually visible from the exact right side: the outer face of the near side panel and its silhouette. Anything mounted between the panels is hidden behind that panel and must NOT protrude, float or appear in front of it. Do not borrow visible elements from the three-quarter reference images."
  },
  "top-view": {
    angle: "direct overhead top view looking straight down, product centred",
    camera: "long focal length, camera perfectly perpendicular to the floor, no tilt",
    scene: "seamless neutral background, soft even shadow under the product",
    aspect: "1:1 square"
  },
  "front-three-quarter": {
    angle: "front three-quarter view matching the master lens behaviour",
    camera: "realistic product-photography perspective, level verticals",
    scene: "seamless neutral background, minimal contact shadow",
    aspect: "1:1 square"
  },
  "rear-three-quarter": {
    angle: "rear three-quarter view matching the master lens behaviour",
    camera: "realistic product-photography perspective, level verticals",
    scene: "seamless neutral background, minimal contact shadow",
    aspect: "1:1 square"
  },
  "material-pass": {
    angle: "EXACTLY the framing, camera angle, crop and composition of the first reference image - do not move the camera, do not zoom, do not recompose, do not add or remove any element",
    camera: "identical to the first reference image",
    scene: "same seamless warm off-white background (#F7F4EE) and the same soft studio light as the brand's other product photographs; this is a material-realism pass only: replace the flat CG shading with the photorealistic birch plywood, beech and steel described in the lock, nothing else changes",
    aspect: "same aspect ratio as the first reference image"
  },
  "lifestyle-scene": {
    angle: "natural editorial ecommerce angle, product fully visible",
    camera: "realistic editorial perspective, credible verticals, moderate depth of field",
    scene: "real domestic kitchen, product in genuine use position, few supporting objects",
    aspect: "1:1 square editorial"
  }
};

// =====================================================================
// CLI
// =====================================================================
function parseArgs(argv) {
  const out = { live: false };
  for (let i = 0; i < argv.length; i += 1) {
    const token = argv[i];
    if (!token.startsWith("--")) continue;
    const key = token.slice(2);
    if (key === "live") { out.live = true; continue; }
    out[key] = argv[i + 1];
    i += 1;
  }
  return out;
}

async function loadEnv(envPath) {
  if (!envPath) return {};
  try {
    const raw = await readFile(envPath, "utf8");
    return Object.fromEntries(
      raw.split(/\r?\n/)
        .filter((line) => line.trim() && !line.trim().startsWith("#"))
        .map((line) => {
          const at = line.indexOf("=");
          return [line.slice(0, at).trim(), line.slice(at + 1).trim().replace(/^["']|["']$/g, "")];
        })
    );
  } catch {
    return {};
  }
}

// =====================================================================
// Profil de marque : Markdown decoupe par titres de niveau 2
// =====================================================================
function parseBrand(markdown) {
  const sections = {};
  let current = null;
  for (const line of markdown.split(/\r?\n/)) {
    const heading = /^##\s+(.+?)\s*$/.exec(line);
    if (heading) {
      current = heading[1].toLowerCase();
      sections[current] = [];
    } else if (current) {
      sections[current].push(line);
    }
  }
  return Object.fromEntries(
    Object.entries(sections).map(([key, lines]) => [key, lines.join("\n").trim()])
  );
}

// =====================================================================
// Assemblage du prompt — ordre de blocs de image-prompt-system.md
// =====================================================================
function buildPrompt({ lock, brand, shot, shotId, referenceCount, inpaint = false }) {
  const parts = (lock.visible_parts ?? []).map((p) => `- ${p}`).join("\n");
  const dims = lock.overall_mm ?? {};
  const block = (title, body) => (body ? `## ${title}\n${body}\n` : "");

  return [
    `# ${shotId} — ${lock.product_name}`,
    "",
    block("Objective",
      `Produce one premium commercial product photograph: a ${shotId} of the exact product "${lock.product_name}"` +
      `${lock.variant ? `, variant "${lock.variant}"` : ""}. This is a photograph of an existing physical product, not a concept.`),

    block("Exact product identity",
      `${lock.description ?? ""}\n` +
      `Overall assembled envelope: ${dims.depth ?? "?"} mm depth x ${dims.width ?? "?"} mm width x ${dims.height ?? "?"} mm height.\n` +
      `The product has exactly ${lock.part_count} visible parts:\n${parts}`),

    block("Visual invariants — reproduce exactly",
      inpaint
        ? `The supplied image contains a finished 3D render of the product on a transparent ` +
          `background. The product is already correct: do not redraw, restyle, resize, move or ` +
          `retouch it, and do not change its position in the frame. Paint the transparent area ` +
          `only — build the full scene around the product exactly where it stands: room, walls, ` +
          `counter, floor, furniture, textiles, props, ambient light and the contact shadow. ` +
          `A person may appear in that transparent area and may be partly hidden behind the ` +
          `product, which is correct and expected. Match light direction, colour temperature, ` +
          `camera height and perspective to the product as rendered, so it sits believably in ` +
          `the space rather than looking pasted on.`
        : referenceCount > 0
        ? `The attached ${referenceCount} images are orthographic and three-quarter renders of the SAME approved 3D model, ` +
          `from different angles. They are the geometric ground truth. Reproduce the silhouette, panel taper, part count, ` +
          `part positions, thicknesses, spacing and hardware positions exactly as shown. Where the renders and this text ` +
          `disagree, the renders win. Change only lighting, material realism, background and photographic treatment.`
        : `No reference image is attached. Follow every geometric statement in this prompt literally and do not invent structure.`),

    block("Prohibited changes",
      (lock.prohibited_changes ?? []).map((c) => `- ${c}`).join("\n") +
      `\n- Do not add, remove, merge, mirror, round off, simplify or relocate any part.` +
      `\n- Do not change the number of visible parts (${lock.part_count}).` +
      `\n- Do not turn rectangular panel parts into round dowels or tubes.`),

    // L'occlusion est la contrainte que les references ne portent pas : le
    // modele voit une piece sur 7 vues sur 8 et n'a aucune raison de la masquer
    // sur la huitieme. Il faut lui dire ce qui est CACHE dans cette vue-la.
    block("Requested angle", `${shot.angle}.${shot.occlusion ? `\n\n${shot.occlusion}` : ""}`),
    block("Camera and lens", `${shot.camera}. Keep the entire product inside the frame, sharp, and fully readable.`),
    block("Scene", `${shot.scene}.\n${
      (shotId === "lifestyle-scene" ? brand["scene lifestyle"] : brand["scene neutral"]) ?? brand["scene"] ?? ""
    }`),
    block("Composition",
      `Airy, balanced, intentional composition with controlled negative space. The product is the unmistakable focal point.`),
    block("Brand identity", brand["identity"] ?? ""),
    block("Materials and textures",
      `${(lock.materials ?? []).map((m) => `- ${m}`).join("\n")}\n${brand["materials"] ?? ""}`),
    block("Lighting", brand["lighting"] ?? ""),
    block("Human interaction",
      shotId === "lifestyle-scene"
        ? (brand["human interaction"] ?? "A fictional person may appear, safely and naturally.")
        : "No person, no hands, no pets in frame."),
    block("Output", `Compose for ${shot.aspect}.`),
    block("Negative constraints",
      `${brand["negative"] ?? ""}\n` +
      `- no text, typography, logo, watermark, dimension line, annotation, arrow, label or callout of any kind\n` +
      `- no missing part, no extra part, no floating part, no structural deformation`),
    block("QA expectation",
      `The result must match the attached renders part for part. A reviewer will count the ${lock.part_count} visible parts ` +
      `and compare the silhouette against the render of the same angle.`)
  ].filter(Boolean).join("\n");
}

// =====================================================================
// Main
// =====================================================================
async function main() {
  const args = parseArgs(process.argv.slice(2));
  const shotId = args.shot ?? "master-product";
  const shot = SHOTS[shotId];
  if (!shot) {
    throw new Error(`Shot inconnu : ${shotId}. Connus : ${Object.keys(SHOTS).join(", ")}`);
  }
  if (!args.lock) throw new Error("--lock <product-lock.json> est requis");

  const lock = JSON.parse(await readFile(args.lock, "utf8"));
  const brandPath = args.brand?.endsWith(".md")
    ? args.brand
    : path.join(path.dirname(new URL(import.meta.url).pathname.slice(1)), "..", "brands", `${args.brand ?? "_gabarit"}.md`);
  const brand = parseBrand(await readFile(brandPath, "utf8"));

  // --- references
  // refs-mode : all         -> toutes les vues (contexte large, angle dilue)
  //             angle       -> uniquement la vue du meme angle (angle le plus net)
  //             angle+master-> l'angle demande puis le master (compromis)
  // Trop de references pousse le modele vers une vue "moyenne" : sur une vue de
  // profil il rend alors des elements qui ne sont visibles que de trois-quarts.
  let references = [];
  if (args.refs) {
    const mode = args["refs-mode"] ?? "all";
    const files = (await readdir(args.refs)).filter((f) => /\.(png|jpe?g|webp)$/i.test(f));
    const rank = (f) => (f.startsWith(shotId) ? 0 : f.startsWith("master-product") ? 1 : 2);
    let chosen = files.sort((a, b) => rank(a) - rank(b) || a.localeCompare(b));
    if (mode === "angle") chosen = chosen.filter((f) => f.startsWith(shotId));
    else if (mode === "angle+master") chosen = chosen.filter((f) => rank(f) < 2);
    references = chosen
      .slice(0, Number(args["max-refs"] ?? 8))
      .map((f) => path.join(args.refs, f));
  }

  // --- inpainting : le produit vient de Blender et n'est PAS redessine.
  // L'API n'edite que les zones ou le masque est transparent (alpha 0). Le
  // rendu Blender sur fond transparent fait office de masque tel quel.
  const base = args.base ?? null;
  const mask = args.mask ?? (base ? base : null);
  if (base) references = [];                 // l'image de base remplace les refs

  const prompt = buildPrompt({
    lock, brand, shot, shotId,
    referenceCount: references.length,
    inpaint: Boolean(base)
  });

  const env = { ...await loadEnv(args.env), ...process.env };
  // --model l'emporte : input_fidelity n'existe pas sur tous les modeles et
  // c'est le levier principal de fidelite aux references.
  const model = args.model ?? env.OPENAI_IMAGE_MODEL ?? "gpt-image-1";
  const outDir = path.join(args.out ?? "visuals", shotId);
  await mkdir(outDir, { recursive: true });

  const refDigests = await Promise.all(references.map(async (file) => ({
    path: path.relative(process.cwd(), file).replaceAll("\\", "/"),
    sha256: createHash("sha256").update(await readFile(file)).digest("hex")
  })));

  const request = {
    shot_id: shotId,
    product_name: lock.product_name,
    product_fingerprint: lock.fingerprint ?? null,
    variant: lock.variant ?? null,
    mode: base ? "inpaint" : references.length > 0 ? "edit" : "generate",
    base_image: base,
    mask_image: mask,
    model,
    size: args.size ?? "1024x1024",
    quality: args.quality ?? "high",
    background: args.background ?? "auto",
    input_fidelity: "high",
    reference_images: refDigests,
    prompt_path: path.join(outDir, "prompt.md").replaceAll("\\", "/"),
    requested_at: new Date().toISOString()
  };

  await writeFile(path.join(outDir, "prompt.md"), prompt, "utf8");
  await writeFile(path.join(outDir, "request.json"), JSON.stringify(request, null, 2), "utf8");

  if (!args.live) {
    console.log(`DRY-RUN ${shotId}`);
    console.log(`  references  : ${references.length}`);
    for (const r of refDigests) console.log(`    - ${r.path}`);
    console.log(`  prompt      : ${path.join(outDir, "prompt.md")} (${prompt.length} caracteres)`);
    console.log(`  requete     : ${path.join(outDir, "request.json")}`);
    console.log(`  modele      : ${model}   mode : ${request.mode}`);
    console.log("Aucun appel API. Relancer avec --live pour generer.");
    return;
  }

  if (!env.OPENAI_API_KEY) {
    throw new Error("OPENAI_API_KEY absente. Passer --env <chemin du .env> ou definir la variable.");
  }

  const endpoint = (references.length > 0 || base)
    ? "https://api.openai.com/v1/images/edits"
    : "https://api.openai.com/v1/images/generations";

  // input_fidelity n'existe que sur certains modeles (gpt-image-1). On l'envoie
  // quand c'est utile, et on rejoue sans si l'API le refuse.
  async function callApi(withFidelity) {
    const form = new FormData();
    form.append("model", model);
    form.append("prompt", prompt);
    form.append("size", request.size);
    form.append("quality", request.quality);
    form.append("background", request.background);
    form.append("n", "1");
    if (base) {
      if (withFidelity) form.append("input_fidelity", "high");
      const bytes = await readFile(base);
      form.append("image[]", new Blob([bytes], { type: "image/png" }), path.basename(base));
      if (mask) {
        const mbytes = await readFile(mask);
        form.append("mask", new Blob([mbytes], { type: "image/png" }), path.basename(mask));
      }
    } else if (references.length > 0) {
      if (withFidelity) form.append("input_fidelity", "high");
      for (const file of references) {
        const bytes = await readFile(file);
        form.append("image[]", new Blob([bytes], { type: "image/png" }), path.basename(file));
      }
    }
    const res = await fetch(endpoint, {
      method: "POST",
      headers: { Authorization: `Bearer ${env.OPENAI_API_KEY}` },
      body: form
    });
    return { res, body: await res.json() };
  }

  console.log(`Appel ${endpoint} — ${references.length} reference(s), modele ${model}...`);
  let useFidelity = references.length > 0 && args["no-fidelity"] === undefined;
  let { res: response, body: payload } = await callApi(useFidelity);
  if (!response.ok && /input_fidelity/i.test(payload?.error?.message ?? "")) {
    console.log("  input_fidelity non supporte par ce modele — nouvel essai sans.");
    useFidelity = false;
    ({ res: response, body: payload } = await callApi(false));
  }
  request.input_fidelity = useFidelity ? "high" : null;
  if (!response.ok) {
    const message = payload?.error?.message ?? response.statusText;
    await writeFile(path.join(outDir, "error.json"),
      JSON.stringify({ status: response.status, error: payload?.error ?? null }, null, 2), "utf8");
    throw new Error(`OpenAI ${response.status} : ${message}`);
  }

  const b64 = payload?.data?.[0]?.b64_json;
  if (!b64) throw new Error("Reponse sans image (b64_json absent).");
  const imagePath = path.join(outDir, `${shotId}.png`);
  await writeFile(imagePath, Buffer.from(b64, "base64"));
  await writeFile(path.join(outDir, "metadata.json"), JSON.stringify({
    ...request,
    status: "generated",
    output_path: imagePath.replaceAll("\\", "/"),
    openai_created: payload.created ?? null,
    usage: payload.usage ?? null,
    generated_at: new Date().toISOString()
  }, null, 2), "utf8");

  console.log(`Image ecrite : ${imagePath}`);
  console.log(`Metadonnees  : ${path.join(outDir, "metadata.json")}`);
}

main().catch((error) => {
  console.error("ECHEC :", error.message);
  process.exitCode = 1;
});
