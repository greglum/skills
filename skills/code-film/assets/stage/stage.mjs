export function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

export function lerp(a, b, t) {
  return a + (b - a) * t;
}

export function smoothstep(edge0, edge1, x) {
  if (edge1 === edge0) return x >= edge1 ? 1 : 0;
  const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

export function easeOutCubic(t) {
  const x = clamp(t, 0, 1);
  return 1 - Math.pow(1 - x, 3);
}

export function easeInOutCubic(t) {
  const x = clamp(t, 0, 1);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
}

export function mixSeed(baseSeed, frameIndex) {
  let h = (Number(baseSeed) >>> 0) ^ Math.imul((Number(frameIndex) >>> 0) + 1, 0x9e3779b1);
  h ^= h >>> 16;
  h = Math.imul(h, 0x85ebca6b);
  h ^= h >>> 13;
  h = Math.imul(h, 0xc2b2ae35);
  h ^= h >>> 16;
  return h >>> 0;
}

export function createRng(seed = 42) {
  let state = ((Number(seed) >>> 0) ^ 0x9e3779b1) >>> 0 || 1;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function effectiveFontSizeFromTransform(fontSize, matrix) {
  const sx = Math.hypot(matrix?.a ?? 1, matrix?.b ?? 0);
  const sy = Math.hypot(matrix?.c ?? 0, matrix?.d ?? 1);
  const scale = Math.min(sx, sy);
  return Number((fontSize * scale).toFixed(2));
}

export function computeSafeZone(width, height, aspect = '16:9') {
  const portrait = aspect === '9:16' || (aspect !== '16:9' && height > width);
  const top = Math.round(height * (portrait ? 0.14 : 0.08));
  const bottom = portrait ? Math.max(Math.round(height * 0.35), 220) : Math.round(height * 0.10);
  const left = Math.round(width * 0.06);
  const right = Math.round(width * (portrait ? 0.13 : 0.06));
  const safeWidth = Math.max(0, width - left - right);
  const safeHeight = Math.max(0, height - top - bottom);
  return {
    top,
    bottom,
    left,
    right,
    x: left,
    y: top,
    width: safeWidth,
    height: safeHeight,
  };
}

export function transformBox(matrix, x, y, width, height) {
  const a = matrix?.a ?? 1;
  const b = matrix?.b ?? 0;
  const c = matrix?.c ?? 0;
  const d = matrix?.d ?? 1;
  const e = matrix?.e ?? 0;
  const f = matrix?.f ?? 0;
  const corners = [
    [x, y],
    [x + width, y],
    [x, y + height],
    [x + width, y + height],
  ];
  let minX = Infinity;
  let minY = Infinity;
  let maxX = -Infinity;
  let maxY = -Infinity;
  for (const [cx, cy] of corners) {
    const px = a * cx + c * cy + e;
    const py = b * cx + d * cy + f;
    if (px < minX) minX = px;
    if (py < minY) minY = py;
    if (px > maxX) maxX = px;
    if (py > maxY) maxY = py;
  }
  return {
    x: minX,
    y: minY,
    width: maxX - minX,
    height: maxY - minY,
    right: maxX,
    bottom: maxY,
  };
}

export function splitBalancedCaption(text, maxCharsPerLine = 42) {
  const raw = String(text ?? '').trim();
  if (!raw) {
    return { lines: [], lineCount: 0, lineLengths: [], balanced: true };
  }
  if (raw.includes('\n')) {
    const explicitLines = raw.split(/\r?\n/).map(line => line.trim()).filter(Boolean);
    const lengths = explicitLines.map(line => line.length);
    const maxLen = lengths.length ? Math.max(...lengths) : 0;
    const minLen = lengths.length ? Math.min(...lengths) : 0;
    const balanced = explicitLines.length <= 1 || (explicitLines.length === 2 && minLen >= Math.floor(maxLen * 0.45));
    return { lines: explicitLines, lineCount: explicitLines.length, lineLengths: lengths, balanced };
  }

  const cleaned = raw.replace(/\s+/g, ' ').trim();
  if (cleaned.length <= maxCharsPerLine) {
    return { lines: [cleaned], lineCount: 1, lineLengths: [cleaned.length], balanced: true };
  }

  const words = cleaned.split(' ');
  let bestSplit = null;
  let bestScore = Infinity;
  for (let idx = 1; idx < words.length; idx++) {
    const line1 = words.slice(0, idx).join(' ');
    const line2 = words.slice(idx).join(' ');
    if (line1.length <= maxCharsPerLine && line2.length <= maxCharsPerLine) {
      const score = Math.abs(line1.length - line2.length);
      if (score < bestScore) {
        bestScore = score;
        bestSplit = [line1, line2];
      }
    }
  }
  if (bestSplit) {
    const lengths = bestSplit.map(line => line.length);
    const balanced = Math.min(...lengths) >= Math.floor(Math.max(...lengths) * 0.45);
    return { lines: bestSplit, lineCount: 2, lineLengths: lengths, balanced };
  }

  const lines = [];
  let current = '';
  for (const word of words) {
    if (!current) {
      current = word;
    } else if (current.length + 1 + word.length <= maxCharsPerLine) {
      current = `${current} ${word}`;
    } else {
      lines.push(current);
      current = word;
    }
  }
  if (current) lines.push(current);
  const lengths = lines.map(line => line.length);
  const maxLen = lengths.length ? Math.max(...lengths) : 0;
  const minLen = lengths.length ? Math.min(...lengths) : 0;
  const balanced = lines.length <= 1 || (lines.length === 2 && minLen >= Math.floor(maxLen * 0.45));
  return { lines, lineCount: lines.length, lineLengths: lengths, balanced };
}

function makeLayerCanvas(doc, width, height, zIndex) {
  const canvas = doc.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  canvas.style.position = 'absolute';
  canvas.style.inset = '0';
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;
  canvas.style.zIndex = String(zIndex);
  canvas.style.pointerEvents = 'none';
  return canvas;
}

export function createStage({
  root,
  width = 1920,
  height = 1080,
  fps = 30,
  duration = 4.0,
  aspect,
  seed = 42,
  render,
}) {
  if (!root || typeof root.ownerDocument?.createElement !== 'function') {
    throw new Error('createStage requires a valid DOM root element');
  }
  if (typeof render !== 'function') {
    throw new Error('createStage requires a render callback');
  }

  const doc = root.ownerDocument;
  const win = doc.defaultView || globalThis;
  const resolvedAspect = aspect || (height > width ? '9:16' : '16:9');
  const safe = computeSafeZone(width, height, resolvedAspect);
  const totalFrames = Math.max(1, Math.round(duration * fps));

  root.innerHTML = '';
  root.style.position = 'relative';
  root.style.width = `${width}px`;
  root.style.height = `${height}px`;
  root.style.overflow = 'hidden';

  const backdropEl = doc.createElement('div');
  backdropEl.style.position = 'absolute';
  backdropEl.style.inset = '0';
  backdropEl.style.width = `${width}px`;
  backdropEl.style.height = `${height}px`;
  backdropEl.style.zIndex = '0';

  const motionCanvas = makeLayerCanvas(doc, width, height, 1);
  const hudCanvas = makeLayerCanvas(doc, width, height, 2);
  root.appendChild(backdropEl);
  root.appendChild(motionCanvas);
  root.appendChild(hudCanvas);

  const motionCtx = motionCanvas.getContext('2d');
  const hudCtx = hudCanvas.getContext('2d');

  let recordedBoxes = [];
  let currentFrame = 0;
  let currentTime = 0;

  function useCamera(ctx, { zoom = 1, panX = 0, panY = 0, rotateRad = 0 } = {}) {
    ctx.save();
    ctx.translate(width / 2 + panX, height / 2 + panY);
    if (rotateRad !== 0) ctx.rotate(rotateRad);
    if (zoom !== 1) ctx.scale(zoom, zoom);
    ctx.translate(-width / 2, -height / 2);
    return () => ctx.restore();
  }

  function buildFontString(weight, size, family) {
    return `${weight} ${size}px ${family}`;
  }

  function drawText(ctx, text, x, y, opts = {}) {
    const content = String(text ?? '');
    if (!content) return null;
    const fontWeight = opts.fontWeight ?? 600;
    const fontFamily =
      opts.fontFamily ?? '-apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif';
    let fontSize = opts.fontSize ?? 32;
    const align = opts.align ?? 'left';
    const baseline = opts.baseline ?? 'top';
    const fitWidth = opts.fitWidth !== false;
    const minFontSize = opts.minFontSize ?? 12;

    ctx.save();
    ctx.textAlign = align;
    ctx.textBaseline = baseline;
    ctx.font = buildFontString(fontWeight, fontSize, fontFamily);
    let metrics = ctx.measureText(content);
    if (opts.maxWidth && fitWidth && metrics.width > opts.maxWidth && metrics.width > 0) {
      const scaled = Math.floor(fontSize * (opts.maxWidth / metrics.width));
      fontSize = Math.max(minFontSize, scaled);
      ctx.font = buildFontString(fontWeight, fontSize, fontFamily);
      metrics = ctx.measureText(content);
    }

    const leftOffset =
      Number.isFinite(metrics.actualBoundingBoxLeft)
        ? metrics.actualBoundingBoxLeft
        : align === 'center'
          ? metrics.width / 2
          : align === 'right'
            ? metrics.width
            : 0;
    const rightOffset =
      Number.isFinite(metrics.actualBoundingBoxRight)
        ? metrics.actualBoundingBoxRight
        : align === 'center'
          ? metrics.width / 2
          : align === 'right'
            ? 0
            : metrics.width;
    const ascent =
      Number.isFinite(metrics.actualBoundingBoxAscent) && metrics.actualBoundingBoxAscent > 0
        ? metrics.actualBoundingBoxAscent
        : baseline === 'top'
          ? 0
          : baseline === 'middle'
            ? fontSize * 0.5
            : fontSize * 0.85;
    const descent =
      Number.isFinite(metrics.actualBoundingBoxDescent) && metrics.actualBoundingBoxDescent > 0
        ? metrics.actualBoundingBoxDescent
        : baseline === 'top'
          ? fontSize
          : baseline === 'middle'
            ? fontSize * 0.5
            : fontSize * 0.2;

    const localX = x - leftOffset;
    const localY = y - ascent;
    const boxWidth = Math.max(metrics.width, leftOffset + rightOffset);
    const boxHeight = Math.max(fontSize, ascent + descent);

    if (opts.background) {
      const padX = opts.paddingX ?? 12;
      const padY = opts.paddingY ?? 6;
      ctx.fillStyle = opts.background;
      ctx.fillRect(localX - padX, localY - padY, boxWidth + padX * 2, boxHeight + padY * 2);
    }

    ctx.fillStyle = opts.color ?? '#f4f7fb';
    ctx.fillText(content, x, y);

    const ctm = ctx.getTransform();
    const screenBox = transformBox(ctm, localX, localY, boxWidth, boxHeight);
    const effectiveFontSize = effectiveFontSizeFromTransform(fontSize, ctm);
    const clipped = Boolean(opts.maxWidth && metrics.width > opts.maxWidth + 1);
    ctx.restore();

    const record = {
      role: opts.role ?? 'text',
      text: content,
      fontSize: effectiveFontSize,
      declaredFontSize: fontSize,
      lineCount: 1,
      lineLengths: [content.length],
      balanced: true,
      clipped,
      ...screenBox,
    };
    recordedBoxes.push(record);
    return record;
  }

  function drawCaptions(ctx, text, opts = {}) {
    const content = String(text ?? '').trim();
    if (!content) return null;
    const maxChars = opts.maxCharsPerLine ?? (resolvedAspect === '9:16' ? 30 : 48);
    const split = splitBalancedCaption(content, maxChars);
    const fontSize = opts.fontSize ?? Math.max(22, Math.round(height * (resolvedAspect === '9:16' ? 0.024 : 0.032)));
    const lineHeight = Math.round(fontSize * 1.28);
    const fontFamily =
      opts.fontFamily ?? '-apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif';
    const fontWeight = opts.fontWeight ?? 600;
    const padX = opts.paddingX ?? Math.round(fontSize * 0.85);
    const padY = opts.paddingY ?? Math.round(fontSize * 0.45);
    const bottomMargin = opts.bottomMargin ?? Math.round(fontSize * 0.65);

    ctx.save();
    ctx.font = buildFontString(fontWeight, fontSize, fontFamily);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';

    const maxTextWidth = Math.max(...split.lines.map(line => ctx.measureText(line).width), 0);
    const boxWidth = Math.min(safe.width, maxTextWidth + padX * 2);
    const boxHeight = split.lineCount * lineHeight + padY * 2;
    const centerX = safe.x + safe.width / 2;
    const boxX = centerX - boxWidth / 2;
    const boxY = safe.y + safe.height - bottomMargin - boxHeight;

    ctx.fillStyle = opts.background ?? 'rgba(8, 12, 24, 0.86)';
    if (typeof ctx.roundRect === 'function') {
      ctx.beginPath();
      ctx.roundRect(boxX, boxY, boxWidth, boxHeight, Math.round(fontSize * 0.4));
      ctx.fill();
    } else {
      ctx.fillRect(boxX, boxY, boxWidth, boxHeight);
    }
    ctx.strokeStyle = opts.borderColor ?? 'rgba(148, 163, 184, 0.35)';
    ctx.lineWidth = 1.5;
    if (typeof ctx.roundRect === 'function') {
      ctx.stroke();
    } else {
      ctx.strokeRect(boxX, boxY, boxWidth, boxHeight);
    }

    ctx.fillStyle = opts.color ?? '#f8fafc';
    for (let i = 0; i < split.lines.length; i++) {
      ctx.fillText(split.lines[i], centerX, boxY + padY + i * lineHeight);
    }

    const ctm = ctx.getTransform();
    const screenBox = transformBox(ctm, boxX, boxY, boxWidth, boxHeight);
    const effectiveFontSize = effectiveFontSizeFromTransform(fontSize, ctm);
    ctx.restore();

    const clipped = maxTextWidth + padX * 2 > safe.width + 1;
    const record = {
      role: 'caption',
      text: content,
      fontSize: effectiveFontSize,
      declaredFontSize: fontSize,
      lineCount: split.lineCount,
      lineLengths: split.lineLengths,
      balanced: split.balanced,
      clipped,
      ...screenBox,
    };
    recordedBoxes.push(record);
    return record;
  }

  function getLayout() {
    return {
      schema: 1,
      width,
      height,
      aspect: resolvedAspect,
      fps,
      duration,
      frame: currentFrame,
      t: currentTime,
      safe,
      items: recordedBoxes.map(item => ({ ...item })),
    };
  }

  async function seekTo(timeSec) {
    currentTime = clamp(Number(timeSec) || 0, 0, duration);
    currentFrame = clamp(Math.round(currentTime * fps), 0, Math.max(0, totalFrames - 1));
    recordedBoxes = [];
    motionCtx.clearRect(0, 0, width, height);
    hudCtx.clearRect(0, 0, width, height);
    await render({
      t: currentTime,
      frame: currentFrame,
      totalFrames,
      progress: duration > 0 ? clamp(currentTime / duration, 0, 1) : 0,
      width,
      height,
      fps,
      duration,
      aspect: resolvedAspect,
      safe,
      rng: createRng(mixSeed(seed, currentFrame)),
      backdropEl,
      motionCtx,
      hudCtx,
      useCamera,
      drawText,
      drawCaptions,
    });
    return getLayout();
  }

  function dispose() {
    recordedBoxes = [];
    root.innerHTML = '';
    if (win.__CODE_FILM_STAGE__ && win.__CODE_FILM_STAGE__.seekTo === seekTo) {
      delete win.__CODE_FILM_STAGE__;
    }
  }

  const controller = {
    schema: 1,
    ready: true,
    width,
    height,
    fps,
    duration,
    aspect: resolvedAspect,
    seed,
    safe,
    seekTo,
    getLayout,
    dispose,
  };
  win.__CODE_FILM_STAGE__ = controller;
  return controller;
}
