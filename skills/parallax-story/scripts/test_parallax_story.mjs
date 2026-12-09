import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { decodePngRgba, encodePngRgba, sanitizeLogText } from './png_codec.mjs';
import {
  buildTransitionStops,
  isAllowedNavigationUrl,
  isAllowedRequestUrl,
  parseCli,
  startLocalDenyProxy,
  validateExecutablePath,
  validateUrl,
} from './qa_parallax.mjs';
import { cleanRgbaLayer, findWebpEncoder, inspectAlphaBounds } from './rgba_layers.mjs';

const RGBA_SCRIPT = fileURLToPath(new URL('./rgba_layers.mjs', import.meta.url));
const QA_SCRIPT = fileURLToPath(new URL('./qa_parallax.mjs', import.meta.url));
const CONTRAST_SCRIPT = fileURLToPath(new URL('./pixel_contrast.mjs', import.meta.url));

async function withTempDir(fn) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'parallax-story-test-'));
  try {
    return await fn(dir);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

function makeRgbaBuffer(width, height, r = 0, g = 0, b = 0, a = 0) {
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

function paintRect(buf, width, x0, y0, x1, y1, r, g, b, a) {
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const o = (y * width + x) * 4;
      buf[o] = r;
      buf[o + 1] = g;
      buf[o + 2] = b;
      buf[o + 3] = a;
    }
  }
}

test('clean-rgba despeckles stray islands, fills bleed RGB on alpha=0, flips, and splits doors', async () => {
  await withTempDir(async (dir) => {
    const W = 40;
    const H = 30;
    const srcBuf = makeRgbaBuffer(W, H, 255, 255, 255, 0);
    paintRect(srcBuf, W, 0, 20, 12, 30, 80, 90, 100, 255);
    paintRect(srcBuf, W, 32, 0, 40, 30, 90, 80, 70, 255);
    paintRect(srcBuf, W, 20, 10, 22, 12, 240, 240, 240, 255);

    const srcPng = path.join(dir, 'raw.png');
    const outPng = path.join(dir, 'clean.png');
    const leftPng = path.join(dir, 'left.png');
    const rightPng = path.join(dir, 'right.png');
    await fs.promises.writeFile(srcPng, encodePngRgba(W, H, srcBuf));

    const res = await cleanRgbaLayer(srcPng, outPng, {
      bleedRgb: [10, 20, 30],
      flipX: true,
      windowRadius: 4,
      minNeighbors: 15,
      splitFlanksOut: [leftPng, rightPng],
      quiet: true,
    });
    assert.equal(res.status, 'PASS');
    assert.equal(res.despeckledPixels, 4);

    const decoded = decodePngRgba(await fs.promises.readFile(outPng));
    const clearedIdx = (10 * W + 19) * 4;
    assert.equal(decoded.data[clearedIdx + 3], 0);
    assert.deepEqual([...decoded.data.subarray(clearedIdx, clearedIdx + 3)], [10, 20, 30]);

    const flippedLeftEdgeIdx = (25 * W + (W - 1)) * 4;
    assert.equal(decoded.data[flippedLeftEdgeIdx + 3], 255);

    const leftDecoded = decodePngRgba(await fs.promises.readFile(leftPng));
    const rightDecoded = decodePngRgba(await fs.promises.readFile(rightPng));
    assert.equal(leftDecoded.data[(25 * W + (W - 1)) * 4 + 3], 0);
    assert.equal(rightDecoded.data[(25 * W + (W - 1)) * 4 + 3], 255);

    const smallPng = path.join(dir, 'small.png');
    const smallOut = path.join(dir, 'small-clean.png');
    await fs.promises.writeFile(smallPng, encodePngRgba(8, 8, makeRgbaBuffer(8, 8, 80, 90, 100, 255)));
    await assert.rejects(cleanRgbaLayer(smallPng, smallOut, { quiet: true }), /remove every visible pixel/);
    assert.equal(fs.existsSync(smallOut), false);

    const overwriteErr = spawnSync(
      process.execPath,
      [RGBA_SCRIPT, 'clean-rgba', '--src', srcPng, '--out', outPng],
      { encoding: 'utf8' }
    );
    assert.equal(overwriteErr.status, 2);

    const physicalDir = path.join(dir, 'physical');
    const nestedDir = path.join(physicalDir, 'nested');
    await fs.promises.mkdir(nestedDir, { recursive: true });
    const alias = path.join(dir, 'alias');
    fs.symlinkSync(nestedDir, alias, 'dir');
    const neighboringOut = path.join(dir, 'shared.png');
    await fs.promises.writeFile(neighboringOut, 'keep this file');
    const physicalResult = await cleanRgbaLayer(srcPng, `${alias}/../shared.png`, {
      force: true,
      quiet: true,
      splitFlanksOut: [`${alias}/../left.png`, `${alias}/../right.png`],
    });
    const resolvedDir = await fs.promises.realpath(physicalDir);
    assert.equal(physicalResult.out, path.join(resolvedDir, 'shared.png'));
    assert.equal(physicalResult.splitLeft, path.join(resolvedDir, 'left.png'));
    assert.equal(physicalResult.splitRight, path.join(resolvedDir, 'right.png'));
    assert.equal(await fs.promises.readFile(neighboringOut, 'utf8'), 'keep this file');
    assert.equal(decodePngRgba(await fs.promises.readFile(physicalResult.out)).width, W);

    const symSrc = path.join(dir, 'sym.png');
    fs.symlinkSync(srcPng, symSrc);
    const symErr = spawnSync(
      process.execPath,
      [RGBA_SCRIPT, 'clean-rgba', '--src', symSrc, '--out', path.join(dir, 'out2.png')],
      { encoding: 'utf8' }
    );
    assert.equal(symErr.status, 2);
  });
});

test('inspect-alpha detects anchored borders, solid >85% wipe spines, and floating islands', async () => {
  await withTempDir(async (dir) => {
    const W = 40;
    const H = 40;
    const spineBuf = makeRgbaBuffer(W, H, 0, 0, 0, 0);
    paintRect(spineBuf, W, 14, 0, 26, H, 50, 60, 70, 255);
    const spinePng = path.join(dir, 'spine.png');
    await fs.promises.writeFile(spinePng, encodePngRgba(W, H, spineBuf));

    const spineReport = await inspectAlphaBounds(spinePng, { quiet: true });
    assert.equal(spineReport.floatingIsland, false);
    assert.deepEqual(spineReport.anchored.sort(), ['bottom', 'top']);
    assert.ok(spineReport.solidXBand);
    assert.equal(spineReport.solidXBand.startPct, 35);
    assert.equal(spineReport.solidXBands.length, 1);

    const gw = 120;
    const gh = 40;
    const splitGapBuf = makeRgbaBuffer(gw, gh, 0, 0, 0, 0);
    paintRect(splitGapBuf, gw, 0, 0, 15, gh, 40, 50, 60, 255);
    paintRect(splitGapBuf, gw, 105, 0, 120, gh, 40, 50, 60, 255);
    const splitGapPng = path.join(dir, 'split_gap.png');
    await fs.promises.writeFile(splitGapPng, encodePngRgba(gw, gh, splitGapBuf));
    const gapReport = await inspectAlphaBounds(splitGapPng, { quiet: true });
    assert.equal(gapReport.solidXBands.length, 2);
    assert.ok(gapReport.solidXBand.endPct <= 15);

    const islandBuf = makeRgbaBuffer(W, H, 0, 0, 0, 0);
    paintRect(islandBuf, W, 10, 10, 30, 30, 50, 60, 70, 255);
    const islandPng = path.join(dir, 'island.png');
    await fs.promises.writeFile(islandPng, encodePngRgba(W, H, islandBuf));

    const islandReport = await inspectAlphaBounds(islandPng, { quiet: true });
    assert.equal(islandReport.floatingIsland, true);

    const reqAnchorFail = spawnSync(
      process.execPath,
      [RGBA_SCRIPT, 'inspect-alpha', '--src', islandPng, '--require-anchored'],
      { encoding: 'utf8' }
    );
    assert.equal(reqAnchorFail.status, 1);

    const symlinkScript = path.join(dir, 'rgba_link.mjs');
    fs.symlinkSync(RGBA_SCRIPT, symlinkScript);
    const reqAnchorOk = spawnSync(
      process.execPath,
      [symlinkScript, 'inspect-alpha', '--src', spinePng, '--require-anchored', '--json'],
      { encoding: 'utf8' }
    );
    assert.equal(reqAnchorOk.status, 0, reqAnchorOk.stderr);
    assert.equal(JSON.parse(reqAnchorOk.stdout).status, 'PASS');
  });
});

test('qa_parallax helpers compute exact pre-wipe stops, reject Chrome, reject non-local URLs, and guard overwrite', async () => {
  const stops = buildTransitionStops([{ start: 0.14, end: 0.20, startStr: '0.14', endStr: '0.20' }]);
  assert.deepEqual(
    stops.map((s) => [s.suffix, s.p]),
    [
      ['pre', 0.139],
      ['start', 0.14],
      ['25', 0.155],
      ['50', 0.17],
      ['95', 0.197],
    ]
  );

  const fineStops = buildTransitionStops([{ start: 0.14004, end: 0.2, startStr: '0.14004', endStr: '0.2' }]);
  assert.equal(fineStops.find((s) => s.suffix === 'start').pStr, '0.14004');
  assert.equal(fineStops.find((s) => s.suffix === 'pre').p, 0.13904);

  const narrowStops = buildTransitionStops([{ start: 0.123456789012, end: 0.123456789013 }]);
  for (const s of narrowStops.filter((x) => x.suffix !== 'pre')) {
    assert.ok(s.p >= 0.123456789012 && s.p <= 0.123456789013);
  }

  assert.equal(isAllowedRequestUrl('http://localhost:8124/a', false), true);
  assert.equal(isAllowedRequestUrl('http://127.0.0.1:8124/a', false), true);
  assert.equal(isAllowedRequestUrl('data:image/png;base64,AA==', false), true);
  assert.equal(isAllowedRequestUrl('blob:http://localhost:8124/1', false), true);
  assert.equal(isAllowedRequestUrl('about:srcdoc', false), true);
  assert.equal(isAllowedRequestUrl('https://example.com/a.png', false), false);
  assert.equal(isAllowedRequestUrl('http://127.0.0.2:8080/a', false), false);
  assert.equal(isAllowedRequestUrl('http://foo.localhost:8080/a', false), false);

  assert.throws(() => parseCli(['--chapters', '']), /at least one/);
  assert.throws(() => parseCli(['--transitions', '0.50:0.40']), /End must be > start/);
  assert.throws(() => validateUrl('https://example.com'), /non-local URL/);
  assert.equal(validateUrl('http://127.0.0.1:8124'), 'http://127.0.0.1:8124/');
  assert.equal(isAllowedNavigationUrl('https://example.com', false), false);
  assert.equal(isAllowedNavigationUrl('https://example.com', true), true);
  assert.equal(isAllowedNavigationUrl('about:blank', false), true);
  assert.equal(sanitizeLogText('bad\x1b[31mred\x1b[0m\nline'), 'bad red line');

  await withTempDir(async (dir) => {
    const fakeApp = path.join(dir, 'Google Chrome.app', 'Contents', 'MacOS');
    fs.mkdirSync(fakeApp, { recursive: true });
    const fakeChrome = path.join(fakeApp, 'Google Chrome');
    fs.writeFileSync(fakeChrome, '#!/bin/sh\nexit 0\n', { mode: 0o755 });
    assert.throws(() => validateExecutablePath(fakeChrome), /installed Google Chrome/i);

    const srcBuf = makeRgbaBuffer(20, 20, 10, 20, 30, 255);
    const srcPng = path.join(dir, 'src.png');
    await fs.promises.writeFile(srcPng, encodePngRgba(20, 20, srcBuf));
    const dupOut = path.join(dir, 'dup.png');
    await assert.rejects(
      () => cleanRgbaLayer(srcPng, dupOut, { splitFlanksOut: [dupOut, path.join(dir, 'r.png')], quiet: true }),
      /Duplicate destination path/
    );

    const realDir = path.join(dir, 'real_out');
    const aliasDir = path.join(dir, 'alias_out');
    fs.mkdirSync(realDir);
    fs.symlinkSync(realDir, aliasDir);
    await assert.rejects(
      () =>
        cleanRgbaLayer(srcPng, path.join(realDir, 'a.png'), {
          splitFlanksOut: [path.join(aliasDir, 'a.png'), path.join(realDir, 'b.png')],
          quiet: true,
        }),
      /Duplicate destination path/
    );

    await assert.rejects(
      () => cleanRgbaLayer(srcPng, path.join(dir, 'w.png'), { windowRadius: 1, minNeighbors: 80, quiet: true }),
      /exceeds window size/
    );

    if (process.platform === 'darwin') {
      await assert.rejects(
        () =>
          cleanRgbaLayer(srcPng, path.join(dir, 'caf\u00e9.png'), {
            splitFlanksOut: [path.join(dir, 'cafe\u0301.png'), path.join(dir, 'right-norm.png')],
            quiet: true,
          }),
        /Duplicate destination path/
      );
    }

    if (findWebpEncoder()) {
      const webpDir = path.join(dir, 'webp_clean');
      fs.mkdirSync(webpDir);
      const outCleanPng = path.join(webpDir, 'layer.png');
      const outCleanWebp = path.join(webpDir, 'layer.webp');
      const webpSummary = await cleanRgbaLayer(srcPng, outCleanPng, {
        webpOutPath: outCleanWebp,
        force: false,
        quiet: true,
      });
      assert.equal(webpSummary.status, 'PASS');
      assert.equal(fs.existsSync(outCleanPng), true);
      assert.equal(fs.existsSync(outCleanWebp), true);
      assert.deepEqual(
        fs.readdirSync(webpDir).filter((f) => f.startsWith('.tmp-')),
        []
      );
    }

    const noEncOut = path.join(dir, 'nowebp_out.png');
    const noEncRun = spawnSync(
      process.execPath,
      [
        RGBA_SCRIPT,
        'clean-rgba',
        '--src',
        srcPng,
        '--out',
        noEncOut,
        '--webp-out',
        path.join(dir, 'out.webp'),
      ],
      { encoding: 'utf8', env: { ...process.env, PATH: '/nonexistent' } }
    );
    assert.equal(noEncRun.status, 2, noEncRun.stderr);
    assert.match(noEncRun.stderr, /UNAVAILABLE/);
    assert.equal(fs.existsSync(noEncOut), false);

    const symTarget = path.join(dir, 'sym_target.png');
    const symOut = path.join(dir, 'sym_out.png');
    fs.writeFileSync(symTarget, 'keep');
    fs.symlinkSync(symTarget, symOut);
    await assert.rejects(
      () => cleanRgbaLayer(srcPng, symOut, { force: true, quiet: true }),
      /symbolic link/i
    );

    const blankWebpRun = spawnSync(
      process.execPath,
      [RGBA_SCRIPT, 'clean-rgba', '--src', srcPng, '--out', path.join(dir, 'unused.png'), '--webp-out='],
      { encoding: 'utf8' }
    );
    assert.equal(blankWebpRun.status, 2);

    const outDir = path.join(dir, 'qa');
    fs.mkdirSync(outDir);
    fs.writeFileSync(path.join(outDir, 'qa_report.json'), '{}');

    const overwriteRun = spawnSync(
      process.execPath,
      [QA_SCRIPT, '--url', 'http://localhost:8124', '--out-dir', outDir],
      { encoding: 'utf8' }
    );
    assert.equal(overwriteRun.status, 2);
    assert.match(overwriteRun.stderr, /--force/);

    const partialDir = path.join(dir, 'partial');
    fs.mkdirSync(partialDir);
    fs.writeFileSync(path.join(partialDir, 'qa_1610_c1_p0_00.png'), 'x');
    const partialRun = spawnSync(
      process.execPath,
      [QA_SCRIPT, '--url', 'http://localhost:8124', '--out-dir', partialDir, '--chapters', '0.00'],
      { encoding: 'utf8' }
    );
    assert.equal(partialRun.status, 2);
    assert.match(partialRun.stderr, /--force/);

    const danglingDir = path.join(dir, 'dangling_out');
    fs.symlinkSync(path.join(dir, 'missing_target_dir'), danglingDir);
    const symDirRun = spawnSync(
      process.execPath,
      [QA_SCRIPT, '--url', 'http://localhost:8124', '--out-dir', danglingDir],
      { encoding: 'utf8' }
    );
    assert.equal(symDirRun.status, 2);
    assert.match(symDirRun.stderr, /symbolic link/i);

    const missingPwRun = spawnSync(
      process.execPath,
      [
        QA_SCRIPT,
        '--url',
        'http://localhost:8124',
        '--out-dir',
        path.join(dir, 'fresh'),
        '--playwright',
        path.join(dir, 'missing-playwright.mjs'),
      ],
      { encoding: 'utf8', env: { ...process.env, CHROME_PATH: '' } }
    );
    assert.equal(missingPwRun.status, 2);
    assert.match(missingPwRun.stderr, /UNAVAILABLE/);

    const img = path.join(dir, 'smoke.png');
    await fs.promises.writeFile(img, encodePngRgba(80, 40, makeRgbaBuffer(80, 40, 20, 25, 30, 255)));
    const contrastOk = spawnSync(
      process.execPath,
      [CONTRAST_SCRIPT, '--image', img, '--region', 'ok|#f8fafc|4,4,76,36|16', '--json'],
      { encoding: 'utf8' }
    );
    assert.equal(contrastOk.status, 0, contrastOk.stderr);
    assert.equal(JSON.parse(contrastOk.stdout).status, 'PASS');
  });
});

test('loopback QA proxy denies non-local HTTP and tunnels', async (t) => {
  const blocked = [];
  let denyProxy;
  try {
    denyProxy = await startLocalDenyProxy((msg) => blocked.push(msg));
  } catch (err) {
    if (!err.message.startsWith('UNAVAILABLE: Cannot bind the loopback QA proxy')) throw err;
    t.skip(err.message);
    return;
  }
  try {
    const httpRes = await new Promise((resolve, reject) => {
      const req = http.request(
        {
          host: '127.0.0.1',
          port: denyProxy.port,
          method: 'GET',
          path: 'http://example.com/evil',
          headers: { host: 'example.com' },
        },
        (res) => resolve(res.statusCode)
      );
      req.on('error', reject);
      req.end();
    });
    assert.equal(httpRes, 403);

    const connectResp = await new Promise((resolve, reject) => {
      const sock = net.connect(denyProxy.port, '127.0.0.1', () => {
        sock.write('CONNECT example.com:443 HTTP/1.1\r\nHost: example.com:443\r\n\r\n');
      });
      let chunks = '';
      sock.setEncoding('utf8');
      sock.on('data', (d) => { chunks += d; });
      sock.on('end', () => resolve(chunks));
      sock.on('error', reject);
    });
    assert.equal(connectResp.startsWith('HTTP/1.1 403 Forbidden'), true);
    assert.equal(blocked[0], 'Blocked non-local request: http://example.com/evil');
    assert.equal(blocked[1], 'Blocked non-local tunnel: example.com:443');
  } finally {
    await denyProxy.close();
  }
});
