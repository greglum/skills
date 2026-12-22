import {
  chmodSync,
  closeSync,
  constants,
  fstatSync,
  openSync,
  linkSync,
  lstatSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  realpathSync,
  renameSync,
  rmdirSync,
  rmSync,
  statSync,
  unlinkSync,
} from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { StageError, getPublishLockPath, withPublishLocks } from './publish_lock.mjs';

export { StageError, getPublishLockPath, withPublishLocks } from './publish_lock.mjs';

const CODE_FILM_REPORT_FILES = new Set(['report.json', 'frame_start.png', 'frame_mid.png', 'frame_end.png']);

export function canonicalDestKey(destPath) {
  const abs = resolve(destPath);
  let parentReal;
  try {
    parentReal = realpathSync(dirname(abs));
  } catch {
    parentReal = dirname(abs);
  }
  const canonical = join(parentReal, basename(abs));
  return process.platform === 'darwin' || process.platform === 'win32'
    ? canonical.normalize('NFC').toLowerCase()
    : canonical;
}

export function assertSafeForceDir(absDir, displayPath = absDir) {
  let dirEntries;
  try {
    dirEntries = readdirSync(absDir);
  } catch (cause) {
    throw new StageError('UNSAFE_FORCE_DIR', `Cannot inspect destination directory ${displayPath}: ${cause.message}`);
  }
  if (dirEntries.length === 0) return;

  let reportStat;
  for (const name of dirEntries) {
    if (!CODE_FILM_REPORT_FILES.has(name)) {
      throw new StageError(
        'UNSAFE_FORCE_DIR',
        `Refusing --force replacement of directory containing non-report entry ${name} (only code-film report.json artifacts allowed): ${displayPath}`,
      );
    }
    let entryStat;
    try {
      entryStat = lstatSync(join(absDir, name));
    } catch {
      throw new StageError(
        'UNSAFE_FORCE_DIR',
        `Cannot inspect directory entry ${name} alongside report.json: ${displayPath}`,
      );
    }
    if (entryStat.isSymbolicLink() || !entryStat.isFile()) {
      throw new StageError(
        'UNSAFE_FORCE_DIR',
        `Refusing --force directory replacement with non-file report entry ${name} alongside report.json: ${displayPath}`,
      );
    }
    if (name === 'report.json') reportStat = entryStat;
  }

  if (!reportStat) {
    throw new StageError(
      'UNSAFE_FORCE_DIR',
      `Refusing --force replacement of non-empty directory without a prior code-film report.json: ${displayPath}`,
    );
  }
  let parsed;
  let fd;
  try {
    fd = openSync(join(absDir, 'report.json'), constants.O_RDONLY | (constants.O_NOFOLLOW || 0) | (constants.O_NONBLOCK || 0));
    const opened = fstatSync(fd);
    if (!opened.isFile() || opened.dev !== reportStat.dev || opened.ino !== reportStat.ino) {
      throw new StageError('UNSAFE_FORCE_DIR', `Report changed during inspection: ${displayPath}`);
    }
    parsed = JSON.parse(readFileSync(fd, 'utf8'));
  } catch (cause) {
    if (cause instanceof StageError) throw cause;
    throw new StageError('UNSAFE_FORCE_DIR', `Refusing --force directory replacement with unreadable report.json: ${displayPath}`);
  } finally {
    if (fd !== undefined) closeSync(fd);
  }
  if (!parsed || typeof parsed !== 'object' || parsed.schema !== 1 || !parsed.metrics || typeof parsed.metrics !== 'object') {
    throw new StageError('UNSAFE_FORCE_DIR', `Refusing --force replacement of directory not owned by code-film: ${displayPath}`);
  }
}

export function checkOutputDest(destPath, force, expectedType = 'file') {
  const abs = resolve(destPath);
  const parent = dirname(abs);
  let parentStat;
  try {
    parentStat = statSync(parent);
  } catch (cause) {
    throw new StageError('INVALID_OUTPUT_PARENT', `Output parent directory does not exist: ${parent} (${cause.code || ''})`);
  }
  if (!parentStat.isDirectory()) {
    throw new StageError('INVALID_OUTPUT_PARENT', `Output parent is not a directory: ${parent}`);
  }

  let existingStat = null;
  try {
    existingStat = lstatSync(abs);
  } catch (cause) {
    if (cause.code !== 'ENOENT') {
      throw new StageError('INVALID_OUTPUT_PATH', `Cannot inspect output path ${abs}: ${cause.message}`);
    }
  }

  if (existingStat) {
    if (existingStat.isSymbolicLink()) {
      throw new StageError('UNSAFE_OUTPUT', `Refusing symlink destination path: ${abs}`);
    }
    if (!force) {
      throw new StageError('OUTPUT_EXISTS', `Destination already exists without --force: ${abs}`);
    }
    if (expectedType === 'dir' && !existingStat.isDirectory()) {
      throw new StageError('INVALID_OUTPUT_TYPE', `Destination exists as a file where directory is required: ${abs}`);
    }
    if (expectedType === 'file' && existingStat.isDirectory()) {
      throw new StageError('INVALID_OUTPUT_TYPE', `Destination exists as a directory where file is required: ${abs}`);
    }
    if (expectedType === 'dir') {
      assertSafeForceDir(abs);
    }
  }
  return abs;
}

export function createTempStageDir(destPath, prefix) {
  const targetDir = resolve(dirname(destPath));
  const name = `${prefix}${process.pid}-${Date.now()}-${Math.floor(Math.random() * 1e6)}`;
  const stagedDir = join(targetDir, name);
  mkdirSync(stagedDir, { recursive: false });
  return stagedDir;
}

export function publishStagedFiles(entries, force) {
  const seen = new Set();
  for (const { dest } of entries) {
    const key = canonicalDestKey(dest);
    if (seen.has(key)) {
      throw new StageError('OVERLAPPING_OUTPUT', `Duplicate output destination path: ${dest}`);
    }
    seen.add(key);
  }

  return withPublishLocks(entries.map(entry => entry.dest), () => {
    if (!force) {
      const created = [];
      let failedDest = null;
      try {
        for (const { staged, dest } of entries) {
          failedDest = dest;
          const stagedStat = lstatSync(staged);
          linkSync(staged, dest);
          created.push({ staged, dest, dev: stagedStat.dev, ino: stagedStat.ino });
        }
        failedDest = null;
      } catch (err) {
        let isOwnAlias = false;
        if (err?.code === 'EEXIST' && failedDest && created.length > 0) {
          try {
            const cur = lstatSync(failedDest);
            isOwnAlias = created.some(item => item.dev === cur.dev && item.ino === cur.ino);
          } catch {}
        }
        for (const item of created) {
          try {
            const cur = lstatSync(item.dest);
            if (cur.dev === item.dev && cur.ino === item.ino) {
              unlinkSync(item.dest);
            }
          } catch {}
        }
        throw new StageError(
          err?.code === 'EEXIST' ? (isOwnAlias ? 'OVERLAPPING_OUTPUT' : 'OUTPUT_EXISTS') : 'PUBLISH_FAILED',
          `Atomic output publication failed: ${err.message}`,
        );
      }
      for (const item of created) {
        try {
          unlinkSync(item.staged);
        } catch {}
      }
      return entries.map(entry => entry.dest);
    }

    const backups = [];
    const createdNew = [];
    const seenInodes = new Set();
    const stamp = `${process.pid}-${Date.now()}-${Math.floor(Math.random() * 1e6)}`;
    let failedDest = null;
    try {
      for (const { dest } of entries) {
        try {
          const st = lstatSync(dest);
          if (st.isSymbolicLink() || st.isDirectory()) {
            throw new StageError('UNSAFE_OUTPUT', `Refusing --force replacement of non-file destination: ${dest}`);
          }
          const inodeKey = `${st.dev}:${st.ino}`;
          if (seenInodes.has(inodeKey)) {
            throw new StageError('OVERLAPPING_OUTPUT', `Overlapping destination paths share inode: ${dest}`);
          }
          seenInodes.add(inodeKey);
        } catch (cause) {
          if (cause instanceof StageError) throw cause;
          if (cause.code !== 'ENOENT') throw cause;
        }
      }
      for (let i = 0; i < entries.length; i++) {
        const { dest } = entries[i];
        let existingStat = null;
        try {
          existingStat = lstatSync(dest);
        } catch (cause) {
          if (cause.code !== 'ENOENT') throw cause;
        }
        if (existingStat) {
          if (existingStat.isSymbolicLink() || existingStat.isDirectory()) {
            throw new StageError('UNSAFE_OUTPUT', `Refusing --force replacement of non-file destination: ${dest}`);
          }
          const backup = `${dest}.bak-${stamp}-${i}`;
          renameSync(dest, backup);
          backups.push({ dest, backup });
        }
      }
      for (const { staged, dest } of entries) {
        failedDest = dest;
        const stagedStat = lstatSync(staged);
        linkSync(staged, dest);
        createdNew.push({ staged, dest, dev: stagedStat.dev, ino: stagedStat.ino });
      }
      failedDest = null;
    } catch (err) {
      let isOwnAlias = false;
      if (err?.code === 'EEXIST' && failedDest && createdNew.length > 0) {
        try {
          const cur = lstatSync(failedDest);
          isOwnAlias = createdNew.some(item => item.dev === cur.dev && item.ino === cur.ino);
        } catch {}
      }
      for (const item of createdNew) {
        try {
          const cur = lstatSync(item.dest);
          if (cur.dev === item.dev && cur.ino === item.ino) {
            unlinkSync(item.dest);
          }
        } catch {}
      }
      const retainedBackups = [];
      for (let i = backups.length - 1; i >= 0; i--) {
        const { dest, backup } = backups[i];
        try {
          linkSync(backup, dest);
          try {
            unlinkSync(backup);
          } catch {}
        } catch {
          retainedBackups.push(backup);
        }
      }
      const retainSuffix =
        retainedBackups.length > 0
          ? ` (preserved concurrent outputs; retained backups: ${retainedBackups.join(', ')})`
          : '';
      if (err instanceof StageError) {
        if (retainSuffix) {
          throw new StageError(err.reasonCode, `${err.message}${retainSuffix}`);
        }
        throw err;
      }
      throw new StageError(
        err?.code === 'EEXIST' ? (isOwnAlias ? 'OVERLAPPING_OUTPUT' : 'OUTPUT_EXISTS') : 'PUBLISH_FAILED',
        `Transactional output replacement failed: ${err.message}${retainSuffix}`,
      );
    }
    for (const { backup } of backups) {
      try {
        rmSync(backup, { force: true });
      } catch {}
    }
    for (const item of createdNew) {
      try {
        unlinkSync(item.staged);
      } catch {}
    }
    return entries.map(entry => entry.dest);
  });
}

function moveDirEntriesExclusively(srcDir, destDir, restoreMode) {
  const names = readdirSync(srcDir);
  mkdirSync(destDir);
  const moved = [];
  try {
    for (const name of names) {
      const srcPath = join(srcDir, name);
      const destPath = join(destDir, name);
      const st = lstatSync(srcPath);
      if (st.isFile() && !st.isSymbolicLink()) {
        linkSync(srcPath, destPath);
        moved.push({ name, kind: 'file', dev: st.dev, ino: st.ino });
      } else {
        renameSync(srcPath, destPath);
        moved.push({ name, kind: 'other' });
      }
    }
  } catch (err) {
    for (let i = moved.length - 1; i >= 0; i--) {
      const item = moved[i];
      const srcPath = join(srcDir, item.name);
      const destPath = join(destDir, item.name);
      try {
        if (item.kind === 'file') {
          const srcCur = lstatSync(srcPath);
          const cur = lstatSync(destPath);
          if (cur.dev === item.dev && cur.ino === item.ino && srcCur.dev === item.dev && srcCur.ino === item.ino) {
            unlinkSync(destPath);
          }
        } else {
          renameSync(destPath, srcPath);
        }
      } catch {}
    }
    try {
      rmdirSync(destDir);
    } catch {}
    throw err;
  }
  if (restoreMode !== undefined) {
    try {
      chmodSync(destDir, restoreMode);
    } catch {}
  }
  try {
    rmSync(srcDir, { recursive: true, force: true });
  } catch {}
}

export function publishStagedDir(stagedDir, destDir, force) {
  const absDestDir = resolve(destDir);
  return withPublishLocks([absDestDir, join(absDestDir, '_dir_')], () => {
    let existingStat = null;
    try {
      existingStat = lstatSync(absDestDir);
    } catch (cause) {
      if (cause.code !== 'ENOENT') throw cause;
    }
    if (!existingStat) {
      try {
        moveDirEntriesExclusively(stagedDir, absDestDir);
        return destDir;
      } catch (err) {
        if (err?.code === 'EEXIST' || err?.code === 'ENOTEMPTY') {
          throw new StageError('OUTPUT_EXISTS', `Destination appeared before publication: ${destDir}`);
        }
        throw err;
      }
    }
    if (!force) {
      throw new StageError('OUTPUT_EXISTS', `Destination already exists without --force: ${destDir}`);
    }
    if (existingStat.isSymbolicLink() || !existingStat.isDirectory()) {
      throw new StageError('INVALID_OUTPUT_TYPE', `Refusing --force replacement of non-directory destination: ${destDir}`);
    }
    assertSafeForceDir(absDestDir, destDir);
    const backup = `${absDestDir}.bak-${process.pid}-${Date.now()}-${Math.floor(Math.random() * 1e6)}`;
    renameSync(absDestDir, backup);
    try {
      assertSafeForceDir(backup, destDir);
      moveDirEntriesExclusively(stagedDir, absDestDir);
    } catch (err) {
      let restored = false;
      try {
        moveDirEntriesExclusively(backup, absDestDir, existingStat.mode & 0o777);
        restored = true;
      } catch {}
      if (!restored) {
        const code =
          err instanceof StageError
            ? err.reasonCode
            : err?.code === 'EEXIST' || err?.code === 'ENOTEMPTY'
              ? 'OUTPUT_EXISTS'
              : 'PUBLISH_FAILED';
        const baseMsg = err instanceof StageError ? err.message : `Directory publication failed: ${err?.message || String(err)}`;
        throw new StageError(code, `${baseMsg} (retained backup at ${backup})`);
      }
      throw err;
    }
    try {
      rmSync(backup, { recursive: true, force: true });
    } catch {}
    return destDir;
  });
}
