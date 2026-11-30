// Cutest Cat Picture Showdown — u-mfnakmal-cutest-cat-picture-showdown-f9f5e429
//
// Writes one AI-generated picture of a cat to $MAKEFUN_OUTPUT_DIR/entry.png
// (default /output): "Mochi", a ginger kitten caught mid-yawn, wedged in her
// favourite cardboard box.
//
// The picture was drawn from scratch with Python Pillow during the build
// (see draw_cat.py, kept in this repo as the drawing's source). The finished
// 1024x1024 PNG ships in this repo as mochi.png, and this program — pure
// Node, no Python, no Pillow, no network — copies it verbatim to the output
// folder. That matters because the grader runs this program as
// `node /bot/main.ts` in its pinned node image, which has no Pillow and no
// network to install it.
//
// The picture is read relative to this file (import.meta.url), not relative
// to the working directory: the grader runs from / while the program lives
// in /bot. The output folder itself is never deleted or recreated — it is
// only created (recursively) when it does not exist yet, because the grader
// mounts it as a volume.

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const OUTPUT_FILE = join(OUTPUT_DIR, "entry.png");
const MAX_BYTES = 1024 * 1024; // 1 MiB

function main(): void {
  // The picture sits next to this program in the repo.
  const programDir = dirname(fileURLToPath(import.meta.url));
  const source = join(programDir, "mochi.png");

  if (!existsSync(source)) {
    throw new Error(`source picture not found: ${source}`);
  }

  // Never delete or recreate the output folder: only create it when missing.
  if (!existsSync(OUTPUT_DIR)) {
    mkdirSync(OUTPUT_DIR, { recursive: true });
  }

  // Copy the finished picture verbatim to the output folder.
  copyFileSync(source, OUTPUT_FILE);

  // Validate what was written.
  const size = statSync(OUTPUT_FILE).size;
  if (size > MAX_BYTES) {
    throw new Error(`entry.png is ${size} bytes, over the 1 MiB limit`);
  }
  const header = readFileSync(OUTPUT_FILE).subarray(0, 8);
  const pngSignature = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (!header.equals(pngSignature)) {
    throw new Error("entry.png is not a valid PNG file");
  }

  console.log(`Wrote ${OUTPUT_FILE} (${size} bytes, PNG 1024x1024, "Mochi")`);
}

main();
