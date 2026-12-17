package eu.nyeo.nyzro

object NyzroSdk {
    init {
        System.loadLibrary("nyzro_sdk")
    }

    external fun nativeVersion(): String
    external fun nativeLastError(): String
    external fun nativeMountArchive(archivePath: String, password: String?, cacheMb: Int): Long
    external fun nativeUnmountArchive(handle: Long)
    external fun nativeVfsListDirJson(handle: Long, prefix: String?): String
    external fun nativeVfsReadRange(handle: Long, relPath: String, offset: Long, length: Int): ByteArray
    external fun nativeApplyDeltaPatch(oldNzo: String, patchNyzd: String, outNzo: String, optsJson: String?): String
    external fun nativeSetLicenseKey(licenseKey: String?): Int
    external fun nativeClearLicenseKey(): Int
    external fun nativeSetAppId(appId: String?): Int
    external fun nativeGetLicenseStatusJson(): String
    external fun nativeUpdaterCheckJson(optsJson: String): String
    external fun nativeUpdaterApplyJson(optsJson: String): String
    external fun nativeUpdaterApplyLocalPatchJson(optsJson: String): String
}
