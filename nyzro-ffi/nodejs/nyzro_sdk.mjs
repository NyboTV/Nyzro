import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import koffi from 'koffi';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

function resolveDefaultLib() {
  const candidates = [];
  if (process.platform === 'win32') {
    candidates.push(
      path.join(__dirname, 'native', `${process.platform}-${process.arch}`, 'nyzro_sdk.dll'),
      path.join(__dirname, '..', 'bin', 'win-x64', 'nyzro_sdk.dll'),
      path.join(process.cwd(), 'nyzro_sdk.dll'),
    );
  } else if (process.platform === 'darwin') {
    candidates.push(
      path.join(__dirname, 'native', `${process.platform}-${process.arch}`, 'libnyzro_sdk.dylib'),
      path.join(__dirname, '..', 'bin', 'macos-arm64', 'libnyzro_sdk.dylib'),
      path.join(process.cwd(), 'libnyzro_sdk.dylib'),
    );
  } else {
    candidates.push(
      path.join(__dirname, 'native', `${process.platform}-${process.arch}`, 'libnyzro_sdk.so'),
      path.join(__dirname, '..', 'bin', 'linux-x64', 'libnyzro_sdk.so'),
      path.join(process.cwd(), 'libnyzro_sdk.so'),
    );
  }
  const found = candidates.find((p) => fs.existsSync(p));
  if (!found) {
    throw new Error(`Could not locate Nyzro native SDK library. Checked: ${candidates.join(', ')}`);
  }
  return found;
}

export class NyzroSDK {
  constructor(libraryPath) {
    this._lib = koffi.load(libraryPath || resolveDefaultLib());
    this._fn = {
      version: this._lib.func('const char* nyzro_sdk_version()'),
      lastError: this._lib.func('const char* nyzro_last_error()'),
      setLicense: this._lib.func('int32 nyzro_sdk_set_license_key(const char*)'),
      setAppId: this._lib.func('int32 nyzro_sdk_set_app_id(const char*)'),
      setDebug: this._lib.func('int32 nyzro_sdk_set_debug(uint32, const char*)'),
      allocStats: this._lib.func('int32 nyzro_allocator_stats_json(_Out_ uint8*, size_t)'),
      freeBuf: this._lib.func('void nyzro_free_buffer(void*, size_t)'),
      mount: this._lib.func('int32 nyzro_mount_archive(const char*, const char*, uint32, uint32, _Out_ void**)'),
      unmountEx: this._lib.func('int32 nyzro_unmount_archive_ex(void*, uint32)'),
      listDir: this._lib.func('int32 nyzro_vfs_list_dir_json(void*, const char*, _Out_ void**, _Out_ size_t*)'),
      entrySize: this._lib.func('int32 nyzro_vfs_get_entry_size(void*, const char*, _Out_ uint64*)'),
      readEntry: this._lib.func('int32 nyzro_vfs_read_entry(void*, const char*, _Out_ uint8*, size_t, _Out_ size_t*)'),
      readRange: this._lib.func('int32 nyzro_vfs_read_range(void*, const char*, uint64, size_t, _Out_ uint8*, size_t, _Out_ size_t*)'),
      setBudget: this._lib.func('int32 nyzro_vfs_set_budget_ex(void*, uint32, uint32, uint32, uint32)'),
      updaterKeygen: this._lib.func('int32 nyzro_updater_keygen_json(_Out_ void**, _Out_ size_t*)'),
      updaterBuild: this._lib.func('int32 nyzro_updater_build_manifest_json(const char*, _Out_ void**, _Out_ size_t*)'),
      updaterCheck: this._lib.func('int32 nyzro_updater_check_json(const char*, _Out_ void**, _Out_ size_t*)'),
      updaterApply: this._lib.func('int32 nyzro_updater_apply(const char*, void*, void*, void*, _Out_ void**, _Out_ size_t*)'),
      updaterLocal: this._lib.func('int32 nyzro_updater_apply_local_patch(const char*, void*, _Out_ void**, _Out_ size_t*)'),
    };
  }

  _consumeJson(outPtrArr, outLenArr) {
    const ptr = outPtrArr[0];
    const len = Number(outLenArr[0]);
    if (!ptr || len === 0) return null;
    try {
      const bytes = koffi.decode(ptr, 'uint8', len);
      return JSON.parse(Buffer.from(bytes).toString('utf8'));
    } finally {
      this._fn.freeBuf(ptr, len);
    }
  }

  _throwErr(rc, label) {
    throw new Error(`${label} (rc=${rc}): ${this.lastError()}`);
  }

  version() { return this._fn.version(); }
  lastError() { return this._fn.lastError() || ''; }
  setLicenseKey(key) {
    const rc = this._fn.setLicense(key || null);
    if (rc !== 0) this._throwErr(rc, 'nyzro_sdk_set_license_key');
  }
  setAppId(appId) {
    const rc = this._fn.setAppId(appId || null);
    if (rc !== 0) this._throwErr(rc, 'nyzro_sdk_set_app_id');
  }
  setDebug(enabled, logFilePath = null) {
    const rc = this._fn.setDebug(enabled ? 1 : 0, logFilePath || null);
    if (rc !== 0) this._throwErr(rc, 'nyzro_sdk_set_debug');
  }
  allocatorStats() {
    const buf = Buffer.alloc(1024);
    const written = this._fn.allocStats(buf, buf.length);
    if (written <= 0) return {};
    return JSON.parse(buf.subarray(0, written).toString('utf8'));
  }

  mount(archivePath, opts = {}) {
    const handleOut = [null];
    const rc = this._fn.mount(
      archivePath,
      opts.password || null,
      opts.useGpu ? 1 : 0,
      opts.cacheMb ?? 128,
      handleOut,
    );
    if (rc !== 0 || !handleOut[0]) this._throwErr(rc, 'nyzro_mount_archive');
    return new NyzroVfsMount(this, handleOut[0]);
  }

  updaterKeygen() {
    const p = [null], l = [0];
    const rc = this._fn.updaterKeygen(p, l);
    if (rc !== 0) this._throwErr(rc, 'nyzro_updater_keygen_json');
    return this._consumeJson(p, l);
  }

  updaterBuildManifest(request) {
    const p = [null], l = [0];
    const rc = this._fn.updaterBuild(JSON.stringify(request), p, l);
    if (rc !== 0) this._throwErr(rc, 'nyzro_updater_build_manifest_json');
    return this._consumeJson(p, l);
  }

  updaterCheck(opts) {
    const p = [null], l = [0];
    const rc = this._fn.updaterCheck(JSON.stringify(opts), p, l);
    if (rc !== 0) this._throwErr(rc, 'nyzro_updater_check_json');
    return this._consumeJson(p, l);
  }

  updaterApply(opts) {
    const p = [null], l = [0];
    const rc = this._fn.updaterApply(JSON.stringify(opts), null, null, null, p, l);
    if (rc !== 0) this._throwErr(rc, 'nyzro_updater_apply');
    return this._consumeJson(p, l);
  }

  updaterApplyLocalPatch(opts) {
    const p = [null], l = [0];
    const rc = this._fn.updaterLocal(JSON.stringify(opts), null, p, l);
    if (rc !== 0) this._throwErr(rc, 'nyzro_updater_apply_local_patch');
    return this._consumeJson(p, l);
  }
}

export class NyzroVfsMount {
  constructor(sdk, handle) {
    this._sdk = sdk;
    this._h = handle;
  }

  listDir(prefix = null) {
    const p = [null], l = [0];
    const rc = this._sdk._fn.listDir(this._h, prefix || null, p, l);
    if (rc !== 0) this._sdk._throwErr(rc, 'nyzro_vfs_list_dir_json');
    return this._sdk._consumeJson(p, l);
  }

  entrySize(relPath) {
    const sz = [0];
    const rc = this._sdk._fn.entrySize(this._h, relPath, sz);
    if (rc !== 0) this._sdk._throwErr(rc, 'nyzro_vfs_get_entry_size');
    return Number(sz[0]);
  }

  contains(relPath) {
    const sz = [0];
    return this._sdk._fn.entrySize(this._h, relPath, sz) === 0;
  }

  read(relPath) {
    const sz = this.entrySize(relPath);
    const buf = Buffer.allocUnsafe(sz);
    const written = [0];
    const rc = this._sdk._fn.readEntry(this._h, relPath, buf, sz, written);
    if (rc !== 0) this._sdk._throwErr(rc, 'nyzro_vfs_read_entry');
    return buf.subarray(0, Number(written[0]));
  }

  readRange(relPath, offset, length) {
    const buf = Buffer.allocUnsafe(length);
    const written = [0];
    const rc = this._sdk._fn.readRange(this._h, relPath, offset, length, buf, length, written);
    if (rc !== 0) this._sdk._throwErr(rc, 'nyzro_vfs_read_range');
    return buf.subarray(0, Number(written[0]));
  }

  setBudget(maxConcurrentDecodes = 2, maxThroughputMbS = 200, allowGpu = false) {
    const rc = this._sdk._fn.setBudget(this._h, maxConcurrentDecodes, maxThroughputMbS, allowGpu ? 1 : 0, 0);
    if (rc !== 0) this._sdk._throwErr(rc, 'nyzro_vfs_set_budget_ex');
  }

  close() {
    if (this._h) {
      this._sdk._fn.unmountEx(this._h, 2000);
      this._h = null;
    }
  }
}
