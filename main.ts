// Cutest Cat Picture Showdown — u-mfnakmal-cutest-cat-picture-showdown-f9f5e429
//
// Writes one AI-generated picture of a cat to /output/entry.png (or
// $MAKEFUN_OUTPUT_DIR/entry.png): "Mochi", a ginger kitten caught mid-yawn,
// wedged in her favourite cardboard box, drawn from scratch with Python
// Pillow (headless Chromium cannot run on this machine).
//
// The program never deletes or recreates the output folder: it only creates
// the folder if missing and writes entry.png inside it.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const OUT_FILE = join(OUT_DIR, 'entry.png');
const SCRIPT = join(dirname(fileURLToPath(import.meta.url)), 'draw_cat.py');

function main(): void {
  if (!existsSync(OUT_DIR)) mkdirSync(OUT_DIR, { recursive: true });

  const r = spawnSync('python3', [SCRIPT, OUT_FILE], { stdio: 'inherit' });
  if (r.error) throw r.error;
  if (r.status !== 0) throw new Error(`draw_cat.py exited with ${r.status}`);

  const st = statSync(OUT_FILE);
  if (st.size > 1_048_576) {
    throw new Error(`entry.png is ${st.size} bytes, over the 1 MiB cap`);
  }
  console.log(`entry.png OK: ${st.size} bytes at ${OUT_FILE}`);
}

main();
