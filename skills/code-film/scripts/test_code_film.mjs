import assert from 'node:assert/strict';
import http from 'node:http';
import {
  chmodSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  rmSync,
  symlinkSync,
  writeFileSync,
} from 'node:fs';
import { execFileSync, spawn, spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { deflateSync } from 'node:zlib';
import { createPhysicalWorld } from '../assets/stage/physical-world.mjs';
import {
  computeSafeZone,
  createRng,
  effectiveFontSizeFromTransform,
  mixSeed,
  splitBalancedCaption,
  transformBox,
} from '../assets/stage/stage.mjs';
import { evaluateLayoutFrame, evaluateSeekDeterminism, groupVisualLines } from './check_layout.mjs';
import { verifyAnimatedWebp, writePipeChunk } from './render_code_film.mjs';
import { checkOutputDest, createLoopbackServer, publishStagedDir, publishStagedFiles } from './stage_io.mjs';

const SCRIPT_DIR = fileURLToPath(new URL('.', import.meta.url));
const CHECK_SCRIPT = resolve(SCRIPT_DIR, 'check_layout.mjs');
const RENDER_SCRIPT = resolve(SCRIPT_DIR, 'render_code_film.mjs');

function crc32(buf) {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i++) {
    c ^= buf[i];
    for (let k = 0; k < 8; k++) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
  }
  return (c ^ 0xffffffff) >>> 0;
}

function pngChunk(type, data) {
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length, 0);
  const tag = Buffer.from(type, 'ascii');
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(Buffer.concat([tag, data])), 0);
  return Buffer.concat([len, tag, data, crc]);
}

function makeSolidPng(width, height, rgba, mutatePixel = false) {
  const raw = Buffer.alloc((1 + width * 4) * height);
  for (let y = 0; y < height; y++) {
    const rowOffset = y * (1 + width * 4);
    raw[rowOffset] = 0;
    for (let x = 0; x < width; x++) {
      const px = rowOffset + 1 + x * 4;
      raw[px] = rgba[0];
      raw[px + 1] = rgba[1];
      raw[px + 2] = rgba[2];
      raw[px + 3] = rgba[3];
    }
  }
  if (mutatePixel) {
    raw[1] = (raw[1] + 40) & 0xff;
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8;
  ihdr[9] = 6;
  ihdr[10] = 0;
  ihdr[11] = 0;
  ihdr[12] = 0;
  const sig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  return Buffer.concat([sig, pngChunk('IHDR', ihdr), pngChunk('IDAT', deflateSync(raw)), pngChunk('IEND', Buffer.alloc(0))]);
}

function makeMockEnvironment() {
  const dir = mkdtempSync(join(tmpdir(), 'code-film-test-'));
  const playwright = join(dir, 'playwright.mjs');
  writeFileSync(
    playwright,
    "import { writeFileSync } from 'node:fs';\n" +
      'export const chromium = { launch: async options => {\n' +
      "if (process.env.MOCK_LAUNCH_LOG) writeFileSync(process.env.MOCK_LAUNCH_LOG, JSON.stringify(options));\n" +
      "throw new Error('MOCK_LAUNCH_ONLY'); }};\n",
  );
  const html = join(dir, 'index.html');
  writeFileSync(html, '<!doctype html><html><body><div id="stage"></div></body></html>');
  const shell = join(dir, 'chrome-headless-shell');
  writeFileSync(shell, '#!/bin/sh\nexit 0\n');
  chmodSync(shell, 0o700);
  return { dir, playwright, html, shell };
}

test('computeSafeZone enforces 16:9 and 9:16 margins including 220px portrait floor', () => {
  const landscape = computeSafeZone(1920, 1080, '16:9');
  assert.deepEqual(landscape, {
    top: 86,
    bottom: 108,
    left: 115,
    right: 115,
    x: 115,
    y: 86,
    width: 1690,
    height: 886,
  });

  const portrait = computeSafeZone(1080, 1920, '9:16');
  assert.deepEqual(portrait, {
    top: 269,
    bottom: 672,
    left: 65,
    right: 140,
    x: 65,
    y: 269,
    width: 875,
    height: 979,
  });

  const compactPortrait = computeSafeZone(360, 600, '9:16');
  assert.equal(compactPortrait.bottom, 220);
  assert.equal(compactPortrait.top, 84);
  assert.equal(compactPortrait.left, 22);
  assert.equal(compactPortrait.right, 47);
});

test('transformBox and evaluateLayoutFrame catch offscreen and safe-zone violations', () => {
  const safe = computeSafeZone(1920, 1080, '16:9');
  const shiftedBox = transformBox({ a: 1, b: 0, c: 0, d: 1, e: 1700, f: 400 }, 0, 0, 300, 48);
  assert.equal(shiftedBox.right, 2000);

  const offscreenFindings = evaluateLayoutFrame(
    {
      frame: 1,
      safe,
      items: [{ role: 'headline', text: 'Overflow Right', fontSize: 40, lineCount: 1, balanced: true, clipped: false, ...shiftedBox }],
    },
    { width: 1920, height: 1080, aspect: '16:9' },
  );
  assert.ok(offscreenFindings.some(f => f.code === 'TEXT_OFFSCREEN'));

  const marginFindings = evaluateLayoutFrame(
    {
      frame: 2,
      safe,
      items: [{ role: 'eyebrow', text: 'Too High', fontSize: 22, lineCount: 1, balanced: true, clipped: false, x: 140, y: 20, width: 200, height: 24, right: 340, bottom: 44 }],
    },
    { width: 1920, height: 1080, aspect: '16:9' },
  );
  assert.ok(marginFindings.some(f => f.code === 'SAFE_ZONE_VIOLATION'));
});

test('evaluateLayoutFrame detects text overlap, tiny fonts, caption overflow, imbalance, and clipping', () => {
  const safe = computeSafeZone(1920, 1080, '16:9');
  const items = [
    { role: 'headline', text: 'Title', fontSize: 48, lineCount: 1, balanced: true, clipped: false, x: 200, y: 200, width: 300, height: 60, right: 500, bottom: 260 },
    { role: 'subhead', text: 'Collides', fontSize: 10, lineCount: 1, balanced: true, clipped: true, x: 250, y: 230, width: 240, height: 30, right: 490, bottom: 260 },
  ];
  const findings = evaluateLayoutFrame({ frame: 0, safe, items }, { width: 1920, height: 1080, aspect: '16:9' });
  const codes = new Set(findings.map(f => f.code));
  assert.ok(codes.has('TEXT_OVERLAP'));
  assert.ok(codes.has('FONT_TOO_SMALL'));
  assert.ok(codes.has('TEXT_CLIPPED'));

  const wrappedLong = splitBalancedCaption('One two three four five six seven eight nine ten eleven twelve thirteen fourteen', 28);
  assert.ok(wrappedLong.lineCount >= 3);
  const unbalancedSplit = splitBalancedCaption('This opening line is disproportionately wide compared to\nhi', 60);
  assert.equal(unbalancedSplit.lineCount, 2);
  assert.equal(unbalancedSplit.balanced, false);

  const capFindings = evaluateLayoutFrame(
    {
      frame: 3,
      safe,
      items: [
        { role: 'caption', text: 'Three lines', fontSize: 24, ...wrappedLong, clipped: false, x: 200, y: 760, width: 500, height: 110, right: 700, bottom: 870 },
        { role: 'caption', text: 'Unbalanced', fontSize: 24, ...unbalancedSplit, clipped: false, x: 200, y: 550, width: 500, height: 80, right: 700, bottom: 630 },
      ],
    },
    { width: 1920, height: 1080, aspect: '16:9' },
  );
  const capCodes = new Set(capFindings.map(f => f.code));
  assert.ok(capCodes.has('CAPTION_OVERFLOW'));
  assert.ok(capCodes.has('CAPTION_UNBALANCED'));

  const cleanCaption = splitBalancedCaption('Deterministic pipeline steps keep captions centered and balanced.', 36);
  assert.equal(cleanCaption.lineCount, 2);
  assert.equal(cleanCaption.balanced, true);
  const cleanFindings = evaluateLayoutFrame(
    {
      frame: 4,
      safe,
      items: [{ role: 'caption', text: 'Balanced', fontSize: 24, ...cleanCaption, clipped: false, x: 400, y: 820, width: 500, height: 80, right: 900, bottom: 900 }],
    },
    { width: 1920, height: 1080, aspect: '16:9' },
  );
  assert.equal(cleanFindings.length, 0);

  const explicitBalanced = splitBalancedCaption('Deterministic seek repeats\nevery stage frame cleanly', 48);
  assert.equal(explicitBalanced.lineCount, 2);
  assert.deepEqual(explicitBalanced.lineLengths, [26, 25]);
  assert.equal(explicitBalanced.balanced, true);
  const explicitFindings = evaluateLayoutFrame(
    {
      frame: 5,
      safe,
      items: [{ role: 'caption', text: 'Explicit Balanced', fontSize: 24, ...explicitBalanced, clipped: false, x: 400, y: 820, width: 500, height: 80, right: 900, bottom: 900 }],
    },
    { width: 1920, height: 1080, aspect: '16:9' },
  );
  assert.equal(explicitFindings.length, 0);

  const scaledSize = effectiveFontSizeFromTransform(24, { a: 0.25, b: 0, c: 0, d: 0.25, e: 0, f: 0 });
  assert.equal(scaledSize, 6);
  const scaledFindings = evaluateLayoutFrame(
    {
      frame: 6,
      safe,
      items: [{ role: 'headline', text: 'Scaled Tiny', fontSize: scaledSize, lineCount: 1, balanced: true, clipped: false, x: 200, y: 200, width: 120, height: 24, right: 320, bottom: 224 }],
    },
    { width: 1920, height: 1080, aspect: '16:9' },
  );
  assert.ok(scaledFindings.some(f => f.code === 'FONT_TOO_SMALL'));
});

test('evaluateSeekDeterminism passes identical frames and fails altered pixel or layout replay', () => {
  const pngA = makeSolidPng(8, 8, [12, 34, 56, 255], false);
  const pngB = makeSolidPng(8, 8, [12, 34, 56, 255], false);
  const pngMut = makeSolidPng(8, 8, [12, 34, 56, 255], true);
  const layoutA = { items: [{ role: 'headline', text: 'Lock', x: 100, y: 120, width: 80, height: 40 }] };
  const layoutShift = { items: [{ role: 'headline', text: 'Lock', x: 104, y: 120, width: 80, height: 40 }] };

  const ok = evaluateSeekDeterminism([{ label: 't=0', pngA, pngB, layoutA, layoutB: layoutA }], 0.5);
  assert.equal(ok.findings.length, 0);
  assert.equal(ok.pixelStats[0].exactMatch, true);

  const badPx = evaluateSeekDeterminism([{ label: 't=0', pngA, pngB: pngMut, layoutA, layoutB: layoutA }], 0.05);
  assert.equal(badPx.findings[0].code, 'NONDETERMINISTIC_SEEK');

  const badLayout = evaluateSeekDeterminism([{ label: 't=mid', pngA, pngB, layoutA, layoutB: layoutShift }], 0.5);
  assert.equal(badLayout.findings[0].code, 'NONDETERMINISTIC_SEEK');
});

test('ADR 0010, ADR 0012, and ADR 0028 boundaries hold across check_layout and render_code_film CLIs', () => {
  const env = makeMockEnvironment();
  try {
    const chromeDir = join(env.dir, 'Google Chrome.app', 'Contents', 'MacOS');
    mkdirSync(chromeDir, { recursive: true });
    const fakeChrome = join(chromeDir, 'Google Chrome');
    writeFileSync(fakeChrome, '#!/bin/sh\nexit 0\n');
    chmodSync(fakeChrome, 0o700);
    const chromeAlias = join(env.dir, 'headless-alias');
    symlinkSync(fakeChrome, chromeAlias);

    for (const [label, scriptPath, outName] of [
      ['check', CHECK_SCRIPT, 'layout-out'],
      ['render', RENDER_SCRIPT, 'film-out.mp4'],
    ]) {
      for (const badBrowser of [fakeChrome, chromeAlias, join(env.dir, 'missing')]) {
        const dest = join(env.dir, `${label}-ban-${Math.random()}-${outName}`);
        const res = spawnSync('node', [scriptPath, env.playwright, env.html, dest], {
          env: { ...process.env, CHROME_PATH: badBrowser },
          encoding: 'utf8',
        });
        assert.equal(res.status, 2);
        assert.ok(res.stderr.includes('CHROME_PATH'));
        assert.equal(JSON.parse(res.stdout).status, 'ERROR');
      }

      const symTarget = join(env.dir, `${label}-sym.html`);
      symlinkSync(env.html, symTarget);
      const resSym = spawnSync('node', [scriptPath, env.playwright, symTarget, join(env.dir, `${label}-sym-${outName}`)], {
        env: { ...process.env, CHROME_PATH: env.shell },
        encoding: 'utf8',
      });
      assert.equal(resSym.status, 2);
      assert.equal(JSON.parse(resSym.stdout).reason_code, 'UNSAFE_INPUT');

      const resRemote = spawnSync('node', [scriptPath, env.playwright, 'https://example.com/stage.html', join(env.dir, `${label}-rem-${outName}`)], {
        env: { ...process.env, CHROME_PATH: env.shell },
        encoding: 'utf8',
      });
      assert.equal(resRemote.status, 2);
      assert.equal(JSON.parse(resRemote.stdout).reason_code, 'REMOTE_TARGET_BLOCKED');

      const fifoPath = join(env.dir, `${label}-fifo.html`);
      execFileSync('mkfifo', [fifoPath]);
      const resFifo = spawnSync('node', [scriptPath, env.playwright, fifoPath, join(env.dir, `${label}-fifo-${outName}`)], {
        env: { ...process.env, CHROME_PATH: env.shell },
        encoding: 'utf8',
      });
      assert.equal(resFifo.status, 2);
      assert.equal(JSON.parse(resFifo.stdout).reason_code, 'UNSAFE_INPUT');
    }

    const keepFile = join(env.dir, 'keep.mp4');
    writeFileSync(keepFile, 'SENTINEL_MP4_BYTES');
    const colRender = spawnSync('node', [RENDER_SCRIPT, env.playwright, env.html, keepFile], {
      env: { ...process.env, CHROME_PATH: env.shell },
      encoding: 'utf8',
    });
    assert.equal(colRender.status, 2);
    assert.equal(JSON.parse(colRender.stdout).reason_code, 'OUTPUT_EXISTS');
    assert.equal(readFileSync(keepFile, 'utf8'), 'SENTINEL_MP4_BYTES');

    const failForce = spawnSync('node', [RENDER_SCRIPT, env.playwright, env.html, keepFile, '--force'], {
      env: { ...process.env, CHROME_PATH: env.shell },
      encoding: 'utf8',
    });
    assert.equal(failForce.status, 2);
    assert.equal(readFileSync(keepFile, 'utf8'), 'SENTINEL_MP4_BYTES');
  } finally {
    rmSync(env.dir, { recursive: true, force: true });
  }
});

test('createRng is repeatable per seed/frame, honors seed=0, and physical-world degrades cleanly without Three.js', async () => {
  const r0a = createRng(0);
  const r0b = createRng(0);
  const r1 = createRng(1);
  assert.deepEqual([r0a(), r0a()], [r0b(), r0b()]);
  assert.notDeepEqual([r0a(), r0a()], [r1(), r1()]);

  const s1a = createRng(mixSeed(42, 15));
  const s1b = createRng(mixSeed(42, 15));
  const s2 = createRng(mixSeed(42, 16));
  const seq1 = [s1a(), s1a(), s1a()];
  const seq2 = [s1b(), s1b(), s1b()];
  const seq3 = [s2(), s2(), s2()];
  assert.deepEqual(seq1, seq2);
  assert.notDeepEqual(seq1, seq3);

  const world = await createPhysicalWorld({ threeModuleUrl: null, width: 1280, height: 720 });
  assert.equal(world.available, false);
  world.dispose();
});

test('loopback static server confines paths inside stage root and blocks traversal or symlink escapes', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'code-film-srv-'));
  const outside = mkdtempSync(join(tmpdir(), 'code-film-outside-'));
  let srv = null;
  try {
    const rootHtml = join(dir, 'index.html');
    const secretFile = join(outside, 'secret.txt');
    writeFileSync(rootHtml, '<html>ok</html>');
    writeFileSync(secretFile, 'TOP_SECRET');
    symlinkSync(secretFile, join(dir, 'escaped.txt'));

    srv = await createLoopbackServer(rootHtml);
    const resHome = await fetch(`${srv.origin}/`);
    assert.equal(resHome.status, 200);
    assert.equal(await resHome.text(), '<html>ok</html>');

    const srvUrl = new URL(srv.origin);
    const encStatus = await new Promise((res, rej) => {
      const req = http.get({ hostname: '127.0.0.1', port: srvUrl.port, path: '/%2e%2e/secret.txt' }, reply => {
        reply.resume();
        res(reply.statusCode);
      });
      req.on('error', rej);
    });
    assert.equal(encStatus, 403);

    const rawStatus = await new Promise((res, rej) => {
      const req = http.get({ hostname: '127.0.0.1', port: srvUrl.port, path: '/../secret.txt' }, reply => {
        reply.resume();
        res(reply.statusCode);
      });
      req.on('error', rej);
    });
    assert.equal(rawStatus, 403);

    const resEsc = await fetch(`${srv.origin}/escaped.txt`);
    assert.equal(resEsc.status, 403);

    writeFileSync(join(dir, '.env'), 'SECRET=1');
    const resDot = await fetch(`${srv.origin}/.env`);
    assert.equal(resDot.status, 403);
  } finally {
    if (srv) await srv.close();
    rmSync(dir, { recursive: true, force: true });
    rmSync(outside, { recursive: true, force: true });
  }
});

test('writePipeChunk rejects promptly when child exits before or during backpressured pipe write', async () => {
  const exitedChild = spawn(process.execPath, ['-e', 'process.exit(8)'], { stdio: ['pipe', 'ignore', 'ignore'] });
  await new Promise(res => exitedChild.once('close', res));
  await assert.rejects(() => writePipeChunk(exitedChild, Buffer.alloc(1024)), /exited|closed/i);

  const dyingChild = spawn(process.execPath, ['-e', 'setTimeout(() => process.exit(8), 25)'], {
    stdio: ['pipe', 'ignore', 'ignore'],
  });
  await assert.rejects(() => writePipeChunk(dyingChild, Buffer.alloc(2 * 1024 * 1024)), /exited|closed|EPIPE/i);
});

function makeRiffWebp(chunks) {
  const bodyParts = [Buffer.from('WEBP', 'ascii')];
  for (const [fourcc, payloadLen] of chunks) {
    const hdr = Buffer.alloc(8);
    hdr.write(fourcc, 0, 'ascii');
    hdr.writeUInt32LE(payloadLen, 4);
    const pad = payloadLen & 1;
    bodyParts.push(hdr, Buffer.alloc(payloadLen + pad));
  }
  const body = Buffer.concat(bodyParts);
  const riff = Buffer.alloc(8);
  riff.write('RIFF', 0, 'ascii');
  riff.writeUInt32LE(body.length, 4);
  return Buffer.concat([riff, body]);
}

test('verifyAnimatedWebp, transactional publishStagedFiles, overlapping outputs, --force dir guard, and capture failure abort', () => {
  const dir = mkdtempSync(join(tmpdir(), 'code-film-tx-'));
  try {
    const staticWebp = join(dir, 'static.webp');
    writeFileSync(staticWebp, makeRiffWebp([['VP8 ', 12]]));
    assert.equal(verifyAnimatedWebp(staticWebp).valid, false);

    const singleFrameWebp = join(dir, 'single.webp');
    writeFileSync(singleFrameWebp, makeRiffWebp([['ANIM', 6], ['ANMF', 16]]));
    assert.equal(verifyAnimatedWebp(singleFrameWebp).valid, false);

    const animWebp = join(dir, 'anim.webp');
    writeFileSync(animWebp, makeRiffWebp([['ANIM', 6], ['ANMF', 16], ['ANMF', 16]]));
    assert.deepEqual(verifyAnimatedWebp(animWebp), { valid: true, reason: null, anmfCount: 2, hasAnim: true });

    const stagedMp4 = join(dir, 'staged.mp4');
    const destMp4 = join(dir, 'out.mp4');
    const destWebp = join(dir, 'out.webp');
    writeFileSync(stagedMp4, 'NEW_MP4');
    writeFileSync(destMp4, 'OLD_MP4');
    assert.throws(
      () => publishStagedFiles([{ staged: stagedMp4, dest: destMp4 }, { staged: join(dir, 'missing.webp'), dest: destWebp }], true),
      /PUBLISH_FAILED|ENOENT/,
    );
    assert.equal(readFileSync(destMp4, 'utf8'), 'OLD_MP4');
    assert.equal(existsSync(destWebp), false);

    const userDir = join(dir, 'user-dir');
    mkdirSync(userDir);
    writeFileSync(join(userDir, 'user-notes.txt'), 'KEEP_NOTES');
    assert.throws(() => checkOutputDest(userDir, true, 'dir'), /UNSAFE_FORCE_DIR|report\.json/);
    assert.equal(readFileSync(join(userDir, 'user-notes.txt'), 'utf8'), 'KEEP_NOTES');

    const reportDir = join(dir, 'report-dir');
    mkdirSync(reportDir);
    writeFileSync(join(reportDir, 'report.json'), JSON.stringify({ schema: 1, metrics: {} }));
    assert.equal(checkOutputDest(reportDir, true, 'dir'), resolve(reportDir));

    const lateDest = join(dir, 'late-dest');
    const lateStaged = join(dir, 'late-staged');
    mkdirSync(lateDest);
    mkdirSync(lateStaged);
    writeFileSync(join(lateDest, 'notes.txt'), 'KEEP_LATE_NOTES');
    writeFileSync(join(lateStaged, 'report.json'), JSON.stringify({ schema: 1, metrics: {} }));
    assert.throws(() => publishStagedDir(lateStaged, lateDest, true), /UNSAFE_FORCE_DIR|report\.json/);
    assert.equal(readFileSync(join(lateDest, 'notes.txt'), 'utf8'), 'KEEP_LATE_NOTES');

    const env = makeMockEnvironment();
    try {
      const samePath = join(env.dir, 'same.mp4');
      const overlapRes = spawnSync(
        'node',
        [RENDER_SCRIPT, env.playwright, env.html, samePath, '--webp-preview', samePath, '--force'],
        { env: { ...process.env, CHROME_PATH: env.shell }, encoding: 'utf8' },
      );
      assert.equal(overlapRes.status, 2);
      assert.equal(JSON.parse(overlapRes.stdout).reason_code, 'OVERLAPPING_OUTPUT');

      if (process.platform === 'darwin') {
        const cafeNfc = join(env.dir, 'caf\u00e9.mp4');
        const cafeNfd = join(env.dir, 'cafe\u0301.mp4');
        writeFileSync(cafeNfc, 'KEEP_CAFE');
        const uniOverlap = spawnSync(
          'node',
          [RENDER_SCRIPT, env.playwright, env.html, cafeNfc, '--webp-preview', cafeNfd, '--force'],
          { env: { ...process.env, CHROME_PATH: env.shell }, encoding: 'utf8' },
        );
        assert.equal(uniOverlap.status, 2);
        assert.equal(JSON.parse(uniOverlap.stdout).reason_code, 'OVERLAPPING_OUTPUT');
        assert.equal(readFileSync(cafeNfc, 'utf8'), 'KEEP_CAFE');
      }

      const mismatchPw = join(env.dir, 'mismatch-pw.mjs');
      writeFileSync(
        mismatchPw,
        'export const chromium = { launch: async () => ({\n' +
          '  newContext: async () => ({ newPage: async () => ({\n' +
          '    on: () => {},\n' +
          '    route: async () => {},\n' +
          '    goto: async () => {},\n' +
          '    evaluate: async fn => (fn.length === 0 ? { width: 640, height: 360, fps: 25 } : undefined),\n' +
          '    waitForFunction: async () => {},\n' +
          '  }) }),\n' +
          '  close: async () => {},\n' +
          '}) };\n',
      );
      const misRes = spawnSync(
        'node',
        [CHECK_SCRIPT, mismatchPw, env.html, join(env.dir, 'mis-out'), '--width', '320', '--height', '180', '--fps', '10', '--duration', '0.5'],
        { env: { ...process.env, CHROME_PATH: env.shell }, encoding: 'utf8' },
      );
      assert.equal(misRes.status, 1);
      assert.equal(JSON.parse(misRes.stdout).findings[0].code, 'STAGE_CONTRACT_MISMATCH');

      const hasFfmpeg = spawnSync('ffmpeg', ['-version']).status === 0;
      if (hasFfmpeg) {
        const pngB64 = makeSolidPng(320, 180, [10, 20, 30, 255]).toString('base64');
        const throwPw = join(env.dir, 'throw-pw.mjs');
        writeFileSync(
          throwPw,
          `const frameBuf = Buffer.from('${pngB64}', 'base64');\n` +
            'export const chromium = { launch: async () => ({\n' +
            '  newContext: async () => ({ newPage: async () => ({\n' +
            '    on: () => {},\n' +
            '    route: async () => {},\n' +
            '    goto: async () => {},\n' +
            '    evaluate: async fn => (fn.length === 0 ? { width: 320, height: 180, fps: 10 } : undefined),\n' +
            '    waitForFunction: async () => {},\n' +
            '    _n: 0,\n' +
            '    screenshot: async function () { if (this._n++ > 0) throw new Error("BOOM_SCREENSHOT"); return frameBuf; },\n' +
            '  }) }),\n' +
            '  close: async () => {},\n' +
            '}) };\n',
        );
        const failOutDir = join(env.dir, 'cap-out');
        mkdirSync(failOutDir);
        const capOut = join(failOutDir, 'film.mp4');
        const resCap = spawnSync(
          'node',
          [RENDER_SCRIPT, throwPw, env.html, capOut, '--width', '320', '--height', '180', '--fps', '10', '--duration', '0.5'],
          { env: { ...process.env, CHROME_PATH: env.shell }, encoding: 'utf8', timeout: 8000 },
        );
        assert.equal(resCap.status, 2);
        assert.equal(JSON.parse(resCap.stdout).reason_code, 'CAPTURE_FAILED');

        const shortWav = join(env.dir, 'short_05s.wav');
        const wavHdr = Buffer.alloc(44 + 48000);
        wavHdr.write('RIFF', 0, 'ascii');
        wavHdr.writeUInt32LE(36 + 48000, 4);
        wavHdr.write('WAVEfmt ', 8, 'ascii');
        wavHdr.writeUInt32LE(16, 16);
        wavHdr.writeUInt16LE(1, 20);
        wavHdr.writeUInt16LE(1, 22);
        wavHdr.writeUInt32LE(48000, 24);
        wavHdr.writeUInt32LE(96000, 28);
        wavHdr.writeUInt16LE(2, 32);
        wavHdr.writeUInt16LE(16, 34);
        wavHdr.write('data', 36, 'ascii');
        wavHdr.writeUInt32LE(48000, 40);
        writeFileSync(shortWav, wavHdr);

        const okPw = join(env.dir, 'ok-pw.mjs');
        writeFileSync(
          okPw,
          `const frameBuf = Buffer.from('${pngB64}', 'base64');\n` +
            'export const chromium = { launch: async () => ({\n' +
            '  newContext: async () => ({ newPage: async () => ({\n' +
            '    on: () => {},\n' +
            '    route: async () => {},\n' +
            '    goto: async () => {},\n' +
            '    evaluate: async fn => (fn.length === 0 ? { width: 320, height: 180, fps: 30 } : undefined),\n' +
            '    waitForFunction: async () => {},\n' +
            '    screenshot: async () => frameBuf,\n' +
            '  }) }),\n' +
            '  close: async () => {},\n' +
            '}) };\n',
        );
        const oddOut = join(env.dir, 'odd_61.mp4');
        const oddRes = spawnSync(
          'node',
          [RENDER_SCRIPT, okPw, env.html, oddOut, '--width', '320', '--height', '180', '--fps', '30', '--duration', '2.02', '--audio', shortWav],
          { env: { ...process.env, CHROME_PATH: env.shell }, encoding: 'utf8', timeout: 15000 },
        );
        assert.equal(oddRes.status, 0, oddRes.stderr + oddRes.stdout);
        assert.equal(JSON.parse(oddRes.stdout).metrics.totalFrames, 61);
      }
    } finally {
      rmSync(env.dir, { recursive: true, force: true });
    }
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test('SIGINT cleans up active staging directories promptly', async () => {
  const env = makeMockEnvironment();
  try {
    const hangPw = join(env.dir, 'hang-pw.mjs');
    writeFileSync(
      hangPw,
      'export const chromium = { launch: async () => ({\n' +
        '  newContext: async () => ({ newPage: async () => ({\n' +
        '    on: () => {},\n' +
        '    route: async () => {},\n' +
        '    goto: () => new Promise(() => {}),\n' +
        '  }) }),\n' +
        '  close: async () => {},\n' +
        '}) };\n',
    );
    const sigOut = join(env.dir, 'sig-out');
    const child = spawn('node', [CHECK_SCRIPT, hangPw, env.html, sigOut], {
      env: { ...process.env, CHROME_PATH: env.shell },
      stdio: 'ignore',
    });
    const deadline = Date.now() + 4000;
    let sawStage = false;
    while (Date.now() < deadline) {
      if (readdirSync(env.dir).some(name => name.startsWith('.check-layout-'))) {
        sawStage = true;
        break;
      }
      await new Promise(r => setTimeout(r, 25));
    }
    assert.equal(sawStage, true);
    child.kill('SIGINT');
    await new Promise(r => child.once('exit', r));
    assert.equal(readdirSync(env.dir).some(name => name.startsWith('.check-layout-')), false);
    assert.equal(existsSync(sigOut), false);
  } finally {
    rmSync(env.dir, { recursive: true, force: true });
  }
});

test('groupVisualLines groups mixed inline font sizes cleanly while splitting stacked lines', () => {
  const mixedInline = groupVisualLines([
    { top: 315, bottom: 335, width: 60 },
    { top: 300, bottom: 345, width: 90 },
    { top: 315, bottom: 335, width: 60 },
  ]);
  assert.equal(mixedInline.length, 1);
  assert.equal(mixedInline[0].width, 210);

  const stacked = groupVisualLines([
    { top: 300, bottom: 324, width: 120 },
    { top: 323, bottom: 347, width: 120 },
    { top: 346, bottom: 370, width: 120 },
  ]);
  assert.equal(stacked.length, 3);
});

test('staging cleanup EACCES preserves exit codes in both check_layout and render_code_film CLIs', () => {
  const env = makeMockEnvironment();
  try {
    const hookFile = join(env.dir, 'rm-hook.mjs');
    writeFileSync(
      hookFile,
      [
        "import { createRequire, registerHooks } from 'node:module';",
        "const realFs = createRequire(import.meta.url)('node:fs');",
        'globalThis.__realFs = realFs;',
        "const skip = new Set(['default', 'rmSync']);",
        'const reexports = Object.keys(realFs)',
        "  .filter(k => /^[a-zA-Z_$][a-zA-Z0-9_$]*$/.test(k) && !skip.has(k))",
        "  .map(k => 'export const ' + k + ' = globalThis.__realFs.' + k + ';')",
        "  .join('\\n');",
        'registerHooks({',
        '  load(url, context, nextLoad) {',
        "    if (url === 'node:fs') {",
        '      return {',
        "        format: 'module',",
        '        shortCircuit: true,',
        '        source:',
        '          reexports +',
        '          \'\\nexport const rmSync = (p, o) => { if (/[.](?:check-layout|render-code-film)-/.test(String(p))) { const e = new Error("Simulated EACCES"); e.code = "EACCES"; throw e; } return globalThis.__realFs.rmSync(p, o); };\' +',
        "          '\\nexport default globalThis.__realFs;\\n',",
        '      };',
        '    }',
        '    return nextLoad(url, context);',
        '  },',
        '});',
      ].join('\n'),
    );

    const navFailPw = join(env.dir, 'navfail-pw.mjs');
    writeFileSync(
      navFailPw,
      'export const chromium = { launch: async () => ({\n' +
        '  newContext: async () => ({ newPage: async () => ({\n' +
        '    on: () => {},\n' +
        '    route: async () => {},\n' +
        '    goto: async () => { throw new Error("NAV_FAIL"); },\n' +
        '  }) }),\n' +
        '  close: async () => {},\n' +
        '}) };\n',
    );
    const checkRes = spawnSync(
      'node',
      ['--import', hookFile, CHECK_SCRIPT, navFailPw, env.html, join(env.dir, 'check-out')],
      { env: { ...process.env, CHROME_PATH: env.shell }, encoding: 'utf8', timeout: 8000 },
    );
    assert.equal(checkRes.status, 2);
    const checkJson = JSON.parse(checkRes.stdout);
    assert.equal(checkJson.status, 'ERROR');
    assert.equal(checkJson.reason_code, 'CHECK_FAILED');
    assert.match(checkRes.stderr, /Warning: failed to remove staging directory/);

    const hasFfmpeg = spawnSync('ffmpeg', ['-version']).status === 0;
    if (hasFfmpeg) {
      const pngB64 = makeSolidPng(320, 180, [10, 20, 30, 255]).toString('base64');
      const okPw = join(env.dir, 'ok-pw.mjs');
      writeFileSync(
        okPw,
        `const frameBuf = Buffer.from('${pngB64}', 'base64');\n` +
          'export const chromium = { launch: async () => ({\n' +
          '  newContext: async () => ({ newPage: async () => ({\n' +
          '    on: () => {},\n' +
          '    route: async () => {},\n' +
          '    goto: async () => {},\n' +
          '    evaluate: async fn => (fn.length === 0 ? { width: 320, height: 180, fps: 10 } : undefined),\n' +
          '    waitForFunction: async () => {},\n' +
          '    screenshot: async () => frameBuf,\n' +
          '  }) }),\n' +
          '  close: async () => {},\n' +
          '}) };\n',
      );
      const outMp4 = join(env.dir, 'film-cleanup.mp4');
      const renderRes = spawnSync(
        'node',
        ['--import', hookFile, RENDER_SCRIPT, okPw, env.html, outMp4, '--width', '320', '--height', '180', '--fps', '10', '--duration', '0.5'],
        { env: { ...process.env, CHROME_PATH: env.shell }, encoding: 'utf8', timeout: 10000 },
      );
      assert.equal(renderRes.status, 0, renderRes.stderr + renderRes.stdout);
      assert.equal(JSON.parse(renderRes.stdout).status, 'PASS');
      assert.equal(existsSync(outMp4), true);
      assert.match(renderRes.stderr, /Warning: failed to remove staging directory/);
    }
  } finally {
    rmSync(env.dir, { recursive: true, force: true });
  }
});
