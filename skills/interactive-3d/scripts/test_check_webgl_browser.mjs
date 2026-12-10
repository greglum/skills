import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, mkdtempSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { deflateSync } from 'node:zlib';

const SCRIPT = join(dirname(fileURLToPath(import.meta.url)), 'check-webgl-browser.mjs');

function makeRgbaPng(width, height, pixelFn) {
  const stride = width * 4;
  const raw = Buffer.alloc(height * (stride + 1));
  for (let y = 0; y < height; y++) {
    const rowStart = y * (stride + 1);
    raw[rowStart] = 0;
    for (let x = 0; x < width; x++) {
      const [r, g, b, a] = pixelFn(x, y);
      const idx = rowStart + 1 + x * 4;
      raw[idx] = r;
      raw[idx + 1] = g;
      raw[idx + 2] = b;
      raw[idx + 3] = a;
    }
  }
  function crc32(buf) {
    let c = 0xffffffff;
    for (const byte of buf) {
      c ^= byte;
      for (let i = 0; i < 8; i++) c = (c >>> 1) ^ (c & 1 ? 0xedb88320 : 0);
    }
    return (c ^ 0xffffffff) >>> 0;
  }
  function chunk(kind, data) {
    const k = Buffer.from(kind, 'ascii');
    const len = Buffer.alloc(4);
    len.writeUInt32BE(data.length, 0);
    const crcBuf = Buffer.alloc(4);
    crcBuf.writeUInt32BE(crc32(Buffer.concat([k, data])), 0);
    return Buffer.concat([len, k, data, crcBuf]);
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8;
  ihdr[9] = 6;
  return Buffer.concat([
    Buffer.from('89504e470d0a1a0a', 'hex'),
    chunk('IHDR', ihdr),
    chunk('IDAT', deflateSync(raw)),
    chunk('IEND', Buffer.alloc(0)),
  ]);
}

function writeMockPlaywright(dir, scenario) {
  const png = scenario === 'blank'
    ? makeRgbaPng(8, 8, () => [0, 0, 0, 255])
    : makeRgbaPng(8, 8, (x, y) => [x * 30, y * 30, 120, 255]);
  const pngHex = png.toString('hex');
  const modPath = join(dir, 'mock-playwright.mjs');
  writeFileSync(
    modPath,
    `import { writeFileSync } from 'node:fs';
const PNG = Buffer.from(${JSON.stringify(pngHex)}, 'hex');
const SCENARIO = ${JSON.stringify(scenario)};
export const chromium = {
  async launch() {
    return {
      async newContext() {
        return {
          async newPage() {
            const listeners = {};
            let step = 0;
            return {
              async addInitScript() {},
              on(ev, fn) { (listeners[ev] ||= []).push(fn); },
              async route() {},
              async goto() {
                if (SCENARIO === 'console_error') {
                  for (const fn of listeners.console || []) fn({ type: () => 'error', text: () => 'WebGL shader failed' });
                }
              },
              async waitForTimeout() {},
              async evaluate() {
                step += 1;
                if (step === 1) {
                  return {
                    count: SCENARIO === 'no_canvas' ? 0 : 1,
                    rects: SCENARIO === 'no_canvas' ? [] : [{ width: 800, height: 600, bufferWidth: 800, bufferHeight: 600 }],
                    hasGpuContext: SCENARIO !== 'no_webgl',
                    contexts: SCENARIO === 'no_webgl' ? [] : ['webgl2'],
                  };
                }
                if (step === 3) {
                  return SCENARIO === 'busy_idle' ? 12 : 0;
                }
                return null;
              },
              locator() {
                return {
                  first() {
                    return {
                      async waitFor() {},
                      async screenshot({ path }) {
                        writeFileSync(path, PNG);
                        return PNG;
                      },
                    };
                  },
                };
              },
              async screenshot({ path }) {
                writeFileSync(path, PNG);
                return PNG;
              },
            };
          },
        };
      },
      async close() {},
    };
  },
};
`,
    'utf8',
  );
  return modPath;
}

test('rejects installed Google Chrome and symlink alias before creating output', () => {
  const dir = mkdtempSync(join(tmpdir(), 'i3d-chrome-'));
  try {
    const fakeChrome = join(dir, 'Google Chrome.app', 'Contents', 'MacOS', 'Google Chrome');
    mkdtempSync(join(dir, 'dummy'));
    const chromeDir = join(dir, 'Google Chrome.app', 'Contents', 'MacOS');
    spawnSync('mkdir', ['-p', chromeDir], { check: true });
    writeFileSync(fakeChrome, '#!/bin/sh\nexit 1\n');
    chmodSync(fakeChrome, 0o700);
    const alias = join(dir, 'chromium-alias');
    symlinkSync(fakeChrome, alias);
    const html = join(dir, 'scene.html');
    writeFileSync(html, '<canvas></canvas>');
    const mock = writeMockPlaywright(dir, 'pass');
    const out = join(dir, 'never-created');
    for (const target of [fakeChrome, alias]) {
      const res = spawnSync(process.execPath, [SCRIPT, mock, html, out], {
        env: { ...process.env, CHROME_PATH: target },
        encoding: 'utf8',
      });
      assert.notEqual(res.status, 0);
      assert.match(res.stderr, /CHROME_PATH/);
      assert.equal(spawnSync('test', ['-e', out]).status, 1);
    }
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test('passes healthy zero-idle WebGL scene and fails planted defects', () => {
  const dir = mkdtempSync(join(tmpdir(), 'i3d-scenarios-'));
  try {
    const html = join(dir, 'scene.html');
    writeFileSync(html, '<canvas></canvas>');
    const cases = [
      ['pass', 0, 'PASS'],
      ['blank', 1, 'FAIL'],
      ['console_error', 1, 'FAIL'],
      ['busy_idle', 1, 'FAIL'],
      ['no_canvas', 1, 'FAIL'],
      ['no_webgl', 2, 'UNAVAILABLE'],
    ];
    for (const [scenario, expectedCode, expectedStatus] of cases) {
      const subDir = join(dir, scenario);
      spawnSync('mkdir', ['-p', subDir]);
      const mock = writeMockPlaywright(subDir, scenario);
      const out = join(subDir, 'out');
      const res = spawnSync(
        process.execPath,
        [SCRIPT, mock, html, out, '--max-idle-frames=0'],
        { env: { ...process.env, CHROME_PATH: '' }, encoding: 'utf8' },
      );
      assert.equal(res.status, expectedCode, `${scenario}: ${res.stderr}\n${res.stdout}`);
      const parsed = JSON.parse(res.stdout);
      assert.equal(parsed.status, expectedStatus);
    }
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
