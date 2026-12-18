-- Nyzro LuaJIT / LÖVE2D Zero-Compile FFI Binding
-- Copyright (c) 2026 Nyeo. All Rights Reserved.

local ffi = require("ffi")

ffi.cdef[[
const char* nyzro_sdk_version(void);
const char* nyzro_last_error(void);
int32_t nyzro_sdk_set_license_key(const char* key);
int32_t nyzro_sdk_set_app_id(const char* app_id);
void nyzro_free_buffer(uint8_t* ptr, size_t len);
int32_t nyzro_mount_archive(const char* archive_nzo, const char* password, uint32_t use_gpu, uint32_t cache_mb, void** out_handle);
int32_t nyzro_unmount_archive_ex(void* handle, uint32_t timeout_ms);
int32_t nyzro_vfs_list_dir_json(const void* handle, const char* dir_prefix, uint8_t** out_ptr, size_t* out_len);
int32_t nyzro_vfs_get_entry_size(const void* handle, const char* rel_path, uint64_t* out_size);
int32_t nyzro_vfs_read_entry(void* handle, const char* rel_path, uint8_t* dst, size_t dst_cap, size_t* out_written);
int32_t nyzro_vfs_read_range(void* handle, const char* rel_path, uint64_t offset, size_t length, uint8_t* dst, size_t dst_cap, size_t* out_written);
int32_t nyzro_vfs_set_budget_ex(void* handle, uint32_t max_concurrent_decodes, uint32_t max_throughput_mb_s, uint32_t allow_gpu, uint32_t throttle_fg);
int32_t nyzro_updater_keygen_json(uint8_t** out_ptr, size_t* out_len);
int32_t nyzro_updater_build_manifest_json(const char* request_json, uint8_t** out_ptr, size_t* out_len);
int32_t nyzro_updater_check_json(const char* options_json, uint8_t** out_ptr, size_t* out_len);
int32_t nyzro_updater_apply(const char* options_json, const void* ctrl, void* cb, void* ud, uint8_t** out_ptr, size_t* out_len);
int32_t nyzro_updater_apply_local_patch(const char* options_json, const void* ctrl, uint8_t** out_ptr, size_t* out_len);
]]

local M = { _lib = nil }

function M.load(explicit_path)
  if explicit_path and explicit_path ~= "" then
    M._lib = ffi.load(explicit_path)
    return M._lib
  end
  local env_path = os.getenv("NYZRO_SDK_LIB")
  if env_path and env_path ~= "" then
    M._lib = ffi.load(env_path)
    return M._lib
  end
  local candidates
  if ffi.os == "Windows" then
    candidates = { "./nyzro_sdk.dll", "./bin/win-x64/nyzro_sdk.dll", "nyzro_sdk" }
  elseif ffi.os == "OSX" then
    candidates = { "./libnyzro_sdk.dylib", "./bin/macos-arm64/libnyzro_sdk.dylib", "libnyzro_sdk.dylib" }
  else
    candidates = { "./libnyzro_sdk.so", "./bin/linux-x64/libnyzro_sdk.so", "libnyzro_sdk.so" }
  end
  local last_err = nil
  for _, cand in ipairs(candidates) do
    local ok, loaded = pcall(ffi.load, cand)
    if ok then
      M._lib = loaded
      return M._lib
    end
    last_err = loaded
  end
  error("Failed to load nyzro_sdk native library (set NYZRO_SDK_LIB or pass explicit path): " .. tostring(last_err))
end

local function lib()
  if not M._lib then M.load() end
  return M._lib
end

local function consume_str(out_ptr, out_len)
  if out_ptr[0] == nil then return "" end
  local len = tonumber(out_len[0])
  local s = len > 0 and ffi.string(out_ptr[0], len) or ""
  lib().nyzro_free_buffer(out_ptr[0], out_len[0])
  return s
end

function M.version() return ffi.string(lib().nyzro_sdk_version()) end
function M.last_error() return ffi.string(lib().nyzro_last_error()) end
function M.set_license_key(key)
  local rc = lib().nyzro_sdk_set_license_key((key and key ~= "") and key or nil)
  if rc ~= 0 then error("nyzro_sdk_set_license_key failed: " .. M.last_error()) end
end
function M.set_app_id(app_id)
  local rc = lib().nyzro_sdk_set_app_id((app_id and app_id ~= "") and app_id or nil)
  if rc ~= 0 then error("nyzro_sdk_set_app_id failed: " .. M.last_error()) end
end

function M.mount(archive_path, cache_mb, password)
  local h = ffi.new("void*[1]")
  local rc = lib().nyzro_mount_archive(archive_path, password, 0, cache_mb or 128, h)
  if rc ~= 0 then error("nyzro_mount_archive failed: " .. M.last_error()) end
  local gc_handle = ffi.gc(h[0], function(ptr)
    if ptr ~= nil then lib().nyzro_unmount_archive_ex(ptr, 2000) end
  end)
  local obj = { _h = gc_handle }
  function obj:list_dir(prefix)
    local p = ffi.new("uint8_t*[1]"); local l = ffi.new("size_t[1]")
    if lib().nyzro_vfs_list_dir_json(self._h, prefix, p, l) ~= 0 then error(M.last_error()) end
    return consume_str(p, l)
  end
  function obj:read(rel_path)
    local sz = ffi.new("uint64_t[1]")
    if lib().nyzro_vfs_get_entry_size(self._h, rel_path, sz) ~= 0 then error(M.last_error()) end
    local n = tonumber(sz[0])
    local buf = ffi.new("uint8_t[?]", math.max(1, n))
    local wr = ffi.new("size_t[1]")
    if lib().nyzro_vfs_read_entry(self._h, rel_path, buf, n, wr) ~= 0 then error(M.last_error()) end
    return ffi.string(buf, tonumber(wr[0]))
  end
  function obj:close()
    if self._h ~= nil then
      local h = self._h
      self._h = nil
      ffi.gc(h, nil)
      lib().nyzro_unmount_archive_ex(h, 2000)
    end
  end
  return obj
end

function M.updater_check(options_json)
  local p = ffi.new("uint8_t*[1]"); local l = ffi.new("size_t[1]")
  if lib().nyzro_updater_check_json(options_json, p, l) ~= 0 then error(M.last_error()) end
  return consume_str(p, l)
end

function M.updater_apply(options_json)
  local p = ffi.new("uint8_t*[1]"); local l = ffi.new("size_t[1]")
  if lib().nyzro_updater_apply(options_json, nil, nil, nil, p, l) ~= 0 then error(M.last_error()) end
  return consume_str(p, l)
end

return M
