#!/usr/bin/env node
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import process from 'node:process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';
import { checkPixelContrast } from './pixel_contrast.mjs';
import { CliUsageError, assertWritableOutput, parseNum, sanitizeLogText, writeFileSafe } from './png_codec.mjs';

export const UPSTREAM_NOTICE =
  'Adapted from google-gemini/demolab (482f4ef68d6faf4daca4443aca7a63d073f8f21d, ' +
  'skills/nano-banana-parallax/scripts/qa_capture.mjs), Copyright 2026 Google LLC, ' +
  'Apache License 2.0 (see ./LICENSE-APACHE-2.0.txt). Local modifications: refusal of ' +
  'installed Google Chrome on macOS, background-only contrast captures, untrusted ' +
  '__QA_TEXT_BOXES__ gate, ANSI log sanitization, local-redirect blocking, and full output preflight.';

const VIEWPORTS = [
  { name: '1610', width: 1440, height: 900, auditContrast: true },
  { name: '169', width: 1366, height: 768, auditContrast: true },
  { name: 'mobile', width: 390, height: 844, auditContrast: true },
];

const INSTALLED_CHROME_RE =
  /(?:^|[/\\])(?:Google Chrome(?: (?:Beta|Canary|Dev))?\.app|google-chrome(?:-stable|-beta|-unstable)?)(?:[/\\]|$)|^\/opt\/google\/chrome(?:-beta|-unstable)?(?:\/|$)/i;

export function validateExecutablePath(rawPath) {
  if (!rawPath) return undefined;
  let resolved;
  try {
    resolved = fs.realpathSync(rawPath);
    if (!fs.statSync(resolved).isFile()) throw new Error('Expected a file');
    fs.accessSync(resolved, fs.constants.X_OK);
  } catch (err) {
    throw new CliUsageError(
      `Browser executable must exist and be executable (${rawPath}): ${err.message}`
    );
  }
  if (INSTALLED_CHROME_RE.test(rawPath) || INSTALLED_CHROME_RE.test(resolved)) {
    throw new CliUsageError(
      'Refusing installed Google Chrome on macOS (Chromium keychain issue 577651758); use Playwright Chromium or chrome-headless-shell.'
    );
  }
  return resolved;
}

export function isAllowedNavigationUrl(rawUrl, allowRemote = false) {
  let u;
  try {
    u = new URL(rawUrl);
  } catch {
    return false;
  }
  if (u.protocol === 'about:' && u.pathname === 'blank') return true;
  if (u.protocol === 'file:') return true;
  if (u.protocol === 'http:' || u.protocol === 'https:') {
    if (allowRemote) return true;
    const localHosts = new Set(['localhost', '127.0.0.1', '::1', '[::1]']);
    return localHosts.has(u.hostname.toLowerCase());
  }
  return false;
}

export function validateUrl(rawUrl, allowRemote = false) {
  let u;
  try {
    u = new URL(rawUrl);
  } catch {
    throw new CliUsageError(`Invalid --url: "${rawUrl}".`);
  }
  if (u.protocol === 'file:') return u.toString();
  if (u.protocol === 'http:' || u.protocol === 'https:') {
    if (!isAllowedNavigationUrl(u.toString(), allowRemote)) {
      throw new CliUsageError(`Refusing non-local URL "${rawUrl}" without --allow-remote.`);
    }
    return u.toString();
  }
  throw new CliUsageError(`Unsupported URL scheme "${u.protocol}". Use http(s) or file.`);
}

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

Automated Playwright multi-viewport capture and background-only pixel-contrast QA for 2.5D parallax stories.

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
  --timeout <ms>              Max wait per frame for #screenshot-ready (default: 25000)
  --playwright <path>         Path to existing playwright/index.mjs module
  --executable <path>         Headless Chromium/shell executable (never installed Google Chrome)
  --allow-remote              Allow non-localhost http(s) URLs and redirects
  --force                     Overwrite pre-existing capture artifacts and qa_report.json
  -h, --help                  Show this help`);
}

function buildUrl(baseUrl, params) {
  const u = new URL(baseUrl);
  for (const [k, v] of Object.entries(params)) u.searchParams.set(k, String(v));
  return u.toString();
}

const fmtP = (pStr) => String(pStr).trim().replace(/[^0-9A-Za-z_-]/g, '_');

async function loadPlaywright(explicitPath) {
  if (explicitPath) {
    const resolved = path.resolve(explicitPath);
    if (!fs.existsSync(resolved)) {
      throw new CliUsageError(`UNAVAILABLE: --playwright path not found: ${resolved}`);
    }
    return import(pathToFileURL(resolved).href);
  }
  try {
    return await import('playwright');
  } catch {
    const localCandidate = path.resolve(process.cwd(), 'node_modules/playwright/index.mjs');
    if (fs.existsSync(localCandidate)) {
      return import(pathToFileURL(localCandidate).href);
    }
    throw new CliUsageError(
      'UNAVAILABLE: Playwright module not found; pass --playwright <playwright/index.mjs> or install playwright.'
    );
  }
}

async function extractPageDiagnostics(
  page,
  { isCoverBeat, coverAllowBusyBg, collectBoxes, trustPageBoxes, markBgHide }
) {
  return page.evaluate(
    ({ isCoverArg, coverAllowArg, collectBoxesArg, trustBoxesArg, markBgArg }) => {
      const effectiveOpacity = (el) => {
        const ownCs = getComputedStyle(el);
        if (ownCs.visibility === 'hidden' || ownCs.visibility === 'collapse') return 0;
        let cur = el;
        let op = 1;
        while (cur && cur.nodeType === 1) {
          const cs = cur === el ? ownCs : getComputedStyle(cur);
          if (cs.display === 'none') return 0;
          op *= parseFloat(cs.opacity || '1');
          if (op <= 0) return 0;
          cur = cur.parentElement;
        }
        return op;
      };

      const vw = window.innerWidth;
      const vh = window.innerHeight;
      const brokenImages = [];
      for (const img of document.querySelectorAll('img')) {
        if (img.closest('dialog:not([open])') || effectiveOpacity(img) <= 0.01) continue;
        if (img.loading === 'lazy') {
          const ir = img.getBoundingClientRect();
          if (ir.bottom <= 0 || ir.top >= vh || ir.right <= 0 || ir.left >= vw) continue;
        }
        if (!img.complete || img.naturalWidth === 0) {
          brokenImages.push(img.getAttribute('src') || img.id || 'img');
        }
      }
      if (!collectBoxesArg) return { boxes: [], brokenImages, usedPageBoxes: false };

      const canvas = document.createElement('canvas');
      canvas.width = 1;
      canvas.height = 1;
      const ctx = canvas.getContext('2d', { willReadFrequently: true });
      const resolveRgba = (cssColor, extraOp = 1) => {
        const s = String(cssColor);
        ctx.fillStyle = '#010203';
        ctx.fillStyle = s;
        if (ctx.fillStyle === '#010203') {
          ctx.fillStyle = '#040506';
          ctx.fillStyle = s;
          if (ctx.fillStyle === '#040506') return s;
        }
        ctx.clearRect(0, 0, 1, 1);
        ctx.fillRect(0, 0, 1, 1);
        const [r, g, b, aByte] = ctx.getImageData(0, 0, 1, 1).data;
        const a = Math.max(0, Math.min(1, (aByte / 255) * extraOp));
        return a >= 0.999 ? `rgb(${r}, ${g}, ${b})` : `rgba(${r}, ${g}, ${b}, ${Number(a.toFixed(4))})`;
      };

      if (trustBoxesArg && Array.isArray(window.__QA_TEXT_BOXES__) && window.__QA_TEXT_BOXES__.length > 0) {
        const boxes = window.__QA_TEXT_BOXES__.map((rawBox) => {
          const picked = {};
          for (const key of ['label', 'color', 'fontSize', 'fontWeight', 'x0', 'y0', 'x1', 'y1', 'x', 'y', 'w', 'h']) {
            if (rawBox && Object.hasOwn(rawBox, key) && rawBox[key] !== undefined) {
              picked[key] = rawBox[key];
            }
          }
          const lbl = String(picked.label || 'text');
          const op =
            rawBox && typeof rawBox.opacity === 'number' && Number.isFinite(rawBox.opacity)
              ? Math.max(0, Math.min(1, rawBox.opacity))
              : 1;
          picked.color = resolveRgba(picked.color, op);
          picked.allowBusyBg = Boolean(isCoverArg && coverAllowArg && /cover|hero|title|h1/i.test(lbl));
          return picked;
        });
        return { brokenImages, boxes, usedPageBoxes: true };
      }

      const selector =
        'h1, h2, h3, h4, p, a, button, li, figcaption, address, .cover-title, .brand-mark, [data-qa-text]';
      const boxes = [];

      for (const el of document.querySelectorAll(selector)) {
        if (el.closest('dialog:not([open])')) continue;
        const text = (el.innerText || el.textContent || '').trim();
        if (!text) continue;
        const hasDirectText = Array.from(el.childNodes).some(
          (n) => n.nodeType === Node.TEXT_NODE && n.textContent.trim().length > 0
        );
        if (
          el.querySelector('h1, h2, h3, p, button, a') &&
          !hasDirectText &&
          !el.hasAttribute('data-qa-text')
        ) {
          continue;
        }
        const effOp = effectiveOpacity(el);
        if (effOp <= 0.01) continue;

        const r = el.getBoundingClientRect();
        if (r.width < 4 || r.height < 4 || r.right <= 0 || r.left >= vw || r.bottom <= 0 || r.top >= vh) {
          continue;
        }

        const cs = getComputedStyle(el);
        const tag = el.tagName.toLowerCase();
        const isCoverTitle = Boolean(
          isCoverArg && coverAllowArg && (tag === 'h1' || el.classList.contains('cover-title'))
        );
        const elColor = resolveRgba(cs.color, effOp);
        const elSize = parseFloat(cs.fontSize || '16');
        const elWeight = parseInt(cs.fontWeight || '400', 10) || 400;

        const runs = [];
        const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
        let tn;
        while ((tn = walker.nextNode())) {
          const runText = (tn.textContent || '').trim();
          if (!runText) continue;
          const ownerEl = tn.parentElement;
          if (!ownerEl || ownerEl.closest('dialog:not([open])')) continue;
          if (ownerEl !== el && ownerEl.closest(selector) !== el) continue;
          const oOp = effectiveOpacity(ownerEl);
          if (oOp <= 0.01) continue;
          const oCs = ownerEl === el ? cs : getComputedStyle(ownerEl);
          runs.push({
            tn,
            runText,
            ownerEl,
            oColor: ownerEl === el ? elColor : resolveRgba(oCs.color, oOp),
            oSize: parseFloat(oCs.fontSize || '16'),
            oWeight: parseInt(oCs.fontWeight || '400', 10) || 400,
          });
        }
        if (runs.length === 0) continue;

        const allSameStyle = runs.every(
          (u) => u.oColor === elColor && u.oSize === elSize && u.oWeight === elWeight
        );
        if (allSameStyle) {
          const x0 = Math.max(0, Math.round(r.left));
          const y0 = Math.max(0, Math.round(r.top));
          const x1 = Math.min(vw, Math.round(r.right));
          const y1 = Math.min(vh, Math.round(r.bottom));
          if (x1 - x0 < 4 || y1 - y0 < 4) continue;
          if (markBgArg) el.setAttribute('data-qa-bg-hide', '1');
          boxes.push({
            label: el.getAttribute('data-qa-label') || `${tag}: ${text.replace(/\s+/g, ' ').slice(0, 36)}`,
            color: elColor,
            fontSize: elSize,
            fontWeight: elWeight,
            x0,
            y0,
            x1,
            y1,
            allowBusyBg: isCoverTitle,
          });
        } else {
          const baseLabel = el.getAttribute('data-qa-label') || tag;
          for (const u of runs) {
            const range = document.createRange();
            range.selectNodeContents(u.tn);
            const rr = range.getBoundingClientRect();
            const x0 = Math.max(0, Math.round(rr.left));
            const y0 = Math.max(0, Math.round(rr.top));
            const x1 = Math.min(vw, Math.round(rr.right));
            const y1 = Math.min(vh, Math.round(rr.bottom));
            if (x1 - x0 < 4 || y1 - y0 < 4) continue;
            if (markBgArg) u.ownerEl.setAttribute('data-qa-bg-hide', '1');
            boxes.push({
              label: `${baseLabel}: ${u.runText.replace(/\s+/g, ' ').slice(0, 36)}`,
              color: u.oColor,
              fontSize: u.oSize,
              fontWeight: u.oWeight,
              x0,
              y0,
              x1,
              y1,
              allowBusyBg: isCoverTitle,
            });
          }
          if (markBgArg) el.setAttribute('data-qa-bg-hide', '1');
        }
      }
      return { boxes, brokenImages, usedPageBoxes: false };
    },
    {
      isCoverArg: isCoverBeat,
      coverAllowArg: coverAllowBusyBg,
      collectBoxesArg: collectBoxes,
      trustBoxesArg: trustPageBoxes,
      markBgArg: markBgHide,
    }
  );
}

async function captureBgOnlyPng(page, { outBgPng, usedPageBoxes, trustPageBoxes, force }) {
  await page.evaluate((includeCommon) => {
    const style = document.createElement('style');
    style.id = '__qa_hide_text__';
    const extra = includeCommon
      ? ', h1, h2, h3, h4, h5, h6, p, a, button, li, span, label, figcaption, address, .cover-title, .brand-mark, [data-qa-text]'
      : '';
    style.textContent =
      `[data-qa-bg-hide="1"], [data-qa-bg-hide="1"] *, [data-qa-bg-hide="1"]::before, [data-qa-bg-hide="1"]::after${extra}` +
      ' { -webkit-text-fill-color: transparent !important; -webkit-text-stroke-color: transparent !important; ' +
      'text-decoration-color: transparent !important; text-shadow: none !important; caret-color: transparent !important; }\n' +
      '[data-qa-bg-hide="1"]::placeholder { -webkit-text-fill-color: transparent !important; }\n' +
      '[data-qa-bg-hide="1"] svg text, [data-qa-bg-hide="1"] svg tspan { fill: transparent !important; stroke: transparent !important; }';
    document.head.appendChild(style);
  }, usedPageBoxes || trustPageBoxes);
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  const bgBuf = await page.screenshot({ fullPage: false, animations: 'disabled' });
  await page.evaluate(() => {
    document.getElementById('__qa_hide_text__')?.remove();
    for (const el of document.querySelectorAll('[data-qa-bg-hide="1"]')) {
      el.removeAttribute('data-qa-bg-hide');
    }
  });
  await writeFileSafe(outBgPng, bgBuf, 'background PNG', force);
}

export async function handleLocalNavigationRoute(route, allowRemote, onBlocked) {
  const req = route.request();
  if (!req.isNavigationRequest()) return route.continue();
  let currentUrl = req.url();
  if (!isAllowedNavigationUrl(currentUrl, allowRemote)) {
    onBlocked?.(`Blocked non-local navigation/redirect: ${sanitizeLogText(currentUrl)}`);
    return route.abort('blockedbyclient');
  }
  if (allowRemote || !/^https?:/i.test(currentUrl)) return route.continue();

  let currentMethod = typeof req.method === 'function' ? req.method() : 'GET';
  for (let hop = 0; hop < 10; hop++) {
    const fetchOpts =
      hop === 0
        ? { maxRedirects: 0 }
        : { url: currentUrl, method: currentMethod, maxRedirects: 0 };
    const resp = await route.fetch(fetchOpts);
    const status = resp.status();
    if (status >= 300 && status < 400) {
      const headers = resp.headers ? resp.headers() : {};
      const loc = headers.location || headers.Location;
      if (!loc) return route.fulfill({ response: resp });
      let nextUrl;
      try {
        nextUrl = new URL(loc, currentUrl).toString();
      } catch {
        onBlocked?.(`Blocked malformed redirect Location: ${sanitizeLogText(loc)}`);
        return route.abort('blockedbyclient');
      }
      if (!isAllowedNavigationUrl(nextUrl, false)) {
        onBlocked?.(`Blocked non-local redirect target: ${sanitizeLogText(nextUrl)}`);
        return route.abort('blockedbyclient');
      }
      if (status !== 307 && status !== 308) currentMethod = 'GET';
      currentUrl = nextUrl;
      continue;
    }
    return route.fulfill({ response: resp });
  }
  onBlocked?.(`Blocked excessive redirect chain from: ${sanitizeLogText(req.url())}`);
  return route.abort('blockedbyclient');
}

async function captureFrame(context, summary, opts, job) {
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
  const errors = [];
  page.on('pageerror', (err) => errors.push(sanitizeLogText(err.message)));

  if (!opts.allowRemote) {
    await page.route('**/*', (route) =>
      handleLocalNavigationRoute(route, false, (msg) => errors.push(msg))
    );
  }

  try {
    if (emulateReducedMotion) await page.emulateMedia({ reducedMotion: 'reduce' });
    const isFileUrl = new URL(url).protocol === 'file:';
    const resp = await page.goto(url, { waitUntil: 'networkidle', timeout: opts.waitTimeoutMs });
    if (!isAllowedNavigationUrl(page.url(), opts.allowRemote)) {
      const msg = `Blocked landed URL outside allowlist: ${sanitizeLogText(page.url())}`;
      errors.push(msg);
      summary.pageErrors.push({ tag, errors });
      summary.allPassed = false;
      return { outPng, outBgPng, boxes: null };
    }
    if (!isFileUrl && (!resp || !resp.ok())) {
      const msg = `HTTP ${resp ? resp.status() : 'no-response'} for ${sanitizeLogText(url)}`;
      errors.push(msg);
      console.error(`  [FAIL] ${tag}: ${msg}`);
      summary.pageErrors.push({ tag, errors });
      summary.allPassed = false;
      return { outPng, outBgPng, boxes: null };
    }
    await page.waitForSelector('#screenshot-ready', { state: 'attached', timeout: opts.waitTimeoutMs });
    await page.evaluate(() => document.fonts.ready);
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));

    const pngBuf = await page.screenshot({ fullPage: false, animations: 'disabled' });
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

    if (outBgPng && boxes.length > 0) {
      await captureBgOnlyPng(page, {
        outBgPng,
        usedPageBoxes: rawDiag.usedPageBoxes,
        trustPageBoxes: opts.trustPageBoxes,
        force: opts.force,
      });
    }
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
      ...(outBgPng && boxes.length > 0 ? { bgPng: outBgPng } : {}),
      boxCount: boxes.length,
    });
    if (errors.length > 0) {
      summary.pageErrors.push({ tag, errors });
      summary.allPassed = false;
    }
    return { outPng, outBgPng, boxes };
  } finally {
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

  if (opts.force) {
    await fsp.rm(reportPath, { force: true });
  }
  await fsp.mkdir(outDirResolved, { recursive: true });
  const browser = await chromium.launch({ headless: true, executablePath });
  const summary = { captures: [], contrastAudits: [], pageErrors: [], allPassed: true };

  try {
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
      });
      try {
        for (const job of vpJobs) {
          const { outPng, outBgPng, boxes } = await captureFrame(context, summary, opts, job);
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
    await browser.close();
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

function realpathSafe(p) {
  try {
    return fs.realpathSync(p);
  } catch {
    return path.resolve(p);
  }
}

if (process.argv[1] && realpathSafe(process.argv[1]) === realpathSafe(fileURLToPath(import.meta.url))) {
  main().catch((err) => {
    console.error(`QA runner error: ${err.message}`);
    process.exitCode = 2;
  });
}
