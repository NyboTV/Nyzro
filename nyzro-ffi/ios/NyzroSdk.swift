// Nyzro Developer & Game Engine SDK — Swift Wrapper for iOS (NyzroSDK.xcframework)
// Copyright (c) 2026 NYEO Digital. All Rights Reserved.
// Contact & Commercial Licensing: https://nyeo.eu/nyzro | info@nyeo.eu
//
// PROPRIETARY COMMERCIAL SDK LICENSE (see LICENSE_SDK_COMMERCIAL.md):
// Free strictly for 30-day local evaluation and hobby projects under 50,000 EUR annual revenue.
// Commercial shipping requires an offline Ed25519 NYZLIC-2 license key.

import Foundation
import NyzroSDK

public enum NyzroError: Error, LocalizedError {
    case ffiError(code: Int32, message: String)
    case invalidUtf8

    public var errorDescription: String? {
        switch self {
        case let .ffiError(code, message):
            return "Nyzro error (\(code)): \(message)"
        case .invalidUtf8:
            return "Nyzro returned invalid UTF-8 data."
        }
    }
}

@inline(__always)
private func nyzroLastErrorString() -> String {
    guard let ptr = nyzro_last_error() else { return "Unknown error" }
    return String(cString: ptr)
}

private func nyzroConsumeOwnedString(_ ptr: UnsafeMutablePointer<UInt8>?, _ len: Int) -> String {
    guard let ptr = ptr else { return "" }
    defer { nyzro_free_buffer(ptr, len) }
    guard len > 0 else { return "" }
    let data = Data(bytes: ptr, count: len)
    return String(data: data, encoding: .utf8) ?? ""
}

public enum NyzroLicense {
    public static func sdkVersion() -> String {
        guard let ptr = nyzro_sdk_version() else { return "" }
        return String(cString: ptr)
    }

    public static func setLicenseKey(_ key: String?) throws {
        let rc: Int32
        if let key = key, !key.isEmpty {
            rc = key.withCString { nyzro_sdk_set_license_key($0) }
        } else {
            rc = nyzro_sdk_set_license_key(nil)
        }
        guard rc == 0 else {
            throw NyzroError.ffiError(code: rc, message: nyzroLastErrorString())
        }
    }

    public static func setAppId(_ appId: String?) throws {
        let rc: Int32
        if let appId = appId, !appId.isEmpty {
            rc = appId.withCString { nyzro_sdk_set_app_id($0) }
        } else {
            rc = nyzro_sdk_set_app_id(nil)
        }
        guard rc == 0 else {
            throw NyzroError.ffiError(code: rc, message: nyzroLastErrorString())
        }
    }

    public static func statusJson() throws -> String {
        var buffer = [UInt8](repeating: 0, count: 4096)
        let rc = buffer.withUnsafeMutableBufferPointer { ptr in
            nyzro_sdk_license_status_json(ptr.baseAddress, ptr.count)
        }
        guard rc >= 0 else {
            throw NyzroError.ffiError(code: rc, message: nyzroLastErrorString())
        }
        let endIdx = buffer.firstIndex(of: 0) ?? buffer.count
        return String(bytes: buffer[..<endIdx], encoding: .utf8) ?? ""
    }
}

public final class NyzroArchiveMount {
    private var handle: OpaquePointer?

    private init(handle: OpaquePointer) {
        self.handle = handle
    }

    deinit {
        close()
    }

    public static func open(
        path: String,
        password: String? = nil,
        cacheMb: UInt32 = 64
    ) throws -> NyzroArchiveMount {
        var outHandle: OpaquePointer?
        let rc: Int32 = path.withCString { pathPtr in
            if let password = password, !password.isEmpty {
                return password.withCString { pwPtr in
                    nyzro_mount_archive(pathPtr, pwPtr, 0, cacheMb, &outHandle)
                }
            }
            return nyzro_mount_archive(pathPtr, nil, 0, cacheMb, &outHandle)
        }
        guard rc == 0, let validHandle = outHandle else {
            throw NyzroError.ffiError(code: rc, message: nyzroLastErrorString())
        }
        return NyzroArchiveMount(handle: validHandle)
    }

    public func close(timeoutMs: UInt32 = 2000) {
        if let h = handle {
            _ = nyzro_unmount_archive_ex(h, timeoutMs)
            handle = nil
        }
    }

    public func listDirJson(prefix: String? = nil) throws -> String {
        guard let h = handle else {
            throw NyzroError.ffiError(code: NYZRO_ERR_INVALID_HANDLE, message: "Archive mount is closed")
        }
        var outPtr: UnsafeMutablePointer<UInt8>?
        var outLen: Int = 0
        let rc: Int32
        if let prefix = prefix {
            rc = prefix.withCString { nyzro_vfs_list_dir_json(h, $0, &outPtr, &outLen) }
        } else {
            rc = nyzro_vfs_list_dir_json(h, nil, &outPtr, &outLen)
        }
        guard rc == 0 else {
            throw NyzroError.ffiError(code: rc, message: nyzroLastErrorString())
        }
        return nyzroConsumeOwnedString(outPtr, outLen)
    }

    public func entrySize(path: String) throws -> UInt64 {
        guard let h = handle else {
            throw NyzroError.ffiError(code: NYZRO_ERR_INVALID_HANDLE, message: "Archive mount is closed")
        }
        var size: UInt64 = 0
        let rc = path.withCString { nyzro_vfs_get_entry_size(h, $0, &size) }
        guard rc == 0 else {
            throw NyzroError.ffiError(code: rc, message: nyzroLastErrorString())
        }
        return size
    }

    public func readEntry(path: String) throws -> Data {
        guard let h = handle else {
            throw NyzroError.ffiError(code: NYZRO_ERR_INVALID_HANDLE, message: "Archive mount is closed")
        }
        let size = Int(try entrySize(path: path))
        if size == 0 {
            return Data()
        }
        var data = Data(count: size)
        var written: Int = 0
        let rc: Int32 = data.withUnsafeMutableBytes { rawBuf in
            let dst = rawBuf.bindMemory(to: UInt8.self).baseAddress
            return path.withCString { pathPtr in
                nyzro_vfs_read_entry(h, pathPtr, dst, size, &written)
            }
        }
        guard rc == 0 else {
            throw NyzroError.ffiError(code: rc, message: nyzroLastErrorString())
        }
        if written < size {
            data.removeSubrange(written..<size)
        }
        return data
    }

    public func readRange(path: String, offset: UInt64, length: Int) throws -> Data {
        guard let h = handle else {
            throw NyzroError.ffiError(code: NYZRO_ERR_INVALID_HANDLE, message: "Archive mount is closed")
        }
        if length <= 0 {
            return Data()
        }
        var data = Data(count: length)
        var written: Int = 0
        let rc: Int32 = data.withUnsafeMutableBytes { rawBuf in
            let dst = rawBuf.bindMemory(to: UInt8.self).baseAddress
            return path.withCString { pathPtr in
                nyzro_vfs_read_range(h, pathPtr, offset, length, dst, length, &written)
            }
        }
        guard rc == 0 else {
            throw NyzroError.ffiError(code: rc, message: nyzroLastErrorString())
        }
        if written < length {
            data.removeSubrange(written..<length)
        }
        return data
    }
}

public enum NyzroUpdater {
    public static func applyLocalPatch(optionsJson: String) throws -> String {
        var outPtr: UnsafeMutablePointer<UInt8>?
        var outLen: Int = 0
        let rc = optionsJson.withCString {
            nyzro_updater_apply_local_patch($0, nil, &outPtr, &outLen)
        }
        guard rc == 0 else {
            throw NyzroError.ffiError(code: rc, message: nyzroLastErrorString())
        }
        return nyzroConsumeOwnedString(outPtr, outLen)
    }
}
