import { rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { computeSafeZone } from '../assets/stage/stage.mjs';
import {
  StageError,
  checkOutputDest,
  comparePngBuffers,
  createLoopbackServer,
  createTempStageDir,
  emitJson,
  errorPayload,
  publishStagedDir,
  resolveBrowserExecutable,
  validateTargetInput,
  writeDiagnostic,
} from './stage_io.mjs';

export function evaluateLayoutFrame(layout, stageDims) {
  const width = Number(stageDims.width);
  const height = Number(stageDims.height);
  const aspect = stageDims.aspect || (height > width ? '9:16' : '16:9');
  const safe = layout?.safe || computeSafeZone(width, height, aspect);
  const minFontSize = Number(stageDims.minFontSize ?? 14);
  const items = Array.isArray(layout?.items) ? layout.items : [];
  const findings = [];
  const label = `frame=${layout?.frame ?? 0}`;

  for (let i = 0; i < items.length; i++) {
    const item = items[i];
    const desc = `${label} ${item.role || 'item'} "${String(item.text || '').slice(0, 32)}"`;

    if (item.x < -0.5 || item.y < -0.5 || item.right > width + 0.5 || item.bottom > height + 0.5) {
      findings.push({
        severity: 'error',
        code: 'TEXT_OFFSCREEN',
        message: `${desc} extends outside canvas bounds ${width}x${height}`,
      });
    } else if (
      item.x < safe.x - 1 ||
      item.y < safe.y - 1 ||
      item.right > safe.x + safe.width + 1 ||
      item.bottom > safe.y + safe.height + 1
    ) {
      findings.push({
        severity: 'error',
        code: 'SAFE_ZONE_VIOLATION',
        message: `${desc} exceeds safe zone (${safe.x},${safe.y},${safe.width},${safe.height})`,
      });
    }

    if (typeof item.fontSize === 'number' && item.fontSize < minFontSize) {
      findings.push({
        severity: 'error',
        code: 'FONT_TOO_SMALL',
        message: `${desc} font size ${item.fontSize}px is below ${minFontSize}px`,
      });
    }

    if (item.clipped === true) {
      findings.push({
        severity: 'error',
        code: 'TEXT_CLIPPED',
        message: `${desc} overflows declared maxWidth and is clipped`,
      });
    }

    if (item.role === 'caption') {
      if (item.lineCount > 2) {
        findings.push({
          severity: 'error',
          code: 'CAPTION_OVERFLOW',
          message: `${desc} wrapped to ${item.lineCount} lines (maximum 2)`,
        });
      } else if (item.lineCount === 2 && item.balanced === false) {
        findings.push({
          severity: 'error',
          code: 'CAPTION_UNBALANCED',
          message: `${desc} has unbalanced 2-line caption lengths ${JSON.stringify(item.lineLengths)}`,
        });
      }
    }

    for (let j = i + 1; j < items.length; j++) {
      const other = items[j];
      const pad = 1;
      const overlapX = item.x + pad < other.right && other.x + pad < item.right;
      const overlapY = item.y + pad < other.bottom && other.y + pad < item.bottom;
      if (overlapX && overlapY) {
        findings.push({
          severity: 'error',
          code: 'TEXT_OVERLAP',
          message: `${desc} overlaps ${other.role || 'item'} "${String(other.text || '').slice(0, 24)}"`,
        });
      }
    }
  }

  return findings;
}

export function groupVisualLines(rangeList) {
  const visualLines = [];
  for (const r of rangeList) {
    const top = Number(r.top);
    const bottom = typeof r.bottom === 'number' ? Number(r.bottom) : top + Number(r.height || 0);
    const width = Number(r.width || 0);
    const rectH = Math.max(1, bottom - top);
    let matched = null;
    let bestOverlap = 0;
    for (const line of visualLines) {
      const lineH = Math.max(1, line.bottom - line.top);
      const overlap = Math.min(bottom, line.bottom) - Math.max(top, line.top);
      if (overlap > Math.min(rectH, lineH) * 0.25 && overlap > bestOverlap) {
        matched = line;
        bestOverlap = overlap;
      }
    }
    if (matched) {
      matched.top = Math.min(matched.top, top);
      matched.bottom = Math.max(matched.bottom, bottom);
      matched.width += width;
    } else {
      visualLines.push({ top, bottom, width });
    }
  }
  return visualLines;
}

export function evaluateSeekDeterminism(pairs, maxPixelDiff = 0.5) {
  const findings = [];
  const pixelStats = [];
  for (const pair of pairs) {
    const diff = comparePngBuffers(pair.pngA, pair.pngB);
    pixelStats.push({ label: pair.label, ...diff });
    if (diff.dimensionMismatch || diff.meanAbsDiff > maxPixelDiff) {
      findings.push({
        severity: 'error',
        code: 'NONDETERMINISTIC_SEEK',
        message: `Seek replay ${pair.label} differed: meanAbsDiff=${diff.meanAbsDiff}, maxAbsDiff=${diff.maxAbsDiff}`,
      });
    }
    if (pair.layoutA && pair.layoutB) {
      const itemsA = pair.layoutA.items || [];
      const itemsB = pair.layoutB.items || [];
      let layoutMatch = itemsA.length === itemsB.length;
      if (layoutMatch) {
        for (let k = 0; k < itemsA.length; k++) {
          const a = itemsA[k];
          const b = itemsB[k];
          if (
            a.text !== b.text ||
            a.role !== b.role ||
            Math.abs(a.x - b.x) > 0.5 ||
            Math.abs(a.y - b.y) > 0.5 ||
            Math.abs(a.width - b.width) > 0.5 ||
            Math.abs(a.height - b.height) > 0.5
          ) {
            layoutMatch = false;
            break;
          }
        }
      }
      if (!layoutMatch) {
        findings.push({
          severity: 'error',
          code: 'NONDETERMINISTIC_SEEK',
          message: `Seek replay ${pair.label} altered reported layout geometry`,
        });
      }
    }
  }
  return { findings, pixelStats };
}

export function parseCheckLayoutArgs(argv) {
  const positionals = [];
  const options = {
    width: 1920,
    height: 1080,
    fps: 30,
    duration: 4.0,
    aspect: null,
    seed: 42,
    samples: 5,
    maxPixelDiff: 0.5,
    minFontSize: 14,
    force: false,
    allowRemote: false,
    swiftshader: false,
  };

  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    const nextVal = flag => {
      const eq = arg.indexOf('=');
      if (eq !== -1) return arg.slice(eq + 1);
      if (i + 1 >= argv.length) throw new StageError('INVALID_ARGUMENTS', `Missing value for ${flag}`);
      i += 1;
      return argv[i];
    };

    if (arg === '--width' || arg.startsWith('--width=')) options.width = Number(nextVal('--width'));
    else if (arg === '--height' || arg.startsWith('--height=')) options.height = Number(nextVal('--height'));
    else if (arg === '--fps' || arg.startsWith('--fps=')) options.fps = Number(nextVal('--fps'));
    else if (arg === '--duration' || arg.startsWith('--duration=')) options.duration = Number(nextVal('--duration'));
    else if (arg === '--aspect' || arg.startsWith('--aspect=')) options.aspect = nextVal('--aspect');
    else if (arg === '--seed' || arg.startsWith('--seed=')) options.seed = Number(nextVal('--seed'));
    else if (arg === '--samples' || arg.startsWith('--samples=')) options.samples = Number(nextVal('--samples'));
    else if (arg === '--max-pixel-diff' || arg.startsWith('--max-pixel-diff=')) {
      options.maxPixelDiff = Number(nextVal('--max-pixel-diff'));
    } else if (arg === '--min-font-size' || arg.startsWith('--min-font-size=')) {
      options.minFontSize = Number(nextVal('--min-font-size'));
    } else if (arg === '--force') options.force = true;
    else if (arg === '--allow-remote') options.allowRemote = true;
    else if (arg === '--swiftshader') options.swiftshader = true;
    else if (arg.startsWith('--')) throw new StageError('INVALID_ARGUMENTS', `Unknown option: ${arg}`);
    else positionals.push(arg);
  }

  const [playwrightPath, targetInput, destination] = positionals;
  if (!playwrightPath || !targetInput || !destination) {
    throw new StageError(
      'INVALID_ARGUMENTS',
      'Usage: node check_layout.mjs <playwright/index.mjs> <stage-html-or-url> <out-dir> [--width 1920] [--height 1080]',
    );
  }
  if (
    !Number.isInteger(options.width) ||
    !Number.isInteger(options.height) ||
    options.width < 160 ||
    options.height < 160 ||
    options.width > 3840 ||
    options.height > 3840 ||
    options.width % 2 !== 0 ||
    options.height % 2 !== 0
  ) {
    throw new StageError('INVALID_ARGUMENTS', '--width and --height must be even integers in [160, 3840]');
  }
  if (!Number.isFinite(options.fps) || options.fps < 1 || options.fps > 120) {
    throw new StageError('INVALID_ARGUMENTS', '--fps must be in [1, 120]');
  }
  if (!Number.isFinite(options.duration) || options.duration < 0.4 || options.duration > 600) {
    throw new StageError('INVALID_ARGUMENTS', '--duration must be in [0.4, 600]');
  }
  if (!Number.isInteger(options.samples) || options.samples < 3 || options.samples > 120) {
    throw new StageError('INVALID_ARGUMENTS', '--samples must be an integer in [3, 120]');
  }
  if (!Number.isFinite(options.maxPixelDiff) || options.maxPixelDiff < 0) {
    throw new StageError('INVALID_ARGUMENTS', '--max-pixel-diff must be finite >= 0');
  }
  if (!options.aspect) options.aspect = options.height > options.width ? '9:16' : '16:9';
  if (!['16:9', '9:16'].includes(options.aspect)) {
    throw new StageError('INVALID_ARGUMENTS', '--aspect must be 16:9 or 9:16');
  }

  return { playwrightPath, targetInput, destination, options };
}

function appendStageQuery(rawUrl, options) {
  const url = new URL(rawUrl);
  url.searchParams.set('width', String(options.width));
  url.searchParams.set('height', String(options.height));
  url.searchParams.set('fps', String(options.fps));
  url.searchParams.set('duration', String(options.duration));
  url.searchParams.set('aspect', options.aspect);
  url.searchParams.set('seed', String(options.seed));
  return url.href;
}

export async function runCheckLayoutCli(argv = process.argv.slice(2)) {
  let stagedDir = null;
  let server = null;
  let browser = null;

  const onSignal = sig => {
    if (stagedDir) {
      try {
        rmSync(stagedDir, { recursive: true, force: true });
      } catch {}
    }
    process.exit(sig === 'SIGTERM' ? 143 : 130);
  };
  process.once('SIGINT', onSignal);
  process.once('SIGTERM', onSignal);

  try {
    const { playwrightPath, targetInput, destination, options } = parseCheckLayoutArgs(argv);
    const executablePath = resolveBrowserExecutable();
    const target = validateTargetInput(targetInput, options.allowRemote);
    const outputDir = checkOutputDest(destination, options.force, 'dir');

    const { chromium } = await import(pathToFileURL(resolve(playwrightPath)).href);
    const launchOptions = { headless: true };
    if (executablePath) launchOptions.executablePath = executablePath;
    if (options.swiftshader) launchOptions.args = ['--use-angle=swiftshader'];

    try {
      browser = await chromium.launch(launchOptions);
    } catch (cause) {
      throw new StageError('BROWSER_LAUNCH_FAILED', cause?.message || String(cause));
    }

    stagedDir = createTempStageDir(outputDir, '.check-layout-');
    if (target.kind === 'local') {
      server = await createLoopbackServer(target.filePath);
    }
    const targetUrl = appendStageQuery(server ? server.baseUrl : target.href, options);
    const allowedOrigin = new URL(targetUrl).origin;

    const context = await browser.newContext({
      viewport: { width: options.width, height: options.height },
      deviceScaleFactor: 1,
    });
    const page = await context.newPage();

    const pageErrors = [];
    const consoleErrors = [];
    const blockedRequests = [];

    page.on('pageerror', err => pageErrors.push(err.message));
    page.on('console', msg => {
      if (msg.type() === 'error') consoleErrors.push(msg.text());
    });
    if (!options.allowRemote) {
      await page.route('**/*', route => {
        const reqUrl = route.request().url();
        if (/^(?:data:|blob:|about:)/i.test(reqUrl)) return route.continue();
        try {
          const parsed = new URL(reqUrl);
          if (parsed.origin === allowedOrigin) return route.continue();
        } catch {}
        blockedRequests.push(reqUrl);
        return route.abort();
      });
    }

    await page.goto(targetUrl, { waitUntil: 'domcontentloaded' });
    await page.evaluate(async () => {
      if (document.fonts && document.fonts.ready) {
        await document.fonts.ready;
      }
    });
    await page.waitForFunction(() => Boolean(window.__CODE_FILM_STAGE__ && window.__CODE_FILM_STAGE__.ready), null, {
      timeout: 10000,
    });

    const stageMeta = await page.evaluate(() => {
      const st = window.__CODE_FILM_STAGE__;
      return { width: st?.width, height: st?.height, fps: st?.fps };
    });
    if (
      stageMeta?.width !== options.width ||
      stageMeta?.height !== options.height ||
      !Number.isFinite(stageMeta?.fps) ||
      Math.abs(stageMeta.fps - options.fps) > 0.01
    ) {
      return emitJson(
        {
          schema: 1,
          status: 'FAIL',
          artifacts: [],
          metrics: { width: options.width, height: options.height, fps: options.fps, stageMeta },
          findings: [
            {
              severity: 'error',
              code: 'STAGE_CONTRACT_MISMATCH',
              message: `Stage reported ${stageMeta?.width}x${stageMeta?.height} @ ${stageMeta?.fps}fps, expected ${options.width}x${options.height} @ ${options.fps}fps`,
            },
          ],
        },
        1,
      );
    }

    const totalFrames = Math.max(1, Math.round(options.duration * options.fps));
    const lastTime = (totalFrames - 1) / options.fps;
    const sampleTimes = [];
    for (let s = 0; s < options.samples; s++) {
      sampleTimes.push(Number(((lastTime * s) / Math.max(1, options.samples - 1)).toFixed(6)));
    }

    const findings = [];
    const framesChecked = [];

    const captureFrameLayout = async tSec => {
      return await page.evaluate(async timeArg => {
        const st = window.__CODE_FILM_STAGE__;
        const canvasLayout = await st.seekTo(timeArg);
        const domItems = [];
        const seenCaptionRoots = new Set();
        const collectVisualLines = rangeList => {
          const visualLines = [];
          for (const r of rangeList) {
            const top = Number(r.top);
            const bottom = typeof r.bottom === 'number' ? Number(r.bottom) : top + Number(r.height || 0);
            const width = Number(r.width || 0);
            const rectH = Math.max(1, bottom - top);
            let matched = null;
            let bestOverlap = 0;
            for (const line of visualLines) {
              const lineH = Math.max(1, line.bottom - line.top);
              const overlap = Math.min(bottom, line.bottom) - Math.max(top, line.top);
              if (overlap > Math.min(rectH, lineH) * 0.25 && overlap > bestOverlap) {
                matched = line;
                bestOverlap = overlap;
              }
            }
            if (matched) {
              matched.top = Math.min(matched.top, top);
              matched.bottom = Math.max(matched.bottom, bottom);
              matched.width += width;
            } else {
              visualLines.push({ top, bottom, width });
            }
          }
          return visualLines;
        };

        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        let node = walker.nextNode();
        while (node) {
          const txt = node.nodeValue ? node.nodeValue.trim() : '';
          const parent = node.parentElement;
          if (txt && parent) {
            const style = getComputedStyle(parent);
            if (style.display !== 'none' && style.visibility !== 'hidden' && Number(style.opacity) > 0) {
              const captionRoot = typeof parent.closest === 'function' ? parent.closest('[data-role="caption"]') : null;
              if (captionRoot) {
                if (!seenCaptionRoots.has(captionRoot)) {
                  seenCaptionRoots.add(captionRoot);
                  const capStyle = getComputedStyle(captionRoot);
                  const capRects = [];
                  const capTexts = [];
                  let capMinFont = Infinity;
                  const cw = document.createTreeWalker(captionRoot, NodeFilter.SHOW_TEXT);
                  let cNode = cw.nextNode();
                  while (cNode) {
                    const cTxt = cNode.nodeValue ? cNode.nodeValue.trim() : '';
                    const cParent = cNode.parentElement;
                    if (cTxt && cParent) {
                      const cs = getComputedStyle(cParent);
                      if (cs.display !== 'none' && cs.visibility !== 'hidden' && Number(cs.opacity) > 0) {
                        const r = document.createRange();
                        r.selectNodeContents(cNode);
                        const pieces = Array.from(r.getClientRects()).filter(px => px.width > 0 && px.height > 0);
                        capRects.push(...pieces);
                        capTexts.push(cTxt);
                        capMinFont = Math.min(capMinFont, parseFloat(cs.fontSize) || 16);
                      }
                    }
                    cNode = cw.nextNode();
                  }
                  if (capRects.length > 0) {
                    const visualLines = collectVisualLines(capRects);
                    const minX = Math.min(...capRects.map(r => r.x));
                    const minY = Math.min(...capRects.map(r => r.y));
                    const maxR = Math.max(...capRects.map(r => r.right));
                    const maxB = Math.max(...capRects.map(r => r.bottom));
                    const lineCount = Math.max(1, visualLines.length);
                    const maxLineW = Math.max(...visualLines.map(l => l.width));
                    const minLineW = Math.min(...visualLines.map(l => l.width));
                    const balanced = lineCount <= 1 || (lineCount === 2 && minLineW >= maxLineW * 0.45);
                    domItems.push({
                      role: 'caption',
                      text: capTexts.join(' '),
                      fontSize: Number.isFinite(capMinFont) ? capMinFont : parseFloat(capStyle.fontSize) || 16,
                      lineCount,
                      lineLengths: visualLines.map(l => Math.round(l.width)),
                      balanced,
                      clipped:
                        captionRoot.scrollWidth > captionRoot.clientWidth + 1 ||
                        captionRoot.scrollHeight > captionRoot.clientHeight + 1,
                      x: minX,
                      y: minY,
                      width: maxR - minX,
                      height: maxB - minY,
                      right: maxR,
                      bottom: maxB,
                    });
                  }
                }
                node = walker.nextNode();
                continue;
              }
              const range = document.createRange();
              range.selectNodeContents(node);
              const rect = range.getBoundingClientRect();
              if (rect.width > 0 && rect.height > 0) {
                const rawRects = Array.from(range.getClientRects()).filter(r => r.width > 0 && r.height > 0);
                const visualLines = collectVisualLines(rawRects);
                const lineCount = Math.max(1, visualLines.length);
                const maxLineW = visualLines.length ? Math.max(...visualLines.map(l => l.width)) : rect.width;
                const minLineW = visualLines.length ? Math.min(...visualLines.map(l => l.width)) : rect.width;
                const balanced = lineCount <= 1 || (lineCount === 2 && minLineW >= maxLineW * 0.45);
                domItems.push({
                  role: parent.dataset.role || 'dom-text',
                  text: txt,
                  fontSize: parseFloat(style.fontSize) || 16,
                  lineCount,
                  lineLengths: visualLines.map(l => Math.round(l.width)),
                  balanced,
                  clipped: parent.scrollWidth > parent.clientWidth + 1 || parent.scrollHeight > parent.clientHeight + 1,
                  x: rect.x,
                  y: rect.y,
                  width: rect.width,
                  height: rect.height,
                  right: rect.right,
                  bottom: rect.bottom,
                });
              }
            }
          }
          node = walker.nextNode();
        }
        return {
          ...canvasLayout,
          items: [...(canvasLayout.items || []), ...domItems],
        };
      }, tSec);
    };

    for (const tSec of sampleTimes) {
      const layout = await captureFrameLayout(tSec);
      const frameFindings = evaluateLayoutFrame(layout, {
        width: options.width,
        height: options.height,
        aspect: options.aspect,
        minFontSize: options.minFontSize,
      });
      findings.push(...frameFindings);
      framesChecked.push({ t: tSec, itemCount: layout.items.length, findings: frameFindings.length });
    }

    const midTime = sampleTimes[Math.floor(sampleTimes.length / 2)];
    const lStart1 = await captureFrameLayout(0);
    const pngStart1 = await page.screenshot({ type: 'png' });
    const lMid1 = await captureFrameLayout(midTime);
    const pngMid1 = await page.screenshot({ type: 'png' });
    await captureFrameLayout(lastTime);
    const pngEnd = await page.screenshot({ type: 'png' });
    const lMid2 = await captureFrameLayout(midTime);
    const pngMid2 = await page.screenshot({ type: 'png' });
    const lStart2 = await captureFrameLayout(0);
    const pngStart2 = await page.screenshot({ type: 'png' });

    const det = evaluateSeekDeterminism(
      [
        { label: 't=0', pngA: pngStart1, pngB: pngStart2, layoutA: lStart1, layoutB: lStart2 },
        { label: `t=${midTime}`, pngA: pngMid1, pngB: pngMid2, layoutA: lMid1, layoutB: lMid2 },
      ],
      options.maxPixelDiff,
    );
    findings.push(...det.findings);

    for (const msg of pageErrors) findings.push({ severity: 'error', code: 'PAGE_ERROR', message: msg });
    for (const msg of consoleErrors) findings.push({ severity: 'error', code: 'CONSOLE_ERROR', message: msg });
    for (const reqUrl of blockedRequests) {
      findings.push({ severity: 'error', code: 'BLOCKED_NETWORK', message: `Blocked non-local request: ${reqUrl}` });
    }

    const report = {
      schema: 1,
      status: findings.length > 0 ? 'FAIL' : 'PASS',
      metrics: {
        width: options.width,
        height: options.height,
        aspect: options.aspect,
        fps: options.fps,
        duration: options.duration,
        samplesChecked: framesChecked.length,
        seekDeterminism: det.pixelStats,
        pageErrors: pageErrors.length,
        consoleErrors: consoleErrors.length,
        blockedRequests: blockedRequests.length,
      },
      findings,
    };

    if (findings.length > 0) {
      return emitJson({ ...report, artifacts: [] }, 1);
    }

    writeFileSync(join(stagedDir, 'report.json'), `${JSON.stringify(report, null, 2)}\n`);
    writeFileSync(join(stagedDir, 'frame_start.png'), pngStart1);
    writeFileSync(join(stagedDir, 'frame_mid.png'), pngMid1);
    writeFileSync(join(stagedDir, 'frame_end.png'), pngEnd);

    publishStagedDir(stagedDir, outputDir, options.force);
    stagedDir = null;
    return emitJson(
      {
        ...report,
        artifacts: [
          join(outputDir, 'report.json'),
          join(outputDir, 'frame_start.png'),
          join(outputDir, 'frame_mid.png'),
          join(outputDir, 'frame_end.png'),
        ],
      },
      0,
    );
  } catch (err) {
    const code = err instanceof StageError ? err.reasonCode : 'CHECK_FAILED';
    const message = err?.message || String(err);
    writeDiagnostic(message);
    return emitJson(errorPayload(code, message), 2);
  } finally {
    process.removeListener('SIGINT', onSignal);
    process.removeListener('SIGTERM', onSignal);
    if (browser) await browser.close().catch(() => {});
    if (server) await server.close().catch(() => {});
    if (stagedDir) {
      try {
        rmSync(stagedDir, { recursive: true, force: true });
      } catch (cleanupErr) {
        writeDiagnostic(`Warning: failed to remove staging directory ${stagedDir}: ${cleanupErr.message}`);
      }
    }
  }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const code = await runCheckLayoutCli();
  process.exit(code);
}
