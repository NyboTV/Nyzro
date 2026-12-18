import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import https from 'node:https';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = 'NyboTV/Nyzro';

if (process.env.NYZRO_SDK_SKIP_DOWNLOAD === '1') {
  process.exit(0);
}

function getPlatformSpec(ver) {
  if (process.platform === 'win32' && process.arch === 'x64') {
    return {
      platDir: 'win32-x64',
      bundlePlat: 'win-x64',
      libName: 'nyzro_sdk.dll',
      archive: `Nyzro-SDK-v${ver}.zip`,
      archiveSubpath: `Nyzro-SDK-v${ver}/bin/win-x64/nyzro_sdk.dll`,
    };
  }
  if (process.platform === 'linux' && process.arch === 'x64') {
    return {
      platDir: 'linux-x64',
      bundlePlat: 'linux-x64',
      libName: 'libnyzro_sdk.so',
      archive: `Nyzro-${ver}-Linux-x64.tar.gz`,
      archiveSubpath: `Nyzro-${ver}/libnyzro_sdk.so`,
    };
  }
  if (process.platform === 'darwin' && process.arch === 'arm64') {
    return {
      platDir: 'darwin-arm64',
      bundlePlat: 'macos-arm64',
      libName: 'libnyzro_sdk.dylib',
      archive: `Nyzro-${ver}-macOS-arm64.tar.gz`,
      archiveSubpath: `Nyzro-${ver}/libnyzro_sdk.dylib`,
    };
  }
  return null;
}

function downloadBuffer(url, redirects = 5) {
  return new Promise((resolve, reject) => {
    https
      .get(
        url,
        { headers: { 'User-Agent': 'nyeo-nyzro-sdk-postinstall' } },
        (res) => {
          if (res.statusCode >= 300 && res.statusCode < 400 && res.headers.location && redirects > 0) {
            res.resume();
            const nextUrl = new URL(res.headers.location, url).toString();
            downloadBuffer(nextUrl, redirects - 1).then(resolve, reject);
            return;
          }
          if (res.statusCode !== 200) {
            res.resume();
            reject(new Error(`HTTP ${res.statusCode} fetching ${url}`));
            return;
          }
          const chunks = [];
          res.on('data', (c) => chunks.push(c));
          res.on('end', () => resolve(Buffer.concat(chunks)));
          res.on('error', reject);
        },
      )
      .on('error', reject);
  });
}

function parseExpectedHash(sumsText, filename) {
  for (const rawLine of sumsText.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line) continue;
    const m = /^([0-9a-fA-F]{64})\s+\*?(.+)$/.exec(line);
    if (m && m[2].trim() === filename) {
      return m[1].toLowerCase();
    }
  }
  return null;
}

async function main() {
  const pkg = JSON.parse(fs.readFileSync(path.join(__dirname, 'package.json'), 'utf8'));
  const ver = String(pkg.version || '').trim();
  const spec = getPlatformSpec(ver);
  if (!spec) {
    console.warn(
      `[@nyeo/nyzro-sdk] Prebuilt binary auto-download is unavailable for ${process.platform}/${process.arch}; pass a custom libraryPath to new NyzroSDK(path).`,
    );
    return;
  }

  const targetDir = path.join(__dirname, 'native', spec.platDir);
  const targetLib = path.join(targetDir, spec.libName);
  const bundledLib = path.join(__dirname, '..', 'bin', spec.bundlePlat, spec.libName);
  if (fs.existsSync(targetLib) || fs.existsSync(bundledLib)) {
    return;
  }

  const baseUrl = `https://github.com/${REPO}/releases/download/v${ver}`;
  const sumsText = (await downloadBuffer(`${baseUrl}/SHA256SUMS.txt`)).toString('utf8');
  const expected = parseExpectedHash(sumsText, spec.archive);
  if (!expected) {
    throw new Error(`Checksum entry for ${spec.archive} not found in SHA256SUMS.txt`);
  }

  const archiveBuf = await downloadBuffer(`${baseUrl}/${spec.archive}`);
  const actual = createHash('sha256').update(archiveBuf).digest('hex').toLowerCase();
  if (actual !== expected) {
    throw new Error(`SHA-256 mismatch for ${spec.archive}: expected ${expected}, got ${actual}`);
  }

  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'nyzro-sdk-npm-'));
  try {
    const archivePath = path.join(tmpDir, spec.archive);
    const extractDir = path.join(tmpDir, 'out');
    fs.mkdirSync(extractDir, { recursive: true });
    fs.writeFileSync(archivePath, archiveBuf);

    if (spec.archive.endsWith('.zip')) {
      execFileSync(
        'powershell.exe',
        [
          '-NoProfile',
          '-NonInteractive',
          '-Command',
          `Expand-Archive -LiteralPath '${archivePath.replace(/'/g, "''")}' -DestinationPath '${extractDir.replace(/'/g, "''")}' -Force`,
        ],
        { stdio: 'ignore' },
      );
    } else {
      execFileSync('tar', ['-xzf', archivePath, '-C', extractDir], { stdio: 'ignore' });
    }

    let extractedLib = path.join(extractDir, spec.archiveSubpath);
    if (!fs.existsSync(extractedLib)) {
      const flatCandidate = path.join(extractDir, spec.libName);
      if (fs.existsSync(flatCandidate)) {
        extractedLib = flatCandidate;
      } else {
        for (const ent of fs.readdirSync(extractDir, { withFileTypes: true })) {
          if (ent.isDirectory()) {
            const directCand = path.join(extractDir, ent.name, spec.libName);
            if (fs.existsSync(directCand)) {
              extractedLib = directCand;
              break;
            }
            const binCand = path.join(extractDir, ent.name, 'bin', spec.bundlePlat, spec.libName);
            if (fs.existsSync(binCand)) {
              extractedLib = binCand;
              break;
            }
          }
        }
      }
    }
    if (!fs.existsSync(extractedLib)) {
      throw new Error(`Expected library ${spec.archiveSubpath} (or flat ${spec.libName}) missing in ${spec.archive}`);
    }
    fs.mkdirSync(targetDir, { recursive: true });
    fs.copyFileSync(extractedLib, targetLib);
    if (process.platform !== 'win32') {
      fs.chmodSync(targetLib, 0o755);
    }
    console.log(`[@nyeo/nyzro-sdk] Verified SHA-256 and installed ${spec.libName} (${ver}).`);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
}

main().catch((err) => {
  console.warn(
    `[@nyeo/nyzro-sdk] Warning: could not auto-download native library (${err?.message || err}). ` +
      `Set NYZRO_SDK_SKIP_DOWNLOAD=1 or pass a library path to new NyzroSDK(libraryPath) after placing ${process.platform === 'win32' ? 'nyzro_sdk.dll' : 'libnyzro_sdk'}.`,
  );
});
