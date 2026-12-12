# Nyzro Android JNI SDK (Java / Kotlin / libGDX)

`libnyzro_sdk.so` exports `Java_eu_nyeo_nyzro_NyzroSdk_*` JNI symbols directly for `arm64-v8a` and `armeabi-v7a` (zero C++ glue code needed).

## Installation in Gradle / Android Studio / libGDX
1. Copy `bin/android-arm64/libnyzro_sdk.so` -> `app/src/main/jniLibs/arm64-v8a/libnyzro_sdk.so`
2. Copy `bin/android-armv7/libnyzro_sdk.so` -> `app/src/main/jniLibs/armeabi-v7a/libnyzro_sdk.so`
3. Add `NyzroSdk.kt` (or `NyzroSdk.java`) to package `eu.nyeo.nyzro`.
4. Use `NyzroSdk.mountArchive(...)`, `NyzroSdk.vfsReadRange(...)`, `NyzroSdk.updaterCheckJson(...)`, `NyzroSdk.updaterApplyJson(...)`, and `NyzroSdk.updaterApplyLocalPatchJson(...)`.
