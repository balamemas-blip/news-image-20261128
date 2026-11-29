/**
 * main.ts — entry point for the news-image-20261128 submission.
 *
 * Copies the rendered front page (entry.png) into ./output/entry.png and
 * proves the copy is faithful: the source must be a real PNG (magic
 * bytes), must fit the 1 MiB bounty limit, and the copy must be
 * byte-for-byte identical to the source. Deterministic: running it twice
 * produces the same sha256 every time.
 *
 * Run with:  node main.ts
 * (Node stdlib only — no dependencies.)
 */

import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);
const MAX_BYTES = 1_048_576; // 1 MiB bounty limit

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, "entry.png");
const outputDir = join(here, "output");
const targetPath = join(outputDir, "entry.png");

function sha256Hex(data: Buffer): string {
  return createHash("sha256").update(data).digest("hex");
}

function fail(message: string): never {
  throw new Error(`main.ts: ${message}`);
}

// 1. Read the source image.
const source = readFileSync(sourcePath);

// 2. Validate: real PNG magic bytes.
if (!source.subarray(0, PNG_MAGIC.length).equals(PNG_MAGIC)) {
  fail("entry.png does not start with the PNG magic bytes");
}

// 3. Validate: within the 1 MiB size limit.
if (source.length > MAX_BYTES) {
  fail(
    `entry.png is ${source.length} bytes, over the ${MAX_BYTES} byte limit`,
  );
}

// 4. Copy into ./output.
mkdirSync(outputDir, { recursive: true });
copyFileSync(sourcePath, targetPath);

// 5. Verify the copy byte-for-byte.
const copied = readFileSync(targetPath);
if (!copied.equals(source)) {
  fail("output/entry.png differs from entry.png");
}

console.log(`source : ${sourcePath}`);
console.log(`output : ${targetPath}`);
console.log(`size   : ${source.length} bytes`);
console.log(`sha256 : ${sha256Hex(source)}`);
console.log("OK: PNG valid, within 1 MiB, copy verified byte-for-byte.");
