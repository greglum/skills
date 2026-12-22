import { createStage, easeInOutCubic, easeOutCubic, lerp, smoothstep } from './stage.mjs';

const params = new URLSearchParams(globalThis.location?.search || '');
const width = Number(params.get('width')) || 1280;
const height = Number(params.get('height')) || 720;
const fps = Number(params.get('fps')) || 30;
const duration = Number(params.get('duration')) || 4.0;
const aspect = params.get('aspect') || (height > width ? '9:16' : '16:9');
const seedParam = params.get('seed');
const seed = seedParam !== null && seedParam !== '' && Number.isFinite(Number(seedParam)) ? Number(seedParam) : 42;

const ACTS = [
  {
    startFrac: 0.0,
    endFrac: 0.34,
    tag: 'ACT 01 / DETERMINISTIC CLOCK',
    headline: 'Every Frame Seeks Purely',
    sub: 'Seeded layout and motion state depend only on time t.',
    caption: 'Deterministic seek repeats every stage frame cleanly.',
    accent: '#38bdf8',
  },
  {
    startFrac: 0.34,
    endFrac: 0.68,
    tag: 'ACT 02 / CTM SAFE-ZONE CHECK',
    headline: 'Transformed Type Verified',
    sub: 'Canvas matrices project corner bounds before encoding.',
    caption: 'CTM box checks catch clipped or colliding overlays.',
    accent: '#a78bfa',
  },
  {
    startFrac: 0.68,
    endFrac: 1.0,
    tag: 'ACT 03 / BT.709 RELEASE LOCK',
    headline: 'Broadcast Range Sealed',
    sub: 'Constant cadence H.264 pairs with faststart verification.',
    caption: 'Verified frames stream directly into BT.709 MP4.',
    accent: '#34d399',
  },
];

function drawPanel(ctx, x, y, w, h, radius, fill, stroke) {
  ctx.save();
  ctx.fillStyle = fill;
  ctx.strokeStyle = stroke;
  ctx.lineWidth = 2;
  ctx.beginPath();
  if (typeof ctx.roundRect === 'function') {
    ctx.roundRect(x, y, w, h, radius);
  } else {
    ctx.rect(x, y, w, h);
  }
  ctx.fill();
  ctx.stroke();
  ctx.restore();
}

const root = document.getElementById('stage');

const stage = createStage({
  root,
  width,
  height,
  fps,
  duration,
  aspect,
  seed,
  render({ progress, safe, aspect: activeAspect, rng, motionCtx, hudCtx, useCamera, drawText, drawCaptions }) {
    const portrait = activeAspect === '9:16' || height > width;
    const act = ACTS.find(item => progress < item.endFrac) || ACTS[ACTS.length - 1];
    const actSpan = Math.max(0.05, act.endFrac - act.startFrac);
    const localProgress = Math.max(0, Math.min(1, (progress - act.startFrac) / actSpan));
    const entryEase = easeOutCubic(Math.min(1, localProgress * 2.4));

    const grad = motionCtx.createLinearGradient(0, 0, width, height);
    grad.addColorStop(0, '#070b17');
    grad.addColorStop(0.55, '#0f172a');
    grad.addColorStop(1, '#09111f');
    motionCtx.fillStyle = grad;
    motionCtx.fillRect(0, 0, width, height);

    const zoom = lerp(0.985, 1.035, easeInOutCubic(progress));
    const panX = Math.sin(progress * Math.PI * 2) * (portrait ? 10 : 18);
    const panY = Math.cos(progress * Math.PI * 2) * 8;
    const restoreCamera = useCamera(motionCtx, { zoom, panX, panY });

    motionCtx.save();
    motionCtx.strokeStyle = 'rgba(56, 189, 248, 0.24)';
    motionCtx.lineWidth = 4;
    const step = portrait ? 92 : 110;
    const scrollX = (progress * step * 8) % step;
    const scrollY = (progress * step * 4) % step;
    for (let gx = -step + scrollX; gx < width + step; gx += step) {
      motionCtx.beginPath();
      motionCtx.moveTo(gx, 0);
      motionCtx.lineTo(gx, height);
      motionCtx.stroke();
    }
    for (let gy = -step + scrollY; gy < height + step; gy += step) {
      motionCtx.beginPath();
      motionCtx.moveTo(0, gy);
      motionCtx.lineTo(width, gy);
      motionCtx.stroke();
    }
    motionCtx.restore();

    const vizX = safe.x + (portrait ? 8 : Math.round(safe.width * 0.46));
    const vizY = portrait ? safe.y + Math.round(safe.height * 0.34) : safe.y + Math.round(safe.height * 0.14);
    const vizW = portrait ? safe.width - 16 : Math.round(safe.width * 0.52);
    const vizH = portrait ? Math.round(safe.height * 0.40) : Math.round(safe.height * 0.62);

    drawPanel(motionCtx, vizX, vizY, vizW, vizH, 20, 'rgba(15, 23, 42, 0.82)', 'rgba(148, 163, 184, 0.32)');

    const beamX = vizX + 16 + ((progress * 3.5) % 1) * (vizW - 64);
    const beamGrad = motionCtx.createLinearGradient(beamX - 24, vizY, beamX + 24, vizY);
    beamGrad.addColorStop(0, 'rgba(56, 189, 248, 0)');
    beamGrad.addColorStop(0.5, 'rgba(248, 250, 252, 0.22)');
    beamGrad.addColorStop(1, 'rgba(56, 189, 248, 0)');
    motionCtx.fillStyle = beamGrad;
    motionCtx.fillRect(beamX - 24, vizY + 12, 48, vizH - 24);

    const nodeCount = 3;
    const nodes = [];
    for (let i = 0; i < nodeCount; i++) {
      const nx = vizX + lerp(vizW * 0.18, vizW * 0.82, i / (nodeCount - 1));
      const ny = vizY + vizH * 0.38 + Math.sin(progress * Math.PI * 10 + i * 1.4) * (vizH * 0.12);
      nodes.push({ x: nx, y: ny });
    }

    motionCtx.save();
    motionCtx.strokeStyle = act.accent;
    motionCtx.lineWidth = 6;
    motionCtx.beginPath();
    motionCtx.moveTo(nodes[0].x, nodes[0].y);
    for (let i = 1; i < nodes.length; i++) {
      motionCtx.lineTo(nodes[i].x, nodes[i].y);
    }
    motionCtx.stroke();

    const packetSeg = (progress * 8) % (nodeCount - 1);
    const segIdx = Math.min(nodeCount - 2, Math.floor(packetSeg));
    const segT = packetSeg - segIdx;
    const px = lerp(nodes[segIdx].x, nodes[segIdx + 1].x, segT);
    const py = lerp(nodes[segIdx].y, nodes[segIdx + 1].y, segT);
    motionCtx.fillStyle = '#f8fafc';
    motionCtx.beginPath();
    motionCtx.arc(px, py, Math.max(10, Math.round(vizW * 0.024)), 0, Math.PI * 2);
    motionCtx.fill();

    for (let i = 0; i < nodes.length; i++) {
      const pulse = 1 + 0.18 * Math.sin(progress * Math.PI * 12 + i);
      const r = Math.max(16, Math.round(vizW * 0.04)) * pulse;
      motionCtx.fillStyle = '#0f172a';
      motionCtx.strokeStyle = act.accent;
      motionCtx.lineWidth = 4;
      motionCtx.beginPath();
      motionCtx.arc(nodes[i].x, nodes[i].y, r, 0, Math.PI * 2);
      motionCtx.fill();
      motionCtx.stroke();
    }

    motionCtx.strokeStyle = '#f8fafc';
    motionCtx.lineWidth = 5;
    motionCtx.beginPath();
    const waveX0 = vizX + vizW * 0.08;
    const waveW = vizW * 0.84;
    const waveY0 = vizY + vizH * 0.58;
    for (let s = 0; s <= 40; s++) {
      const u = s / 40;
      const wx = waveX0 + u * waveW;
      const wy = waveY0 + Math.sin(u * Math.PI * 6 + progress * Math.PI * 16) * (vizH * 0.06);
      if (s === 0) motionCtx.moveTo(wx, wy);
      else motionCtx.lineTo(wx, wy);
    }
    motionCtx.stroke();

    const barCount = 12;
    const barAreaX = vizX + vizW * 0.10;
    const barAreaW = vizW * 0.80;
    const barBaseY = vizY + vizH * 0.90;
    const barStep = barAreaW / barCount;
    for (let b = 0; b < barCount; b++) {
      const jit = 0.2 + rng() * 0.12;
      const amp = (0.3 + 0.65 * (0.5 + 0.5 * Math.sin(progress * Math.PI * 14 + b * 0.9)) + jit * 0.05) * (vizH * 0.20);
      const bh = Math.max(10, amp);
      motionCtx.fillStyle = b % 2 === 0 ? act.accent : '#e2e8f0';
      motionCtx.fillRect(barAreaX + b * barStep + 4, barBaseY - bh, Math.max(8, barStep - 8), bh);
    }
    motionCtx.restore();
    restoreCamera();

    const textColX = safe.x + 12;
    const textColW = portrait ? safe.width - 24 : Math.round(safe.width * 0.42);
    const titleStartY = safe.y + Math.round(safe.height * (portrait ? 0.03 : 0.16));
    const slideOffset = lerp(18, 0, entryEase);

    const tagSize = Math.max(18, Math.round((portrait ? width : height) * 0.022));
    const headSize = Math.max(30, Math.round((portrait ? width : height) * (portrait ? 0.044 : 0.056)));
    const subSize = Math.max(20, Math.round((portrait ? width : height) * 0.028));

    drawText(hudCtx, act.tag, textColX, titleStartY + slideOffset * 0.4, {
      role: 'eyebrow',
      fontSize: tagSize,
      fontWeight: 700,
      fontFamily: '"SF Mono", Menlo, Monaco, monospace',
      color: act.accent,
      maxWidth: textColW,
    });

    const headY = titleStartY + tagSize + 18 + slideOffset;
    drawText(hudCtx, act.headline, textColX, headY, {
      role: 'headline',
      fontSize: headSize,
      fontWeight: 700,
      color: '#f8fafc',
      maxWidth: textColW,
    });

    const subY = headY + headSize + 20 + slideOffset * 0.7;
    drawText(hudCtx, act.sub, textColX, subY, {
      role: 'subhead',
      fontSize: subSize,
      fontWeight: 500,
      color: '#cbd5e1',
      maxWidth: textColW,
    });

    const barW = Math.round((safe.width - 24) * clampProgress(progress));
    hudCtx.save();
    hudCtx.fillStyle = 'rgba(148, 163, 184, 0.22)';
    hudCtx.fillRect(safe.x + 12, safe.y + safe.height - 6, safe.width - 24, 4);
    hudCtx.fillStyle = act.accent;
    hudCtx.fillRect(safe.x + 12, safe.y + safe.height - 6, barW, 4);
    hudCtx.restore();

    const captionYMargin = Math.round(height * 0.022);
    drawCaptions(hudCtx, act.caption, {
      bottomMargin: captionYMargin,
      fontSize: Math.max(20, Math.round((portrait ? width : height) * 0.027)),
      maxCharsPerLine: portrait ? 32 : 48,
    });
  },
});

function clampProgress(value) {
  return smoothstep(0, 1, value);
}

stage.seekTo(0);
