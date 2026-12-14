#pragma once

#include "../include/nyzro_sdk.h"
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
        if (rc != 0) {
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

} // namespace nyzro
