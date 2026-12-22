import {
  accessSync,
  closeSync,
  constants,
  createReadStream,
  fstatSync,
  lstatSync,
  openSync,
  readSync,
  realpathSync,
  statSync,
  writeFileSync,
} from 'node:fs';
import http from 'node:http';
import { basename, dirname, extname, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { inflateSync } from 'node:zlib';
import { StageError } from './publish_io.mjs';

export {
  StageError,
  assertSafeForceDir,
  canonicalDestKey,
  checkOutputDest,
  createTempStageDir,
  getPublishLockPath,
  publishStagedDir,
  publishStagedFiles,
  withPublishLocks,
} from './publish_io.mjs';

export function writeDiagnostic(message) {
  process.stderr.write(`${message}\n`);
}

export function emitJson(payload, exitCode) {
  process.stdout.write(`${JSON.stringify(payload, null, 2)}\n`);
  return exitCode;
}

export function errorPayload(reasonCode, message, metrics = {}) {
  return {
    schema: 1,
    status: 'ERROR',
    reason_code: reasonCode,
    error: message,
    artifacts: [],
    metrics,
    findings: [],
  };
}

export function resolveBrowserExecutable() {
  const configured = process.env.CHROME_PATH || undefined;
  if (!configured) return undefined;
  let executablePath;
  try {
    executablePath = realpathSync(configured);
    if (!statSync(executablePath).isFile()) {
      throw new Error('Expected executable file');
    }
    accessSync(executablePath, constants.X_OK);
  } catch (cause) {
    throw new StageError('INVALID_CHROME_PATH', `CHROME_PATH must name an executable headless browser: ${cause.message}`);
  }
  const installed =
    /(?:^|[/\\])(?:Google Chrome(?: (?:Beta|Canary|Dev))?\.app|google-chrome(?:-stable|-beta|-unstable)?)(?:[/\\]|$)|^\/opt\/google\/chrome(?:-beta|-unstable)?(?:\/|$)/i;
  if ([configured, executablePath].some(item => installed.test(item))) {
    throw new StageError(
      'CHROME_PATH_BANNED',
      'CHROME_PATH must not use installed Google Chrome; use bundled Chromium or a headless shell',
    );
  }
  return executablePath;
}

export function validateRegularLocalFile(rawPath, label) {
  const abs = resolve(rawPath);
  let st;
  try {
    st = lstatSync(abs);
  } catch (cause) {
    throw new StageError('INPUT_NOT_FOUND', `${label} does not exist: ${abs} (${cause.code || cause.message})`);
  }
  if (st.isSymbolicLink() || !st.isFile()) {
    throw new StageError('UNSAFE_INPUT', `${label} must be a regular local file, not a symlink, FIFO, or directory: ${abs}`);
  }
  return abs;
}

export function snapshotRegularFile(srcPath, destPath, label, maxBytes = 256 * 1024 * 1024) {
  const flags = constants.O_RDONLY | (constants.O_NOFOLLOW || 0) | (constants.O_NONBLOCK || 0);
  let fd = -1;
  try {
    fd = openSync(srcPath, flags);
    const st = fstatSync(fd);
    if (!st.isFile()) {
      throw new StageError('UNSAFE_INPUT', `${label} must be a regular local file`);
    }
    if (st.size > maxBytes) {
      throw new StageError('INPUT_TOO_LARGE', `${label} exceeds ${maxBytes} bytes`);
    }
    const buf = Buffer.allocUnsafe(st.size);
    let offset = 0;
    while (offset < st.size) {
      const read = readSync(fd, buf, offset, st.size - offset, null);
      if (read === 0) break;
      offset += read;
    }
    writeFileSync(destPath, buf.subarray(0, offset));
    return destPath;
  } catch (err) {
    if (err instanceof StageError) throw err;
    throw new StageError('UNSAFE_INPUT', `Cannot safely read ${label}: ${err.message}`);
  } finally {
    if (fd >= 0) closeSync(fd);
  }
}

export function validateTargetInput(rawTarget, allowRemote) {
  if (/^https?:\/\//i.test(rawTarget)) {
    const parsed = new URL(rawTarget);
    const loopback = ['127.0.0.1', 'localhost', '::1', '[::1]'].includes(parsed.hostname.toLowerCase());
    if (!loopback && !allowRemote) {
      throw new StageError('REMOTE_TARGET_BLOCKED', `Remote HTTP target refused without --allow-remote: ${parsed.hostname}`);
    }
    return { kind: 'url', href: parsed.href };
  }
  if (/^file:\/\//i.test(rawTarget)) {
    const filePath = validateRegularLocalFile(fileURLToPath(new URL(rawTarget)), 'stage target');
    return { kind: 'local', filePath };
  }
  const filePath = validateRegularLocalFile(rawTarget, 'stage target');
  return { kind: 'local', filePath };
}

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.webp': 'image/webp',
  '.wasm': 'application/wasm',
};

export async function createLoopbackServer(targetFile) {
  const realTarget = realpathSync(targetFile);
  const rootDir = realpathSync(dirname(realTarget));
  const entryName = basename(realTarget);
  const sockets = new Set();

  const server = http.createServer((req, res) => {
    if (req.method !== 'GET' && req.method !== 'HEAD') {
      res.writeHead(405);
      res.end();
      return;
    }
    let reqPath;
    try {
      const rawUrl = String(req.url || '/');
      const qIdx = rawUrl.indexOf('?');
      const rawPath = qIdx === -1 ? rawUrl : rawUrl.slice(0, qIdx);
      reqPath = decodeURIComponent(rawPath);
    } catch {
      res.writeHead(400);
      res.end();
      return;
    }

    if (reqPath.includes('\\') || reqPath.includes('\0')) {
      res.writeHead(403);
      res.end();
      return;
    }

    const rel = reqPath === '/' ? entryName : reqPath.replace(/^\/+/, '');
    if (!rel || rel.split('/').some(seg => seg === '..' || seg === '.' || seg === '' || seg.startsWith('.'))) {
      res.writeHead(403);
      res.end();
      return;
    }

    const candidate = resolve(rootDir, rel);
    if (candidate !== rootDir && !candidate.startsWith(`${rootDir}${sep}`)) {
      res.writeHead(403);
      res.end();
      return;
    }

    let fd = -1;
    try {
      const openFlags = constants.O_RDONLY | (constants.O_NOFOLLOW || 0) | (constants.O_NONBLOCK || 0);
      fd = openSync(candidate, openFlags);
      const fdStat = fstatSync(fd);
      if (!fdStat.isFile() || fdStat.size > 64 * 1024 * 1024) {
        closeSync(fd);
        fd = -1;
        res.writeHead(403);
        res.end();
        return;
      }
      const real = realpathSync(candidate);
      if (!real.startsWith(`${rootDir}${sep}`)) {
        closeSync(fd);
        fd = -1;
        res.writeHead(403);
        res.end();
        return;
      }
      const mime = MIME_TYPES[extname(real).toLowerCase()] || 'application/octet-stream';
      res.writeHead(200, { 'Content-Type': mime, 'Cache-Control': 'no-store' });
      if (req.method === 'HEAD') {
        closeSync(fd);
        fd = -1;
        res.end();
        return;
      }
      const streamFd = fd;
      fd = -1;
      const stream = createReadStream(null, { fd: streamFd, autoClose: true });
      stream.on('error', () => {
        if (!res.headersSent) res.writeHead(500);
        res.end();
      });
      stream.pipe(res);
    } catch (cause) {
      if (fd >= 0) {
        try {
          closeSync(fd);
        } catch {}
      }
      const forbiddenCodes = new Set(['ELOOP', 'ENXIO', 'EISDIR']);
      const statusCode = cause.code === 'ENOENT' ? 404 : forbiddenCodes.has(cause.code) ? 403 : 500;
      res.writeHead(statusCode);
      res.end();
    }
  });

  server.on('connection', socket => {
    sockets.add(socket);
    socket.on('close', () => sockets.delete(socket));
  });

  await new Promise((res, rej) => {
    server.once('error', rej);
    server.listen(0, '127.0.0.1', () => {
      server.removeListener('error', rej);
      res();
    });
  });

  const addr = server.address();
  const origin = `http://127.0.0.1:${addr.port}`;
  return {
    origin,
    baseUrl: `${origin}/${entryName}`,
    async close() {
      for (const socket of sockets) socket.destroy();
      await new Promise(done => server.close(() => done()));
    },
  };
}

function paethPredictor(a, b, c) {
  const p = a + b - c;
  const pa = Math.abs(p - a);
  const pb = Math.abs(p - b);
  const pc = Math.abs(p - c);
  if (pa <= pb && pa <= pc) return a;
  if (pb <= pc) return b;
  return c;
}

export function decodePngPixels(buffer) {
  if (!Buffer.isBuffer(buffer) || buffer.length < 24 || buffer.subarray(0, 8).toString('hex') !== '89504e470d0a1a0a') {
    throw new Error('Invalid PNG header');
  }
  let offset = 8;
  let width = 0;
  let height = 0;
  let bitDepth = 0;
  let colorType = 0;
  const idatChunks = [];
  while (offset + 8 <= buffer.length) {
    const len = buffer.readUInt32BE(offset);
    const type = buffer.subarray(offset + 4, offset + 8).toString('ascii');
    const data = buffer.subarray(offset + 8, offset + 8 + len);
    if (type === 'IHDR') {
      width = data.readUInt32BE(0);
      height = data.readUInt32BE(4);
      bitDepth = data[8];
      colorType = data[9];
    } else if (type === 'IDAT') {
      idatChunks.push(data);
    } else if (type === 'IEND') {
      break;
    }
    offset += 12 + len;
  }
  if (bitDepth !== 8 || (colorType !== 2 && colorType !== 6) || !width || !height) {
    throw new Error(`Unsupported PNG format: width=${width}, height=${height}, depth=${bitDepth}, color=${colorType}`);
  }
  const bpp = colorType === 6 ? 4 : 3;
  const stride = width * bpp;
  const raw = inflateSync(Buffer.concat(idatChunks));
  const pixels = new Uint8Array(width * height * 4);
  let prev = new Uint8Array(stride);

  for (let y = 0; y < height; y++) {
    const rowStart = y * (stride + 1);
    const filter = raw[rowStart];
    const row = new Uint8Array(stride);
    for (let i = 0; i < stride; i++) {
      const x = raw[rowStart + 1 + i];
      const a = i >= bpp ? row[i - bpp] : 0;
      const b = prev[i];
      const c = i >= bpp ? prev[i - bpp] : 0;
      if (filter === 0) row[i] = x;
      else if (filter === 1) row[i] = (x + a) & 0xff;
      else if (filter === 2) row[i] = (x + b) & 0xff;
      else if (filter === 3) row[i] = (x + ((a + b) >> 1)) & 0xff;
      else if (filter === 4) row[i] = (x + paethPredictor(a, b, c)) & 0xff;
      else throw new Error(`Unsupported PNG scanline filter ${filter}`);
    }
    prev = row;
    for (let x = 0; x < width; x++) {
      const srcIdx = x * bpp;
      const dstIdx = (y * width + x) * 4;
      pixels[dstIdx] = row[srcIdx];
      pixels[dstIdx + 1] = row[srcIdx + 1];
      pixels[dstIdx + 2] = row[srcIdx + 2];
      pixels[dstIdx + 3] = bpp === 4 ? row[srcIdx + 3] : 255;
    }
  }
  return { width, height, pixels };
}

export function comparePngBuffers(bufA, bufB) {
  const imgA = decodePngPixels(bufA);
  const imgB = decodePngPixels(bufB);
  if (imgA.width !== imgB.width || imgA.height !== imgB.height) {
    return {
      width: imgA.width,
      height: imgA.height,
      dimensionMismatch: true,
      meanAbsDiff: 255,
      maxAbsDiff: 255,
      changedPixels: imgA.width * imgA.height,
      totalPixels: imgA.width * imgA.height,
      exactMatch: false,
    };
  }
  const totalPixels = imgA.width * imgA.height;
  let sumDiff = 0;
  let maxAbsDiff = 0;
  let changedPixels = 0;
  for (let i = 0; i < imgA.pixels.length; i += 4) {
    const dr = Math.abs(imgA.pixels[i] - imgB.pixels[i]);
    const dg = Math.abs(imgA.pixels[i + 1] - imgB.pixels[i + 1]);
    const db = Math.abs(imgA.pixels[i + 2] - imgB.pixels[i + 2]);
    const da = Math.abs(imgA.pixels[i + 3] - imgB.pixels[i + 3]);
    const pxMax = Math.max(dr, dg, db, da);
    if (pxMax > 0) {
      changedPixels += 1;
      if (pxMax > maxAbsDiff) maxAbsDiff = pxMax;
    }
    sumDiff += (dr + dg + db + da) / 4;
  }
  return {
    width: imgA.width,
    height: imgA.height,
    dimensionMismatch: false,
    meanAbsDiff: Number((sumDiff / Math.max(1, totalPixels)).toFixed(6)),
    maxAbsDiff,
    changedPixels,
    totalPixels,
    exactMatch: changedPixels === 0,
  };
}

export function isLoopbackHostname(hostname) {
  return ['127.0.0.1', 'localhost', '::1', '[::1]'].includes(String(hostname).toLowerCase());
}
