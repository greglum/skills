import assert from 'node:assert/strict';
import {
  chmodSync,
  existsSync,
  lstatSync,
  mkdirSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  rmdirSync,
  rmSync,
  unlinkSync,
  utimesSync,
  writeFileSync,
} from 'node:fs';
import { spawn } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import test from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { getPublishLockPath, publishStagedDir, publishStagedFiles, withPublishLocks } from './stage_io.mjs';

const SCRIPT_DIR = fileURLToPath(new URL('.', import.meta.url));
const STAGE_IO_URL = pathToFileURL(resolve(SCRIPT_DIR, 'stage_io.mjs')).href;

function runPublishModuleChild(scriptBody, extraEnv = null) {
  return new Promise((res, rej) => {
    const child = spawn(process.execPath, ['--input-type=module', '-e', scriptBody], {
      env: extraEnv ? { ...process.env, ...extraEnv } : process.env,
      stdio: ['ignore', 'pipe', 'pipe'],
    });
    const out = [];
    const err = [];
    child.stdout.on('data', c => out.push(c));
    child.stderr.on('data', c => err.push(c));
    child.on('error', rej);
    child.on('close', code => {
      res({
        code,
        stdout: Buffer.concat(out).toString('utf8'),
        stderr: Buffer.concat(err).toString('utf8'),
      });
    });
  });
}

async function waitForFile(filePath, timeoutMs = 4000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    if (existsSync(filePath)) return;
    await new Promise(r => setTimeout(r, 20));
  }
  throw new Error(`Timed out waiting for marker file: ${filePath}`);
}

function makeHookedChildScript(hooks, actionBody) {
  return `
    import { createRequire, registerHooks } from 'node:module';
    const realFs = createRequire(import.meta.url)('node:fs');
    const sleepView = new Int32Array(new SharedArrayBuffer(4));
    globalThis.__realFs = realFs;
    globalThis.__hooks = {
      mkdirSync(orig, args) { ${hooks.mkdir || 'return orig(...args);'} },
      renameSync(orig, args) { ${hooks.rename || 'return orig(...args);'} },
      linkSync(orig, args) { ${hooks.link || 'return orig(...args);'} },
    };
    const skip = new Set(['default', 'mkdirSync', 'renameSync', 'linkSync']);
    const reexports = Object.keys(realFs)
      .filter(k => /^[a-zA-Z_$][a-zA-Z0-9_$]*$/.test(k) && !skip.has(k))
      .map(k => 'export const ' + k + ' = globalThis.__realFs.' + k + ';')
      .join('\\n');
    registerHooks({
      load(url, context, nextLoad) {
        if (url === 'node:fs') {
          return {
            format: 'module',
            shortCircuit: true,
            source:
              reexports +
              '\\nexport const mkdirSync = (...a) => globalThis.__hooks.mkdirSync(globalThis.__realFs.mkdirSync, a);' +
              '\\nexport const renameSync = (...a) => globalThis.__hooks.renameSync(globalThis.__realFs.renameSync, a);' +
              '\\nexport const linkSync = (...a) => globalThis.__hooks.linkSync(globalThis.__realFs.linkSync, a);' +
              '\\nexport default globalThis.__realFs;\\n',
          };
        }
        return nextLoad(url, context);
      },
    });
    const { publishStagedDir } = await import(${JSON.stringify(STAGE_IO_URL)});
    ${actionBody}
  `;
}

test('concurrent-writer rollback preserves foreign files and retains backups without clobbering', () => {
  const dir = mkdtempSync(join(tmpdir(), 'code-film-race-'));
  try {
    const fullDir = join(dir, 'full');
    mkdirSync(fullDir);
    const fullDestA = join(fullDir, 'a.mp4');
    const fullDestB = join(fullDir, 'b.webp');
    const fullStagedA = join(fullDir, 'staged-a.mp4');
    const fullStagedB = join(fullDir, 'staged-b.webp');
    writeFileSync(fullDestA, 'OLD_A');
    writeFileSync(fullDestB, 'OLD_B');
    writeFileSync(fullStagedA, 'WRITER_A_1');
    writeFileSync(fullStagedB, 'WRITER_A_2');

    let fullTriggered = false;
    const fullEntries = [
      {
        dest: fullDestA,
        get staged() {
          if (!fullTriggered) {
            fullTriggered = true;
            writeFileSync(fullDestA, 'WRITER_B_A');
            writeFileSync(fullDestB, 'WRITER_B_B');
          }
          return fullStagedA;
        },
      },
      { staged: fullStagedB, dest: fullDestB },
    ];
    assert.throws(
      () => publishStagedFiles(fullEntries, true),
      err => err?.reasonCode === 'OUTPUT_EXISTS' && /retained backups/.test(err.message),
    );
    assert.equal(readFileSync(fullDestA, 'utf8'), 'WRITER_B_A');
    assert.equal(readFileSync(fullDestB, 'utf8'), 'WRITER_B_B');
    const fullBaksA = readdirSync(fullDir).filter(name => name.startsWith('a.mp4.bak-'));
    const fullBaksB = readdirSync(fullDir).filter(name => name.startsWith('b.webp.bak-'));
    assert.equal(fullBaksA.length, 1);
    assert.equal(fullBaksB.length, 1);
    assert.equal(readFileSync(join(fullDir, fullBaksA[0]), 'utf8'), 'OLD_A');
    assert.equal(readFileSync(join(fullDir, fullBaksB[0]), 'utf8'), 'OLD_B');

    const partialDir = join(dir, 'partial');
    mkdirSync(partialDir);
    const partDestA = join(partialDir, 'a.mp4');
    const partDestB = join(partialDir, 'b.webp');
    const partStagedA = join(partialDir, 'staged-a.mp4');
    const partStagedB = join(partialDir, 'staged-b.webp');
    writeFileSync(partDestA, 'OLD_A');
    writeFileSync(partDestB, 'OLD_B');
    writeFileSync(partStagedA, 'WRITER_A_1');
    writeFileSync(partStagedB, 'WRITER_A_2');

    let partialTriggered = false;
    const partialEntries = [
      { staged: partStagedA, dest: partDestA },
      {
        dest: partDestB,
        get staged() {
          if (!partialTriggered) {
            partialTriggered = true;
            writeFileSync(partDestB, 'WRITER_B_B');
          }
          return partStagedB;
        },
      },
    ];
    assert.throws(
      () => publishStagedFiles(partialEntries, true),
      err => err?.reasonCode === 'OUTPUT_EXISTS' && /retained backups/.test(err.message),
    );
    assert.equal(readFileSync(partDestA, 'utf8'), 'OLD_A');
    assert.equal(readFileSync(partDestB, 'utf8'), 'WRITER_B_B');
    assert.equal(readdirSync(partialDir).filter(name => name.startsWith('a.mp4.bak-')).length, 0);
    const partBaksB = readdirSync(partialDir).filter(name => name.startsWith('b.webp.bak-'));
    assert.equal(partBaksB.length, 1);
    assert.equal(readFileSync(join(partialDir, partBaksB[0]), 'utf8'), 'OLD_B');

    const unsafeDest = join(dir, 'unsafe-dest');
    const unsafeStaged = join(dir, 'unsafe-staged');
    mkdirSync(unsafeDest);
    mkdirSync(unsafeStaged);
    writeFileSync(join(unsafeDest, 'notes.txt'), 'KEEP_UNSAFE_NOTES');
    writeFileSync(join(unsafeStaged, 'report.json'), JSON.stringify({ schema: 1, metrics: {} }));
    assert.throws(
      () => publishStagedDir(unsafeStaged, unsafeDest, true),
      err => err?.reasonCode === 'UNSAFE_FORCE_DIR' && err.message.includes(unsafeDest) && !err.message.includes('.bak-'),
    );
    assert.equal(readFileSync(join(unsafeDest, 'notes.txt'), 'utf8'), 'KEEP_UNSAFE_NOTES');
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test('publish locks serialize cooperating processes across rollback, reap stale locks, and preserve empty dirs', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'code-film-locks-'));
  let busyLockDir = null;
  try {
    const noForceDir = join(dir, 'no-force');
    mkdirSync(noForceDir);
    const nfDestA = join(noForceDir, 'a.mp4');
    const nfDestB = join(noForceDir, 'b.webp');
    const nfStagedA = join(noForceDir, 'staged-a.mp4');
    const nfStagedB = join(noForceDir, 'staged-b.webp');
    const nfBStagedA = join(noForceDir, 'b-staged-a.mp4');
    const nfMarker = join(noForceDir, 'ready.flag');
    writeFileSync(nfDestB, 'OLD_B');
    writeFileSync(nfStagedA, 'WRITER_A_1');
    writeFileSync(nfStagedB, 'WRITER_A_2');
    writeFileSync(nfBStagedA, 'WRITER_B_1');

    const nfChildAPromise = runPublishModuleChild(`
      import { writeFileSync } from 'node:fs';
      import { publishStagedFiles } from ${JSON.stringify(STAGE_IO_URL)};
      const sleepView = new Int32Array(new SharedArrayBuffer(4));
      const entries = [
        { staged: ${JSON.stringify(nfStagedA)}, dest: ${JSON.stringify(nfDestA)} },
        {
          dest: ${JSON.stringify(nfDestB)},
          get staged() {
            if (!globalThis.__nfDone) {
              globalThis.__nfDone = true;
              writeFileSync(${JSON.stringify(nfMarker)}, 'ready');
              Atomics.wait(sleepView, 0, 0, 250);
            }
            return ${JSON.stringify(nfStagedB)};
          },
        },
      ];
      try {
        publishStagedFiles(entries, false);
        process.exit(0);
      } catch (err) {
        process.stdout.write(err?.reasonCode || 'UNKNOWN');
        process.exit(1);
      }
    `);
    await waitForFile(nfMarker);
    const nfChildBPromise = runPublishModuleChild(`
      import { publishStagedFiles } from ${JSON.stringify(STAGE_IO_URL)};
      publishStagedFiles([{ staged: ${JSON.stringify(nfBStagedA)}, dest: ${JSON.stringify(nfDestA)} }], true);
    `);
    const [nfResA, nfResB] = await Promise.all([nfChildAPromise, nfChildBPromise]);
    assert.equal(nfResA.code, 1);
    assert.equal(nfResA.stdout, 'OUTPUT_EXISTS');
    assert.equal(nfResB.code, 0, nfResB.stderr);
    assert.equal(readFileSync(nfDestA, 'utf8'), 'WRITER_B_1');
    assert.equal(readFileSync(nfDestB, 'utf8'), 'OLD_B');
    assert.equal(
      readdirSync(noForceDir).some(n => n.startsWith('.code-film-publish.') || n.includes('.bak-')),
      false,
    );

    const forceDir = join(dir, 'force');
    mkdirSync(forceDir);
    const fDestA = join(forceDir, 'a.mp4');
    const fDestB = join(forceDir, 'b.webp');
    const fStagedA = join(forceDir, 'staged-a.mp4');
    const fMissingB = join(forceDir, 'missing-b.webp');
    const fBStagedA = join(forceDir, 'b-staged-a.mp4');
    const fMarker = join(forceDir, 'ready.flag');
    writeFileSync(fDestA, 'OLD_A');
    writeFileSync(fDestB, 'OLD_B');
    writeFileSync(fStagedA, 'WRITER_A_1');
    writeFileSync(fBStagedA, 'WRITER_B_1');

    const fChildAPromise = runPublishModuleChild(`
      import { writeFileSync } from 'node:fs';
      import { publishStagedFiles } from ${JSON.stringify(STAGE_IO_URL)};
      const sleepView = new Int32Array(new SharedArrayBuffer(4));
      const entries = [
        { staged: ${JSON.stringify(fStagedA)}, dest: ${JSON.stringify(fDestA)} },
        {
          dest: ${JSON.stringify(fDestB)},
          get staged() {
            if (!globalThis.__fDone) {
              globalThis.__fDone = true;
              writeFileSync(${JSON.stringify(fMarker)}, 'ready');
              Atomics.wait(sleepView, 0, 0, 250);
            }
            return ${JSON.stringify(fMissingB)};
          },
        },
      ];
      try {
        publishStagedFiles(entries, true);
        process.exit(0);
      } catch (err) {
        process.stdout.write(err?.reasonCode || 'UNKNOWN');
        process.exit(1);
      }
    `);
    await waitForFile(fMarker);
    const fChildBPromise = runPublishModuleChild(`
      import { publishStagedFiles } from ${JSON.stringify(STAGE_IO_URL)};
      publishStagedFiles([{ staged: ${JSON.stringify(fBStagedA)}, dest: ${JSON.stringify(fDestA)} }], true);
    `);
    const [fResA, fResB] = await Promise.all([fChildAPromise, fChildBPromise]);
    assert.equal(fResA.code, 1);
    assert.equal(fResA.stdout, 'PUBLISH_FAILED');
    assert.equal(fResB.code, 0, fResB.stderr);
    assert.equal(readFileSync(fDestA, 'utf8'), 'WRITER_B_1');
    assert.equal(readFileSync(fDestB, 'utf8'), 'OLD_B');
    assert.equal(
      readdirSync(forceDir).some(n => n.startsWith('.code-film-publish.') || n.includes('.bak-')),
      false,
    );

    const staleDir = join(dir, 'stale');
    mkdirSync(staleDir);
    const staleLockDir = getPublishLockPath(staleDir);
    mkdirSync(staleLockDir, 0o700);
    writeFileSync(join(staleLockDir, 'owner-999999999-1-dead01.json'), JSON.stringify({ pid: 999999999, createdAt: 1 }), { flag: 'wx', mode: 0o600 });
    const staleStaged = join(staleDir, 's.mp4');
    const staleDest = join(staleDir, 'd.mp4');
    writeFileSync(staleStaged, 'OK_AFTER_REAP');
    publishStagedFiles([{ staged: staleStaged, dest: staleDest }], false);
    assert.equal(readFileSync(staleDest, 'utf8'), 'OK_AFTER_REAP');
    assert.equal(existsSync(staleLockDir), false);

    const busyDir = join(dir, 'busy');
    mkdirSync(busyDir);
    busyLockDir = getPublishLockPath(busyDir);
    mkdirSync(busyLockDir, 0o700);
    const busyOwner = join(busyLockDir, `owner-${process.pid}-1-cafe01.json`);
    writeFileSync(busyOwner, JSON.stringify({ pid: process.pid, createdAt: Date.now() }), { flag: 'wx', mode: 0o600 });
    assert.throws(
      () => withPublishLocks([join(busyDir, 'out.mp4')], () => {}, 60),
      err => err?.reasonCode === 'OUTPUT_LOCKED',
    );
    assert.equal(existsSync(busyLockDir), true);
    assert.equal(existsSync(busyOwner), true);

    const pausedDir = join(dir, 'paused-reaper');
    mkdirSync(pausedDir);
    const pausedLockDir = getPublishLockPath(pausedDir);
    mkdirSync(pausedLockDir, 0o700);
    const staleOwner = join(pausedLockDir, 'owner-999999999-1-dead02.json');
    writeFileSync(staleOwner, JSON.stringify({ pid: 999999999, createdAt: 1 }), { flag: 'wx', mode: 0o600 });
    withPublishLocks([join(pausedDir, 'out.mp4')], () => {
      assert.throws(() => unlinkSync(staleOwner), err => err?.code === 'ENOENT');
      assert.throws(() => rmdirSync(pausedLockDir), err => err?.code === 'ENOTEMPTY' || err?.code === 'EEXIST');
      const liveEntries = readdirSync(pausedLockDir);
      assert.equal(liveEntries.length, 1);
      assert.match(liveEntries[0], /^owner-/);
      assert.throws(
        () => withPublishLocks([join(pausedDir, 'out.mp4')], () => {}, 40),
        err => err?.reasonCode === 'OUTPUT_LOCKED',
      );
    });
    assert.equal(existsSync(pausedLockDir), false);

    const emptyParent = join(dir, 'empty-dir-case');
    mkdirSync(emptyParent);
    const emptyDest = join(emptyParent, 'out-dir');
    mkdirSync(emptyDest);
    const emptyIno = lstatSync(emptyDest).ino;
    const stagedEmpty = join(emptyParent, 'staged-dir');
    mkdirSync(stagedEmpty);
    writeFileSync(join(stagedEmpty, 'report.json'), JSON.stringify({ schema: 1, metrics: {} }));
    assert.throws(
      () => publishStagedDir(stagedEmpty, emptyDest, false),
      err => err?.reasonCode === 'OUTPUT_EXISTS',
    );
    assert.equal(lstatSync(emptyDest).ino, emptyIno);

    const rbParent = join(dir, 'dir-rollback');
    mkdirSync(rbParent);
    const rbDest = join(rbParent, 'report-dir');
    mkdirSync(rbDest);
    writeFileSync(join(rbDest, 'report.json'), JSON.stringify({ schema: 1, metrics: { ok: true } }));
    writeFileSync(join(rbDest, 'frame_start.png'), 'ORIG_FRAME');
    assert.throws(
      () => publishStagedDir(join(rbParent, 'missing-staged'), rbDest, true),
      err => err?.code === 'ENOENT',
    );
    assert.equal(readFileSync(join(rbDest, 'frame_start.png'), 'utf8'), 'ORIG_FRAME');
    assert.equal(
      readdirSync(rbParent).some(n => n.startsWith('.code-film-publish.') || n.includes('.bak-')),
      false,
    );
  } finally {
    if (busyLockDir) rmSync(busyLockDir, { recursive: true, force: true });
    rmSync(dir, { recursive: true, force: true });
  }
});

test('forced publishStagedDir serializes with inner file publishers and unreadable locks preserve ownership', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'code-film-guard-'));
  let ownerPathToRestore = null;
  let unreadableLockDir = null;
  try {
    const mixedParent = join(dir, 'mixed-dir-file');
    mkdirSync(mixedParent);
    const targetDir = join(mixedParent, 'report-out');
    mkdirSync(targetDir);
    const existingMp4 = join(targetDir, 'film.mp4');
    writeFileSync(existingMp4, 'OLD_MP4');
    writeFileSync(join(targetDir, 'report.json'), JSON.stringify({ schema: 1, metrics: {} }));

    const stagedReportDir = join(mixedParent, 'staged-report');
    mkdirSync(stagedReportDir);
    writeFileSync(join(stagedReportDir, 'report.json'), JSON.stringify({ schema: 1, metrics: { updated: true } }));

    assert.throws(
      () => publishStagedDir(stagedReportDir, targetDir, true),
      err => err?.reasonCode === 'UNSAFE_FORCE_DIR',
    );
    assert.equal(readFileSync(existingMp4, 'utf8'), 'OLD_MP4');

    const stagedMp4 = join(mixedParent, 'staged.mp4');
    const missingWebp = join(mixedParent, 'missing.webp');
    const marker = join(mixedParent, 'ready.flag');
    writeFileSync(stagedMp4, 'NEW_MP4');

    const childAPromise = runPublishModuleChild(`
      import { writeFileSync } from 'node:fs';
      import { publishStagedFiles } from ${JSON.stringify(STAGE_IO_URL)};
      const sleepView = new Int32Array(new SharedArrayBuffer(4));
      const entries = [
        { staged: ${JSON.stringify(stagedMp4)}, dest: ${JSON.stringify(existingMp4)} },
        {
          dest: ${JSON.stringify(join(targetDir, 'b.webp'))},
          get staged() {
            if (!globalThis.__dDone) {
              globalThis.__dDone = true;
              writeFileSync(${JSON.stringify(marker)}, 'ready');
              Atomics.wait(sleepView, 0, 0, 250);
            }
            return ${JSON.stringify(missingWebp)};
          },
        },
      ];
      try {
        publishStagedFiles(entries, true);
        process.exit(0);
      } catch (err) {
        process.stdout.write(err?.reasonCode || 'UNKNOWN');
        process.exit(1);
      }
    `);
    await waitForFile(marker);
    const childBPromise = runPublishModuleChild(`
      import { publishStagedDir } from ${JSON.stringify(STAGE_IO_URL)};
      try {
        publishStagedDir(${JSON.stringify(stagedReportDir)}, ${JSON.stringify(targetDir)}, true);
        process.exit(0);
      } catch (err) {
        process.stdout.write(err?.reasonCode || 'UNKNOWN');
        process.exit(1);
      }
    `);
    const [resA, resB] = await Promise.all([childAPromise, childBPromise]);
    assert.equal(resA.code, 1);
    assert.equal(resA.stdout, 'PUBLISH_FAILED');
    assert.equal(resB.code, 1);
    assert.equal(resB.stdout, 'UNSAFE_FORCE_DIR');
    assert.equal(readFileSync(existingMp4, 'utf8'), 'OLD_MP4');
    assert.equal(
      readdirSync(targetDir).some(n => n.startsWith('.code-film-publish.') || n.includes('.bak-')),
      false,
    );
    assert.equal(
      readdirSync(mixedParent).some(n => n.startsWith('.code-film-publish.') || n.includes('.bak-')),
      false,
    );

    const unreadableDir = join(dir, 'unreadable');
    mkdirSync(unreadableDir);
    unreadableLockDir = getPublishLockPath(unreadableDir);
    mkdirSync(unreadableLockDir, 0o700);
    const ownerPath = join(unreadableLockDir, 'owner-999999999-1-beef01.json');
    writeFileSync(ownerPath, JSON.stringify({ pid: 999999999, createdAt: 1 }), { flag: 'wx', mode: 0o600 });
    chmodSync(ownerPath, 0o000);
    ownerPathToRestore = ownerPath;
    utimesSync(ownerPath, new Date(1000), new Date(1000));
    assert.throws(
      () => withPublishLocks([join(unreadableDir, 'out.mp4')], () => {}, 60),
      err => err?.reasonCode === 'OUTPUT_LOCKED',
    );
    assert.equal(existsSync(ownerPath), true);
  } finally {
    if (ownerPathToRestore) {
      try {
        chmodSync(ownerPathToRestore, 0o600);
      } catch {}
    }
    if (unreadableLockDir) rmSync(unreadableLockDir, { recursive: true, force: true });
    rmSync(dir, { recursive: true, force: true });
  }
});

test('external locks hold across dir recreation and rollback in reverse concurrency ordering', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'code-film-rev-'));
  try {
    const rev1Parent = join(dir, 'rev1');
    mkdirSync(rev1Parent);
    const rev1Target = join(rev1Parent, 'report-out');
    mkdirSync(rev1Target);
    writeFileSync(join(rev1Target, 'report.json'), JSON.stringify({ schema: 1, metrics: { v: 1 } }));
    const rev1Staged = join(rev1Parent, 'staged-v2');
    mkdirSync(rev1Staged);
    writeFileSync(join(rev1Staged, 'report.json'), JSON.stringify({ schema: 1, metrics: { v: 2 } }));
    const rev1BReport = join(rev1Parent, 'b-report.json');
    writeFileSync(rev1BReport, JSON.stringify({ schema: 1, metrics: { v: 99 } }));
    const rev1Marker = join(rev1Parent, 'ready.flag');

    const r1APromise = runPublishModuleChild(
      makeHookedChildScript(
        {
          mkdir: `const r = orig(...args); if (!globalThis.__hit && args[0] === ${JSON.stringify(rev1Target)}) { globalThis.__hit = true; realFs.writeFileSync(${JSON.stringify(rev1Marker)}, 'ready'); Atomics.wait(sleepView, 0, 0, 250); } return r;`,
        },
        `publishStagedDir(${JSON.stringify(rev1Staged)}, ${JSON.stringify(rev1Target)}, true); process.exit(0);`,
      ),
    );
    await waitForFile(rev1Marker);
    const r1BPromise = runPublishModuleChild(`
      import { publishStagedFiles } from ${JSON.stringify(STAGE_IO_URL)};
      try { publishStagedFiles([{ staged: ${JSON.stringify(rev1BReport)}, dest: ${JSON.stringify(join(rev1Target, 'report.json'))} }], false); process.exit(0); }
      catch (err) { process.stdout.write(err?.reasonCode || 'UNKNOWN'); process.exit(1); }
    `);
    const [r1A, r1B] = await Promise.all([r1APromise, r1BPromise]);
    assert.equal(r1A.code, 0, r1A.stderr);
    assert.equal(r1B.code, 1);
    assert.equal(r1B.stdout, 'OUTPUT_EXISTS');
    assert.equal(JSON.parse(readFileSync(join(rev1Target, 'report.json'), 'utf8')).metrics.v, 2);
    assert.equal(existsSync(getPublishLockPath(rev1Target)), false);

    const rev2Parent = join(dir, 'rev2');
    mkdirSync(rev2Parent);
    const rev2Target = join(rev2Parent, 'report-out');
    mkdirSync(rev2Target);
    writeFileSync(join(rev2Target, 'report.json'), JSON.stringify({ schema: 1, metrics: { v: 1 } }));
    const rev2Staged = join(rev2Parent, 'staged-v2');
    mkdirSync(rev2Staged);
    writeFileSync(join(rev2Staged, 'report.json'), JSON.stringify({ schema: 1, metrics: { v: 2 } }));
    const rev2BMp4 = join(rev2Parent, 'b-film.mp4');
    writeFileSync(rev2BMp4, 'WRITER_B_MP4');
    const rev2Marker = join(rev2Parent, 'ready.flag');

    const r2APromise = runPublishModuleChild(
      makeHookedChildScript(
        {
          rename: `const r = orig(...args); if (!globalThis.__inj && args[0] === ${JSON.stringify(rev2Target)} && String(args[1]).startsWith(${JSON.stringify(rev2Target + '.bak-')})) { globalThis.__inj = true; realFs.writeFileSync(args[1] + '/film.mp4', 'OLD_LATE_MP4'); } return r;`,
          mkdir: `const r = orig(...args); if (!globalThis.__rbHit && args[0] === ${JSON.stringify(rev2Target)}) { globalThis.__rbHit = true; realFs.writeFileSync(${JSON.stringify(rev2Marker)}, 'ready'); Atomics.wait(sleepView, 0, 0, 250); } return r;`,
        },
        `try { publishStagedDir(${JSON.stringify(rev2Staged)}, ${JSON.stringify(rev2Target)}, true); process.exit(0); } catch (err) { process.stdout.write(err?.reasonCode || 'UNKNOWN'); process.exit(1); }`,
      ),
    );
    await waitForFile(rev2Marker);
    const r2BPromise = runPublishModuleChild(`
      import { publishStagedFiles } from ${JSON.stringify(STAGE_IO_URL)};
      publishStagedFiles([{ staged: ${JSON.stringify(rev2BMp4)}, dest: ${JSON.stringify(join(rev2Target, 'film.mp4'))} }], true);
    `);
    const [r2A, r2B] = await Promise.all([r2APromise, r2BPromise]);
    assert.equal(r2A.code, 1);
    assert.equal(r2A.stdout, 'UNSAFE_FORCE_DIR');
    assert.equal(r2B.code, 0, r2B.stderr);
    assert.equal(readFileSync(join(rev2Target, 'film.mp4'), 'utf8'), 'WRITER_B_MP4');
    assert.equal(JSON.parse(readFileSync(join(rev2Target, 'report.json'), 'utf8')).metrics.v, 1);
    assert.equal(readdirSync(rev2Parent).some(n => n.includes('.bak-')), false);
    assert.equal(existsSync(getPublishLockPath(rev2Target)), false);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test('delete-protected rollback cleanup preserves original evidence and distinct TMPDIRs serialize', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'code-film-v8-'));
  const dpParent = join(dir, 'del-protect-a');
  try {
    mkdirSync(dpParent);
    const dpDest = join(dpParent, 'report-dir');
    mkdirSync(dpDest);
    writeFileSync(join(dpDest, 'report.json'), JSON.stringify({ schema: 1, metrics: { v: 1 } }));
    writeFileSync(join(dpDest, 'frame_start.png'), 'ORIG_FRAME');

    const dpResA = await runPublishModuleChild(
      makeHookedChildScript(
        {
          rename: `const r = orig(...args); if (args[0] === ${JSON.stringify(dpDest)} && String(args[1]).startsWith(${JSON.stringify(dpDest + '.bak-')})) { realFs.chmodSync(args[1], 0o500); } return r;`,
        },
        `try { publishStagedDir(${JSON.stringify(join(dpParent, 'missing-staged'))}, ${JSON.stringify(dpDest)}, true); process.exit(0); } catch (err) { process.stdout.write(err?.code || err?.reasonCode || 'ERR'); process.exit(1); }`,
      ),
    );
    assert.equal(dpResA.code, 1);
    assert.equal(dpResA.stdout, 'ENOENT');
    assert.equal(readFileSync(join(dpDest, 'frame_start.png'), 'utf8'), 'ORIG_FRAME');
    assert.equal(JSON.parse(readFileSync(join(dpDest, 'report.json'), 'utf8')).metrics.v, 1);

    const dp2Parent = join(dir, 'del-protect-b');
    mkdirSync(dp2Parent);
    const dp2Dest = join(dp2Parent, 'report-dir');
    mkdirSync(dp2Dest);
    writeFileSync(join(dp2Dest, 'report.json'), JSON.stringify({ schema: 1, metrics: { v: 1 } }));
    writeFileSync(join(dp2Dest, 'frame_start.png'), 'ORIG_FRAME');

    const dpResB = await runPublishModuleChild(
      makeHookedChildScript(
        {
          link: `if (String(args[1]).startsWith(${JSON.stringify(dp2Dest + '/')})) { globalThis.__destLinks = (globalThis.__destLinks || 0) + 1; if (globalThis.__destLinks === 2) { const e = new Error('Simulated EPERM'); e.code = 'EPERM'; throw e; } } return orig(...args);`,
        },
        `try { publishStagedDir(${JSON.stringify(join(dp2Parent, 'missing-staged'))}, ${JSON.stringify(dp2Dest)}, true); process.exit(0); } catch (err) { process.stdout.write(err?.reasonCode || err?.code || 'ERR'); process.exit(1); }`,
      ),
    );
    assert.equal(dpResB.code, 1);
    assert.equal(dpResB.stdout, 'PUBLISH_FAILED');
    assert.equal(existsSync(dp2Dest), false);
    const bakName = readdirSync(dp2Parent).find(n => n.startsWith('report-dir.bak-'));
    assert.ok(bakName);
    assert.equal(readFileSync(join(dp2Parent, bakName, 'frame_start.png'), 'utf8'), 'ORIG_FRAME');
    assert.equal(JSON.parse(readFileSync(join(dp2Parent, bakName, 'report.json'), 'utf8')).metrics.v, 1);

    const tmpA = join(dir, 'tmpA');
    const tmpB = join(dir, 'tmpB');
    mkdirSync(tmpA);
    mkdirSync(tmpB);
    const diffParent = join(dir, 'diff-tmpdir');
    mkdirSync(diffParent);
    const diffTarget = join(diffParent, 'report-out');
    mkdirSync(diffTarget);
    writeFileSync(join(diffTarget, 'report.json'), JSON.stringify({ schema: 1, metrics: { v: 1 } }));
    const diffStaged = join(diffParent, 'staged-v2');
    mkdirSync(diffStaged);
    writeFileSync(join(diffStaged, 'report.json'), JSON.stringify({ schema: 1, metrics: { v: 2 } }));
    const diffBReport = join(diffParent, 'b-report.json');
    writeFileSync(diffBReport, JSON.stringify({ schema: 1, metrics: { v: 99 } }));
    const diffMarker = join(diffParent, 'ready.flag');

    const dtAPromise = runPublishModuleChild(
      makeHookedChildScript(
        {
          mkdir: `const r = orig(...args); if (!globalThis.__hit && args[0] === ${JSON.stringify(diffTarget)}) { globalThis.__hit = true; realFs.writeFileSync(${JSON.stringify(diffMarker)}, 'ready'); Atomics.wait(sleepView, 0, 0, 250); } return r;`,
        },
        `publishStagedDir(${JSON.stringify(diffStaged)}, ${JSON.stringify(diffTarget)}, true); process.exit(0);`,
      ),
      { TMPDIR: tmpA },
    );
    await waitForFile(diffMarker);
    const dtBPromise = runPublishModuleChild(
      `
        import { publishStagedFiles } from ${JSON.stringify(STAGE_IO_URL)};
        try { publishStagedFiles([{ staged: ${JSON.stringify(diffBReport)}, dest: ${JSON.stringify(join(diffTarget, 'report.json'))} }], false); process.exit(0); }
        catch (err) { process.stdout.write(err?.reasonCode || 'UNKNOWN'); process.exit(1); }
      `,
      { TMPDIR: tmpB },
    );
    const [dtA, dtB] = await Promise.all([dtAPromise, dtBPromise]);
    assert.equal(dtA.code, 0, dtA.stderr);
    assert.equal(dtB.code, 1);
    assert.equal(dtB.stdout, 'OUTPUT_EXISTS');
    assert.equal(JSON.parse(readFileSync(join(diffTarget, 'report.json'), 'utf8')).metrics.v, 2);
    assert.equal(existsSync(getPublishLockPath(diffTarget)), false);
  } finally {
    if (existsSync(dpParent)) {
      for (const name of readdirSync(dpParent)) {
        if (name.includes('.bak-')) {
          try {
            chmodSync(join(dpParent, name), 0o700);
          } catch {}
        }
      }
    }
    rmSync(dir, { recursive: true, force: true });
  }
});
