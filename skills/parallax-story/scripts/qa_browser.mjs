import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { CliUsageError, sanitizeLogText, writeFileSafe } from './png_codec.mjs';

export const UPSTREAM_NOTICE =
  'Adapted from google-gemini/demolab (482f4ef68d6faf4daca4443aca7a63d073f8f21d, ' +
  'skills/nano-banana-parallax/scripts/qa_capture.mjs), Copyright 2026 Google LLC, ' +
  'Apache License 2.0 (see ./LICENSE-APACHE-2.0.txt). Local modifications: macOS ' +
  'installed Google Chrome refusal, local deny proxy and URL allowlist guards, ' +
  '-webkit-text-fill-color and per-run Range DOM extraction, untrusted __QA_TEXT_BOXES__ ' +
  'gate, and background-only glyph hiding.';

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

export function isAllowedRequestUrl(rawUrl, allowRemote = false) {
  let u;
  try {
    u = new URL(rawUrl);
  } catch {
    return false;
  }
  if (u.protocol === 'data:' || u.protocol === 'blob:' || u.protocol === 'file:') return true;
  if (u.protocol === 'about:') return u.pathname === 'blank' || u.pathname === 'srcdoc';
  if (u.protocol === 'http:' || u.protocol === 'https:' || u.protocol === 'ws:' || u.protocol === 'wss:') {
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

export async function startLocalDenyProxy(onBlocked) {
  let currentHandler = onBlocked || null;
  const server = http.createServer((req, res) => {
    currentHandler?.(`Blocked non-local request: ${sanitizeLogText(req.url)}`);
    res.writeHead(403, { 'content-type': 'text/plain', connection: 'close' });
    res.end('blocked');
  });
  server.on('connect', (req, socket) => {
    currentHandler?.(`Blocked non-local tunnel: ${sanitizeLogText(req.url)}`);
    socket.write('HTTP/1.1 403 Forbidden\r\n\r\n');
    socket.destroy();
  });
  await new Promise((resolve, reject) => {
    server.once('error', (err) => reject(
      ['EACCES', 'EPERM', 'EADDRNOTAVAIL'].includes(err.code)
        ? new CliUsageError(`UNAVAILABLE: Cannot bind the loopback QA proxy (${err.code}).`)
        : err
    ));
    server.listen(0, '127.0.0.1', resolve);
  });
  const addr = server.address();
  return {
    port: addr.port,
    setOnBlocked(fn) {
      currentHandler = fn || null;
    },
    close() {
      return new Promise((resolve) => server.close(() => resolve()));
    },
  };
}

export async function loadPlaywright(explicitPath) {
  if (explicitPath) {
    const resolved = path.resolve(explicitPath);
    if (!fs.existsSync(resolved)) {
      throw new CliUsageError(`UNAVAILABLE: --playwright path not found: ${resolved}`);
    }
    return import(pathToFileURL(resolved).href);
  }
  try {
    return await import('playwright');
  } catch (err) {
    if (err.code !== 'ERR_MODULE_NOT_FOUND') throw err;
    throw new CliUsageError(
      'UNAVAILABLE: Playwright module not found; pass --playwright with an explicitly trusted module path.'
    );
  }
}

export async function extractPageDiagnostics(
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
        const ir = img.getBoundingClientRect();
        if (!ir.width || !ir.height || ir.bottom <= 0 || ir.top >= vh || ir.right <= 0 || ir.left >= vw) continue;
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
            const op =
            rawBox && typeof rawBox.opacity === 'number' && Number.isFinite(rawBox.opacity)
              ? Math.max(0, Math.min(1, rawBox.opacity))
              : 1;
          picked.color = resolveRgba(picked.color, op);
          picked.allowBusyBg = Boolean(isCoverArg && coverAllowArg && rawBox?.isCoverTitle === true);
          return picked;
        });
        return { brokenImages, boxes, usedPageBoxes: true };
      }

      const glyphCssColor = (style) =>
        style.webkitTextFillColor && style.webkitTextFillColor !== 'initial'
          ? style.webkitTextFillColor
          : style.color;

      const selector =
        'h1, h2, h3, h4, p, a, button, li, figcaption, address, .cover-title, .brand-mark, [data-qa-text]';
      const boxes = [];

      for (const el of document.querySelectorAll(selector)) {
        if (el.closest('dialog:not([open])')) continue;
        const text = (el.innerText || el.textContent || '').trim();
        if (!text) continue;
        const effOp = effectiveOpacity(el);
        if (effOp <= 0.01) continue;

        const r = el.getBoundingClientRect();
        if (r.width < 4 || r.height < 4 || r.right <= 0 || r.left >= vw || r.bottom <= 0 || r.top >= vh) {
          continue;
        }

        const cs = getComputedStyle(el);
        const tag = el.tagName.toLowerCase();
        const isCoverTitle = Boolean(
          isCoverArg && coverAllowArg && el.classList.contains('cover-title')
        );
        const elColor = resolveRgba(glyphCssColor(cs), effOp);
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
            oColor: ownerEl === el ? elColor : resolveRgba(glyphCssColor(oCs), oOp),
            oSize: parseFloat(oCs.fontSize || '16'),
            oWeight: parseInt(oCs.fontWeight || '400', 10) || 400,
          });
        }
        if (runs.length === 0) continue;

        const hasNestedSelector = Boolean(el.querySelector(selector));
        const allSameStyle = runs.every(
          (u) => u.oColor === elColor && u.oSize === elSize && u.oWeight === elWeight
        );
        if (allSameStyle && !hasNestedSelector) {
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

export async function captureBgOnlyPng(page, { outBgPng, usedPageBoxes, trustPageBoxes, force }) {
  const hideError = await page.evaluate((includeCommon) => {
    const style = document.createElement('style');
    style.id = '__qa_hide_text__';
    const targets = '[data-qa-bg-hide="1"], [data-qa-bg-hide="1"] *' + (includeCommon
      ? ', h1, h2, h3, h4, h5, h6, p, a, button, li, span, label, figcaption, address, .cover-title, .brand-mark, [data-qa-text]'
      : '');
    style.textContent =
      `${targets}, :is(${targets})::before, :is(${targets})::after` +
      ' { -webkit-text-fill-color: transparent !important; -webkit-text-stroke-color: transparent !important; ' +
      'text-decoration-color: transparent !important; text-shadow: none !important; caret-color: transparent !important; }\n' +
      '[data-qa-bg-hide="1"]::placeholder { -webkit-text-fill-color: transparent !important; }\n' +
      '[data-qa-bg-hide="1"] svg text, [data-qa-bg-hide="1"] svg tspan { fill: transparent !important; stroke: transparent !important; }';
    document.head.appendChild(style);
    if (!style.sheet) return 'The page blocked the text-hiding stylesheet.';
    const transparent = 'rgba(0, 0, 0, 0)';
    const hasTextClip = (computed) => computed.backgroundClip.split(',').some((clip) => clip.trim() === 'text');
    const glyphVisible = (computed) => (
      computed.webkitTextFillColor !== transparent ||
      (parseFloat(computed.webkitTextStrokeWidth) > 0 && computed.webkitTextStrokeColor !== transparent) ||
      computed.textShadow !== 'none' || hasTextClip(computed)
    );
    for (const el of document.querySelectorAll(targets)) {
      const directText = Array.from(el.childNodes).some((node) => node.nodeType === Node.TEXT_NODE && node.data.trim());
      const svgGlyph = el.matches('svg text, svg tspan');
      const computed = getComputedStyle(el);
      if (computed.visibility !== 'visible' || Number(computed.opacity) === 0 || !el.getClientRects().length) continue;
      const clippedText = hasTextClip(computed) && el.innerText?.trim();
      const visibleSvgPaint = svgGlyph && [computed.fill, computed.stroke].some(
        (paint) => paint !== 'none' && paint !== transparent
      );
      const visiblePseudo = ['::before', '::after'].some((pseudo) => {
        const generated = getComputedStyle(el, pseudo);
        return !['none', 'normal', '""'].includes(generated.content) && glyphVisible(generated);
      });
      if (clippedText || visibleSvgPaint || (directText && glyphVisible(computed)) || visiblePseudo) {
        return 'The text-hiding stylesheet left visible glyph paint in the background capture.';
      }
    }
    return null;
  }, usedPageBoxes || trustPageBoxes);
  if (hideError) return hideError;
  const bgBuf = await page.screenshot({ fullPage: false });
  await page.evaluate(() => {
    document.getElementById('__qa_hide_text__')?.remove();
    for (const el of document.querySelectorAll('[data-qa-bg-hide="1"]')) {
      el.removeAttribute('data-qa-bg-hide');
    }
  });
  await writeFileSafe(outBgPng, bgBuf, 'background PNG', force);
  return null;
}
