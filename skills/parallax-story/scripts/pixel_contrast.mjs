#!/usr/bin/env node
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import {
  CliUsageError,
  assertRegularFileNoSymlink,
  assertWritableOutput,
  decodePngRgba,
  encodePngRgba,
  parseNum,
  readImageRgba,
  sanitizeLogText,
  UnsupportedPngFeatureError,
  writeFileSafe,
} from './png_codec.mjs';

export {
  CliUsageError,
  UnsupportedPngFeatureError,
  parseNum,
  sanitizeLogText,
  assertRegularFileNoSymlink,
  assertWritableOutput,
  writeFileSafe,
  decodePngRgba,
  encodePngRgba,
  readImageRgba,
};

export const UPSTREAM_NOTICE =
  'Adapted from google-gemini/demolab (482f4ef68d6faf4daca4443aca7a63d073f8f21d, ' +
  'skills/nano-banana-parallax/scripts/layer_pipeline.mjs), Copyright 2026 Google LLC, ' +
  'Apache License 2.0 (see ./LICENSE-APACHE-2.0.txt). Local modifications: pure-stdlib ' +
  'PNG codec, CSS Color 4 parsing, WCAG 2.1 0.04045 sRGB threshold, background-only audit, ' +
  'fail-closed single-screenshot estimate, and symlink/output guards.';

const WEIGHT_MAP = { normal: 400, bold: 700, bolder: 700, lighter: 300 };
const HEX_RE = /^#([0-9a-f]{3}|[0-9a-f]{4}|[0-9a-f]{6}|[0-9a-f]{8})$/i;

const LIN_LUT = Float64Array.from({ length: 256 }, (_, i) => {
  const c = i / 255;
  return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
});

function rgbLuma(r, g, b) {
  return 0.2126 * LIN_LUT[r] + 0.7152 * LIN_LUT[g] + 0.0722 * LIN_LUT[b];
}

function wcagRatio(l1, l2) {
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
}

export function parseCssColor(raw) {
  const text = String(raw ?? '').trim();
  const hexM = HEX_RE.exec(text);
  if (hexM) {
    let h = hexM[1];
    if (h.length <= 4) h = h.replace(/(.)/g, '$1$1');
    return [
      parseInt(h.slice(0, 2), 16),
      parseInt(h.slice(2, 4), 16),
      parseInt(h.slice(4, 6), 16),
      h.length === 8 ? parseInt(h.slice(6, 8), 16) / 255 : 1,
    ];
  }
  const fnM = /^rgba?\(([^)]+)\)$/i.exec(text);
  if (fnM) {
    const inner = fnM[1].trim();
    let rgbTokens;
    let alphaToken;
    if (inner.includes(',')) {
      if (inner.includes('/')) throw new CliUsageError(`Unsupported color format: ${JSON.stringify(raw)}`);
      const parts = inner.split(',').map((p) => p.trim());
      if (parts.length !== 3 && parts.length !== 4) {
        throw new CliUsageError(`Unsupported color format: ${JSON.stringify(raw)}`);
      }
      rgbTokens = parts.slice(0, 3);
      alphaToken = parts[3];
    } else {
      const slashParts = inner.split('/').map((p) => p.trim());
      if (slashParts.length > 2) throw new CliUsageError(`Unsupported color format: ${JSON.stringify(raw)}`);
      rgbTokens = slashParts[0].split(/\s+/).filter(Boolean);
      if (rgbTokens.length !== 3) throw new CliUsageError(`Unsupported color format: ${JSON.stringify(raw)}`);
      alphaToken = slashParts[1];
      if (slashParts.length === 2 && !alphaToken) {
        throw new CliUsageError(`Unsupported color format: ${JSON.stringify(raw)}`);
      }
    }
    const ch = rgbTokens.map((tok) =>
      tok.endsWith('%')
        ? Math.round((parseNum(tok.slice(0, -1), `RGB channel in "${raw}"`, 0, 100) / 100) * 255)
        : Math.round(parseNum(tok, `RGB channel in "${raw}"`, 0, 255))
    );
    let a = 1;
    if (alphaToken !== undefined) {
      a = alphaToken.endsWith('%')
        ? parseNum(alphaToken.slice(0, -1), `alpha in "${raw}"`, 0, 100) / 100
        : parseNum(alphaToken, `alpha in "${raw}"`, 0, 1);
    }
    return [...ch, a];
  }
  throw new CliUsageError(`Unsupported color format: ${JSON.stringify(raw)}`);
}

function percentileSorted(arr, q) {
  if (arr.length <= 1) return arr[0] ?? 0;
  const idx = (q / 100) * (arr.length - 1);
  const lo = Math.floor(idx);
  const hi = Math.ceil(idx);
  return lo === hi ? arr[lo] : arr[lo] + (idx - lo) * (arr[hi] - arr[lo]);
}

const COORDS_MODES = new Set(['auto', 'px', 'norm']);

function resolveBoxPixels(region, imgW, imgH, coordsMode = 'auto') {
  const shouldScale = (vals) =>
    coordsMode === 'norm' || (coordsMode === 'auto' && Math.max(...vals.map(Math.abs)) <= 1.05);
  let x0;
  let y0;
  let x1;
  let y1;
  if ('x0' in region && 'y0' in region && 'x1' in region && 'y1' in region) {
    [x0, y0, x1, y1] = ['x0', 'y0', 'x1', 'y1'].map((k) => parseNum(region[k], k));
    if (x1 <= x0 || y1 <= y0) {
      throw new CliUsageError(`Invalid box bounds for "${sanitizeLogText(region.label || 'text')}": x1<=x0 or y1<=y0.`);
    }
    if (shouldScale([x0, y0, x1, y1])) {
      x0 *= imgW;
      x1 *= imgW;
      y0 *= imgH;
      y1 *= imgH;
    }
  } else {
    let [x, y, w, h] = ['x', 'y', 'w', 'h'].map((k) => parseNum(region[k], k));
    if (w <= 0 || h <= 0) {
      throw new CliUsageError(`Invalid box dimensions for "${sanitizeLogText(region.label || 'text')}": w<=0 or h<=0.`);
    }
    if (shouldScale([x, y, w, h])) {
      x *= imgW;
      w *= imgW;
      y *= imgH;
      h *= imgH;
    }
    x0 = x;
    y0 = y;
    x1 = x + w;
    y1 = y + h;
  }
  const ix0 = Math.max(0, Math.min(imgW, Math.round(x0)));
  const iy0 = Math.max(0, Math.min(imgH, Math.round(y0)));
  const ix1 = Math.max(0, Math.min(imgW, Math.round(x1)));
  const iy1 = Math.max(0, Math.min(imgH, Math.round(y1)));
  if (ix1 <= ix0 || iy1 <= iy0) {
    throw new CliUsageError(
      `Region "${sanitizeLogText(region.label || 'text')}" has empty intersection with ${imgW}x${imgH} image.`
    );
  }
  return [ix0, iy0, ix1, iy1];
}

function sampleRgb(rgba, i, matteRgb, regionLabel) {
  const a = rgba[i + 3];
  const r = rgba[i];
  const g = rgba[i + 1];
  const b = rgba[i + 2];
  if (a === 255) return [r, g, b];
  if (!matteRgb) {
    throw new CliUsageError(
      `Region "${regionLabel}" contains translucent pixels (alpha < 255); capture an opaque screenshot or pass --matte <color>.`
    );
  }
  const pa = a / 255;
  return [
    Math.round(pa * r + (1 - pa) * matteRgb[0]),
    Math.round(pa * g + (1 - pa) * matteRgb[1]),
    Math.round(pa * b + (1 - pa) * matteRgb[2]),
  ];
}

function patchBgStats(
  rgba,
  imgW,
  x0,
  y0,
  x1,
  y1,
  fgRgb,
  fgAlpha,
  fgLuma,
  maskGlyphs = true,
  matteRgb = null,
  regionLabel = 'text'
) {
  const [fr, fg, fb] = fgRgb;
  const threshSq = 38 * 38;
  const w = x1 - x0;
  const total = (y1 - y0) * w;
  const translucent = fgAlpha < 0.999;

  let [mr, mg, mb] = fgRgb;
  if (maskGlyphs && translucent && total > 0) {
    const step = Math.max(1, Math.floor(total / 256));
    const sr = [];
    const sg = [];
    const sb = [];
    for (let p = 0; p < total; p += step) {
      const i = ((y0 + Math.floor(p / w)) * imgW + x0 + (p % w)) * 4;
      const [r, g, b] = sampleRgb(rgba, i, matteRgb, regionLabel);
      sr.push(r);
      sg.push(g);
      sb.push(b);
    }
    const med = (a) => a.sort((x, y) => x - y)[a.length >> 1];
    mr = fgAlpha * fr + (1 - fgAlpha) * med(sr);
    mg = fgAlpha * fg + (1 - fgAlpha) * med(sg);
    mb = fgAlpha * fb + (1 - fgAlpha) * med(sb);
  }

  let bgCount = total;
  if (maskGlyphs) {
    bgCount = 0;
    for (let y = y0; y < y1; y++) {
      for (let x = x0; x < x1; x++) {
        const i = (y * imgW + x) * 4;
        const [r, g, b] = sampleRgb(rgba, i, matteRgb, regionLabel);
        const dr = r - mr;
        const dg = g - mg;
        const db = b - mb;
        if (dr * dr + dg * dg + db * db > threshSq) bgCount++;
      }
    }
  }

  const useAll = !maskGlyphs || bgCount < Math.max(20, Math.floor(0.45 * total));
  const count = useAll ? total : bgCount;
  const ratios = new Float64Array(count);
  const lumas = new Float64Array(count);
  const rs = new Uint8Array(count);
  const gs = new Uint8Array(count);
  const bs = new Uint8Array(count);

  let k = 0;
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const i = (y * imgW + x) * 4;
      const [r, g, b] = sampleRgb(rgba, i, matteRgb, regionLabel);
      if (!useAll) {
        const dr = r - mr;
        const dg = g - mg;
        const db = b - mb;
        if (dr * dr + dg * dg + db * db <= threshSq) continue;
      }
      const bgLuma = rgbLuma(r, g, b);
      const effFgLuma = translucent
        ? rgbLuma(
            Math.round(fgAlpha * fr + (1 - fgAlpha) * r),
            Math.round(fgAlpha * fg + (1 - fgAlpha) * g),
            Math.round(fgAlpha * fb + (1 - fgAlpha) * b)
          )
        : fgLuma;
      lumas[k] = bgLuma;
      ratios[k] = wcagRatio(effFgLuma, bgLuma);
      rs[k] = r;
      gs[k] = g;
      bs[k] = b;
      k++;
    }
  }

  ratios.sort();
  rs.sort();
  gs.sort();
  bs.sort();
  let sum = 0;
  for (let i = 0; i < count; i++) sum += lumas[i];
  const mean = count ? sum / count : 0;
  let sq = 0;
  for (let i = 0; i < count; i++) sq += (lumas[i] - mean) ** 2;

  return {
    ratios,
    std: count ? Math.sqrt(sq / count) : 0,
    medBgRgb: [rs, gs, bs].map((c) => Math.round(percentileSorted(c, 50))),
    total,
    usedCount: count,
  };
}

function evaluateRegion(
  data,
  imgW,
  [x0, y0, x1, y1],
  fgRgb,
  fgAlpha,
  fgLuma,
  reqRatio,
  reqWorst,
  maxLumaStd,
  skipBusy,
  maskGlyphs,
  matteRgb,
  regionLabel
) {
  const main = patchBgStats(
    data, imgW, x0, y0, x1, y1, fgRgb, fgAlpha, fgLuma, maskGlyphs, matteRgb, regionLabel
  );
  const medRatio = percentileSorted(main.ratios, 50);
  const worstP15 = percentileSorted(main.ratios, 15);
  const bgStd = main.std;

  const boxW = x1 - x0;
  const boxH = y1 - y0;
  const botY0 = Math.max(y0, Math.min(y1 - 1, y0 + Math.floor(boxH * 0.7)));
  const bot = patchBgStats(
    data, imgW, x0, botY0, x1, y1, fgRgb, fgAlpha, fgLuma, maskGlyphs, matteRgb, regionLabel
  );
  const lastLineMed = percentileSorted(bot.ratios, 50);
  const lastLineP20 = percentileSorted(bot.ratios, 20);

  let worstCellMed = medRatio;
  if (boxW >= 30 && boxH >= 16) {
    const cols = boxW >= 90 ? 3 : 2;
    for (let r = 0; r < 2; r++) {
      const cy0 = y0 + Math.round((boxH * r) / 2);
      const cy1 = y0 + Math.round((boxH * (r + 1)) / 2);
      for (let c = 0; c < cols; c++) {
        const cx0 = x0 + Math.round((boxW * c) / cols);
        const cx1 = x0 + Math.round((boxW * (c + 1)) / cols);
        if (cx1 > cx0 && cy1 > cy0) {
          const cell = patchBgStats(
            data, imgW, cx0, cy0, cx1, cy1, fgRgb, fgAlpha, fgLuma, maskGlyphs, matteRgb, regionLabel
          );
          worstCellMed = Math.min(worstCellMed, percentileSorted(cell.ratios, 50));
        }
      }
    }
  }

  const reasons = [];
  const metricsOk = [medRatio, worstP15, worstCellMed, lastLineMed, lastLineP20, bgStd].every(Number.isFinite);
  if (!metricsOk) {
    reasons.push('non-finite contrast metric');
  } else {
    if (medRatio < reqRatio) reasons.push(`median ${medRatio.toFixed(2)}:1 < ${reqRatio.toFixed(2)}:1`);
    if (worstP15 < reqWorst) reasons.push(`worst-15% ${worstP15.toFixed(2)}:1 < ${reqWorst.toFixed(2)}:1`);
    if (worstCellMed < reqWorst) reasons.push(`worst-subcell ${worstCellMed.toFixed(2)}:1 < ${reqWorst.toFixed(2)}:1`);
    if (lastLineP20 < reqWorst) reasons.push(`last-line(bot-30%) ${lastLineP20.toFixed(2)}:1 < ${reqWorst.toFixed(2)}:1`);
    if (!skipBusy && bgStd > maxLumaStd) {
      reasons.push(`crosses horizon/busy edge (bg_std=${bgStd.toFixed(2)} > ${maxLumaStd.toFixed(2)})`);
    }
  }
  return {
    medRatio,
    worstCellMed,
    worstP15,
    lastLineMed,
    lastLineP20,
    bgStd,
    medBgRgb: main.medBgRgb,
    maskedFraction: main.total ? (main.total - main.usedCount) / main.total : 0,
    reasons,
  };
}

export async function checkPixelContrast(
  imagePath,
  regions,
  {
    bgImagePath = null,
    matteColor = null,
    coordsMode = 'auto',
    minRatioOverride = null,
    worstFactor = 0.85,
    maxLumaStd = 0.2,
    allowBusyBg = false,
    quiet = false,
  } = {}
) {
  if (!Array.isArray(regions) || regions.length === 0) {
    throw new CliUsageError('Provide at least one contrast region.');
  }
  if (!COORDS_MODES.has(coordsMode)) {
    throw new CliUsageError(`Invalid --coords "${coordsMode}"; expected auto, px, or norm.`);
  }
  if (minRatioOverride !== null && minRatioOverride !== undefined) {
    minRatioOverride = parseNum(minRatioOverride, '--min-ratio', 0, Infinity, true);
  }
  worstFactor = parseNum(worstFactor, 'worstFactor', 0, 1, true);
  maxLumaStd = parseNum(maxLumaStd, '--max-luma-std', 0, 1);
  let matteRgb = null;
  if (matteColor !== null && matteColor !== undefined && String(matteColor).trim() !== '') {
    const [mr, mg, mb, ma] = parseCssColor(matteColor);
    if (ma < 0.999) throw new CliUsageError('--matte color must be opaque.');
    matteRgb = [mr, mg, mb];
  }
  if (!imagePath && !bgImagePath) {
    throw new CliUsageError('Provide imagePath or bgImagePath.');
  }

  const img = imagePath ? await readImageRgba(imagePath) : null;
  const bg = bgImagePath ? await readImageRgba(bgImagePath) : null;
  if (img && bg && (img.width !== bg.width || img.height !== bg.height)) {
    throw new CliUsageError(
      `--bg-image dimensions ${bg.width}x${bg.height} do not match --image ${img.width}x${img.height}.`
    );
  }
  const { width: imgW, height: imgH, data } = bg || img;
  const mode = bg ? 'background-only' : 'single-screenshot-estimate';
  const displayName = path.basename(bgImagePath || imagePath);
  if (!quiet) {
    console.log(`Pixel-contrast audit [${mode}] on ${displayName} (${imgW}x${imgH}):`);
  }

  let allPassed = true;
  let anyInconclusive = false;
  const results = [];

  for (const region of regions) {
    const label = sanitizeLogText(region.label || 'text') || 'text';
    const [fr, fg, fb, fgAlpha] = parseCssColor(region.color);
    const fgRgb = [fr, fg, fb];
    const fontSize =
      region.fontSize != null && region.fontSize !== ''
        ? parseNum(String(region.fontSize).trim().replace(/px$/i, ''), 'fontSize', 0, Infinity, true)
        : 16;
    const rawW = String(region.fontWeight ?? 400).trim().toLowerCase();
    const fontWeight = Object.hasOwn(WEIGHT_MAP, rawW)
      ? WEIGHT_MAP[rawW]
      : Math.round(parseNum(rawW, 'fontWeight', 1, 1000));
    const isLarge = fontSize >= 24 || (fontSize >= 18.66 && fontWeight >= 700);
    const reqRatio =
      minRatioOverride ??
      (region.minRatio != null
        ? parseNum(region.minRatio, `${label}.minRatio`, 0, Infinity, true)
        : isLarge
          ? 3.0
          : 4.5);
    const reqWorst = reqRatio * worstFactor;
    const box = resolveBoxPixels(region, imgW, imgH, coordsMode);
    const [x0, y0, x1, y1] = box;
    const fgLuma = rgbLuma(fr, fg, fb);
    if (region.allowBusyBg !== undefined && typeof region.allowBusyBg !== 'boolean') {
      throw new CliUsageError(`${label}.allowBusyBg must be a Boolean.`);
    }
    const skipBusy = allowBusyBg || region.allowBusyBg === true;

    let chosen;
    let passed;
    let inconclusive = false;
    if (bg) {
      chosen = evaluateRegion(
        data, imgW, box, fgRgb, fgAlpha, fgLuma, reqRatio, reqWorst, maxLumaStd, skipBusy, false, matteRgb, label
      );
      passed = chosen.reasons.length === 0;
    } else {
      const masked = evaluateRegion(
        data, imgW, box, fgRgb, fgAlpha, fgLuma, reqRatio, reqWorst, maxLumaStd, skipBusy, true, matteRgb, label
      );
      const unmasked = evaluateRegion(
        data, imgW, box, fgRgb, fgAlpha, fgLuma, reqRatio, reqWorst, maxLumaStd, skipBusy, false, matteRgb, label
      );
      if (unmasked.reasons.length === 0) {
        chosen = unmasked;
        passed = true;
      } else if (masked.reasons.length > 0) {
        chosen = masked;
        passed = false;
      } else {
        inconclusive = true;
        anyInconclusive = true;
        passed = false;
        chosen = {
          ...unmasked,
          reasons: [
            'inconclusive single-screenshot estimate: glyph masking excluded foreground-colored ' +
              'pixels that fail unmasked contrast; re-run with --bg-image for exact sampling',
            ...unmasked.reasons,
          ],
        };
      }
    }

    results.push({ label, passed, inconclusive, reqRatio, ...chosen });
    const metrics =
      `med=${chosen.medRatio.toFixed(2)}:1 cell_min=${chosen.worstCellMed.toFixed(2)}:1 ` +
      `p15=${chosen.worstP15.toFixed(2)}:1 last_line=${chosen.lastLineMed.toFixed(2)}:1` +
      `(p20=${chosen.lastLineP20.toFixed(2)}:1) std=${chosen.bgStd.toFixed(2)}`;
    if (!passed) {
      allPassed = false;
      if (!quiet) {
        const tag = inconclusive ? 'INCONCLUSIVE' : 'FAIL';
        const fgTag = `${fgRgb.join(', ')}${fgAlpha < 0.999 ? `, a=${fgAlpha.toFixed(2)}` : ''}`;
        console.log(
          `  [${tag}] ${label} (${Math.round(fontSize)}px, box=${x0},${y0}..${x1},${y1}): ` +
            `fg=(${fgTag}) bg_med=(${chosen.medBgRgb.join(', ')}) | ${metrics} -> ${chosen.reasons.join('; ')}`
        );
      }
    } else if (!quiet) {
      console.log(`  [PASS] ${label} (${Math.round(fontSize)}px, box=${x0},${y0}..${x1},${y1}): ${metrics}`);
    }
  }

  if (!quiet) {
    const definiteFail = results.some((r) => !r.passed && !r.inconclusive);
    const tail = allPassed
      ? 'PIXEL-CONTRAST AUDIT PASSED.'
      : definiteFail
        ? 'PIXEL-CONTRAST AUDIT FAILED.'
        : 'PIXEL-CONTRAST AUDIT INCONCLUSIVE (pass --bg-image for authoritative background check).';
    console.log(tail);
  }
  return { passed: allPassed, inconclusive: anyInconclusive, mode, width: imgW, height: imgH, results };
}

function printHelp() {
  console.log(`Usage: node pixel_contrast.mjs (--image <png> | --bg-image <png>) [--boxes <json>]... [--region spec]...

Audit WCAG 2.1 pixel contrast behind text boxes (median, worst-15%, 3x2 sub-cells,
bottom-30% last-line clearance, and background luminance std dev).

Options:
  --image <path>         Screenshot PNG path (non-PNG or non-8-bit/interlaced converts via ffmpeg)
  --bg-image <path>      Clean background-only PNG (disables glyph masking for exact audit)
  --matte <color>        Opaque CSS backing color for translucent PNGs (default: reject alpha < 255)
  --coords <mode>        Coordinate mode: auto (default), px (raw pixels), or norm (0..1)
  --boxes <path>         JSON file containing { boxes: [...] } or [...]
  --region <spec>        'label|color|x0,y0,x1,y1[|fontSize[|fontWeight]]'
  --min-ratio <num>      Override required WCAG contrast ratio
  --max-luma-std <num>   Max background luminance std dev (default: 0.20)
  --allow-busy-bg        Skip bg_std check globally for all audited regions
  --json                 Print machine-readable JSON result
  -h, --help             Show this help`);
}

function parseRegionSpec(spec) {
  const parts = spec.split('|').map((p) => p.trim());
  if (parts.length < 3) {
    throw new CliUsageError("Region format: 'label|color|x0,y0,x1,y1[|fontSize[|fontWeight]]'");
  }
  const coords = parts[2].split(',').map((v) => parseNum(v, 'region coordinate'));
  if (coords.length !== 4) {
    throw new CliUsageError(`Expected 4 coordinates in ${JSON.stringify(parts[2])}`);
  }
  return {
    label: parts[0],
    color: parts[1],
    x0: coords[0],
    y0: coords[1],
    x1: coords[2],
    y1: coords[3],
    ...(parts[3] ? { fontSize: parts[3] } : {}),
    ...(parts[4] ? { fontWeight: parts[4] } : {}),
  };
}

async function main() {
  let values;
  try {
    ({ values } = parseArgs({
      args: process.argv.slice(2),
      options: {
        help: { type: 'boolean', short: 'h' },
        image: { type: 'string' },
        'bg-image': { type: 'string' },
        matte: { type: 'string' },
        coords: { type: 'string' },
        boxes: { type: 'string', multiple: true },
        region: { type: 'string', multiple: true },
        'min-ratio': { type: 'string' },
        'max-luma-std': { type: 'string' },
        'allow-busy-bg': { type: 'boolean' },
        json: { type: 'boolean' },
      },
      strict: true,
    }));
  } catch (err) {
    throw new CliUsageError(err.message);
  }

  if (values.help) {
    printHelp();
    return;
  }

  for (const flag of ['image', 'bg-image', 'matte', 'coords']) {
    if (values[flag] !== undefined && !String(values[flag]).trim()) {
      throw new CliUsageError(`Missing value for --${flag}.`);
    }
  }
  const imageArg = values.image !== undefined ? String(values.image).trim() : null;
  const bgImageArg = values['bg-image'] !== undefined ? String(values['bg-image']).trim() : null;
  if (!imageArg && !bgImageArg) {
    throw new CliUsageError('Missing required argument: --image or --bg-image');
  }

  const regions = [];
  for (const boxPath of values.boxes || []) {
    assertRegularFileNoSymlink(boxPath, 'boxes JSON');
    let payload;
    try {
      payload = JSON.parse(await fsp.readFile(boxPath, 'utf8'));
    } catch (err) {
      throw new CliUsageError(`Invalid JSON in ${boxPath}: ${err.message}`);
    }
    const list = Array.isArray(payload?.boxes) ? payload.boxes : Array.isArray(payload) ? payload : null;
    if (!list) throw new CliUsageError(`Unsupported JSON structure in ${boxPath}`);
    regions.push(...list);
  }
  for (const spec of values.region || []) regions.push(parseRegionSpec(spec));
  if (regions.length === 0) {
    throw new CliUsageError('Provide at least one --boxes JSON file or --region spec.');
  }

  const audit = await checkPixelContrast(imageArg, regions, {
    bgImagePath: bgImageArg,
    matteColor: values.matte !== undefined ? values.matte : null,
    coordsMode: values.coords !== undefined ? String(values.coords).trim() : 'auto',
    minRatioOverride: values['min-ratio'] !== undefined ? values['min-ratio'] : null,
    maxLumaStd: values['max-luma-std'] !== undefined ? values['max-luma-std'] : 0.2,
    allowBusyBg: Boolean(values['allow-busy-bg']),
    quiet: Boolean(values.json),
  });

  if (values.json) {
    const anyDefiniteFail = audit.results.some((r) => !r.passed && !r.inconclusive);
    const status = audit.passed ? 'PASS' : anyDefiniteFail ? 'FAIL' : 'INCONCLUSIVE';
    console.log(
      JSON.stringify(
        {
          status,
          mode: audit.mode,
          ...(imageArg ? { image: path.resolve(imageArg) } : {}),
          ...(bgImageArg ? { bgImage: path.resolve(bgImageArg) } : {}),
          width: audit.width,
          height: audit.height,
          results: audit.results,
        },
        null,
        2
      )
    );
  }
  if (!audit.passed) process.exitCode = 1;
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
    console.error(`Error: ${err.message}`);
    process.exitCode = 2;
  });
}
