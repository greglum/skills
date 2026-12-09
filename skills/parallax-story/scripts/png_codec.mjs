import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import process from 'node:process';
import zlib from 'node:zlib';

const PNG_SIG = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
const MAX_IMAGE_PIXELS = 64_000_000;
const MAX_IMAGE_BYTES = 256 * 1024 * 1024;
const PNG_TYPE_RE = /^[A-Za-z]{4}$/;
const VALID_PNG_DEPTHS = { 0: [1, 2, 4, 8, 16], 2: [8, 16], 3: [1, 2, 4, 8], 4: [8, 16], 6: [8, 16] };

const CRC_TABLE = Uint32Array.from({ length: 256 }, (_, n) => {
  let c = n;
  for (let k = 0; k < 8; k++) c = (c & 1) !== 0 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  return c >>> 0;
});

function crc32(buf) {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i++) c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

export class CliUsageError extends Error {
  constructor(message) {
    super(message);
    this.name = 'CliUsageError';
  }
}

export class UnsupportedPngFeatureError extends CliUsageError {
  constructor(message) {
    super(message);
    this.name = 'UnsupportedPngFeatureError';
  }
}

export function sanitizeLogText(raw) {
  const s = String(raw ?? '');
  let out = '';
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c === 0x1b) {
      out += ' ';
      const next = s.charCodeAt(i + 1);
      if (next === 0x5b) {
        i += 2;
        while (i < s.length && (s.charCodeAt(i) < 0x40 || s.charCodeAt(i) > 0x7e)) i++;
      } else if (next === 0x5d) {
        i += 2;
        while (i < s.length) {
          const oc = s.charCodeAt(i);
          if (oc === 0x07) break;
          if (oc === 0x1b && s.charCodeAt(i + 1) === 0x5c) {
            i++;
            break;
          }
          i++;
        }
      } else if (i + 1 < s.length) {
        i++;
      }
    } else {
      out += c < 0x20 || (c >= 0x7f && c <= 0x9f) ? ' ' : s[i];
    }
  }
  return out.replace(/\s+/g, ' ').trim();
}

export function parseNum(raw, label, lo = -Infinity, hi = Infinity, gt = false) {
  const s = String(raw ?? '').trim();
  const n = s ? Number(s) : NaN;
  if (!Number.isFinite(n) || (gt ? n <= lo : n < lo) || n > hi) {
    throw new CliUsageError(`Invalid ${label}: "${raw}".`);
  }
  return n;
}

export function assertRegularFileNoSymlink(filePath, label) {
  let st;
  try {
    st = fs.lstatSync(filePath);
  } catch (err) {
    throw new CliUsageError(`Cannot stat ${label} (${filePath}): ${err.message}`);
  }
  if (st.isSymbolicLink()) throw new CliUsageError(`Refusing symbolic link for ${label}: ${filePath}`);
  if (!st.isFile()) throw new CliUsageError(`Expected regular file for ${label}: ${filePath}`);
}

export function assertWritableOutput(targetPath, label, force = false) {
  let st = null;
  try {
    st = fs.lstatSync(targetPath);
  } catch (err) {
    if (err.code !== 'ENOENT') {
      throw new CliUsageError(`Cannot inspect ${label} (${targetPath}): ${err.message}`);
    }
  }
  if (st) {
    if (st.isSymbolicLink()) {
      throw new CliUsageError(`Refusing symbolic link output for ${label}: ${targetPath}`);
    }
    if (st.isDirectory()) {
      throw new CliUsageError(`Output path for ${label} is a directory: ${targetPath}`);
    }
    if (!force) {
      throw new CliUsageError(`Refusing to overwrite existing ${label} (${targetPath}); pass --force.`);
    }
  }
}

export async function writeFileSafe(targetPath, content, label, force = false) {
  const parent = path.dirname(targetPath);
  await fsp.mkdir(parent, { recursive: true });
  const directory = await fsp.realpath(parent);
  const abs = path.join(directory, path.basename(targetPath));
  assertWritableOutput(abs, label, force);
  const stagingDir = await fsp.mkdtemp(path.join(directory, '.parallax-'));
  const tmpPath = path.join(stagingDir, 'out');
  try {
    await fsp.writeFile(tmpPath, content, { flag: 'wx' });
    assertWritableOutput(abs, label, force);
    if (!force) {
      try {
        await fsp.link(tmpPath, abs);
      } catch (err) {
        if (err.code === 'EEXIST') {
          throw new CliUsageError(`Refusing to overwrite existing ${label} (${targetPath}); pass --force.`);
        }
        throw err;
      }
    } else {
      await fsp.rename(tmpPath, abs);
    }
  } finally {
    await fsp.rm(stagingDir, { recursive: true, force: true }).catch(() => {});
  }
  return abs;
}

function paethPredictor(a, b, c) {
  const p = a + b - c;
  const pa = Math.abs(p - a);
  const pb = Math.abs(p - b);
  const pc = Math.abs(p - c);
  if (pa <= pb && pa <= pc) return a;
  return pb <= pc ? b : c;
}

export function decodePngRgba(buf) {
  if (!Buffer.isBuffer(buf)) buf = Buffer.from(buf);
  if (buf.length < 33 || !buf.subarray(0, 8).equals(PNG_SIG)) {
    throw new CliUsageError('Invalid PNG signature.');
  }

  let offset = 8;
  let width = 0;
  let height = 0;
  let bitDepth = 0;
  let colorType = -1;
  let sawIhdr = false;
  let unsupportedReason = null;
  let sawPlte = false;
  let sawTrns = false;
  let sawIdat = false;
  let idatClosed = false;
  let sawIend = false;
  let plte = null;
  let trns = null;
  const idatChunks = [];

  while (offset + 12 <= buf.length) {
    const length = buf.readUInt32BE(offset);
    const typeAndDataStart = offset + 4;
    const dataStart = offset + 8;
    const dataEnd = dataStart + length;
    if (length > 0x7fffffff || dataEnd + 4 > buf.length) throw new CliUsageError('Truncated PNG chunk.');
    const type = buf.toString('latin1', typeAndDataStart, dataStart);
    if (!PNG_TYPE_RE.test(type)) throw new CliUsageError(`Invalid PNG chunk type "${type}".`);
    if (!sawIhdr && type !== 'IHDR') throw new CliUsageError('PNG stream must begin with IHDR.');
    if (crc32(buf.subarray(typeAndDataStart, dataEnd)) !== buf.readUInt32BE(dataEnd)) {
      throw new CliUsageError(`CRC mismatch in PNG chunk "${type}".`);
    }
    const chunkData = buf.subarray(dataStart, dataEnd);
    if (type === 'IHDR') {
      if (sawIhdr || chunkData.length !== 13) throw new CliUsageError('Malformed PNG IHDR chunk.');
      sawIhdr = true;
      width = chunkData.readUInt32BE(0);
      height = chunkData.readUInt32BE(4);
      bitDepth = chunkData[8];
      colorType = chunkData[9];
      const compression = chunkData[10];
      const filterMethod = chunkData[11];
      const interlace = chunkData[12];
      if (width < 1 || height < 1 || width * height > MAX_IMAGE_PIXELS) {
        throw new CliUsageError(`Unsupported PNG dimensions: ${width}x${height}.`);
      }
      if (!Object.hasOwn(VALID_PNG_DEPTHS, colorType)) {
        throw new CliUsageError(`Unsupported PNG color type ${colorType}.`);
      }
      if (!VALID_PNG_DEPTHS[colorType].includes(bitDepth)) {
        throw new CliUsageError(`Unsupported PNG bit depth ${bitDepth} for color type ${colorType}.`);
      }
      if (compression !== 0 || filterMethod !== 0) {
        throw new CliUsageError('Unsupported PNG compression or filter method.');
      }
      if (interlace !== 0 && interlace !== 1) {
        throw new CliUsageError(`Unsupported PNG interlace method ${interlace}.`);
      }
      if (bitDepth !== 8) {
        unsupportedReason = `Unsupported PNG bit depth ${bitDepth}; expected 8-bit PNG.`;
      } else if (interlace === 1) {
        unsupportedReason = 'Unsupported interlaced PNG layout.';
      }
    } else if (type === 'PLTE') {
      if (sawPlte || sawIdat || sawTrns) {
        throw new CliUsageError('Invalid PNG PLTE chunk position or duplicate.');
      }
      if (colorType === 0 || colorType === 4) {
        throw new CliUsageError('PNG PLTE chunk is invalid for grayscale color types.');
      }
      if (chunkData.length === 0 || chunkData.length > 768 || chunkData.length % 3 !== 0) {
        throw new CliUsageError('Malformed PNG PLTE chunk.');
      }
      if (colorType === 3 && chunkData.length / 3 > 1 << bitDepth) {
        throw new CliUsageError('PNG PLTE chunk exceeds bit-depth palette limit.');
      }
      sawPlte = true;
      plte = chunkData;
    } else if (type === 'tRNS') {
      if (sawTrns || sawIdat) throw new CliUsageError('Invalid PNG tRNS chunk position or duplicate.');
      if (colorType === 4 || colorType === 6) {
        throw new CliUsageError('PNG tRNS chunk is invalid for alpha color types.');
      }
      if (colorType === 0 && chunkData.length !== 2) throw new CliUsageError('Malformed grayscale tRNS.');
      if (colorType === 2 && chunkData.length !== 6) throw new CliUsageError('Malformed RGB tRNS.');
      if (colorType === 3 && (!plte || chunkData.length === 0 || chunkData.length > plte.length / 3)) {
        throw new CliUsageError('Malformed indexed PNG tRNS chunk.');
      }
      sawTrns = true;
      trns = chunkData;
    } else if (type === 'IDAT') {
      if (idatClosed) throw new CliUsageError('Non-contiguous PNG IDAT chunks.');
      if (colorType === 3 && !plte) throw new CliUsageError('Indexed PNG missing PLTE before IDAT.');
      sawIdat = true;
      idatChunks.push(chunkData);
    } else if (type === 'IEND') {
      if (chunkData.length !== 0) throw new CliUsageError('Malformed PNG IEND chunk.');
      sawIend = true;
      break;
    } else {
      if (sawIdat) idatClosed = true;
      if ((type.charCodeAt(0) & 0x20) === 0) {
        throw new CliUsageError(`Unsupported critical PNG chunk "${type}".`);
      }
    }
    offset = dataEnd + 4;
  }

  if (!sawIhdr || !sawIend || !sawIdat) throw new CliUsageError('Incomplete PNG stream.');
  if (unsupportedReason) {
    throw new UnsupportedPngFeatureError(unsupportedReason);
  }

  const bppByType = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 };
  const bpp = bppByType[colorType];
  const stride = width * bpp;
  const expectedLen = (1 + stride) * height;
  let inflated;
  try {
    inflated = zlib.inflateSync(Buffer.concat(idatChunks), { maxOutputLength: expectedLen });
  } catch (err) {
    throw new CliUsageError(`Invalid PNG IDAT stream: ${err.message}`);
  }
  if (inflated.length !== expectedLen) {
    throw new CliUsageError(`Corrupt PNG scanline length ${inflated.length}; expected ${expectedLen}.`);
  }

  const recon = new Uint8Array(stride * height);
  for (let y = 0; y < height; y++) {
    const srcRowStart = y * (stride + 1);
    const filterType = inflated[srcRowStart];
    const rowStart = y * stride;
    const prevRowStart = (y - 1) * stride;
    for (let x = 0; x < stride; x++) {
      const rawByte = inflated[srcRowStart + 1 + x];
      const a = x >= bpp ? recon[rowStart + x - bpp] : 0;
      const b = y > 0 ? recon[prevRowStart + x] : 0;
      const c = y > 0 && x >= bpp ? recon[prevRowStart + x - bpp] : 0;
      let val;
      if (filterType === 0) val = rawByte;
      else if (filterType === 1) val = (rawByte + a) & 0xff;
      else if (filterType === 2) val = (rawByte + b) & 0xff;
      else if (filterType === 3) val = (rawByte + ((a + b) >> 1)) & 0xff;
      else if (filterType === 4) val = (rawByte + paethPredictor(a, b, c)) & 0xff;
      else throw new CliUsageError(`Unsupported PNG scanline filter type ${filterType}.`);
      recon[rowStart + x] = val;
    }
  }

  const rgba = new Uint8Array(width * height * 4);
  const trnsGray = colorType === 0 && trns ? trns.readUInt16BE(0) & 0xff : -1;
  const trnsRgb =
    colorType === 2 && trns
      ? [trns.readUInt16BE(0) & 0xff, trns.readUInt16BE(2) & 0xff, trns.readUInt16BE(4) & 0xff]
      : null;
  if (colorType === 3 && !plte) throw new CliUsageError('Indexed PNG missing PLTE palette.');
  const paletteCount = plte ? plte.length / 3 : 0;

  for (let i = 0, total = width * height; i < total; i++) {
    const dst = i * 4;
    if (colorType === 6) {
      const src = i * 4;
      rgba[dst] = recon[src];
      rgba[dst + 1] = recon[src + 1];
      rgba[dst + 2] = recon[src + 2];
      rgba[dst + 3] = recon[src + 3];
    } else if (colorType === 2) {
      const src = i * 3;
      const r = recon[src];
      const g = recon[src + 1];
      const b = recon[src + 2];
      rgba[dst] = r;
      rgba[dst + 1] = g;
      rgba[dst + 2] = b;
      rgba[dst + 3] = trnsRgb && r === trnsRgb[0] && g === trnsRgb[1] && b === trnsRgb[2] ? 0 : 255;
    } else if (colorType === 0) {
      const v = recon[i];
      rgba[dst] = v;
      rgba[dst + 1] = v;
      rgba[dst + 2] = v;
      rgba[dst + 3] = trnsGray === v ? 0 : 255;
    } else if (colorType === 4) {
      const src = i * 2;
      const v = recon[src];
      rgba[dst] = v;
      rgba[dst + 1] = v;
      rgba[dst + 2] = v;
      rgba[dst + 3] = recon[src + 1];
    } else {
      const idx = recon[i];
      if (idx >= paletteCount) {
        throw new CliUsageError(`PNG palette index ${idx} out of range (${paletteCount}).`);
      }
      rgba[dst] = plte[idx * 3];
      rgba[dst + 1] = plte[idx * 3 + 1];
      rgba[dst + 2] = plte[idx * 3 + 2];
      rgba[dst + 3] = trns && idx < trns.length ? trns[idx] : 255;
    }
  }
  return { width, height, data: rgba };
}

function makePngChunk(type, data) {
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length, 0);
  const body = Buffer.concat([Buffer.from(type, 'ascii'), data]);
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(body), 0);
  return Buffer.concat([len, body, crc]);
}

export function encodePngRgba(width, height, rgba) {
  if (
    !Number.isInteger(width) ||
    !Number.isInteger(height) ||
    width < 1 ||
    height < 1 ||
    width * height > MAX_IMAGE_PIXELS
  ) {
    throw new CliUsageError(`Invalid PNG dimensions: ${width}x${height}.`);
  }
  if (!rgba || rgba.length !== width * height * 4) {
    throw new CliUsageError('RGBA buffer length does not match width * height * 4.');
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8;
  ihdr[9] = 6;
  const stride = width * 4;
  const raw = Buffer.alloc((stride + 1) * height);
  const srcBuf = Buffer.isBuffer(rgba) ? rgba : Buffer.from(rgba.buffer, rgba.byteOffset, rgba.byteLength);
  for (let y = 0; y < height; y++) {
    const dstRow = y * (stride + 1);
    raw[dstRow] = 0;
    srcBuf.copy(raw, dstRow + 1, y * stride, (y + 1) * stride);
  }
  return Buffer.concat([
    PNG_SIG,
    makePngChunk('IHDR', ihdr),
    makePngChunk('IDAT', zlib.deflateSync(raw)),
    makePngChunk('IEND', Buffer.alloc(0)),
  ]);
}

function detectImageDemuxer(buf) {
  if (buf.length >= 8 && buf.subarray(0, 8).equals(PNG_SIG)) return 'png_pipe';
  if (buf.length >= 3 && buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff) return 'jpeg_pipe';
  if (
    buf.length >= 12 &&
    buf.toString('ascii', 0, 4) === 'RIFF' &&
    buf.toString('ascii', 8, 12) === 'WEBP'
  ) {
    return 'webp_pipe';
  }
  const head6 = buf.length >= 6 ? buf.toString('ascii', 0, 6) : '';
  if (head6 === 'GIF87a' || head6 === 'GIF89a') return 'gif_pipe';
  if (buf.length >= 2 && buf[0] === 0x42 && buf[1] === 0x4d) return 'bmp_pipe';
  if (
    buf.length >= 4 &&
    ((buf[0] === 0x49 && buf[1] === 0x49 && buf[2] === 0x2a && buf[3] === 0x00) ||
      (buf[0] === 0x4d && buf[1] === 0x4d && buf[2] === 0x00 && buf[3] === 0x2a))
  ) {
    return 'tiff_pipe';
  }
  return null;
}

export async function readImageRgba(imagePath) {
  const absPath = path.resolve(imagePath);
  assertRegularFileNoSymlink(absPath, 'image');
  const flags = fs.constants.O_RDONLY | (fs.constants.O_NOFOLLOW ?? 0) | (fs.constants.O_NONBLOCK ?? 0);
  const file = await fsp.open(absPath, flags);
  let demuxer;
  let raw;
  try {
    const stat = await file.stat();
    if (!stat.isFile()) throw new CliUsageError(`Expected regular file for image: ${absPath}`);
    const { size } = stat;
    if (size > MAX_IMAGE_BYTES) throw new CliUsageError('Image input exceeds the 256 MiB limit.');
    const { buffer, bytesRead } = await file.read(Buffer.alloc(12), 0, 12, 0);
    demuxer = detectImageDemuxer(buffer.subarray(0, bytesRead));
    if (!demuxer) {
      throw new CliUsageError(
        `Unsupported image format for "${imagePath}"; expected PNG, JPEG, WebP, GIF, BMP, or TIFF.`
      );
    }
    raw = Buffer.allocUnsafe(size);
    for (let offset = 0; offset < size;) {
      const chunk = await file.read(raw, offset, size - offset, offset);
      if (!chunk.bytesRead) throw new CliUsageError('Image input changed while being read.');
      offset += chunk.bytesRead;
    }
  } finally {
    await file.close();
  }
  let unsupportedPngErr = null;
  if (demuxer === 'png_pipe') {
    try {
      return decodePngRgba(raw);
    } catch (err) {
      if (!(err instanceof UnsupportedPngFeatureError)) throw err;
      unsupportedPngErr = err;
    }
  }
  let proc;
  let tmpDir = null;
  try {
    if (demuxer === 'tiff_pipe') {
      tmpDir = await fsp.mkdtemp(path.join(os.tmpdir(), 'png-codec-'));
      const tmpTif = path.join(tmpDir, 'in.tif');
      await fsp.writeFile(tmpTif, raw, { flag: 'wx' });
      proc = spawnSync(
        'ffmpeg',
        [
          '-v',
          'error',
          '-protocol_whitelist',
          'file,pipe',
          '-f',
          'tiff_pipe',
          '-i',
          tmpTif,
          '-frames:v',
          '1',
          '-pix_fmt',
          'rgba',
          '-f',
          'image2pipe',
          '-vcodec',
          'png',
          '-',
        ],
        { maxBuffer: 128 * 1024 * 1024, timeout: 30_000 }
      );
    } else {
      proc = spawnSync(
        'ffmpeg',
        [
          '-v',
          'error',
          '-protocol_whitelist',
          'pipe',
          '-f',
          demuxer,
          '-i',
          'pipe:0',
          '-frames:v',
          '1',
          '-pix_fmt',
          'rgba',
          '-f',
          'image2pipe',
          '-vcodec',
          'png',
          '-',
        ],
        { input: raw, maxBuffer: 128 * 1024 * 1024, timeout: 30_000 }
      );
    }
  } finally {
    if (tmpDir) await fsp.rm(tmpDir, { recursive: true, force: true }).catch(() => {});
  }
  if (proc.error) {
    if (proc.error.code === 'ENOENT') {
      throw new CliUsageError(
        `UNAVAILABLE: ${unsupportedPngErr ? unsupportedPngErr.message : `Non-PNG image "${imagePath}"`} requires ffmpeg on PATH.`
      );
    }
    if (proc.error.code === 'ETIMEDOUT') {
      throw new CliUsageError(`ffmpeg timed out decoding "${imagePath}".`);
    }
    throw new CliUsageError(`Failed to decode "${imagePath}" with ffmpeg: ${proc.error.message}`);
  }
  if (proc.status !== 0) {
    const stderr = String(proc.stderr || '').trim();
    throw new CliUsageError(`ffmpeg failed to decode "${imagePath}": ${stderr || `exit ${proc.status}`}`);
  }
  return decodePngRgba(proc.stdout);
}
