import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const SCRIPTS = path.dirname(fileURLToPath(import.meta.url));
const RENDER_LOOP = path.join(SCRIPTS, "render_loop.mjs");
const TEMPLATE_HTML = path.resolve(SCRIPTS, "../assets/loop-template.html");

function runFfmpeg(args) {
  const res = spawnSync("ffmpeg", ["-v", "error", "-y", ...args], { encoding: "utf8" });
  assert.equal(res.status, 0, res.stderr || "ffmpeg failed");
}

function runQa(filePath, extra = []) {
  return spawnSync("node", [RENDER_LOOP, "--qa", filePath, ...extra], { encoding: "utf8" });
}

function hasMediaTools() {
  const ff = spawnSync("ffmpeg", ["-version"], { encoding: "utf8" });
  const fp = spawnSync("ffprobe", ["-version"], { encoding: "utf8" });
  return ff.status === 0 && fp.status === 0;
}

test("render_loop rejects Chrome channel", () => {
  const chromeRes = spawnSync(
    "node",
    [RENDER_LOOP, TEMPLATE_HTML, "--check", "--channel", "chrome"],
    { encoding: "utf8" },
  );
  assert.notEqual(chromeRes.status, 0);
  assert.match(chromeRes.stderr, /577651758|Refusing --channel chrome/i);
});

test("render_loop catches untagged color, duplicate seam frames, and seam jumps", (t) => {
  if (!hasMediaTools()) {
    if (process.env.REQUIRE_FFMPEG === "1") {
      assert.fail("ffmpeg and ffprobe are required");
    }
    t.skip("ffmpeg and ffprobe not on PATH");
    return;
  }

  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "render-loop-test-"));
  try {
    const clean = path.join(tmp, "clean_bt709.mp4");
    const untagged = path.join(tmp, "untagged.mp4");
    const duplicateEnd = path.join(tmp, "dup.mp4");
    const seamJump = path.join(tmp, "jump.mp4");

    runFfmpeg([
      "-f", "lavfi", "-i", "color=c=gray:size=160x90:rate=24:duration=1",
      "-vf", "geq=lum='128+100*sin(2*PI*(X/160-T))':cb=128:cr=128,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv",
      "-c:v", "libx264", "-pix_fmt", "yuv420p",
      "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
      clean,
    ]);
    const cleanRes = runQa(clean);
    assert.equal(cleanRes.status, 0, cleanRes.stdout + cleanRes.stderr);
    assert.match(cleanRes.stdout, /-> ok/);

    runFfmpeg([
      "-f", "lavfi", "-i", "color=c=gray:size=160x90:rate=24:duration=1",
      "-vf", "geq=lum='128+100*sin(2*PI*(X/160-T))':cb=128:cr=128",
      "-c:v", "libx264", "-pix_fmt", "yuv420p",
      untagged,
    ]);
    const untaggedRes = runQa(untagged);
    assert.notEqual(untaggedRes.status, 0);
    assert.match(untaggedRes.stdout, /UNTAGGED COLOR/);

    runFfmpeg([
      "-f", "lavfi", "-i", "color=c=gray:size=160x90:rate=24:duration=1",
      "-vf", "geq=lum='128+100*sin(2*PI*(X/160-mod(N\\,23)/23))':cb=128:cr=128,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv",
      "-c:v", "libx264", "-pix_fmt", "yuv420p",
      "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
      duplicateEnd,
    ]);
    const dupRes = runQa(duplicateEnd);
    assert.notEqual(dupRes.status, 0);
    assert.match(dupRes.stdout, /DUPLICATE FRAME/);

    runFfmpeg([
      "-f", "lavfi", "-i", "color=c=gray:size=160x90:rate=24:duration=1",
      "-vf", "geq=lum='128+100*sin(2*PI*(X/160-0.35*T))':cb=128:cr=128,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv",
      "-c:v", "libx264", "-pix_fmt", "yuv420p",
      "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
      seamJump,
    ]);
    const jumpRes = runQa(seamJump);
    assert.notEqual(jumpRes.status, 0);
    assert.match(jumpRes.stdout, /CHECK SEAM/);

    const ignoredRes = runQa(seamJump, ["--ignore-seam"]);
    assert.equal(ignoredRes.status, 0, ignoredRes.stdout + ignoredRes.stderr);
    assert.match(ignoredRes.stdout, /seam jump ignored/);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});
