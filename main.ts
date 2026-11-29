// Entry program for make.fun bounty news-image-20261128.
// Copies the pre-drawn front page (entry.png, in this repository) into the
// output directory. Pure file copy: no network, no randomness, no clock.
// Running it twice writes byte-identical output.
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");

// Output path: first CLI argument wins (a file path, or a directory that
// will hold entry.png); otherwise MAKEFUN_OUTPUT_DIR; otherwise /output.
const arg = process.argv[2];
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const target = arg
  ? (arg.endsWith(".png") ? arg : join(arg, "entry.png"))
  : join(outDir, "entry.png");

const bytes = readFileSync(source);
if (bytes.length < 8 || bytes[0] !== 0x89 || bytes[1] !== 0x50 ||
    bytes[2] !== 0x4e || bytes[3] !== 0x47) {
  throw new Error("entry.png is not a PNG file");
}
if (bytes.length > 1048576) {
  throw new Error("entry.png is larger than 1 MiB: " + bytes.length);
}

mkdirSync(dirname(target), { recursive: true });
copyFileSync(source, target);
const written = statSync(target).size;
if (written !== bytes.length) {
  throw new Error("short copy: wrote " + written + " of " + bytes.length);
}
// Verify the copy: read the written file back and compare byte-for-byte
// against the source, so a silent write error can never pass unnoticed.
const writtenBytes = readFileSync(target);
if (writtenBytes.length !== bytes.length ||
    !writtenBytes.equals(bytes)) {
  throw new Error("copy verification failed: written file differs from source");
}
console.log("wrote " + target + " (" + written + " bytes)");
