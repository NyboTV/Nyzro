export interface UpdateCheckOptions {
  manifest_source: string;
  current_version: string;
  public_key_b64?: string;
  allow_unsigned_dev?: boolean;
}

export interface UpdateApplyOptions extends UpdateCheckOptions {
  target_archive: string;
  password?: string;
  staging_dir?: string;
}

export interface LocalPatchOptions {
  target_archive: string;
  patch_path: string;
  expected_patch_sha256?: string;
  expected_target_sha256?: string;
  password?: string;
}

export class NyzroVfsMount {
  listDir(dirPrefix?: string): unknown[];
  contains(relPath: string): boolean;
  entrySize(relPath: string): number;
  read(relPath: string): Buffer;
  readRange(relPath: string, offset: number, length: number): Buffer;
  setBudget(maxConcurrentDecodes?: number, maxThroughputMbS?: number, allowGpu?: boolean): void;
  close(): void;
}

export class NyzroSDK {
  constructor(libraryPath?: string);
  version(): string;
  lastError(): string;
  setLicenseKey(key?: string | null): void;
  setAppId(appId?: string | null): void;
  setDebug(enabled: boolean, logFilePath?: string | null): void;
  allocatorStats(): Record<string, unknown>;
  mount(archivePath: string, opts?: { password?: string; useGpu?: boolean; cacheMb?: number }): NyzroVfsMount;
  updaterKeygen(): { public_key_b64: string; private_key_b64: string };
  updaterBuildManifest(request: Record<string, unknown>): Record<string, unknown>;
  updaterCheck(opts: UpdateCheckOptions): Record<string, unknown>;
  updaterApply(opts: UpdateApplyOptions): Record<string, unknown>;
  updaterApplyLocalPatch(opts: LocalPatchOptions): Record<string, unknown>;
}
