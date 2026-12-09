#!/usr/bin/env node
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import {
  CliUsageError,
  assertWritableOutput,
  encodePngRgba,
  parseNum,
  readImageRgba,
  sanitizeLogText,
  writeFileSafe,
} from './png_codec.mjs';

export const UPSTREAM_NOTICE =
  'Adapted from google-gemini/demolab (482f4ef68d6faf4daca4443aca7a63d073f8f21d, ' +
  'skills/nano-banana-parallax/scripts/layer_pipeline.mjs), Copyright 2026 Google LLC, ' +
  'Apache License 2.0 (see ./LICENSE-APACHE-2.0.txt). Local modifications: pure-stdlib ' +
  'PNG codec, contiguous solid-band inspection, FFmpeg libwebp probe, duplicate-path checks, ' +
  'and symlink/exclusive output guards.';

function boxSum2d(mask, width, height, radius) {
  const pad = radius + 1;
  const pw = width + 2 * radius + 1;
  const csum = new Int32Array(pw * (height + 2 * radius + 1));

  for (let y = 0; y < height; y++) {
    let rowSum = 0;
    const dst = (y + pad) * pw;
    const prev = dst - pw;
    for (let x = 0; x < width; x++) {
      rowSum += mask[y * width + x];
      csum[dst + x + pad] = csum[prev + x + pad] + rowSum;
    }
    for (let x = width; x < width + radius; x++) {
      csum[dst + x + pad] = csum[prev + x + pad] + rowSum;
    }
  }
  for (let y = height; y < height + radius; y++) {
    const dst = (y + pad) * pw;
    csum.copyWithin(dst, dst - pw, dst);
  }

  const win = 2 * radius + 1;
  const out = new Int32Array(width * height);
  for (let y = 0; y < height; y++) {
    const r1 = (y + win) * pw;
    const r0 = y * pw;
    for (let x = 0; x < width; x++) {
      out[y * width + x] = csum[r1 + x + win] - csum[r0 + x + win] - csum[r1 + x] + csum[r0 + x];
    }
  }
  return out;
}

function flipRgbaHorizontal(src, width, height) {
  const flipped = new Uint8Array(src.length);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const s = (y * width + x) * 4;
      const d = (y * width + (width - 1 - x)) * 4;
      flipped[d] = src[s];
      flipped[d + 1] = src[s + 1];
      flipped[d + 2] = src[s + 2];
      flipped[d + 3] = src[s + 3];
    }
  }
  return flipped;
}

function normalizeFsKey(p) {
  if (process.platform === 'darwin') return p.normalize('NFD').toLowerCase();
  if (process.platform === 'win32') return p.toLowerCase();
  return p;
}

function canonicalOutputKey(destPath) {
  const abs = path.isAbsolute(destPath) ? destPath : `${process.cwd()}${path.sep}${destPath}`;
  const pending = [];
  let cur = abs;
  while (true) {
    try {
      const real = fs.realpathSync.native(cur);
      const joined = pending.length ? path.join(real, ...pending.reverse()) : real;
      return normalizeFsKey(joined);
    } catch (err) {
      if (err.code !== 'ENOENT') break;
      const parent = path.dirname(cur);
      if (parent === cur) break;
      pending.push(path.basename(cur));
      cur = parent;
    }
  }
  return normalizeFsKey(abs);
}

export function findWebpEncoder() {
  const cwebp = spawnSync('cwebp', ['-version'], { encoding: 'utf8' });
  if (!cwebp.error && cwebp.status === 0) {
    return {
      bin: 'cwebp',
      preservesAlphaRgbHint: true,
      argsFn: (src, out) => ['-quiet', '-q', '88', '-alpha_q', '100', '-exact', src, '-o', out],
    };
  }
  const ff = spawnSync('ffmpeg', ['-hide_banner', '-encoders'], { encoding: 'utf8' });
  if (!ff.error && ff.status === 0 && /\blibwebp\b/.test(ff.stdout || '')) {
    return {
      bin: 'ffmpeg',
      preservesAlphaRgbHint: false,
      argsFn: (src, out) => ['-y', '-v', 'error', '-i', src, '-c:v', 'libwebp', '-quality', '88', out],
    };
  }
  return null;
}

async function encodeStagedWebp(encoder, srcPngBuf, webpOutPath) {
  const parent = path.dirname(webpOutPath);
  await fsp.mkdir(parent, { recursive: true });
  const directory = await fsp.realpath(parent);
  const stagingDir = await fsp.mkdtemp(path.join(directory, '.parallax-webp-'));
  const tmpSrcPng = path.join(stagingDir, 'source.png');
  const tmpWebp = path.join(stagingDir, 'out.webp');
  try {
    await fsp.writeFile(tmpSrcPng, srcPngBuf, { flag: 'wx' });
    const proc = spawnSync(encoder.bin, encoder.argsFn(tmpSrcPng, tmpWebp), { encoding: 'utf8' });
    if (proc.status !== 0) {
      throw new CliUsageError(
        `${encoder.bin} failed encoding WebP: ${String(proc.stderr || '').trim() || `exit ${proc.status}`}`
      );
    }
    return tmpWebp;
  } catch (err) {
    await fsp.rm(stagingDir, { recursive: true, force: true }).catch(() => {});
    throw err;
  }
}

async function publishStagedFile(tmpPath, targetPath, label, force) {
  const targetResolved = path.join(path.dirname(path.dirname(tmpPath)), path.basename(targetPath));
  if (!force) {
    assertWritableOutput(targetResolved, label, false);
    try {
      await fsp.link(tmpPath, targetResolved);
    } catch (err) {
      if (err.code === 'EEXIST') {
        throw new CliUsageError(`Refusing to overwrite existing ${label} (${targetPath}); pass --force.`);
      }
      throw err;
    }
  } else {
    assertWritableOutput(targetResolved, label, true);
    await fsp.rename(tmpPath, targetResolved);
  }
}

export async function cleanRgbaLayer(
  srcPath,
  outPngPath,
  {
    bleedRgb = [8, 22, 32],
    flipX = false,
    minNeighbors = 80,
    windowRadius = 12,
    splitFlanksOut = null,
    webpOutPath = null,
    force = false,
    quiet = false,
  } = {}
) {
  const planned = [
    ['out', outPngPath],
    ...(splitFlanksOut
      ? [
          ['split-left', splitFlanksOut[0]],
          ['split-right', splitFlanksOut[1]],
        ]
      : []),
    ...(webpOutPath ? [['webp-out', webpOutPath]] : []),
  ];
  const maxWindowPixels = (2 * windowRadius + 1) ** 2;
  if (minNeighbors > maxWindowPixels) {
    throw new CliUsageError(
      `--min-neighbors (${minNeighbors}) exceeds window size (${maxWindowPixels}) for --radius ${windowRadius}, which would erase all pixels.`
    );
  }
  const seen = new Set();
  for (const [label, dest] of planned) {
    assertWritableOutput(dest, label, force);
    const key = canonicalOutputKey(dest);
    if (seen.has(key)) {
      throw new CliUsageError(`Duplicate destination path for ${label}: ${dest}`);
    }
    seen.add(key);
  }

  let webpEncoder = null;
  if (webpOutPath) {
    webpEncoder = findWebpEncoder();
    if (!webpEncoder) {
      throw new CliUsageError('UNAVAILABLE: --webp-out requires cwebp or ffmpeg with libwebp on PATH.');
    }
  }

  const { width, height, data } = await readImageRgba(srcPath);
  const buf = flipX ? flipRgbaHorizontal(data, width, height) : Uint8Array.from(data);
  const total = width * height;
  const mask = new Uint8Array(total);
  for (let i = 0; i < total; i++) {
    mask[i] = buf[i * 4 + 3] > 10 ? 1 : 0;
  }

  const neighbors = boxSum2d(mask, width, height, windowRadius);
  const [br, bg, bb] = bleedRgb;
  const upperPixels = Math.floor(height / 2) * width;
  let despeckledPixels = 0;
  let zeroCount = 0;
  let upperZeroCount = 0;

  for (let i = 0; i < total; i++) {
    const idx = i * 4;
    if (buf[idx + 3] > 0 && neighbors[i] < minNeighbors) {
      buf[idx + 3] = 0;
      despeckledPixels++;
    }
    if (buf[idx + 3] === 0) {
      buf[idx] = br;
      buf[idx + 1] = bg;
      buf[idx + 2] = bb;
      zeroCount++;
      if (i < upperPixels) upperZeroCount++;
    }
  }

  if (zeroCount === total && despeckledPixels > 0) {
    throw new CliUsageError('Cleanup would remove every visible pixel. Lower --min-neighbors or increase --radius.');
  }

  const outPngBuf = encodePngRgba(width, height, buf);
  let leftPngBuf = null;
  let rightPngBuf = null;
  if (splitFlanksOut) {
    const mid = Math.floor(width / 2);
    const leftBuf = Uint8Array.from(buf);
    const rightBuf = Uint8Array.from(buf);
    for (let y = 0; y < height; y++) {
      for (let x = mid; x < width; x++) {
        const i = (y * width + x) * 4;
        leftBuf[i] = br;
        leftBuf[i + 1] = bg;
        leftBuf[i + 2] = bb;
        leftBuf[i + 3] = 0;
      }
      for (let x = 0; x < mid; x++) {
        const i = (y * width + x) * 4;
        rightBuf[i] = br;
        rightBuf[i + 1] = bg;
        rightBuf[i + 2] = bb;
        rightBuf[i + 3] = 0;
      }
    }
    leftPngBuf = encodePngRgba(width, height, leftBuf);
    rightPngBuf = encodePngRgba(width, height, rightBuf);
  }

  let stagedWebp = null;
  if (webpOutPath && webpEncoder) {
    stagedWebp = await encodeStagedWebp(webpEncoder, outPngBuf, webpOutPath);
  }
  try {
    await writeFileSafe(outPngPath, outPngBuf, 'out', force);
    if (splitFlanksOut) {
      await writeFileSafe(splitFlanksOut[0], leftPngBuf, 'split-left', force);
      await writeFileSafe(splitFlanksOut[1], rightPngBuf, 'split-right', force);
    }
    if (stagedWebp) {
      await publishStagedFile(stagedWebp, webpOutPath, 'webp-out', force);
    }
  } finally {
    if (stagedWebp) await fsp.rm(path.dirname(stagedWebp), { recursive: true, force: true }).catch(() => {});
  }

  const transparentPct = Number(((100 * zeroCount) / total).toFixed(1));
  const upperHalfOpenPct = upperPixels ? Number(((100 * upperZeroCount) / upperPixels).toFixed(1)) : 0;
  const result = {
    status: 'PASS',
    out: path.resolve(outPngPath),
    ...(webpOutPath
      ? {
          webpOut: path.resolve(webpOutPath),
          webpEncoder: webpEncoder.bin,
          webpPreservesAlphaRgbHint: webpEncoder.preservesAlphaRgbHint,
          webpLossless: false,
        }
      : {}),
    ...(splitFlanksOut
      ? {
          splitLeft: path.resolve(splitFlanksOut[0]),
          splitRight: path.resolve(splitFlanksOut[1]),
        }
      : {}),
    width,
    height,
    flipX,
    despeckledPixels,
    transparentPct,
    upperHalfOpenPct,
  };
  if (!quiet) {
    console.log(
      `Cleaned RGBA layer -> ${outPngPath} (${width}x${height}, transparent=${transparentPct}%, ` +
        `upper_half_open=${upperHalfOpenPct}%, despeckled=${despeckledPixels}${flipX ? ', flipped_x=true' : ''})`
    );
  }
  return result;
}

function spanExtent(arr, denom, thresh) {
  let first = -1;
  let last = -1;
  for (let i = 0; i < arr.length; i++) {
    if (arr[i] / denom > thresh) {
      if (first === -1) first = i;
      last = i;
    }
  }
  return first === -1
    ? null
    : {
        startPct: Number(((first / arr.length) * 100).toFixed(2)),
        endPct: Number((((last + 1) / arr.length) * 100).toFixed(2)),
        label: `${((first / arr.length) * 100).toFixed(2)}% .. ${(((last + 1) / arr.length) * 100).toFixed(2)}%`,
      };
}

function contiguousRuns(arr, denom, thresh) {
  const runs = [];
  let start = -1;
  for (let i = 0; i <= arr.length; i++) {
    const ok = i < arr.length && arr[i] / denom > thresh;
    if (ok && start === -1) {
      start = i;
    } else if (!ok && start !== -1) {
      const end = i - 1;
      const startPct = Number(((start / arr.length) * 100).toFixed(2));
      const endPct = Number((((end + 1) / arr.length) * 100).toFixed(2));
      const widthPx = end - start + 1;
      runs.push({
        startPx: start,
        endPx: end,
        widthPx,
        startPct,
        endPct,
        widthPct: Number(((widthPx / arr.length) * 100).toFixed(2)),
        label: `${startPct.toFixed(2)}% .. ${endPct.toFixed(2)}%`,
      });
      start = -1;
    }
  }
  return runs;
}

export async function inspectAlphaBounds(rgbaPath, { quiet = false } = {}) {
  const { width, height, data } = await readImageRgba(rgbaPath);
  const colSolid = new Int32Array(width);
  const rowSolid = new Int32Array(height);
  const colVis = new Int32Array(width);
  const rowVis = new Int32Array(height);
  let zeros = 0;
  let bL = 0;
  let bR = 0;
  let bT = 0;
  let bB = 0;

  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const a = data[(y * width + x) * 4 + 3];
      if (a === 0) zeros++;
      if (a > 240) {
        colSolid[x]++;
        rowSolid[y]++;
      }
      if (a > 20) {
        colVis[x]++;
        rowVis[y]++;
      }
      if (a > 200) {
        if (x < 4) bL++;
        if (x >= width - 4) bR++;
        if (y < 4) bT++;
        if (y >= height - 4) bB++;
      }
    }
  }

  const bw = height * Math.min(4, width);
  const bh = width * Math.min(4, height);
  const anchored = [
    bL / bw > 0.06 && 'left',
    bR / bw > 0.06 && 'right',
    bT / bh > 0.06 && 'top',
    bB / bh > 0.06 && 'bottom',
  ].filter(Boolean);

  const transparentPct = Number(((100 * zeros) / (width * height)).toFixed(1));
  const visibleXSpan = spanExtent(colVis, height, 0.05);
  const visibleYSpan = spanExtent(rowVis, width, 0.05);
  const solidXBands = contiguousRuns(colSolid, height, 0.85);
  const solidYBands = contiguousRuns(rowSolid, width, 0.85);
  const widest = (runs) =>
    runs.length ? runs.reduce((best, r) => (r.widthPx > best.widthPx ? r : best)) : null;
  const solidXBand = widest(solidXBands);
  const solidYBand = widest(solidYBands);

  if (!quiet) {
    console.log(`${sanitizeLogText(path.basename(rgbaPath))}: ${width}x${height}, transparent=${transparentPct}%`);
    console.log(`  anchored outer borders: ${anchored.length ? anchored.join(', ') : 'NONE (warning: floating island!)'}`);
    if (visibleXSpan) console.log(`  visible X span (>5%):  ${visibleXSpan.label}`);
    if (visibleYSpan) console.log(`  visible Y span (>5%):  ${visibleYSpan.label}`);
    if (solidXBands.length) console.log(`  solid X bands (>85%): ${solidXBands.map((b) => b.label).join(', ')}`);
    if (solidYBands.length) console.log(`  solid Y bands (>85%): ${solidYBands.map((b) => b.label).join(', ')}`);
  }

  return {
    file: path.resolve(rgbaPath),
    width,
    height,
    transparentPct,
    anchored,
    floatingIsland: anchored.length === 0,
    visibleXSpan,
    visibleYSpan,
    solidXBands,
    solidYBands,
    solidXBand,
    solidYBand,
  };
}

function printHelp() {
  console.log(`Usage: node rgba_layers.mjs <subcommand> [options]

Subcommands:
  clean-rgba      Despeckle alpha islands, fill edge-bleed RGB on alpha=0, mirror or split doors
                  --src <png> --out <png> [--bleed R,G,B] [--flip-x]
                  [--radius 12] [--min-neighbors 80]
                  [--split-left <png> --split-right <png>] [--webp-out <webp>] [--force] [--json]
                  (lossy cwebp -exact retains approximate alpha=0 RGB; use PNG for bit-exact edge bleed; ffmpeg libwebp may drop alpha=0 RGB)

  inspect-alpha   Measure anchored borders, visible spans, and contiguous solid >85% wipe spines
                  --src <png> [--require-anchored] [--json]`);
}

function requireVal(values, name) {
  if (!String(values[name] ?? '').trim()) {
    throw new CliUsageError(`Missing required argument: --${name}`);
  }
  return values[name];
}

async function main() {
  const [cmd, ...rest] = process.argv.slice(2);
  if (!cmd || cmd === '-h' || cmd === '--help') {
    printHelp();
    return;
  }

  const cmdOpts = {
    'clean-rgba': {
      help: { type: 'boolean', short: 'h' },
      src: { type: 'string' },
      out: { type: 'string' },
      bleed: { type: 'string' },
      'flip-x': { type: 'boolean' },
      radius: { type: 'string' },
      'min-neighbors': { type: 'string' },
      'split-left': { type: 'string' },
      'split-right': { type: 'string' },
      'webp-out': { type: 'string' },
      force: { type: 'boolean' },
      json: { type: 'boolean' },
    },
    'inspect-alpha': {
      help: { type: 'boolean', short: 'h' },
      src: { type: 'string' },
      'require-anchored': { type: 'boolean' },
      json: { type: 'boolean' },
    },
  };

  if (!cmdOpts[cmd]) {
    throw new CliUsageError(`Unknown subcommand: ${cmd}`);
  }

  let values;
  try {
    ({ values } = parseArgs({ args: rest, options: cmdOpts[cmd], strict: true }));
  } catch (err) {
    throw new CliUsageError(err.message);
  }
  if (values.help) {
    printHelp();
    return;
  }

  if (cmd === 'clean-rgba') {
    const bleedParts = String(values.bleed ?? '8,22,32').split(',');
    if (bleedParts.length !== 3 || bleedParts.some((p) => !/^\d+$/.test(p.trim()))) {
      throw new CliUsageError(`Invalid --bleed "${values.bleed}". Expected R,G,B integers in 0..255.`);
    }
    const bleedRgb = bleedParts.map((p) => Math.round(parseNum(p, '--bleed', 0, 255)));
    const hasL = values['split-left'] !== undefined;
    const hasR = values['split-right'] !== undefined;
    if (hasL !== hasR) {
      throw new CliUsageError('Both --split-left and --split-right must be provided together.');
    }
    const radius = values.radius !== undefined ? Math.round(parseNum(values.radius, '--radius', 1, 64)) : 12;
    const minNeighbors =
      values['min-neighbors'] !== undefined
        ? Math.round(parseNum(values['min-neighbors'], '--min-neighbors', 0, 10000))
        : 80;

    if (values['webp-out'] !== undefined && !String(values['webp-out']).trim()) {
      throw new CliUsageError('Missing value for --webp-out.');
    }

    const result = await cleanRgbaLayer(requireVal(values, 'src'), requireVal(values, 'out'), {
      bleedRgb,
      flipX: Boolean(values['flip-x']),
      windowRadius: radius,
      minNeighbors,
      splitFlanksOut: hasL ? [requireVal(values, 'split-left'), requireVal(values, 'split-right')] : null,
      webpOutPath: values['webp-out'] !== undefined ? values['webp-out'].trim() : null,
      force: Boolean(values.force),
      quiet: Boolean(values.json),
    });
    if (values.json) console.log(JSON.stringify(result, null, 2));
  } else {
    const report = await inspectAlphaBounds(requireVal(values, 'src'), { quiet: Boolean(values.json) });
    const passed = !values['require-anchored'] || !report.floatingIsland;
    if (values.json) {
      console.log(JSON.stringify({ status: passed ? 'PASS' : 'FAIL', ...report }, null, 2));
    }
    if (!passed) process.exitCode = 1;
  }
}

function realpathSafe(p) {
  try {
    return fs.realpathSync(p);
  } catch {
    return path.resolve(p);
  }
}

if (process.argv[1] && realpathSafe(process.argv[1]) === realpathSafe(fileURLToPath(import.meta.url))) {
  main().catch((err) => {
    console.error(`Error: ${sanitizeLogText(err.message)}`);
    process.exitCode = 2;
  });
}
