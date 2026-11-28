#!/usr/bin/env node
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import http from "node:http";
import { spawn, spawnSync } from "node:child_process";
import { createRequire } from "node:module";

const USAGE = `Usage:
  node render_loop.mjs <loop.html> --out <loop.mp4> [options]
  node render_loop.mjs <loop.html> --check [options]
  node render_loop.mjs <loop.html> --stills <dir> --at 0,3,6,9
  node render_loop.mjs --qa <file.mp4> [more.mp4 ...]

Options:
  --width <px>       output width (default 1920)
  --height <px>      output height (default 1080)
  --fps <n>          frames per second (default 24)
  --samples <n>      motion-blur sub-frames per frame (default 8; 1 = no blur)
  --shutter <0-1>    shutter fraction of one frame (default 0.5)
  --ss <n>           supersampling factor (default 2)
  --seconds <s>      duration to render (default: page LOOP)
  --crf <n>          x264 CRF quality (default 16)
  --params <query>   extra query params for loop.html
  --executable <p>   Chromium or chrome-headless-shell path
  --ignore-seam      allow an explicit cut at the loop boundary
  --force            overwrite existing output files`;

const BOOL = new Set(["check", "ignore-seam", "force", "help", "qa"]);
function parseArgs(argv) {
  const o = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "-h" || a === "--help") o.help = true;
    else if (a.startsWith("--") && BOOL.has(a.slice(2))) o[a.slice(2)] = true;
    else if (a.startsWith("--")) {
      if (i + 1 >= argv.length) die(`${a} needs a value`, 2);
      o[a.slice(2)] = argv[++i];
    } else o._.push(a);
  }
  return o;
}

function die(msg, code = 1) {
  console.error(msg);
  process.exit(code);
}

const opt = parseArgs(process.argv.slice(2));
if (opt.help || !opt._.length) {
  console.log(USAGE);
  process.exit(opt.help ? 0 : 2);
}

if (opt.channel && opt.channel.toLowerCase().includes("chrome")) {
  die("Refusing --channel chrome on macOS (keychain issue 577651758); use Chromium or chrome-headless-shell.", 2);
}
if (opt.executable && /google chrome\.app|google-chrome/i.test(opt.executable)) {
  die("Refusing installed Google Chrome executable (keychain issue 577651758); use Chromium or chrome-headless-shell.", 2);
}

const num = (v, d) => (v === undefined ? d : Number(v));
const FPS = num(opt.fps, 24);
const SAMPLES = Math.max(1, Math.round(num(opt.samples, 8)));
const SHUTTER = num(opt.shutter, 0.5);
const SS = Math.max(1, Math.round(num(opt.ss, 2)));
const W = num(opt.width, 1920);
const H = num(opt.height, 1080);
const CRF = num(opt.crf, 16);
for (const [k, v] of Object.entries({ FPS, W, H, SHUTTER, SAMPLES, SS })) {
  if (!Number.isFinite(v) || v <= 0) die(`bad value for ${k}`, 2);
}
if (!Number.isFinite(CRF) || CRF < 0) die("bad value for CRF", 2);

for (const tool of ["ffmpeg", "ffprobe"]) {
  if (spawnSync(tool, ["-version"]).status !== 0) die(`${tool} was not found on PATH.`, 2);
}

function probe(file) {
  const r = spawnSync(
    "ffprobe",
    [
      "-v", "error",
      "-select_streams", "v:0",
      "-count_frames",
      "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames,pix_fmt,color_range,color_space,color_primaries,color_transfer:format=duration,bit_rate",
      "-of", "json",
      file,
    ],
    { encoding: "utf8" },
  );
  if (r.status !== 0) die(`ffprobe failed on ${file}: ${r.stderr}`, 2);
  const j = JSON.parse(r.stdout);
  return { s: j.streams[0], f: j.format };
}

function grayFrames(file, w, h, idx) {
  const gw = Math.min(320, Math.max(64, w));
  const gh = Math.max(2, Math.round((gw * h) / w / 2) * 2);
  const sel = idx.map((i) => `eq(n\\,${i})`).join("+");
  const r = spawnSync(
    "ffmpeg",
    ["-v", "error", "-i", file, "-vf", `select=${sel},scale=${gw}:${gh}`, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
    { maxBuffer: 1 << 28 },
  );
  if (r.status !== 0) die(`ffmpeg decode failed on ${file}: ${r.stderr}`, 2);
  const size = gw * gh;
  const out = {};
  idx.forEach((i, k) => (out[i] = r.stdout.subarray(k * size, (k + 1) * size)));
  return out;
}

const meanDiff = (a, b) => {
  let s = 0;
  for (let i = 0; i < a.length; i++) s += Math.abs(a[i] - b[i]);
  return s / a.length;
};

function qa(file) {
  const { s, f } = probe(file);
  const n = Number(s.nb_read_frames);
  if (!(n >= 12)) die(`${file}: too few frames to check (${n})`, 1);
  const ring = [];
  for (let i = -6; i <= 5; i++) ring.push((i + n) % n);
  const fr = grayFrames(file, s.width, s.height, [...new Set(ring)].sort((a, b) => a - b));
  const steps = ring.slice(0, -1).map((a, k) => meanDiff(fr[a], fr[ring[k + 1]]));
  const seamPair = [steps[5], steps[6]];
  const around = [...steps.slice(0, 5), ...steps.slice(7)];
  const ref = Math.max(...around, 0.3);
  const jump = Math.max(...seamPair) / ref > 2;
  const sorted = [...around].sort((a, b) => a - b);
  const typical = sorted[Math.floor(sorted.length / 2)];
  const dup = typical > 1 && steps[5] < 0.2 * typical;
  const tags = [s.color_space, s.color_primaries, s.color_transfer];
  const tagged = tags.every((v) => v === "bt709");
  const ignored = jump && Boolean(opt["ignore-seam"]);
  const verdict =
    jump && !ignored ? "CHECK SEAM"
      : dup ? "DUPLICATE FRAME"
      : !tagged ? "UNTAGGED COLOR"
      : ignored ? "ok (seam jump ignored)"
      : "ok";
  console.log(
    `${path.basename(file)}: ${s.width}x${s.height} ${s.r_frame_rate} fps, ${n} frames, ` +
    `${Number(f.duration).toFixed(2)}s, ${s.pix_fmt} ${tags.map((v) => v || "?").join("/")}/${s.color_range || "?"}; ` +
    `seam ${seamPair.map((v) => v.toFixed(2)).join(", ")} vs ${ref.toFixed(2)} -> ${verdict}`,
  );
  return verdict.startsWith("ok");
}

if (opt.qa) {
  let all = true;
  for (const file of opt._) all = qa(path.resolve(file)) && all;
  process.exit(all ? 0 : 1);
}

function loadPlaywright() {
  for (const base of [path.join(process.cwd(), "noop.js"), import.meta.url]) {
    try {
      return createRequire(base)("playwright");
    } catch {
      continue;
    }
  }
  die("Playwright module not found. Install playwright (never use --channel chrome on macOS).", 2);
}

function findSafeExecutable(explicit) {
  const candidates = explicit ? [explicit] : [
    process.env.CHROME_PATH,
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
  ];
  for (const c of candidates) {
    if (!c) continue;
    if (/google chrome\.app|google-chrome/i.test(c)) {
      die(`Refusing Google Chrome binary ${c} (issue 577651758).`, 2);
    }
    if (fs.existsSync(c)) return c;
  }
  return undefined;
}

const MIME = {
  ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css",
  ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
  ".webp": "image/webp", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".ttf": "font/ttf",
};

function serve(root) {
  const server = http.createServer((req, res) => {
    const url = new URL(req.url, "http://localhost");
    if (url.pathname === "/favicon.ico") { res.writeHead(204); return res.end(); }
    const file = path.resolve(root, "." + decodeURIComponent(url.pathname));
    if (!file.startsWith(root + path.sep) && file !== root) { res.writeHead(403); return res.end(); }
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(404); return res.end("not found"); }
      res.writeHead(200, { "content-type": MIME[path.extname(file).toLowerCase()] || "application/octet-stream" });
      res.end(data);
    });
  });
  return new Promise((ok) => server.listen(0, "127.0.0.1", () => ok(server)));
}

const input = path.resolve(opt._[0]);
if (!fs.existsSync(input)) die(`No such file: ${input}`, 2);
if (!opt.check && !opt.stills && !opt.out) die("Pass --out <file.mp4>, --check, or --stills <dir>.", 2);
const outFile = opt.out ? path.resolve(opt.out) : null;
if (outFile === input) die("--out must not overwrite input HTML.", 2);
if (outFile && fs.existsSync(outFile) && !opt.force) die(`Refusing to overwrite ${outFile} (pass --force).`, 1);

const { chromium } = loadPlaywright();
const executablePath = findSafeExecutable(opt.executable);
const server = await serve(path.dirname(input));
const base = `http://127.0.0.1:${server.address().port}/${encodeURIComponent(path.basename(input))}`;
const extra = opt.params ? "&" + opt.params.replace(/^[?&]/, "") : "";
const browser = await chromium
  .launch({ headless: true, ...(executablePath ? { executablePath } : {}) })
  .catch((e) => {
    server.close();
    die(`Chromium failed to start: ${String(e.message).split("\n")[0]}`, 2);
  });

const errors = [];
async function openPage(w, h, ss) {
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(`${base}?render=1&w=${w}&h=${h}&ss=${ss}${extra}`);
  await page.waitForFunction(() => window.__ready === true || window.__error, null, { timeout: 60000 });
  const err = await page.evaluate(() => window.__error);
  if (err) throw new Error(err);
  return page;
}

async function checkPage() {
  const page = await openPage(320, Math.max(2, Math.round((320 * H) / W)), 1);
  const r = await page.evaluate((fps) => {
    const loop = window.__info.loop, dt = 1 / fps;
    const c = document.getElementById("out");
    const x = c.getContext("2d", { willReadFrequently: true });
    const grab = (t) => { window.__frame(t, fps, 1); return x.getImageData(0, 0, c.width, c.height).data; };
    const diff = (a, b) => {
      let s = 0;
      for (let i = 0; i < a.length; i += 4) s += Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]);
      return s / (a.length / 4);
    };
    const t1 = loop * 0.137;
    const first = grab(t1);
    grab(loop * 0.71);
    const determinism = diff(first, grab(t1));
    let closes = null;
    try {
      window.__frame(loop, fps, 1, 0.5, false);
      closes = diff(x.getImageData(0, 0, c.width, c.height).data, grab(0));
    } catch { closes = null; }
    const steps = [];
    for (let i = 0; i < 12; i++) {
      const t = (loop * (i + 0.5)) / 12;
      steps.push(diff(grab(t), grab(t + dt)));
    }
    const before = diff(grab(loop - 2 * dt), grab(loop - dt));
    const seam = diff(grab(loop - dt), grab(0));
    const after = diff(grab(0), grab(dt));
    let cycle = 0;
    for (let b = 0.5; b < loop - 1e-9; b += 0.5) cycle = Math.max(cycle, diff(grab(b - dt), grab(b)));
    return { loop, determinism, closes, motion: Math.max(...steps), before, seam, after, cycle };
  }, FPS);
  await page.close();
  const closesOk = r.closes === null || r.closes < 0.5;
  const stepOk = r.seam / Math.max(r.before, r.after, r.cycle, 0.5) < 2;
  const seamOk = closesOk && stepOk;
  console.log(
    `checks: loop ${r.loop}s; determinism=${r.determinism === 0 ? "ok" : "FAIL"}; closes=${r.closes?.toFixed(2) ?? "n/a"}; ` +
    `seam=${r.seam.toFixed(2)} -> ${r.determinism !== 0 ? "NOT DETERMINISTIC" : seamOk ? "PASS" : "SEAM JUMP"}`,
  );
  return { ...r, pass: r.determinism === 0 && (seamOk || Boolean(opt["ignore-seam"])) };
}

async function shoot(page, t, file) {
  await page.evaluate(([tt, fps, s, sh]) => window.__frame(tt, fps, s, sh), [t, FPS, SAMPLES, SHUTTER]);
  return page.locator("#out").screenshot(file ? { path: file } : { type: "png" });
}

let exitCode = 0;
try {
  const checks = await checkPage();
  if (!checks.pass) exitCode = 1;

  if (opt.stills) {
    const dir = path.resolve(opt.stills);
    fs.mkdirSync(dir, { recursive: true });
    const times = String(opt.at || "0,3,6,9").split(",").map(Number).filter(Number.isFinite);
    const page = await openPage(W, H, SS);
    for (const t of times) {
      const file = path.join(dir, `still-${t.toFixed(2)}s.png`);
      if (fs.existsSync(file) && !opt.force) { console.error(`Refusing to overwrite ${file}`); exitCode = 1; continue; }
      await shoot(page, t, file);
    }
    await page.close();
  }

  if (outFile && exitCode === 0) {
    fs.mkdirSync(path.dirname(outFile), { recursive: true });
    const seconds = num(opt.seconds, checks.loop);
    const totalFrames = Math.round(seconds * FPS);
    const page = await openPage(W, H, SS);
    const ff = spawn(
      "ffmpeg",
      [
        "-v", "error", "-y",
        "-f", "image2pipe", "-framerate", String(FPS), "-i", "-",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv",
        "-c:v", "libx264", "-preset", "slow", "-crf", String(CRF),
        "-profile:v", "high", "-tune", "animation",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-movflags", "+faststart", outFile,
      ],
      { stdio: ["pipe", "inherit", "inherit"] },
    );
    const done = new Promise((res, rej) => ff.on("close", (code) => (code === 0 ? res() : rej(new Error(`ffmpeg exited ${code}`)))));
    for (let i = 0; i < totalFrames; i++) {
      const buf = await shoot(page, i / FPS);
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    }
    ff.stdin.end();
    await done;
    await page.close();
    if (Math.abs(seconds - checks.loop) < 1e-6 && !qa(outFile)) exitCode = 1;
  }
} catch (e) {
  console.error(String(e && e.message ? e.message : e));
  exitCode = 1;
} finally {
  if (errors.length) console.log("page errors:\n" + [...new Set(errors)].join("\n"));
  await browser.close();
  server.close();
}
process.exit(exitCode);
