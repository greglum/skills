import assert from 'node:assert/strict';
import { accessSync, constants, existsSync, realpathSync, statSync } from 'node:fs';
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { inflateSync } from 'node:zlib';

function resolveTargetUrl(rawTarget, allowRemote) {
  if (/^https?:\/\//i.test(rawTarget)) {
    const parsed = new URL(rawTarget);
    const loopback = ['127.0.0.1', 'localhost', '::1', '[::1]'].includes(parsed.hostname.toLowerCase());
    if (!loopback && !allowRemote) {
      throw new Error(`Remote HTTP target refused without --allow-remote: ${parsed.hostname}`);
    }
    return parsed.href;
  }
  if (/^file:\/\//i.test(rawTarget)) {
    return new URL(rawTarget).href;
  }
  const abs = resolve(rawTarget);
  if (!existsSync(abs) || !statSync(abs).isFile()) {
    throw new Error(`Target HTML file not found: ${abs}`);
  }
  return pathToFileURL(abs).href;
}

function parseViewport(spec) {
  const match = /^(\d+)x(\d+)$/.exec(String(spec).trim());
  if (!match) throw new Error(`Invalid --viewport ${spec}; expected WxH`);
  return { width: Number(match[1]), height: Number(match[2]) };
}

function paethPredictor(a, b, c) {
  const p = a + b - c;
  const pa = Math.abs(p - a);
  const pb = Math.abs(p - b);
  const pc = Math.abs(p - c);
  if (pa <= pb && pa <= pc) return a;
  if (pb <= pc) return b;
  return c;
}

export function analyzePngPixels(buffer) {
  assert.equal(buffer.subarray(0, 8).toString('hex'), '89504e470d0a1a0a', 'Invalid PNG signature');
  let offset = 8;
  let width = 0;
  let height = 0;
  let bitDepth = 0;
  let colorType = 0;
  const idatChunks = [];
  while (offset + 8 <= buffer.length) {
    const len = buffer.readUInt32BE(offset);
    const type = buffer.subarray(offset + 4, offset + 8).toString('ascii');
    const data = buffer.subarray(offset + 8, offset + 8 + len);
    if (type === 'IHDR') {
      width = data.readUInt32BE(0);
      height = data.readUInt32BE(4);
      bitDepth = data[8];
      colorType = data[9];
    } else if (type === 'IDAT') {
      idatChunks.push(data);
    } else if (type === 'IEND') {
      break;
    }
    offset += 12 + len;
  }
  if (bitDepth !== 8 || ![2, 6].includes(colorType) || !width || !height) {
    return { width, height, supported: false, nonUniform: null };
  }
  const bpp = colorType === 6 ? 4 : 3;
  const stride = width * bpp;
  const raw = inflateSync(Buffer.concat(idatChunks));
  let prev = new Uint8Array(stride);
  let minR = 255;
  let maxR = 0;
  let minG = 255;
  let maxG = 0;
  let minB = 255;
  let maxB = 0;
  const stepY = Math.max(1, Math.floor(height / 32));
  const stepX = Math.max(1, Math.floor(width / 32));
  for (let y = 0; y < height; y++) {
    const rowStart = y * (stride + 1);
    const filter = raw[rowStart];
    const row = new Uint8Array(stride);
    for (let i = 0; i < stride; i++) {
      const x = raw[rowStart + 1 + i];
      const a = i >= bpp ? row[i - bpp] : 0;
      const b = prev[i];
      const c = i >= bpp ? prev[i - bpp] : 0;
      if (filter === 0) row[i] = x;
      else if (filter === 1) row[i] = (x + a) & 0xff;
      else if (filter === 2) row[i] = (x + b) & 0xff;
      else if (filter === 3) row[i] = (x + ((a + b) >> 1)) & 0xff;
      else if (filter === 4) row[i] = (x + paethPredictor(a, b, c)) & 0xff;
      else throw new Error(`Unsupported PNG filter ${filter}`);
    }
    prev = row;
    if (y % stepY !== 0) continue;
    for (let x = 0; x < width; x += stepX) {
      const idx = x * bpp;
      minR = Math.min(minR, row[idx]);
      maxR = Math.max(maxR, row[idx]);
      minG = Math.min(minG, row[idx + 1]);
      maxG = Math.max(maxG, row[idx + 1]);
      minB = Math.min(minB, row[idx + 2]);
      maxB = Math.max(maxB, row[idx + 2]);
    }
  }
  const spread = Math.max(maxR - minR, maxG - minG, maxB - minB);
  return { width, height, supported: true, spread, nonUniform: spread >= 4 };
}

export async function runCli() {
  const positionals = [];
  const options = {
    idleMs: 600,
    maxIdleFrames: null,
    viewport: '1280x720',
    dpr: 1,
    reducedMotion: 'no-preference',
    waitMs: 250,
    waitSelector: null,
    allowRemote: false,
    swiftshader: false,
    webgpu: false,
  };

  for (const arg of process.argv.slice(2)) {
    if (arg.startsWith('--idle-ms=')) options.idleMs = Number(arg.slice(10));
    else if (arg.startsWith('--max-idle-frames=')) options.maxIdleFrames = Number(arg.slice(18));
    else if (arg.startsWith('--viewport=')) options.viewport = arg.slice(11);
    else if (arg.startsWith('--dpr=')) options.dpr = Number(arg.slice(6));
    else if (arg.startsWith('--reduced-motion=')) options.reducedMotion = arg.slice(17);
    else if (arg.startsWith('--wait-ms=')) options.waitMs = Number(arg.slice(10));
    else if (arg.startsWith('--wait-selector=')) options.waitSelector = arg.slice(16);
    else if (arg === '--allow-remote') options.allowRemote = true;
    else if (arg === '--swiftshader') options.swiftshader = true;
    else if (arg === '--webgpu') options.webgpu = true;
    else if (arg.startsWith('--')) throw new Error(`Unknown option: ${arg}`);
    else positionals.push(arg);
  }

  const [playwrightPath, targetInput, destination] = positionals;
  if (!playwrightPath || !targetInput || !destination) {
    throw new Error(
      'Usage: node check-webgl-browser.mjs playwright/index.mjs <url-or-html-file> <new-output-folder> [--idle-ms=600] [--max-idle-frames=0]',
    );
  }

  const configured = process.env.CHROME_PATH || undefined;
  let executablePath;
  if (configured) {
    try {
      executablePath = realpathSync(configured);
      if (!statSync(executablePath).isFile()) throw new Error('Expected a file');
      accessSync(executablePath, constants.X_OK);
    } catch (cause) {
      throw new Error('CHROME_PATH must name an executable headless browser', { cause });
    }
    const installed =
      /(?:^|[/\\])(?:Google Chrome(?: (?:Beta|Canary|Dev))?\.app|google-chrome(?:-stable|-beta|-unstable)?)(?:[/\\]|$)|^\/opt\/google\/chrome(?:-beta|-unstable)?(?:\/|$)/i;
    if ([configured, executablePath].some(path => installed.test(path))) {
      throw new Error('CHROME_PATH must not use installed Google Chrome; use bundled Chromium or a headless shell');
    }
  }

  const { chromium } = await import(pathToFileURL(resolve(playwrightPath)).href);
  const targetUrl = resolveTargetUrl(targetInput, options.allowRemote);
  const viewport = parseViewport(options.viewport);
  const output = resolve(destination);
  await mkdir(output, { recursive: true });

  const launchArgs = [];
  if (options.swiftshader) launchArgs.push('--use-angle=swiftshader');
  if (options.webgpu) launchArgs.push('--enable-unsafe-webgpu');

  const launchOptions = { headless: true, executablePath };
  if (launchArgs.length) launchOptions.args = launchArgs;

  const browser = await chromium.launch(launchOptions);
  const pageErrors = [];
  const consoleErrors = [];
  const blockedRequests = [];

  try {
    const context = await browser.newContext({
      viewport,
      deviceScaleFactor: options.dpr,
      reducedMotion: options.reducedMotion,
    });
    const page = await context.newPage();
    await page.addInitScript(() => {
      window.__rafTelemetry = { totalFrames: 0, measuringIdle: false, idleFrames: 0, contexts: [] };
      const origGetContext = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function patchedGetContext(kind, attrs) {
        const ctx = origGetContext.call(this, kind, attrs);
        if (ctx) window.__rafTelemetry.contexts.push(String(kind));
        return ctx;
      };
      const origRaf = window.requestAnimationFrame.bind(window);
      window.requestAnimationFrame = cb =>
        origRaf(ts => {
          window.__rafTelemetry.totalFrames += 1;
          if (window.__rafTelemetry.measuringIdle) window.__rafTelemetry.idleFrames += 1;
          return cb(ts);
        });
    });

    page.on('pageerror', err => pageErrors.push(err.message));
    page.on('console', msg => {
      if (msg.type() === 'error') consoleErrors.push(msg.text());
    });
    if (!options.allowRemote) {
      await page.route('**/*', route => {
        const reqUrl = route.request().url();
        if (/^(?:file:|data:|blob:|about:)/i.test(reqUrl)) return route.continue();
        try {
          const parsed = new URL(reqUrl);
          if (['127.0.0.1', 'localhost', '::1', '[::1]'].includes(parsed.hostname.toLowerCase())) {
            return route.continue();
          }
        } catch {}
        blockedRequests.push(reqUrl);
        return route.abort();
      });
    }

    await page.goto(targetUrl, { waitUntil: 'domcontentloaded' });
    if (options.waitSelector) await page.locator(options.waitSelector).first().waitFor({ timeout: 10000 });
    if (options.waitMs > 0) await page.waitForTimeout(options.waitMs);

    const canvasInfo = await page.evaluate(() => {
      const canvases = Array.from(document.querySelectorAll('canvas'));
      const rects = canvases.map(c => {
        const r = c.getBoundingClientRect();
        return { width: r.width, height: r.height, bufferWidth: c.width, bufferHeight: c.height };
      });
      const hasGpuContext = (window.__rafTelemetry?.contexts || []).some(k => /webgl|webgpu/i.test(k));
      return { count: canvases.length, rects, hasGpuContext, contexts: window.__rafTelemetry?.contexts || [] };
    });

    let idleFrames = 0;
    if (options.idleMs > 0) {
      await page.evaluate(() => {
        if (window.__rafTelemetry) {
          window.__rafTelemetry.idleFrames = 0;
          window.__rafTelemetry.measuringIdle = true;
        }
      });
      await page.waitForTimeout(options.idleMs);
      idleFrames = await page.evaluate(() => {
        if (!window.__rafTelemetry) return 0;
        window.__rafTelemetry.measuringIdle = false;
        return window.__rafTelemetry.idleFrames;
      });
    }

    const canvasLocator = page.locator('canvas').first();
    const hasVisibleCanvas =
      canvasInfo.count > 0 && canvasInfo.rects.some(r => r.width > 0 && r.height > 0 && r.bufferWidth > 0 && r.bufferHeight > 0);

    let pixelStats = { supported: false, nonUniform: null };
    const capturePath = resolve(output, 'capture.png');
    if (hasVisibleCanvas) {
      const pngBuffer = await canvasLocator.screenshot({ path: capturePath, type: 'png' });
      pixelStats = analyzePngPixels(pngBuffer);
    } else {
      await page.screenshot({ path: capturePath, type: 'png' });
    }

    const errors = [...pageErrors, ...consoleErrors];
    const contextUnavailable = canvasInfo.count > 0 && !canvasInfo.hasGpuContext && errors.length === 0;
    const failedChecks = [];
    if (!hasVisibleCanvas) failedChecks.push('missing_or_zero_canvas');
    if (errors.length > 0) failedChecks.push('console_or_page_errors');
    if (pixelStats.supported && pixelStats.nonUniform === false) failedChecks.push('uniform_blank_canvas');
    if (options.maxIdleFrames !== null && idleFrames > options.maxIdleFrames) failedChecks.push('idle_frames_exceeded');

    let status = 'PASS';
    let exitCode = 0;
    if (contextUnavailable) {
      status = 'UNAVAILABLE';
      exitCode = 2;
    } else if (failedChecks.length > 0) {
      status = 'FAIL';
      exitCode = 1;
    }

    const report = {
      status,
      target: targetUrl,
      viewport,
      dpr: options.dpr,
      reducedMotion: options.reducedMotion,
      canvas: canvasInfo,
      pixelStats,
      idleMs: options.idleMs,
      idleFrames,
      maxIdleFrames: options.maxIdleFrames,
      errors,
      blockedRequests,
      failedChecks,
      capture: capturePath,
    };
    await writeFile(resolve(output, 'report.json'), `${JSON.stringify(report, null, 2)}\n`, 'utf8');
    console.log(JSON.stringify(report, null, 2));
    process.exitCode = exitCode;
  } finally {
    await browser.close();
  }
}

const isMain =
  Boolean(process.argv[1]) && realpathSync(process.argv[1]) === realpathSync(fileURLToPath(import.meta.url));

if (isMain) {
  await runCli();
}
