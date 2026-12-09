#!/usr/bin/env node
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { checkPixelContrast } from './pixel_contrast.mjs';
import { CliUsageError, assertWritableOutput, parseNum, sanitizeLogText, writeFileSafe } from './png_codec.mjs';
import {
  captureBgOnlyPng,
  extractPageDiagnostics,
  isAllowedNavigationUrl,
  isAllowedRequestUrl,
  loadPlaywright,
  startLocalDenyProxy,
  validateExecutablePath,
  validateUrl,
} from './qa_browser.mjs';

export { isAllowedNavigationUrl, isAllowedRequestUrl, startLocalDenyProxy, validateExecutablePath, validateUrl };

export const UPSTREAM_NOTICE =
  'Adapted from google-gemini/demolab (482f4ef68d6faf4daca4443aca7a63d073f8f21d, ' +
  'skills/nano-banana-parallax/scripts/qa_capture.mjs), Copyright 2026 Google LLC, ' +
  'Apache License 2.0 (see ./LICENSE-APACHE-2.0.txt). Local modifications: refusal of ' +
  'installed Google Chrome on macOS, background-only contrast captures, untrusted ' +
  '__QA_TEXT_BOXES__ gate, ANSI log sanitization, local-only network isolation, and full output preflight.';

const VIEWPORTS = [
  { name: '1610', width: 1440, height: 900, auditContrast: true },
  { name: '169', width: 1366, height: 768, auditContrast: true },
  { name: 'mobile', width: 390, height: 844, auditContrast: true },
];

export function buildTransitionStops(transitions) {
  const stops = [];
  for (let i = 0; i < transitions.length; i++) {
    const { start, end, startStr } = transitions[i];
    const span = end - start;
    const fracStop = (frac) => {
      const raw = start + span * frac;
      const candidate = span >= 1e-7 ? Number(raw.toPrecision(10)) : raw;
      return Math.max(start, Math.min(end, candidate));
    };
    const items = [
      ['pre', Math.max(0, Number((start - 0.001).toPrecision(12))), null],
      ['start', start, startStr ?? String(start)],
      ['25', fracStop(0.25), null],
      ['50', fracStop(0.5), null],
      ['95', fracStop(0.95), null],
    ];
    for (const [suffix, pVal, exactStr] of items) {
      stops.push({ transitionIndex: i + 1, suffix, p: pVal, pStr: exactStr ?? String(pVal) });
    }
  }
  return stops;
}

export function parseCli(argv) {
  let values;
  try {
    ({ values } = parseArgs({
      args: argv,
      options: {
        help: { type: 'boolean', short: 'h' },
        url: { type: 'string', default: 'http://localhost:8124' },
        'out-dir': { type: 'string', default: './qa-out' },
        chapters: { type: 'string', default: '0.00,0.25,0.50,0.75,0.96' },
        transitions: { type: 'string', default: '' },
        'reduced-motion-p': { type: 'string', default: '0.00,0.50,0.96' },
        'cover-allow-busy-bg': { type: 'boolean', default: false },
        'trust-page-boxes': { type: 'boolean', default: false },
        'skip-contrast': { type: 'boolean', default: false },
        'max-luma-std': { type: 'string', default: '0.20' },
        timeout: { type: 'string', default: '25000' },
        playwright: { type: 'string' },
        executable: { type: 'string' },
        'allow-remote': { type: 'boolean', default: false },
        force: { type: 'boolean', default: false },
      },
      strict: true,
    }));
  } catch (err) {
    throw new CliUsageError(err.message);
  }

  if (values.help) return { help: true };

  const splitStops = (str, flag) =>
    str
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean)
      .map((s) => {
        parseNum(s, flag, 0, 1);
        return s;
      });

  const rawUrl = values.url ?? 'http://localhost:8124';
  const rawOutDir = values['out-dir'] ?? './qa-out';
  if (!rawOutDir.trim()) throw new CliUsageError('--out-dir must not be empty.');
  const rawChapters = values.chapters ?? '0.00,0.25,0.50,0.75,0.96';
  const rawTransitions = values.transitions ?? '';
  const rawReducedP = values['reduced-motion-p'] ?? '0.00,0.50,0.96';
  const rawMaxStd = values['max-luma-std'] ?? '0.20';
  const rawTimeout = values.timeout ?? '25000';

  const chapters = splitStops(rawChapters, '--chapters');
  if (chapters.length === 0) throw new CliUsageError('--chapters requires at least one stop in 0..1.');

  const transitions = rawTransitions
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean)
    .map((pair) => {
      const parts = pair.split(':');
      if (parts.length !== 2) throw new CliUsageError(`Invalid transition range "${pair}". Use start:end.`);
      const startStr = parts[0].trim();
      const endStr = parts[1].trim();
      const start = parseNum(startStr, '--transitions', 0, 1);
      const end = parseNum(endStr, '--transitions', 0, 1);
      if (end <= start) throw new CliUsageError(`Invalid transition range "${pair}". End must be > start.`);
      return { start, end, startStr, endStr };
    });

  const allowRemote = Boolean(values['allow-remote']);
  return {
    help: false,
    url: validateUrl(rawUrl, allowRemote),
    allowRemote,
    outDir: rawOutDir,
    chapters,
    transitions,
    reducedMotionP: splitStops(rawReducedP, '--reduced-motion-p'),
    coverAllowBusyBg: Boolean(values['cover-allow-busy-bg']),
    trustPageBoxes: Boolean(values['trust-page-boxes']),
    skipContrast: Boolean(values['skip-contrast']),
    maxLumaStd: parseNum(rawMaxStd, '--max-luma-std', 0, 1),
    waitTimeoutMs: parseNum(rawTimeout, '--timeout', 0, Infinity, true),
    playwrightPath: values.playwright || null,
    executable: values.executable || null,
    force: Boolean(values.force),
  };
}

function printHelp() {
  console.log(`Usage: node qa_parallax.mjs [options]

Automated Playwright multi-viewport capture and background-only pixel-contrast screening for 2.5D parallax stories.

Options:
  --url <url>                 Preview URL (default: http://localhost:8124)
  --out-dir <dir>             Output directory for PNGs and JSON (default: ./qa-out)
  --chapters <p1,p2,...>      Comma-separated scroll progress stops in 0..1 (non-empty)
  --transitions <s:e,...>     Transition windows sampled at start-0.001, start, 25%, 50%, 95%
  --reduced-motion-p <p,...>  Scroll stops for ?reducedMotion=1 captures
  --cover-allow-busy-bg       Relax bg_std on monumental Z-sandwiched cover titles only
  --trust-page-boxes          Opt-in to page window.__QA_TEXT_BOXES__ coordinates (threshold overrides stripped)
  --skip-contrast             Capture PNGs and boxes without running pixel_contrast.mjs
  --max-luma-std <num>        Max background luminance std dev (default: 0.20)
  --timeout <ms>              Max wait per frame for the screenshot-ready marker (default: 25000)
  --playwright <path>         Explicitly trusted Playwright module path
  --executable <path>         Headless Chromium/shell executable (never installed Google Chrome)
  --allow-remote              Allow non-localhost http(s) URLs, redirects, and subresources
  --force                     Overwrite pre-existing capture artifacts and qa_report.json
  -h, --help                  Show this help`);
}

function buildUrl(baseUrl, params) {
  const u = new URL(baseUrl);
  for (const [k, v] of Object.entries(params)) u.searchParams.set(k, String(v));
  return u.toString();
}

const fmtP = (pStr) => String(pStr).trim().replace(/[^0-9A-Za-z_-]/g, '_');

async function captureFrame(context, summary, opts, job, netGuard) {
  const {
    tag,
    viewportLabel,
    url,
    pNum,
    outPng,
    outBgPng = null,
    outBoxesJson = null,
    isCoverBeat = false,
    emulateReducedMotion = false,
  } = job;
  const page = await context.newPage();
  page.setDefaultTimeout(opts.waitTimeoutMs);
  const errors = [];
  const isFileUrl = new URL(url).protocol === 'file:';
  page.on('pageerror', (err) => errors.push(sanitizeLogText(err.message)));
  netGuard?.setFrame(errors, isFileUrl);

  try {
    if (emulateReducedMotion) await page.emulateMedia({ reducedMotion: 'reduce' });
    let resp = null;
    try {
      resp = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: opts.waitTimeoutMs });
    } catch (err) {
      errors.push(`Navigation failed: ${sanitizeLogText(String(err.message || err).split('\n')[0])}`);
    }
    const landedUrl = page.url();
    let landedProto = '';
    try {
      landedProto = new URL(landedUrl).protocol;
    } catch {}
    if (!opts.allowRemote && (!isAllowedNavigationUrl(landedUrl, false) || (!isFileUrl && landedProto === 'file:'))) {
      errors.push(`Blocked landed URL outside allowlist: ${sanitizeLogText(landedUrl)}`);
    }
    if (errors.length === 0 && !isFileUrl && (!resp || !resp.ok())) {
      const msg = `HTTP ${resp ? resp.status() : 'no-response'} for ${sanitizeLogText(url)}`;
      errors.push(msg);
      console.error(`  [FAIL] ${tag}: ${msg}`);
    }
    if (errors.length > 0) {
      summary.pageErrors.push({ tag, errors });
      summary.allPassed = false;
      return { outPng, outBgPng, boxes: null };
    }
    await page.waitForSelector('html[data-screenshot-ready="1"], #screenshot-ready', {
      state: 'attached',
      timeout: opts.waitTimeoutMs,
    });
    await page.waitForFunction(() => {
      const active = document.getAnimations().filter((animation) => animation.playState === 'running' || animation.pending);
      for (const animation of active) {
        if (animation.playState === 'running') animation.pause();
      }
      return active.length === 0;
    });
    const pngBuf = await page.screenshot({ fullPage: false });
    await writeFileSafe(outPng, pngBuf, tag, opts.force);

    const rawDiag = await extractPageDiagnostics(page, {
      isCoverBeat,
      coverAllowBusyBg: opts.coverAllowBusyBg,
      collectBoxes: Boolean(outBoxesJson),
      trustPageBoxes: opts.trustPageBoxes,
      markBgHide: Boolean(outBgPng),
    });
    const boxes = rawDiag.boxes.map((b) => ({ ...b, label: sanitizeLogText(b.label || 'text') || 'text' }));
    for (const src of rawDiag.brokenImages) {
      errors.push(`Broken visible image: ${sanitizeLogText(src)}`);
    }

    let bgCaptureError = null;
    if (outBgPng && boxes.length > 0) {
      bgCaptureError = await captureBgOnlyPng(page, {
        outBgPng,
        usedPageBoxes: rawDiag.usedPageBoxes,
        trustPageBoxes: opts.trustPageBoxes,
        force: opts.force,
      });
    }
    if (bgCaptureError) errors.push(bgCaptureError);
    if (outBoxesJson) {
      await writeFileSafe(
        outBoxesJson,
        JSON.stringify({ url, viewport: page.viewportSize(), boxes }, null, 2),
        `${tag}_boxes`,
        opts.force
      );
    }

    summary.captures.push({
      tag,
      viewport: viewportLabel,
      p: pNum,
      png: outPng,
      ...(outBgPng && boxes.length > 0 && !bgCaptureError ? { bgPng: outBgPng } : {}),
      boxCount: boxes.length,
    });
    if (errors.length > 0) {
      summary.pageErrors.push({ tag, errors });
      summary.allPassed = false;
    }
    return { outPng, outBgPng, boxes: bgCaptureError ? null : boxes };
  } finally {
    netGuard?.setFrame(null, false);
    for (const p of context.pages()) {
      if (p !== page) await p.close().catch(() => {});
    }
    await page.close();
  }
}

function buildSchedule(opts, outDirResolved) {
  const jobs = [];
  for (const vp of VIEWPORTS) {
    const viewportLabel = `${vp.width}x${vp.height}`;
    opts.chapters.forEach((pStr, idx) => {
      const pNum = Number(pStr);
      const tag = `qa_${vp.name}_c${idx + 1}_p${fmtP(pStr)}`;
      jobs.push({
        tag,
        viewport: vp,
        viewportLabel,
        pNum,
        url: buildUrl(opts.url, { screenshot: 1, p: pStr }),
        outPng: path.join(outDirResolved, `${tag}.png`),
        outBgPng: !opts.skipContrast && vp.auditContrast ? path.join(outDirResolved, `${tag}_bg.png`) : null,
        outBoxesJson: path.join(outDirResolved, `${tag}_boxes.json`),
        isCoverBeat: pNum < (opts.transitions[0]?.start ?? 0.1),
        auditContrast: !opts.skipContrast && vp.auditContrast,
        emulateReducedMotion: false,
      });
    });

    if (vp.name === '1610') {
      for (const stop of buildTransitionStops(opts.transitions)) {
        const tag = `qa_1610_t${stop.transitionIndex}_${stop.suffix}_p${fmtP(stop.pStr)}`;
        jobs.push({
          tag,
          viewport: vp,
          viewportLabel,
          pNum: stop.p,
          url: buildUrl(opts.url, { screenshot: 1, p: stop.pStr }),
          outPng: path.join(outDirResolved, `${tag}.png`),
          outBgPng: null,
          outBoxesJson: null,
          isCoverBeat: false,
          auditContrast: false,
          emulateReducedMotion: false,
        });
      }
      opts.reducedMotionP.forEach((pStr, idx) => {
        const pNum = Number(pStr);
        const tag = `qa_1610_reduced_r${idx + 1}_p${fmtP(pStr)}`;
        jobs.push({
          tag,
          viewport: vp,
          viewportLabel: `${viewportLabel} (reducedMotion)`,
          pNum,
          url: buildUrl(opts.url, { screenshot: 1, reducedMotion: 1, p: pStr }),
          outPng: path.join(outDirResolved, `${tag}.png`),
          outBgPng: null,
          outBoxesJson: null,
          isCoverBeat: false,
          auditContrast: false,
          emulateReducedMotion: true,
        });
      });
    }
  }
  return jobs;
}

async function main() {
  const opts = parseCli(process.argv.slice(2));
  if (opts.help) {
    printHelp();
    return;
  }

  const outDirResolved = path.resolve(opts.outDir);
  let dirStat = null;
  try {
    dirStat = fs.lstatSync(outDirResolved);
  } catch (err) {
    if (err.code !== 'ENOENT') {
      throw new CliUsageError(`Cannot inspect --out-dir (${opts.outDir}): ${err.message}`);
    }
  }
  if (dirStat) {
    if (dirStat.isSymbolicLink()) throw new CliUsageError(`Refusing symbolic link --out-dir: ${opts.outDir}`);
    if (!dirStat.isDirectory()) throw new CliUsageError(`--out-dir is not a directory: ${opts.outDir}`);
  }

  const reportPath = path.join(outDirResolved, 'qa_report.json');
  const schedule = buildSchedule(opts, outDirResolved);
  assertWritableOutput(reportPath, 'qa_report.json', opts.force);
  for (const job of schedule) {
    assertWritableOutput(job.outPng, `${job.tag}.png`, opts.force);
    if (job.outBgPng) assertWritableOutput(job.outBgPng, `${job.tag}_bg.png`, opts.force);
    if (job.outBoxesJson) assertWritableOutput(job.outBoxesJson, `${job.tag}_boxes.json`, opts.force);
  }

  const executablePath = validateExecutablePath(opts.executable || process.env.CHROME_PATH || undefined);
  const { chromium } = await loadPlaywright(opts.playwrightPath);

  if (opts.force) await fsp.rm(reportPath, { force: true });
  await fsp.mkdir(outDirResolved, { recursive: true });
  const denyProxy = !opts.allowRemote ? await startLocalDenyProxy() : null;
  let browser = null;
  const summary = { captures: [], contrastAudits: [], pageErrors: [], allPassed: true };

  try {
    const launchOpts = { headless: true, executablePath };
    if (denyProxy) {
      launchOpts.proxy = {
        server: `http://127.0.0.1:${denyProxy.port}`,
        bypass: '<-loopback>,localhost,127.0.0.1,[::1]',
      };
      launchOpts.args = [
        '--disable-background-networking',
        '--force-webrtc-ip-handling-policy=disable_non_proxied_udp',
        '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1',
      ];
    }
    try {
      browser = await chromium.launch(launchOpts);
    } catch (err) {
      if (err.message.includes("Executable doesn't exist at")) {
        throw new CliUsageError('UNAVAILABLE: Chromium executable is missing.');
      }
      throw err;
    }
    const byVp = new Map();
    for (const job of schedule) {
      if (!byVp.has(job.viewport.name)) byVp.set(job.viewport.name, []);
      byVp.get(job.viewport.name).push(job);
    }
    for (const vp of VIEWPORTS) {
      const vpJobs = byVp.get(vp.name) || [];
      const context = await browser.newContext({
        viewport: { width: vp.width, height: vp.height },
        deviceScaleFactor: 1,
        serviceWorkers: opts.allowRemote ? 'allow' : 'block',
      });
      let frameErrors = null;
      let frameAllowsFile = false;
      if (!opts.allowRemote) {
        await context.route('**/*', (route) => {
          const reqUrl = route.request().url();
          let proto = '';
          try {
            proto = new URL(reqUrl).protocol;
          } catch {}
          if (!isAllowedRequestUrl(reqUrl, false) || (!frameAllowsFile && proto === 'file:')) {
            frameErrors?.push(`Blocked non-local request: ${sanitizeLogText(reqUrl)}`);
            return route.abort('blockedbyclient');
          }
          return route.continue();
        });
      }
      const netGuard = !opts.allowRemote
        ? {
            setFrame(errArr, allowFile) {
              frameErrors = errArr || null;
              frameAllowsFile = Boolean(allowFile);
              denyProxy?.setOnBlocked(errArr ? (msg) => errArr.push(msg) : null);
            },
          }
        : null;
      try {
        for (const job of vpJobs) {
          const { outPng, outBgPng, boxes } = await captureFrame(context, summary, opts, job, netGuard);
          if (boxes && job.auditContrast) {
            if (boxes.length === 0) {
              summary.contrastAudits.push({
                tag: job.tag,
                viewport: job.viewportLabel,
                p: job.pNum,
                passed: false,
                regionCount: 0,
                reason: 'No visible text boxes found.',
              });
              console.error(`  [FAIL] ${job.tag}: 0 visible text boxes found.`);
              summary.allPassed = false;
            } else {
              const audit = await checkPixelContrast(outPng, boxes, {
                bgImagePath: outBgPng,
                maxLumaStd: opts.maxLumaStd,
              });
              summary.contrastAudits.push({
                tag: job.tag,
                viewport: job.viewportLabel,
                p: job.pNum,
                mode: audit.mode,
                passed: audit.passed,
                regionCount: boxes.length,
              });
              if (!audit.passed) summary.allPassed = false;
            }
          }
        }
      } finally {
        await context.close();
      }
    }
  } finally {
    if (browser) await browser.close();
    if (denyProxy) await denyProxy.close();
  }

  await writeFileSafe(reportPath, JSON.stringify(summary, null, 2), 'qa_report.json', opts.force);
  console.log('\n=== QA SUMMARY ===');
  console.log(`Total captures: ${summary.captures.length}`);
  const passedCount = summary.contrastAudits.filter((a) => a.passed).length;
  console.log(`Contrast audits: ${passedCount}/${summary.contrastAudits.length} passed`);
  console.log(`Page runtime/asset errors: ${summary.pageErrors.length}`);
  console.log(`Report written -> ${reportPath}`);
  if (!summary.allPassed) process.exitCode = 1;
}

const realpathSafe = (p) => { try { return fs.realpathSync(p); } catch { return path.resolve(p); } };

if (process.argv[1] && realpathSafe(process.argv[1]) === realpathSafe(fileURLToPath(import.meta.url))) {
  main().catch((err) => {
    console.error(`QA runner error: ${sanitizeLogText(err.message)}`);
    process.exitCode = 2;
  });
}
