import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import zlib from 'node:zlib';
import {
  CliUsageError,
  UnsupportedPngFeatureError,
  checkPixelContrast,
  decodePngRgba,
  encodePngRgba,
  parseCssColor,
  readImageRgba,
} from './pixel_contrast.mjs';

const SCRIPT_PATH = fileURLToPath(new URL('./pixel_contrast.mjs', import.meta.url));
const PNG_SIG = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);

function makeSolidRgba(width, height, r, g, b, a = 255) {
  const buf = new Uint8Array(width * height * 4);
  for (let i = 0; i < width * height; i++) {
    const o = i * 4;
    buf[o] = r;
    buf[o + 1] = g;
    buf[o + 2] = b;
    buf[o + 3] = a;
  }
  return buf;
}

function fillRect(buf, imgW, x0, y0, x1, y1, r, g, b, a = 255) {
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const o = (y * imgW + x) * 4;
      buf[o] = r;
      buf[o + 1] = g;
      buf[o + 2] = b;
      buf[o + 3] = a;
    }
  }
}

function makeFilteredRgbPng(width, height, rgba) {
  const crcTable = Uint32Array.from({ length: 256 }, (_, n) => {
    let c = n;
    for (let k = 0; k < 8; k++) c = (c & 1) !== 0 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    return c >>> 0;
  });
  const crc32 = (b) => {
    let c = 0xffffffff;
    for (let i = 0; i < b.length; i++) c = crcTable[(c ^ b[i]) & 0xff] ^ (c >>> 8);
    return (c ^ 0xffffffff) >>> 0;
  };
  const chunk = (type, data) => {
    const len = Buffer.alloc(4);
    len.writeUInt32BE(data.length, 0);
    const body = Buffer.concat([Buffer.from(type, 'ascii'), data]);
    const crc = Buffer.alloc(4);
    crc.writeUInt32BE(crc32(body), 0);
    return Buffer.concat([len, body, crc]);
  };
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8;
  ihdr[9] = 2;

  const stride = width * 3;
  const rgb = Buffer.alloc(height * stride);
  for (let i = 0; i < width * height; i++) {
    rgb[i * 3] = rgba[i * 4];
    rgb[i * 3 + 1] = rgba[i * 4 + 1];
    rgb[i * 3 + 2] = rgba[i * 4 + 2];
  }
  const paeth = (a, b, c) => {
    const p = a + b - c;
    const pa = Math.abs(p - a);
    const pb = Math.abs(p - b);
    const pc = Math.abs(p - c);
    return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
  };
  const raw = Buffer.alloc(height * (1 + stride));
  for (let y = 0; y < height; y++) {
    const filter = y % 5;
    const dst = y * (1 + stride);
    raw[dst] = filter;
    const row = y * stride;
    const prev = (y - 1) * stride;
    for (let x = 0; x < stride; x++) {
      const cur = rgb[row + x];
      const a = x >= 3 ? rgb[row + x - 3] : 0;
      const b = y > 0 ? rgb[prev + x] : 0;
      const c = y > 0 && x >= 3 ? rgb[prev + x - 3] : 0;
      if (filter === 0) raw[dst + 1 + x] = cur;
      else if (filter === 1) raw[dst + 1 + x] = (cur - a) & 0xff;
      else if (filter === 2) raw[dst + 1 + x] = (cur - b) & 0xff;
      else if (filter === 3) raw[dst + 1 + x] = (cur - ((a + b) >> 1)) & 0xff;
      else raw[dst + 1 + x] = (cur - paeth(a, b, c)) & 0xff;
    }
  }
  return Buffer.concat([
    PNG_SIG,
    chunk('IHDR', ihdr),
    chunk('IDAT', zlib.deflateSync(raw)),
    chunk('IEND', Buffer.alloc(0)),
  ]);
}

async function withTempDir(fn) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'pixel-contrast-test-'));
  try {
    return await fn(dir);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

test('PNG codec round-trips RGBA and decodes RGB across all 5 PNG scanline filters', () => {
  const width = 12;
  const height = 10;
  const rgba = new Uint8Array(width * height * 4);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const o = (y * width + x) * 4;
      rgba[o] = (x * 21 + y * 7) & 0xff;
      rgba[o + 1] = (y * 23 + 11) & 0xff;
      rgba[o + 2] = (x * 13 + y * 19) & 0xff;
      rgba[o + 3] = 255;
    }
  }
  const encoded = encodePngRgba(width, height, rgba);
  const decodedRgba = decodePngRgba(encoded);
  assert.equal(decodedRgba.width, width);
  assert.equal(decodedRgba.height, height);
  assert.deepEqual(decodedRgba.data, rgba);

  const filteredRgbPng = makeFilteredRgbPng(width, height, rgba);
  const decodedRgb = decodePngRgba(filteredRgbPng);
  assert.deepEqual(decodedRgb.data, rgba);
});

test('passes calm high-contrast text and fails low-contrast muted text', async () => {
  await withTempDir(async (dir) => {
    const img = path.join(dir, 'contrast.png');
    const buf = makeSolidRgba(160, 120, 245, 245, 242);
    fillRect(buf, 160, 10, 60, 150, 110, 18, 28, 38);
    await fs.promises.writeFile(img, encodePngRgba(160, 120, buf));

    const passRes = await checkPixelContrast(
      img,
      [
        { label: 'dark on light', color: '#14181f', x0: 10, y0: 10, x1: 150, y1: 50, fontSize: 16 },
        { label: 'light on dark', color: '#f7f7f5', x0: 10, y0: 60, x1: 150, y1: 110, fontSize: 16 },
      ],
      { quiet: true }
    );
    assert.equal(passRes.passed, true);

    const failRes = await checkPixelContrast(
      img,
      [{ label: 'muted fail', color: '#a8adb5', x0: 10, y0: 10, x1: 150, y1: 50, fontSize: 16 }],
      { quiet: true }
    );
    assert.equal(failRes.passed, false);
    assert.ok(failRes.results[0].reasons.some((r) => r.startsWith('median ')));
  });
});

test('catches bright-spot worst-15%, 3x2 sub-cell dip, and bottom-30% last-line treeline crossing', async () => {
  await withTempDir(async (dir) => {
    const spotImg = path.join(dir, 'spot.png');
    const spotBuf = makeSolidRgba(160, 80, 15, 25, 35);
    fillRect(spotBuf, 160, 10, 10, 66, 48, 185, 190, 195);
    await fs.promises.writeFile(spotImg, encodePngRgba(160, 80, spotBuf));

    const spotAudit = await checkPixelContrast(
      spotImg,
      [{ label: 'spot occlusion', color: '#f5f5f0', x0: 10, y0: 10, x1: 150, y1: 70, fontSize: 16 }],
      { quiet: true, allowBusyBg: true }
    );
    assert.equal(spotAudit.passed, false);
    assert.ok(spotAudit.results[0].medRatio >= 4.5);
    assert.ok(spotAudit.results[0].reasons.some((r) => r.includes('worst-15%')));
    assert.ok(spotAudit.results[0].reasons.some((r) => r.includes('worst-subcell')));

    const botImg = path.join(dir, 'bottom.png');
    const botBuf = makeSolidRgba(160, 100, 14, 22, 30);
    fillRect(botBuf, 160, 10, 70, 150, 95, 185, 190, 195);
    await fs.promises.writeFile(botImg, encodePngRgba(160, 100, botBuf));

    const botAudit = await checkPixelContrast(
      botImg,
      [{ label: 'last line hits bright ledge', color: '#f4f4f0', x0: 10, y0: 10, x1: 150, y1: 95, fontSize: 16 }],
      { quiet: true, allowBusyBg: true }
    );
    assert.equal(botAudit.passed, false);
    assert.ok(botAudit.results[0].reasons.some((r) => r.includes('last-line(bot-30%)')));
  });
});

test('flags high bg_std variance and scopes allowBusyBg per region cleanly', async () => {
  await withTempDir(async (dir) => {
    const busyImg = path.join(dir, 'busy.png');
    const buf = makeSolidRgba(160, 140, 18, 22, 28);
    for (let y = 10; y < 60; y++) {
      for (let x = 10; x < 150; x++) {
        if ((Math.floor(x / 6) + Math.floor(y / 6)) % 2 === 0) {
          fillRect(buf, 160, x, y, x + 1, y + 1, 210, 210, 210);
        }
      }
    }
    fillRect(buf, 160, 10, 70, 150, 120, 22, 26, 32);
    await fs.promises.writeFile(busyImg, encodePngRgba(160, 140, buf));

    const strictAudit = await checkPixelContrast(
      busyImg,
      [{ label: 'cover', color: '#6b7280', x0: 10, y0: 10, x1: 150, y1: 60, fontSize: 48 }],
      { quiet: true, minRatioOverride: 1.0 }
    );
    assert.equal(strictAudit.passed, false);
    assert.ok(strictAudit.results[0].reasons.some((r) => r.includes('bg_std=')));

    const scopedAudit = await checkPixelContrast(
      busyImg,
      [
        { label: 'cover', color: '#6b7280', x0: 10, y0: 10, x1: 150, y1: 60, fontSize: 48, allowBusyBg: true, minRatio: 1.0 },
        { label: 'body', color: '#f3f4f6', x0: 10, y0: 70, x1: 150, y1: 120, fontSize: 16 },
      ],
      { quiet: true }
    );
    assert.equal(scopedAudit.passed, true);
    assert.equal(scopedAudit.results[0].reqRatio, 1.0);
    assert.equal(scopedAudit.results[1].reqRatio, 4.5);
  });
});

test('flags masked-only white-on-white+black stripes inconclusive in single mode and fails with --bg-image', async () => {
  await withTempDir(async (dir) => {
    const W = 100;
    const H = 60;
    const buf = makeSolidRgba(W, H, 0, 0, 0);
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        if (x % 5 < 2) fillRect(buf, W, x, y, x + 1, y + 1, 255, 255, 255);
      }
    }
    const img = path.join(dir, 'stripes.png');
    await fs.promises.writeFile(img, encodePngRgba(W, H, buf));

    const single = await checkPixelContrast(
      img,
      [{ label: 'stripe text', color: '#ffffff', x0: 0, y0: 0, x1: W, y1: H, fontSize: 16 }],
      { quiet: true }
    );
    assert.equal(single.mode, 'single-screenshot-estimate');
    assert.equal(single.passed, false);
    assert.equal(single.inconclusive, true);
    assert.equal(single.results[0].inconclusive, true);

    const singleCli = spawnSync(
      process.execPath,
      [SCRIPT_PATH, '--image', img, '--region', 's|#ffffff|0,0,100,60|16', '--json'],
      { encoding: 'utf8' }
    );
    assert.equal(singleCli.status, 1);
    assert.equal(JSON.parse(singleCli.stdout).status, 'INCONCLUSIVE');

    const bgAudit = await checkPixelContrast(
      img,
      [{ label: 'stripe text', color: '#ffffff', x0: 0, y0: 0, x1: W, y1: H, fontSize: 16 }],
      { bgImagePath: img, quiet: true }
    );
    assert.equal(bgAudit.mode, 'background-only');
    assert.equal(bgAudit.passed, false);
    assert.equal(bgAudit.inconclusive, false);

    const bgCli = spawnSync(
      process.execPath,
      [SCRIPT_PATH, '--bg-image', img, '--region', 's|#ffffff|0,0,100,60|16', '--json'],
      { encoding: 'utf8' }
    );
    assert.equal(bgCli.status, 1);
    assert.equal(JSON.parse(bgCli.stdout).status, 'FAIL');
  });
});

test('hardens PNG chunk rules, zlib bounds, tRNS 8-bit masking, box bounds, and CSS Color 4', async () => {
  assert.throws(() => encodePngRgba(10000, 10000, new Uint8Array(0)), CliUsageError);

  const crcTable = Uint32Array.from({ length: 256 }, (_, n) => {
    let c = n;
    for (let k = 0; k < 8; k++) c = (c & 1) !== 0 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    return c >>> 0;
  });
  const crc32 = (b) => {
    let c = 0xffffffff;
    for (let i = 0; i < b.length; i++) c = crcTable[(c ^ b[i]) & 0xff] ^ (c >>> 8);
    return (c ^ 0xffffffff) >>> 0;
  };
  const chunk = (type, data) => {
    const len = Buffer.alloc(4);
    len.writeUInt32BE(data.length, 0);
    const body = Buffer.concat([Buffer.from(type, 'ascii'), data]);
    const crc = Buffer.alloc(4);
    crc.writeUInt32BE(crc32(body), 0);
    return Buffer.concat([len, body, crc]);
  };

  const ihdrGray = Buffer.alloc(13);
  ihdrGray.writeUInt32BE(2, 0);
  ihdrGray.writeUInt32BE(1, 4);
  ihdrGray[8] = 8;
  ihdrGray[9] = 0;
  const trnsHi = Buffer.from([0x01, 0x80]);
  const grayRaw = Buffer.from([0, 0x80, 0x40]);
  const grayPng = Buffer.concat([
    PNG_SIG,
    chunk('IHDR', ihdrGray),
    chunk('tRNS', trnsHi),
    chunk('IDAT', zlib.deflateSync(grayRaw)),
    chunk('IEND', Buffer.alloc(0)),
  ]);
  const grayDecoded = decodePngRgba(grayPng);
  assert.equal(grayDecoded.data[3], 0);
  assert.equal(grayDecoded.data[7], 255);

  const ihdr1x1 = Buffer.alloc(13);
  ihdr1x1.writeUInt32BE(1, 0);
  ihdr1x1.writeUInt32BE(1, 4);
  ihdr1x1[8] = 8;
  ihdr1x1[9] = 6;
  const bombPng = Buffer.concat([
    PNG_SIG,
    chunk('IHDR', ihdr1x1),
    chunk('IDAT', zlib.deflateSync(Buffer.alloc(256))),
    chunk('IEND', Buffer.alloc(0)),
  ]);
  assert.throws(() => decodePngRgba(bombPng), CliUsageError);

  const badCrit = Buffer.concat([
    PNG_SIG,
    chunk('IHDR', ihdr1x1),
    chunk('FOOO', Buffer.from([1, 2, 3])),
    chunk('IDAT', zlib.deflateSync(Buffer.alloc(5))),
    chunk('IEND', Buffer.alloc(0)),
  ]);
  assert.throws(() => decodePngRgba(badCrit), /Unsupported critical PNG chunk/);

  const badIend = Buffer.concat([
    PNG_SIG,
    chunk('IHDR', ihdr1x1),
    chunk('IDAT', zlib.deflateSync(Buffer.alloc(5))),
    chunk('IEND', Buffer.from([0])),
  ]);
  assert.throws(() => decodePngRgba(badIend), /Malformed PNG IEND/);

  assert.deepEqual(parseCssColor('rgb(255 255 255 / 50%)'), [255, 255, 255, 0.5]);
  assert.deepEqual(parseCssColor('rgb(100% 0% 0% / 0.25)'), [255, 0, 0, 0.25]);

  await withTempDir(async (dir) => {
    const transImg = path.join(dir, 'transparent_black.png');
    await fs.promises.writeFile(transImg, encodePngRgba(20, 20, makeSolidRgba(20, 20, 0, 0, 0, 0)));
    await assert.rejects(
      () =>
        checkPixelContrast(
          transImg,
          [{ label: 'over trans', color: '#ffffff', x0: 0, y0: 0, x1: 20, y1: 20 }],
          { bgImagePath: transImg, quiet: true }
        ),
      /translucent pixels/
    );
    const mattedFail = await checkPixelContrast(
      transImg,
      [{ label: 'over white matte', color: '#ffffff', x0: 0, y0: 0, x1: 20, y1: 20 }],
      { bgImagePath: transImg, matteColor: '#ffffff', quiet: true }
    );
    assert.equal(mattedFail.passed, false);
    assert.equal(mattedFail.results[0].medRatio, 1);

    const cliMatte = spawnSync(
      process.execPath,
      [
        SCRIPT_PATH,
        '--bg-image',
        transImg,
        '--matte',
        '#ffffff',
        '--region',
        'm|#ffffff|0,0,20,20|16',
        '--json',
      ],
      { encoding: 'utf8' }
    );
    assert.equal(cliMatte.status, 1);
    assert.equal(JSON.parse(cliMatte.stdout).status, 'FAIL');

    const badTrnsPlte = Buffer.concat([
      PNG_SIG,
      chunk('IHDR', (() => {
        const b = Buffer.alloc(13);
        b.writeUInt32BE(1, 0);
        b.writeUInt32BE(1, 4);
        b[8] = 8;
        b[9] = 2;
        return b;
      })()),
      chunk('tRNS', Buffer.from([0, 0, 0, 0, 0, 0])),
      chunk('PLTE', Buffer.from([1, 2, 3])),
      chunk('IDAT', zlib.deflateSync(Buffer.from([0, 1, 2, 3]))),
      chunk('IEND', Buffer.alloc(0)),
    ]);
    assert.throws(() => decodePngRgba(badTrnsPlte), /PLTE chunk position/);

    const ihdr1Bit = Buffer.alloc(13);
    ihdr1Bit.writeUInt32BE(1, 0);
    ihdr1Bit.writeUInt32BE(1, 4);
    ihdr1Bit[8] = 1;
    ihdr1Bit[9] = 0;
    const png1Bit = Buffer.concat([
      PNG_SIG,
      chunk('IHDR', ihdr1Bit),
      chunk('IDAT', zlib.deflateSync(Buffer.from([0, 0]))),
      chunk('IEND', Buffer.alloc(0)),
    ]);
    assert.throws(() => decodePngRgba(png1Bit), UnsupportedPngFeatureError);

    const ihdr16Bit = Buffer.alloc(13);
    ihdr16Bit.writeUInt32BE(1, 0);
    ihdr16Bit.writeUInt32BE(1, 4);
    ihdr16Bit[8] = 16;
    ihdr16Bit[9] = 2;
    const bad16TrnsBeforePlte = Buffer.concat([
      PNG_SIG,
      chunk('IHDR', ihdr16Bit),
      chunk('tRNS', Buffer.from([0, 0, 0, 0, 0, 0])),
      chunk('PLTE', Buffer.from([1, 2, 3])),
      chunk('IDAT', zlib.deflateSync(Buffer.from([0, 0, 0, 0, 0, 0, 0]))),
      chunk('IEND', Buffer.alloc(0)),
    ]);
    assert.throws(() => decodePngRgba(bad16TrnsBeforePlte), (e) => e instanceof CliUsageError && !(e instanceof UnsupportedPngFeatureError));
    const bad16Path = path.join(dir, 'bad16.png');
    await fs.promises.writeFile(bad16Path, bad16TrnsBeforePlte);
    await assert.rejects(() => readImageRgba(bad16Path), /PLTE chunk position/);

    const ihdrAdam7 = Buffer.alloc(13);
    ihdrAdam7.writeUInt32BE(1, 0);
    ihdrAdam7.writeUInt32BE(1, 4);
    ihdrAdam7[8] = 8;
    ihdrAdam7[9] = 2;
    ihdrAdam7[12] = 1;
    const idatChunk = chunk('IDAT', zlib.deflateSync(Buffer.from([0, 1, 2, 3])));
    idatChunk[idatChunk.length - 1] ^= 0xff;
    const badAdam7Crc = Buffer.concat([
      PNG_SIG,
      chunk('IHDR', ihdrAdam7),
      idatChunk,
      chunk('IEND', Buffer.alloc(0)),
    ]);
    assert.throws(() => decodePngRgba(badAdam7Crc), (e) => e instanceof CliUsageError && !(e instanceof UnsupportedPngFeatureError));
    const badAdam7Path = path.join(dir, 'badadam7.png');
    await fs.promises.writeFile(badAdam7Path, badAdam7Crc);
    await assert.rejects(() => readImageRgba(badAdam7Path), /CRC mismatch/);

    if (spawnSync('ffmpeg', ['-version'], { encoding: 'utf8' }).status === 0) {
      const redPngPath = path.join(dir, 'red8.png');
      const tifPath = path.join(dir, 'red8.tif');
      await fs.promises.writeFile(redPngPath, encodePngRgba(8, 8, makeSolidRgba(8, 8, 255, 0, 0)));
      const genTif = spawnSync(
        'ffmpeg',
        ['-y', '-v', 'error', '-i', redPngPath, '-pix_fmt', 'rgba', tifPath],
        { encoding: 'utf8' }
      );
      if (genTif.status === 0) {
        const decodedTif = await readImageRgba(tifPath);
        assert.equal(decodedTif.width, 8);
        assert.equal(decodedTif.height, 8);
        assert.deepEqual(Array.from(decodedTif.data.subarray(0, 4)), [255, 0, 0, 255]);
      }
    }

    const fakeConcat = path.join(dir, 'concat.txt');
    await fs.promises.writeFile(fakeConcat, "ffconcat version 1.0\nfile '/etc/passwd'\n");
    await assert.rejects(() => readImageRgba(fakeConcat), /Unsupported image format/);

    const tinyBmp = path.join(dir, 'fake.bmp');
    await fs.promises.writeFile(tinyBmp, Buffer.from([0x42, 0x4d, 0, 0, 0, 0]));
    const noFfRun = spawnSync(
      process.execPath,
      [SCRIPT_PATH, '--image', tinyBmp, '--region', 'x|#fff|0,0,1,1|16'],
      { encoding: 'utf8', env: { ...process.env, PATH: '/nonexistent' } }
    );
    assert.equal(noFfRun.status, 2);
    assert.match(noFfRun.stderr, /UNAVAILABLE:/);

    const img1 = path.join(dir, 'one.png');
    await fs.promises.writeFile(img1, encodePngRgba(1, 1, makeSolidRgba(1, 1, 255, 255, 255)));
    const oneAudit = await checkPixelContrast(
      img1,
      [{ label: '1x1', color: 'rgb(255 255 255 / 100%)', x0: 0, y0: 0, x1: 1, y1: 1 }],
      { bgImagePath: img1, quiet: true }
    );
    assert.equal(oneAudit.passed, false);
    assert.equal(oneAudit.results[0].medRatio, 1);

    await assert.rejects(
      () =>
        checkPixelContrast(img1, [{ label: 'inv', color: '#fff', x0: 200, y0: 300, x1: 120, y1: 40 }], {
          quiet: true,
        }),
      CliUsageError
    );
    await assert.rejects(
      () =>
        checkPixelContrast(img1, [{ label: 'off', color: '#fff', x0: 5, y0: 5, x1: 20, y1: 20 }], {
          quiet: true,
        }),
      CliUsageError
    );
  });
});

test('computes translucent text composite contrast and enforces CLI contracts via symlink', async () => {
  await withTempDir(async (dir) => {
    const img = path.join(dir, 'dark.png');
    await fs.promises.writeFile(img, encodePngRgba(120, 80, makeSolidRgba(120, 80, 30, 35, 42)));

    const translucentFail = await checkPixelContrast(
      img,
      [{ label: 'faint caption', color: 'rgba(255, 255, 255, 0.45)', x0: 10, y0: 10, x1: 110, y1: 70, fontSize: 16 }],
      { quiet: true }
    );
    assert.equal(translucentFail.passed, false);

    const boxesJson = path.join(dir, 'boxes.json');
    await fs.promises.writeFile(
      boxesJson,
      JSON.stringify({
        boxes: [{ label: 'clear', color: '#f8fafc', x0: 10, y0: 10, x1: 110, y1: 70, fontSize: 16 }],
      })
    );

    const symlinkScript = path.join(dir, 'pixel_contrast_link.mjs');
    fs.symlinkSync(SCRIPT_PATH, symlinkScript);
    const okRun = spawnSync(process.execPath, [symlinkScript, '--image', img, '--boxes', boxesJson, '--json'], {
      encoding: 'utf8',
    });
    assert.equal(okRun.status, 0, okRun.stderr);
    assert.equal(JSON.parse(okRun.stdout).status, 'PASS');

    const failRun = spawnSync(
      process.execPath,
      [symlinkScript, '--image', img, '--region', 'low|#444850|10,10,110,70|16'],
      { encoding: 'utf8' }
    );
    assert.equal(failRun.status, 1);

    const symlinkImg = path.join(dir, 'img_link.png');
    fs.symlinkSync(img, symlinkImg);
    const symRun = spawnSync(
      process.execPath,
      [symlinkScript, '--image', symlinkImg, '--boxes', boxesJson],
      { encoding: 'utf8' }
    );
    assert.equal(symRun.status, 2);

    const badArgRun = spawnSync(process.execPath, [symlinkScript, '--image', img], { encoding: 'utf8' });
    assert.equal(badArgRun.status, 2);

    const blankBgRun = spawnSync(
      process.execPath,
      [symlinkScript, '--image', img, '--bg-image=', '--region', 'ok|#fff|4,4,76,36|16'],
      { encoding: 'utf8' }
    );
    assert.equal(blankBgRun.status, 2);

    const pxBuf = makeSolidRgba(20, 20, 10, 10, 10);
    fillRect(pxBuf, 20, 0, 0, 1, 1, 255, 255, 255);
    const pxImg = path.join(dir, 'px_mode.png');
    await fs.promises.writeFile(pxImg, encodePngRgba(20, 20, pxBuf));
    const pxRun = spawnSync(
      process.execPath,
      [symlinkScript, '--image', pxImg, '--coords', 'px', '--region', 'p|#ffffff|0,0,1,1|16', '--json'],
      { encoding: 'utf8' }
    );
    assert.equal(pxRun.status, 1);
    assert.equal(JSON.parse(pxRun.stdout).results[0].medRatio, 1);
  });
});
