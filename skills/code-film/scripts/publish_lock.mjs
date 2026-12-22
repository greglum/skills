import { createHash, randomBytes } from 'node:crypto';
import {
  closeSync,
  constants,
  fstatSync,
  linkSync,
  lstatSync,
  mkdirSync,
  openSync,
  readdirSync,
  readSync,
  realpathSync,
  rmdirSync,
  unlinkSync,
  writeSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, dirname, join, resolve } from 'node:path';

const SLEEP_VIEW = new Int32Array(new SharedArrayBuffer(4));
const OWNER_FILE_RE = /^owner-[0-9]+-[0-9]+-[0-9a-f]+\.json$/;

export class StageError extends Error {
  constructor(reasonCode, message) {
    super(message);
    this.reasonCode = reasonCode;
  }
}

function resolveExistingPrefix(absPath) {
  let cur = resolve(absPath);
  const tail = [];
  while (true) {
    try {
      const real = realpathSync(cur);
      return tail.length > 0 ? join(real, ...tail.reverse()) : real;
    } catch {
      const parent = dirname(cur);
      if (parent === cur) {
        return absPath;
      }
      tail.push(basename(cur));
      cur = parent;
    }
  }
}

function canonicalDirKey(dirPath) {
  const canonical = resolveExistingPrefix(resolve(dirPath));
  return process.platform === 'darwin' || process.platform === 'win32'
    ? canonical.normalize('NFC').toLowerCase()
    : canonical;
}

function ensureLockRoot() {
  const uid = typeof process.getuid === 'function' ? process.getuid() : 'default';
  const baseDir = process.platform === 'win32' ? process.env.ProgramData || tmpdir() : '/tmp';
  const root = join(realpathSync(baseDir), `code-film-publish-locks-${uid}`);
  try {
    mkdirSync(root, { mode: 0o700, recursive: false });
  } catch (err) {
    if (err?.code !== 'EEXIST') {
      throw new StageError('PUBLISH_FAILED', `Cannot create publication lock root ${root}: ${err.message}`);
    }
  }
  const st = lstatSync(root);
  if (st.isSymbolicLink() || !st.isDirectory()) {
    throw new StageError('UNSAFE_OUTPUT', `Refusing non-directory publication lock root: ${root}`);
  }
  if (typeof process.getuid === 'function') {
    if (st.uid !== process.getuid()) {
      throw new StageError('UNSAFE_OUTPUT', `Refusing publication lock root owned by another user: ${root}`);
    }
    if ((st.mode & 0o077) !== 0) {
      throw new StageError('UNSAFE_OUTPUT', `Refusing overly permissive publication lock root: ${root}`);
    }
  }
  return root;
}

export function getPublishLockPath(dirPath) {
  return join(ensureLockRoot(), `${createHash('sha256').update(canonicalDirKey(dirPath)).digest('hex')}.lock`);
}

function isPidAlive(pid) {
  if (!Number.isInteger(pid) || pid <= 0) return false;
  try {
    process.kill(pid, 0);
    return true;
  } catch (err) {
    return err?.code !== 'ESRCH';
  }
}

function readLockMeta(lockPath) {
  let fd = -1;
  try {
    fd = openSync(lockPath, constants.O_RDONLY | (constants.O_NOFOLLOW || 0) | (constants.O_NONBLOCK || 0));
    const st = fstatSync(fd);
    if (!st.isFile() || st.size <= 0 || st.size > 4096) return { status: 'invalid' };
    const buf = Buffer.allocUnsafe(st.size);
    let offset = 0;
    while (offset < st.size) {
      const n = readSync(fd, buf, offset, st.size - offset, null);
      if (n === 0) break;
      offset += n;
    }
    if (offset !== st.size) return { status: 'unreadable' };
    try {
      const parsed = JSON.parse(buf.subarray(0, offset).toString('utf8'));
      return parsed && typeof parsed === 'object' ? { status: 'ok', meta: parsed } : { status: 'invalid' };
    } catch {
      return { status: 'invalid' };
    }
  } catch (err) {
    if (err?.code === 'ENOENT') return { status: 'missing' };
    return { status: 'unreadable', code: err?.code || 'READ_ERROR' };
  } finally {
    if (fd >= 0) {
      try {
        closeSync(fd);
      } catch {}
    }
  }
}

function cleanupStaleLockDir(lockDir) {
  let st;
  try {
    st = lstatSync(lockDir);
  } catch (cause) {
    if (cause?.code === 'ENOENT') return true;
    throw new StageError('PUBLISH_FAILED', `Cannot inspect publication lock directory ${lockDir}: ${cause.message}`);
  }
  if (st.isSymbolicLink() || !st.isDirectory()) {
    throw new StageError('UNSAFE_OUTPUT', `Refusing non-directory publication lock path: ${lockDir}`);
  }

  let entries;
  try {
    entries = readdirSync(lockDir);
  } catch (cause) {
    if (cause?.code === 'ENOENT') return true;
    throw new StageError('PUBLISH_FAILED', `Cannot read publication lock directory ${lockDir}: ${cause.message}`);
  }

  if (entries.length === 0) {
    if (Date.now() - st.mtimeMs > 500) {
      try {
        rmdirSync(lockDir);
        return true;
      } catch {
        return false;
      }
    }
    return false;
  }

  let unlinkedAny = false;
  for (const name of entries) {
    const entryPath = join(lockDir, name);
    if (!OWNER_FILE_RE.test(name)) {
      throw new StageError('UNSAFE_OUTPUT', `Unexpected file inside publication lock directory: ${entryPath}`);
    }
    let est;
    try {
      est = lstatSync(entryPath);
    } catch (cause) {
      if (cause?.code === 'ENOENT') continue;
      throw new StageError('PUBLISH_FAILED', `Cannot inspect lock owner file ${entryPath}: ${cause.message}`);
    }
    if (est.isSymbolicLink() || !est.isFile()) {
      throw new StageError('UNSAFE_OUTPUT', `Refusing non-regular lock owner file: ${entryPath}`);
    }
    const readResult = readLockMeta(entryPath);
    if (readResult.status === 'ok') {
      const { meta } = readResult;
      if (Number.isInteger(meta.pid) && meta.pid > 0 && meta.pid !== process.pid && !isPidAlive(meta.pid)) {
        try {
          unlinkSync(entryPath);
          unlinkedAny = true;
        } catch {}
      }
    }
  }
  if (!unlinkedAny) return false;

  let remainingEntries;
  try {
    remainingEntries = readdirSync(lockDir);
  } catch (cause) {
    if (cause?.code === 'ENOENT') return true;
    return false;
  }
  if (remainingEntries.length === 0) {
    try {
      rmdirSync(lockDir);
      return true;
    } catch {
      return false;
    }
  }
  return false;
}

function acquireDirLock(root, dirKey, deadline) {
  const lockDir = join(root, `${createHash('sha256').update(dirKey).digest('hex')}.lock`);
  const tmpPath = join(root, `.tmp-${process.pid}-${Date.now()}-${randomBytes(6).toString('hex')}`);
  let fd = -1;
  let tmpStat;
  try {
    fd = openSync(
      tmpPath,
      constants.O_CREAT | constants.O_EXCL | constants.O_WRONLY | (constants.O_NOFOLLOW || 0),
      0o600,
    );
    const payload = Buffer.from(JSON.stringify({ pid: process.pid, createdAt: Date.now() }), 'utf8');
    let offset = 0;
    while (offset < payload.length) {
      offset += writeSync(fd, payload, offset, payload.length - offset);
    }
    tmpStat = fstatSync(fd);
    closeSync(fd);
    fd = -1;
  } catch (err) {
    if (fd >= 0) {
      try {
        closeSync(fd);
      } catch {}
    }
    try {
      unlinkSync(tmpPath);
    } catch {}
    throw new StageError('PUBLISH_FAILED', `Cannot initialize publication lock for ${dirKey}: ${err.message}`);
  }

  try {
    let firstAttempt = true;
    while (true) {
      if (!firstAttempt && Date.now() > deadline) {
        throw new StageError('OUTPUT_LOCKED', `Timed out waiting for concurrent publication lock in ${dirKey}`);
      }
      firstAttempt = false;
      let createdDir = false;
      try {
        mkdirSync(lockDir, 0o700);
        createdDir = true;
      } catch (err) {
        if (err?.code === 'EEXIST') {
          if (cleanupStaleLockDir(lockDir)) {
            continue;
          }
        } else {
          throw new StageError('PUBLISH_FAILED', `Cannot acquire publication lock for ${dirKey}: ${err.message}`);
        }
      }

      if (createdDir) {
        const ownerName = `owner-${process.pid}-${Date.now()}-${randomBytes(6).toString('hex')}.json`;
        const ownerPath = join(lockDir, ownerName);
        let linked = true;
        try {
          linkSync(tmpPath, ownerPath);
        } catch (err) {
          if (err?.code === 'ENOENT') {
            linked = false;
          } else {
            throw new StageError('PUBLISH_FAILED', `Cannot acquire publication lock owner file for ${dirKey}: ${err.message}`);
          }
        }
        if (!linked) continue;

        let entries;
        try {
          entries = readdirSync(lockDir);
        } catch (err) {
          if (err?.code === 'ENOENT') continue;
          throw new StageError('PUBLISH_FAILED', `Cannot inspect publication lock directory for ${dirKey}: ${err.message}`);
        }
        if (entries.length === 1 && entries[0] === ownerName) {
          return { lockDir, ownerPath, dev: tmpStat.dev, ino: tmpStat.ino };
        }
        try {
          const cur = lstatSync(ownerPath);
          if (cur.dev === tmpStat.dev && cur.ino === tmpStat.ino) {
            unlinkSync(ownerPath);
          }
        } catch {}
        try {
          rmdirSync(lockDir);
        } catch {}
      }

      const remaining = deadline - Date.now();
      if (remaining <= 0) {
        throw new StageError('OUTPUT_LOCKED', `Timed out waiting for concurrent publication lock in ${dirKey}`);
      }
      Atomics.wait(SLEEP_VIEW, 0, 0, Math.min(10, remaining));
    }
  } finally {
    try {
      unlinkSync(tmpPath);
    } catch {}
  }
}

export function withPublishLocks(destPaths, fn, timeoutMs = 2000) {
  const lockKeys = [...new Set(destPaths.map(p => canonicalDirKey(dirname(resolve(p)))))].sort();
  if (lockKeys.length === 0) return fn();
  const root = ensureLockRoot();
  const deadline = Date.now() + timeoutMs;
  const acquired = [];
  try {
    for (const key of lockKeys) {
      acquired.push(acquireDirLock(root, key, deadline));
    }
    return fn();
  } finally {
    for (let i = acquired.length - 1; i >= 0; i--) {
      const { lockDir, ownerPath, dev, ino } = acquired[i];
      try {
        const cur = lstatSync(ownerPath);
        if (cur.dev === dev && cur.ino === ino) {
          unlinkSync(ownerPath);
        }
      } catch {}
      try {
        rmdirSync(lockDir);
      } catch {}
    }
  }
}
