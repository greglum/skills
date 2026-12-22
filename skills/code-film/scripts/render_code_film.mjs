import { spawn, spawnSync } from 'node:child_process';
import { mkdirSync, readdirSync, readFileSync, rmSync, statSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import {
  StageError,
  canonicalDestKey,
  checkOutputDest,
  createLoopbackServer,
  createTempStageDir,
  emitJson,
  errorPayload,
  publishStagedFiles,
  resolveBrowserExecutable,
  snapshotRegularFile,
  validateRegularLocalFile,
  validateTargetInput,
  writeDiagnostic,
} from './stage_io.mjs';

export function parseRenderArgs(argv) {
  const positionals = [];
  const options = {
    width: 1920,
    height: 1080,
    fps: 30,
    duration: 4.0,
    aspect: null,
    seed: 42,
    audio: null,
    webpPreview: null,
    maxWebpBytes: 5_000_000,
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
    else if (arg === '--audio' || arg.startsWith('--audio=')) options.audio = nextVal('--audio');
    else if (arg === '--webp-preview' || arg.startsWith('--webp-preview=')) options.webpPreview = nextVal('--webp-preview');
    else if (arg === '--max-webp-bytes' || arg.startsWith('--max-webp-bytes=')) {
      options.maxWebpBytes = Number(nextVal('--max-webp-bytes'));
    } else if (arg === '--force') options.force = true;
    else if (arg === '--allow-remote') options.allowRemote = true;
    else if (arg === '--swiftshader') options.swiftshader = true;
    else if (arg.startsWith('--')) throw new StageError('INVALID_ARGUMENTS', `Unknown option: ${arg}`);
    else positionals.push(arg);
  }

  const [playwrightPath, targetInput, outMp4] = positionals;
  if (!playwrightPath || !targetInput || !outMp4) {
    throw new StageError(
      'INVALID_ARGUMENTS',
      'Usage: node render_code_film.mjs <playwright/index.mjs> <stage-html-or-url> <out.mp4> [--width 1920] [--height 1080] [--fps 30] [--duration 4.0]',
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
  if (!Number.isInteger(options.maxWebpBytes) || options.maxWebpBytes <= 0) {
    throw new StageError('INVALID_ARGUMENTS', '--max-webp-bytes must be a positive integer');
  }
  if (!options.aspect) options.aspect = options.height > options.width ? '9:16' : '16:9';
  if (!['16:9', '9:16'].includes(options.aspect)) {
    throw new StageError('INVALID_ARGUMENTS', '--aspect must be 16:9 or 9:16');
  }

  return { playwrightPath, targetInput, outMp4, options };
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

export function writePipeChunk(proc, chunk) {
  return new Promise((res, rej) => {
    const stream = proc?.stdin;
    if (!proc || proc.exitCode !== null || proc.killed || !stream || stream.destroyed || stream.writableEnded) {
      rej(new Error('ffmpeg process exited before accepting frame chunk'));
      return;
    }
    let settled = false;
    const finishErr = err => {
      if (settled) return;
      settled = true;
      cleanup();
      rej(err instanceof Error ? err : new Error(String(err)));
    };
    const onDrain = () => {
      if (settled) return;
      settled = true;
      cleanup();
      res();
    };
    const onExit = code => finishErr(new Error(`ffmpeg exited early (code=${code})`));
    const onClose = () => finishErr(new Error('ffmpeg pipe closed before drain'));
    const cleanup = () => {
      stream.removeListener('error', finishErr);
      stream.removeListener('close', onClose);
      stream.removeListener('drain', onDrain);
      proc.removeListener('exit', onExit);
      proc.removeListener('close', onExit);
    };
    stream.once('error', finishErr);
    stream.once('close', onClose);
    proc.once('exit', onExit);
    proc.once('close', onExit);
    if (stream.write(chunk)) {
      if (!settled) {
        settled = true;
        cleanup();
        res();
      }
    } else {
      stream.once('drain', onDrain);
    }
  });
}

function probeAudioInput(audioPath) {
  const probe = spawnSync(
    'ffprobe',
    ['-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=codec_type,codec_name', '-of', 'json', audioPath],
    { encoding: 'utf8', maxBuffer: 4 * 1024 * 1024 },
  );
  if (probe.error || probe.status !== 0) {
    throw new StageError('INVALID_AUDIO_INPUT', `ffprobe could not inspect --audio file: ${probe.stderr || probe.error?.message}`);
  }
  const parsed = JSON.parse(probe.stdout || '{}');
  if (!Array.isArray(parsed.streams) || parsed.streams.length === 0) {
    throw new StageError('INVALID_AUDIO_INPUT', 'Supplied --audio file contains no audio stream');
  }
}

export function verifyAnimatedWebp(webpPath) {
  let buf;
  try {
    buf = readFileSync(webpPath);
  } catch (cause) {
    return { valid: false, reason: `Cannot read WebP artifact: ${cause.message}`, anmfCount: 0, hasAnim: false };
  }
  if (buf.length < 12 || buf.subarray(0, 4).toString('ascii') !== 'RIFF' || buf.subarray(8, 12).toString('ascii') !== 'WEBP') {
    return { valid: false, reason: 'WebP output lacks RIFF WEBP header', anmfCount: 0, hasAnim: false };
  }
  let offset = 12;
  let hasAnim = false;
  let anmfCount = 0;
  while (offset + 8 <= buf.length) {
    const fourcc = buf.subarray(offset, offset + 4).toString('ascii');
    const chunkSize = buf.readUInt32LE(offset + 4);
    const next = offset + 8 + chunkSize + (chunkSize & 1);
    if (next > buf.length) {
      return { valid: false, reason: 'Truncated RIFF chunk in WebP output', anmfCount, hasAnim };
    }
    if (fourcc === 'ANIM') hasAnim = true;
    if (fourcc === 'ANMF') anmfCount += 1;
    offset = next;
  }
  if (!hasAnim || anmfCount < 2) {
    return {
      valid: false,
      reason: `Expected animated WebP with ANIM and >= 2 ANMF frames (hasAnim=${hasAnim}, anmfCount=${anmfCount})`,
      anmfCount,
      hasAnim,
    };
  }
  return { valid: true, reason: null, anmfCount, hasAnim };
}

function verifyVideoContract(mp4Path, expectedWidth, expectedHeight, expectedFps, expectedFrames, expectAudio = false) {
  const probe = spawnSync(
    'ffprobe',
    ['-v', 'error', '-show_streams', '-show_format', '-of', 'json', mp4Path],
    { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 },
  );
  if (probe.error || probe.status !== 0) {
    throw new StageError('FFPROBE_FAILED', `ffprobe failed: ${probe.stderr || probe.error?.message}`);
  }
  const parsed = JSON.parse(probe.stdout || '{}');
  const streams = Array.isArray(parsed.streams) ? parsed.streams : [];
  const vStream = streams.find(s => s.codec_type === 'video');
  if (!vStream) {
    return { findings: [{ severity: 'error', code: 'ENCODE_CONTRACT_FAILED', message: 'Missing video stream' }], stream: null };
  }

  const findings = [];
  if (vStream.codec_name !== 'h264') {
    findings.push({ severity: 'error', code: 'ENCODE_CONTRACT_FAILED', message: `Expected h264, got ${vStream.codec_name}` });
  }
  if (vStream.pix_fmt !== 'yuv420p') {
    findings.push({ severity: 'error', code: 'ENCODE_CONTRACT_FAILED', message: `Expected yuv420p, got ${vStream.pix_fmt}` });
  }
  if (Number(vStream.width) !== expectedWidth || Number(vStream.height) !== expectedHeight) {
    findings.push({
      severity: 'error',
      code: 'ENCODE_CONTRACT_FAILED',
      message: `Expected ${expectedWidth}x${expectedHeight}, got ${vStream.width}x${vStream.height}`,
    });
  }
  if (
    vStream.color_space !== 'bt709' ||
    vStream.color_primaries !== 'bt709' ||
    vStream.color_transfer !== 'bt709' ||
    vStream.color_range !== 'tv'
  ) {
    findings.push({
      severity: 'error',
      code: 'ENCODE_CONTRACT_FAILED',
      message: `Expected BT.709 limited range, got space=${vStream.color_space}, primaries=${vStream.color_primaries}, trc=${vStream.color_transfer}, range=${vStream.color_range}`,
    });
  }
  const [numStr, denStr] = String(vStream.avg_frame_rate || '0/1').split('/');
  const actualFps = Number(denStr) ? Number(numStr) / Number(denStr) : 0;
  if (Math.abs(actualFps - expectedFps) > 0.05) {
    findings.push({
      severity: 'error',
      code: 'ENCODE_CONTRACT_FAILED',
      message: `Expected fps=${expectedFps}, got avg_frame_rate=${vStream.avg_frame_rate}`,
    });
  }
  if (vStream.nb_frames && Number(vStream.nb_frames) !== expectedFrames) {
    findings.push({
      severity: 'error',
      code: 'ENCODE_CONTRACT_FAILED',
      message: `Expected nb_frames=${expectedFrames}, got ${vStream.nb_frames}`,
    });
  }
  if (expectAudio) {
    const aStream = streams.find(s => s.codec_type === 'audio');
    if (!aStream || aStream.codec_name !== 'aac') {
      findings.push({
        severity: 'error',
        code: 'ENCODE_CONTRACT_FAILED',
        message: `Expected AAC audio stream when --audio is provided, got ${aStream ? aStream.codec_name : 'none'}`,
      });
    }
  }
  return { findings, stream: vStream, actualFps: Number(actualFps.toFixed(3)) };
}

function detectWebpEncoder() {
  const enc = spawnSync('ffmpeg', ['-v', 'error', '-encoders'], {
    encoding: 'utf8',
    maxBuffer: 4 * 1024 * 1024,
  });
  if (!enc.error && enc.status === 0) {
    const out = enc.stdout || '';
    if (/^\s*V\S*\s+libwebp_anim\b/m.test(out)) {
      return { kind: 'ffmpeg', codec: 'libwebp_anim' };
    }
    if (/^\s*V\S*\s+libwebp\b/m.test(out)) {
      return { kind: 'ffmpeg', codec: 'libwebp' };
    }
  }
  const img2webp = spawnSync('img2webp', ['-version'], { encoding: 'utf8' });
  if (!img2webp.error && img2webp.status === 0) {
    return { kind: 'img2webp', codec: 'img2webp' };
  }
  return null;
}

function buildThreeActWebp(
  mp4Path,
  webpPath,
  stagedDir,
  durationSec,
  sourceWidth,
  sourceHeight,
  maxWebpBytes,
  webpEncoder,
) {
  const a1End = Math.max(0.2, Math.min(durationSec, durationSec * 0.2)).toFixed(3);
  const a2Start = (durationSec * 0.4).toFixed(3);
  const a2End = Math.min(durationSec, durationSec * 0.6).toFixed(3);
  const a3Start = (durationSec * 0.8).toFixed(3);
  const a3End = durationSec.toFixed(3);
  const portrait = sourceHeight > sourceWidth;

  const presets = [
    { longSide: 640, fps: 12, quality: 72 },
    { longSide: 480, fps: 10, quality: 60 },
    { longSide: 360, fps: 8, quality: 48 },
    { longSide: 280, fps: 6, quality: 38 },
  ];

  for (const preset of presets) {
    const framesDir = join(stagedDir, `webp_frames_${preset.longSide}x${preset.fps}`);
    const scaleExpr = portrait
      ? `scale=-2:${Math.min(sourceHeight, preset.longSide)}:flags=lanczos`
      : `scale=${Math.min(sourceWidth, preset.longSide)}:-2:flags=lanczos`;
    const filterComplex = [
      `[0:v]trim=start=0:end=${a1End},setpts=PTS-STARTPTS[v0]`,
      `[0:v]trim=start=${a2Start}:end=${a2End},setpts=PTS-STARTPTS[v1]`,
      `[0:v]trim=start=${a3Start}:end=${a3End},setpts=PTS-STARTPTS[v2]`,
      `[v0][v1][v2]concat=n=3:v=1:a=0,fps=${preset.fps},${scaleExpr}[out]`,
    ].join(';');

    if (webpEncoder.kind === 'ffmpeg') {
      const res = spawnSync(
        'ffmpeg',
        [
          '-v', 'error', '-nostdin', '-protocol_whitelist', 'file',
          '-i', mp4Path,
          '-filter_complex', filterComplex,
          '-map', '[out]',
          '-vcodec', webpEncoder.codec, '-loop', '0', '-preset', 'default', '-q:v', String(preset.quality),
          '-an', '-y', webpPath,
        ],
        { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 },
      );
      if (res.error || res.status !== 0) {
        throw new StageError('FFMPEG_WEBP_FAILED', `WebP preview encode failed: ${res.stderr || res.error?.message}`);
      }
    } else {
      try {
        rmSync(framesDir, { recursive: true, force: true });
      } catch {}
      mkdirSync(framesDir, { recursive: true });
      const extract = spawnSync(
        'ffmpeg',
        [
          '-v', 'error', '-nostdin', '-protocol_whitelist', 'file',
          '-i', mp4Path,
          '-filter_complex', filterComplex,
          '-map', '[out]',
          '-y', join(framesDir, 'frame_%04d.png'),
        ],
        { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 },
      );
      if (extract.error || extract.status !== 0) {
        throw new StageError('FFMPEG_WEBP_FAILED', `WebP frame extract failed: ${extract.stderr || extract.error?.message}`);
      }
      const framePaths = readdirSync(framesDir)
        .filter(name => name.endsWith('.png'))
        .sort()
        .map(name => join(framesDir, name));
      if (framePaths.length < 2) {
        throw new StageError('FFMPEG_WEBP_FAILED', `WebP frame extract produced fewer than 2 PNG frames (${framePaths.length})`);
      }
      const delayMs = Math.max(10, Math.round(1000 / preset.fps));
      const assemble = spawnSync(
        'img2webp',
        ['-loop', '0', '-d', String(delayMs), '-lossy', '-q', String(preset.quality), ...framePaths, '-o', webpPath],
        { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 },
      );
      if (assemble.error || assemble.status !== 0) {
        throw new StageError('FFMPEG_WEBP_FAILED', `img2webp assembly failed: ${assemble.stderr || assemble.error?.message}`);
      }
    }
    const size = statSync(webpPath).size;
    try {
      rmSync(framesDir, { recursive: true, force: true });
    } catch {}
    if (size < maxWebpBytes) {
      return { ok: true, bytes: size, preset, encoder: webpEncoder.codec };
    }
  }
  return { ok: false, bytes: statSync(webpPath).size, maxWebpBytes, encoder: webpEncoder.codec };
}

export async function runRenderCli(argv = process.argv.slice(2)) {
  let stagedDir = null;
  let webpStageDir = null;
  let server = null;
  let browser = null;
  let activeFfmpeg = null;

  const onSignal = sig => {
    if (activeFfmpeg && activeFfmpeg.exitCode === null) {
      try {
        activeFfmpeg.kill('SIGKILL');
      } catch {}
    }
    if (webpStageDir) {
      try {
        rmSync(webpStageDir, { recursive: true, force: true });
      } catch {}
    }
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
    const { playwrightPath, targetInput, outMp4, options } = parseRenderArgs(argv);
    const executablePath = resolveBrowserExecutable();
    const target = validateTargetInput(targetInput, options.allowRemote);
    const audioInput = options.audio ? validateRegularLocalFile(options.audio, 'audio') : null;
    const outputMp4Path = checkOutputDest(outMp4, options.force, 'file');
    const outputWebpPath = options.webpPreview ? checkOutputDest(options.webpPreview, options.force, 'file') : null;
    if (outputWebpPath && canonicalDestKey(outputMp4Path) === canonicalDestKey(outputWebpPath)) {
      throw new StageError('OVERLAPPING_OUTPUT', 'MP4 and WebP output paths must be distinct');
    }

    const { chromium } = await import(pathToFileURL(resolve(playwrightPath)).href);
    const launchOptions = { headless: true };
    if (executablePath) launchOptions.executablePath = executablePath;
    if (options.swiftshader) launchOptions.args = ['--use-angle=swiftshader'];

    try {
      browser = await chromium.launch(launchOptions);
    } catch (cause) {
      throw new StageError('BROWSER_LAUNCH_FAILED', cause?.message || String(cause));
    }

    for (const tool of ['ffmpeg', 'ffprobe']) {
      const checkTool = spawnSync(tool, ['-version'], { encoding: 'utf8' });
      if (checkTool.error || checkTool.status !== 0) {
        throw new StageError('UNAVAILABLE', `${tool} is required on PATH`);
      }
    }
    let webpEncoder = null;
    if (outputWebpPath) {
      webpEncoder = detectWebpEncoder();
      if (!webpEncoder) {
        throw new StageError(
          'UNAVAILABLE',
          'Animated WebP preview requires ffmpeg with libwebp/libwebp_anim or img2webp on PATH',
        );
      }
    }

    stagedDir = createTempStageDir(outputMp4Path, '.render-code-film-');
    const stagedAudio = audioInput ? snapshotRegularFile(audioInput, join(stagedDir, 'audio_input.bin'), 'audio') : null;
    if (stagedAudio) {
      probeAudioInput(stagedAudio);
    }
    const stagedMp4 = join(stagedDir, 'staged.mp4');
    webpStageDir =
      outputWebpPath && dirname(outputWebpPath) !== dirname(outputMp4Path)
        ? createTempStageDir(outputWebpPath, '.render-code-film-webp-')
        : null;
    const stagedWebp = outputWebpPath ? join(webpStageDir || stagedDir, 'staged.webp') : null;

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
    const ffmpegArgs = [
      '-v', 'error', '-nostdin', '-protocol_whitelist', 'pipe',
      '-f', 'image2pipe', '-vcodec', 'png', '-r', String(options.fps), '-i', 'pipe:0',
    ];
    if (stagedAudio) {
      ffmpegArgs.push('-protocol_whitelist', 'file', '-i', stagedAudio);
    }
    ffmpegArgs.push(
      '-map', '0:v:0',
      '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
      '-r', String(options.fps), '-fps_mode', 'cfr',
      '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
      '-movflags', '+faststart',
    );
    if (stagedAudio) {
      const exactFrameDuration = (totalFrames / options.fps).toFixed(6);
      ffmpegArgs.push(
        '-map', '1:a:0',
        '-af', `apad=whole_dur=${exactFrameDuration}`,
        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
        '-shortest',
      );
    } else {
      ffmpegArgs.push('-an');
    }
    ffmpegArgs.push('-y', stagedMp4);

    const ffmpegProc = spawn('ffmpeg', ffmpegArgs, { stdio: ['pipe', 'ignore', 'pipe'] });
    activeFfmpeg = ffmpegProc;
    const stderrChunks = [];
    ffmpegProc.stderr.on('data', chunk => stderrChunks.push(chunk));
    const closePromise = new Promise(res => ffmpegProc.once('close', code => res(code)));

    try {
      for (let frame = 0; frame < totalFrames; frame++) {
        const tSec = frame / options.fps;
        await page.evaluate(async ts => {
          await window.__CODE_FILM_STAGE__.seekTo(ts);
        }, tSec);
        const pngBuffer = await page.screenshot({ type: 'png' });
        await writePipeChunk(ffmpegProc, pngBuffer);
      }
      ffmpegProc.stdin.end();
    } catch (pipeErr) {
      if (ffmpegProc.stdin && !ffmpegProc.stdin.destroyed) {
        ffmpegProc.stdin.destroy();
      }
      if (ffmpegProc.exitCode === null) {
        try {
          ffmpegProc.kill('SIGKILL');
        } catch {}
      }
      const earlyRc = await Promise.race([
        closePromise,
        new Promise(res => setTimeout(() => res(null), 3000)),
      ]);
      activeFfmpeg = null;
      const errText = Buffer.concat(stderrChunks).toString('utf8').slice(-500);
      const isFfmpegErr = /ffmpeg/i.test(String(pipeErr?.message || ''));
      throw new StageError(
        isFfmpegErr ? 'FFMPEG_FAILED' : 'CAPTURE_FAILED',
        `render failed during frame stream (rc=${earlyRc}): ${errText || pipeErr?.message || String(pipeErr)}`,
      );
    }
    const ffmpegRc = await closePromise;
    activeFfmpeg = null;
    if (ffmpegRc !== 0) {
      const errText = Buffer.concat(stderrChunks).toString('utf8').slice(-500);
      throw new StageError('FFMPEG_FAILED', `ffmpeg exited ${ffmpegRc}: ${errText}`);
    }

    const findings = [];
    for (const msg of pageErrors) findings.push({ severity: 'error', code: 'PAGE_ERROR', message: msg });
    for (const msg of consoleErrors) findings.push({ severity: 'error', code: 'CONSOLE_ERROR', message: msg });
    for (const reqUrl of blockedRequests) {
      findings.push({ severity: 'error', code: 'BLOCKED_NETWORK', message: `Blocked non-local request: ${reqUrl}` });
    }

    const probe = verifyVideoContract(
      stagedMp4,
      options.width,
      options.height,
      options.fps,
      totalFrames,
      Boolean(stagedAudio),
    );
    findings.push(...probe.findings);

    let webpResult = null;
    if (findings.length === 0 && stagedWebp) {
      webpResult = buildThreeActWebp(
        stagedMp4,
        stagedWebp,
        stagedDir,
        options.duration,
        options.width,
        options.height,
        options.maxWebpBytes,
        webpEncoder,
      );
      if (!webpResult.ok) {
        findings.push({
          severity: 'error',
          code: 'WEBP_BUDGET_EXCEEDED',
          message: `3-act WebP (${webpResult.bytes} bytes) meets or exceeds budget ${options.maxWebpBytes} bytes`,
        });
      } else {
        const animCheck = verifyAnimatedWebp(stagedWebp);
        if (!animCheck.valid) {
          findings.push({
            severity: 'error',
            code: 'WEBP_NOT_ANIMATED',
            message: animCheck.reason,
          });
        }
      }
    }

    const mp4Bytes = statSync(stagedMp4).size;
    const metrics = {
      width: options.width,
      height: options.height,
      aspect: options.aspect,
      fps: options.fps,
      duration: options.duration,
      totalFrames,
      mp4Bytes,
      actualFps: probe.actualFps ?? null,
      webpBytes: webpResult?.bytes ?? null,
      webpPreset: webpResult?.preset ?? null,
      webpEncoder: webpResult?.encoder ?? null,
    };

    if (findings.length > 0) {
      return emitJson({ schema: 1, status: 'FAIL', artifacts: [], metrics, findings }, 1);
    }

    const publishEntries = [{ staged: stagedMp4, dest: outputMp4Path }];
    if (outputWebpPath && stagedWebp) {
      publishEntries.push({ staged: stagedWebp, dest: outputWebpPath });
    }
    const artifacts = publishStagedFiles(publishEntries, options.force);

    return emitJson({ schema: 1, status: 'PASS', artifacts, metrics, findings: [] }, 0);
  } catch (err) {
    const code = err instanceof StageError ? err.reasonCode : 'RENDER_FAILED';
    const message = err?.message || String(err);
    writeDiagnostic(message);
    return emitJson(errorPayload(code, message), 2);
  } finally {
    process.removeListener('SIGINT', onSignal);
    process.removeListener('SIGTERM', onSignal);
    if (browser) await browser.close().catch(() => {});
    if (server) await server.close().catch(() => {});
    if (webpStageDir) {
      try {
        rmSync(webpStageDir, { recursive: true, force: true });
      } catch (cleanupErr) {
        writeDiagnostic(`Warning: failed to remove WebP staging directory ${webpStageDir}: ${cleanupErr.message}`);
      }
    }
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
  const code = await runRenderCli();
  process.exit(code);
}
