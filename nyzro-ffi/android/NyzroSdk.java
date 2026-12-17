package eu.nyeo.nyzro;

public final class NyzroSdk {
    static {
        System.loadLibrary("nyzro_sdk");
    }

    private NyzroSdk() {}

    public static native String nativeVersion();
    public static native String nativeLastError();
    public static native long nativeMountArchive(String archivePath, String password, int cacheMb);
    public static native void nativeUnmountArchive(long handle);
    public static native String nativeVfsListDirJson(long handle, String prefix);
    public static native byte[] nativeVfsReadRange(long handle, String relPath, long offset, int length);
    public static native String nativeApplyDeltaPatch(String oldNzo, String patchNyzd, String outNzo, String optsJson);
    public static native int nativeSetLicenseKey(String licenseKey);
    public static native int nativeClearLicenseKey();
    public static native int nativeSetAppId(String appId);
    public static native String nativeGetLicenseStatusJson();
    public static native String nativeUpdaterCheckJson(String optsJson);
    public static native String nativeUpdaterApplyJson(String optsJson);
    public static native String nativeUpdaterApplyLocalPatchJson(String optsJson);
}
