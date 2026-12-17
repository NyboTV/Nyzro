#pragma once

#if __has_include("../include/nyzro_sdk.h")
#include "../include/nyzro_sdk.h"
#else
#include "nyzro_sdk.h"
#endif
#include <cstdint>
#include <stdexcept>
#include <string>
#include <vector>

namespace nyzro {

enum class MlMode : uint32_t {
    Auto = 0,
    Fast = 1,
    Lossless = 1,
    Balanced = 2,
    SmartE8M4 = 2,
    Hybrid = 3,
    SmartE8M3 = 4,
    Max = 5,
    MaxCompact = 5,
};

inline std::string lastMlError() {
    const char* err = nyzro_last_error();
    return err ? std::string(err) : std::string("unknown Nyzro ML error");
}

inline std::string packModel(
    const std::string& srcModelPath,
    const std::string& dstNzo,
    MlMode mode = MlMode::Auto,
    uint32_t vramBudgetMb = 0,
    const std::string& password = {},
    uint8_t recoveryPercent = 3
) {
    uint8_t* ptr = nullptr;
    size_t len = 0;
    const char* pw = password.empty() ? nullptr : password.c_str();
    int32_t rc = nyzro_ml_pack_model(
        srcModelPath.c_str(),
        dstNzo.c_str(),
        static_cast<uint32_t>(mode),
        vramBudgetMb,
        pw,
        recoveryPercent,
        &ptr,
        &len
    );
    if (rc != 0) {
        if (ptr) nyzro_free_buffer(ptr, len);
        throw std::runtime_error("nyzro_ml_pack_model failed: " + lastMlError());
    }
    if (!ptr || len == 0) {
        if (ptr) nyzro_free_buffer(ptr, len);
        return "{}";
    }
    std::string report(reinterpret_cast<const char*>(ptr), len);
    nyzro_free_buffer(ptr, len);
    return report;
}

inline std::string packSafetensorsToNzo(
    const std::string& srcSafetensors,
    const std::string& dstNzo,
    MlMode mode = MlMode::Auto,
    uint32_t vramBudgetMb = 0,
    const std::string& password = {},
    uint8_t recoveryPercent = 3
) {
    uint8_t* ptr = nullptr;
    size_t len = 0;
    const char* pw = password.empty() ? nullptr : password.c_str();
    int32_t rc = nyzro_ml_pack_safetensors(
        srcSafetensors.c_str(),
        dstNzo.c_str(),
        static_cast<uint32_t>(mode),
        vramBudgetMb,
        pw,
        recoveryPercent,
        &ptr,
        &len
    );
    if (rc != 0) {
        if (ptr) nyzro_free_buffer(ptr, len);
        throw std::runtime_error("nyzro_ml_pack_safetensors failed: " + lastMlError());
    }
    if (!ptr || len == 0) {
        if (ptr) nyzro_free_buffer(ptr, len);
        return "{}";
    }
    std::string report(reinterpret_cast<const char*>(ptr), len);
    nyzro_free_buffer(ptr, len);
    return report;
}

class MlModel {
public:
    MlModel() = default;
    ~MlModel() { close(); }

    MlModel(const MlModel&) = delete;
    MlModel& operator=(const MlModel&) = delete;

    MlModel(MlModel&& other) noexcept : handle_(other.handle_) { other.handle_ = nullptr; }
    MlModel& operator=(MlModel&& other) noexcept {
        if (this != &other) {
            close();
            handle_ = other.handle_;
            other.handle_ = nullptr;
        }
        return *this;
    }

    static MlModel openNzo(const std::string& nzoPath, const std::string& password = {}) {
        NyzroMlModelHandle* h = nullptr;
        const char* pw = password.empty() ? nullptr : password.c_str();
        int32_t rc = nyzro_ml_open_nzo(nzoPath.c_str(), pw, &h);
        if (rc != 0) {
            throw std::runtime_error("nyzro_ml_open_nzo failed: " + lastMlError());
        }
        return MlModel(h);
    }

    static MlModel openModel(
        const std::string& modelPath,
        MlMode mode = MlMode::Auto,
        uint32_t vramBudgetMb = 0
    ) {
        NyzroMlModelHandle* h = nullptr;
        int32_t rc = nyzro_ml_open_model(
            modelPath.c_str(),
            static_cast<uint32_t>(mode),
            vramBudgetMb,
            &h
        );
        if (rc != 0 || !h) {
            throw std::runtime_error("nyzro_ml_open_model failed: " + lastMlError());
        }
        return MlModel(h);
    }

    static MlModel openSafetensors(
        const std::string& stPath,
        MlMode mode = MlMode::Auto,
        uint32_t vramBudgetMb = 0
    ) {
        NyzroMlModelHandle* h = nullptr;
        int32_t rc = nyzro_ml_open_safetensors(
            stPath.c_str(),
            static_cast<uint32_t>(mode),
            vramBudgetMb,
            &h
        );
        if (rc != 0 || !h) {
            throw std::runtime_error("nyzro_ml_open_safetensors failed: " + lastMlError());
        }
        return MlModel(h);
    }

    void close() noexcept {
        if (handle_) {
            nyzro_ml_close(handle_);
            handle_ = nullptr;
        }
    }

    std::string statsJson() const {
        uint8_t* ptr = nullptr;
        size_t len = 0;
        int32_t rc = nyzro_ml_stats_json(handle_, &ptr, &len);
        if (rc != 0) {
            if (ptr) nyzro_free_buffer(ptr, len);
            throw std::runtime_error("nyzro_ml_stats_json failed: " + lastMlError());
        }
        if (!ptr || len == 0) {
            if (ptr) nyzro_free_buffer(ptr, len);
            return "{}";
        }
        std::string out(reinterpret_cast<const char*>(ptr), len);
        nyzro_free_buffer(ptr, len);
        return out;
    }

    std::vector<float> gemvF32(const std::string& tensorName, const std::vector<float>& x, size_t rows) const {
        std::vector<float> y(rows, 0.0f);
        int32_t rc = nyzro_ml_gemv_f32(
            handle_,
            tensorName.c_str(),
            x.data(),
            x.size(),
            y.data(),
            y.size()
        );
        if (rc != 0) {
            throw std::runtime_error("nyzro_ml_gemv_f32 failed: " + lastMlError());
        }
        return y;
    }

    std::vector<uint16_t> decompressBf16(const std::string& tensorName, size_t numElems) const {
        std::vector<uint16_t> out(numElems, 0);
        size_t written = 0;
        int32_t rc = nyzro_ml_decompress_bf16(
            handle_,
            tensorName.c_str(),
            out.data(),
            out.size(),
            &written
        );
        if (rc != 0) {
            throw std::runtime_error("nyzro_ml_decompress_bf16 failed: " + lastMlError());
        }
        out.resize(written);
        return out;
    }

private:
    explicit MlModel(NyzroMlModelHandle* h) : handle_(h) {}
    NyzroMlModelHandle* handle_ = nullptr;
};

/// Tensor-aware AI/ML model delta patching & Zero-Disk tensor streaming (#8).
class MlStreamReader final {
public:
    MlStreamReader() = default;
    ~MlStreamReader() noexcept { close(); }
    MlStreamReader(const MlStreamReader&) = delete;
    MlStreamReader& operator=(const MlStreamReader&) = delete;
    MlStreamReader(MlStreamReader&& other) noexcept : handle_(other.handle_) { other.handle_ = nullptr; }
    MlStreamReader& operator=(MlStreamReader&& other) noexcept {
        if (this != &other) {
            close();
            handle_ = other.handle_;
            other.handle_ = nullptr;
        }
        return *this;
    }

    static std::string createDeltaPatch(
        const std::string& oldNzo,
        const std::string& newNzo,
        const std::string& outPatch,
        const std::string& password = ""
    ) {
        uint8_t* ptr = nullptr;
        size_t len = 0;
        const char* pw = password.empty() ? nullptr : password.c_str();
        int32_t rc = nyzro_ml_create_delta_patch(
            oldNzo.c_str(), newNzo.c_str(), outPatch.c_str(), pw, &ptr, &len
        );
        if (rc != 0) {
            if (ptr) nyzro_free_buffer(ptr, len);
            throw std::runtime_error("nyzro_ml_create_delta_patch failed: " + lastMlError());
        }
        std::string out = (ptr && len > 0) ? std::string(reinterpret_cast<const char*>(ptr), len) : "{}";
        if (ptr) nyzro_free_buffer(ptr, len);
        return out;
    }

    static std::string applyDeltaPatch(
        const std::string& oldNzo,
        const std::string& patchPath,
        const std::string& outNewNzo,
        const std::string& password = ""
    ) {
        uint8_t* ptr = nullptr;
        size_t len = 0;
        const char* pw = password.empty() ? nullptr : password.c_str();
        int32_t rc = nyzro_ml_apply_delta_patch(
            oldNzo.c_str(), patchPath.c_str(), outNewNzo.c_str(), pw, &ptr, &len
        );
        if (rc != 0) {
            if (ptr) nyzro_free_buffer(ptr, len);
            throw std::runtime_error("nyzro_ml_apply_delta_patch failed: " + lastMlError());
        }
        std::string out = (ptr && len > 0) ? std::string(reinterpret_cast<const char*>(ptr), len) : "{}";
        if (ptr) nyzro_free_buffer(ptr, len);
        return out;
    }

    static MlStreamReader open(
        const std::string& nzoPath,
        const std::string& password = "",
        uint32_t cacheMb = 64
    ) {
        NyzroMlStreamHandle* h = nullptr;
        const char* pw = password.empty() ? nullptr : password.c_str();
        int32_t rc = nyzro_ml_stream_open(nzoPath.c_str(), pw, cacheMb, &h);
        if (rc != 0 || !h) {
            throw std::runtime_error("nyzro_ml_stream_open failed: " + lastMlError());
        }
        return MlStreamReader(h);
    }

    void close() noexcept {
        if (handle_) {
            nyzro_ml_stream_close(handle_);
            handle_ = nullptr;
        }
    }

    int64_t tensorCount() const {
        return nyzro_ml_stream_tensor_count(handle_);
    }

    std::string manifestJson() const {
        uint8_t* ptr = nullptr;
        size_t len = 0;
        int32_t rc = nyzro_ml_stream_manifest_json(handle_, &ptr, &len);
        if (rc != 0) {
            if (ptr) nyzro_free_buffer(ptr, len);
            throw std::runtime_error("nyzro_ml_stream_manifest_json failed: " + lastMlError());
        }
        std::string out = (ptr && len > 0) ? std::string(reinterpret_cast<const char*>(ptr), len) : "{}";
        if (ptr) nyzro_free_buffer(ptr, len);
        return out;
    }

    std::vector<uint8_t> readTensorBytes(const std::string& tensorName) const {
        uint8_t* ptr = nullptr;
        size_t len = 0;
        int32_t rc = nyzro_ml_stream_read_tensor_bytes(handle_, tensorName.c_str(), &ptr, &len);
        if (rc != 0) {
            if (ptr) nyzro_free_buffer(ptr, len);
            throw std::runtime_error("nyzro_ml_stream_read_tensor_bytes failed: " + lastMlError());
        }
        std::vector<uint8_t> out;
        if (ptr && len > 0) {
            out.assign(ptr, ptr + len);
        }
        if (ptr) nyzro_free_buffer(ptr, len);
        return out;
    }

    std::vector<float> readTensorF32(const std::string& tensorName, size_t numElems) const {
        std::vector<float> out(numElems, 0.0f);
        size_t written = 0;
        int32_t rc = nyzro_ml_stream_read_tensor_f32(
            handle_, tensorName.c_str(), out.data(), out.size(), &written
        );
        if (rc != 0) {
            throw std::runtime_error("nyzro_ml_stream_read_tensor_f32 failed: " + lastMlError());
        }
        out.resize(written);
        return out;
    }

private:
    explicit MlStreamReader(NyzroMlStreamHandle* h) : handle_(h) {}
    NyzroMlStreamHandle* handle_ = nullptr;
};

} // namespace nyzro
