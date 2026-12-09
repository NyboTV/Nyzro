# Nyzro Commercial SDK License — Game Engines, AI & Enterprise

> **Copyright (c) 2026 NYEO Digital - Inh. Nico Eichhorn. All Rights Reserved.**  
> **Licensor:** NYEO Digital — Inh. Nico Eichhorn, Umländerwiek links 61, 26871 Papenburg, Germany  
> **Commercial Licensing:** `info@nyeo.eu` · **VAT ID:** `DE458572051`  
> **SPDX License Identifier:** `LicenseRef-NYEO-Nyzro-Commercial-SDK`

---

> **Binding Original Text:**  
> This English-language Commercial SDK License is the sole, legally binding original agreement governing the use of the Nyzro SDK.

---

## 1. Scope (Covered SDK Components)
This Commercial SDK License governs all developer and runtime components of the **Nyzro SDK**, specifically:
- Shared Library / Binary Component: `nyzro_sdk.dll` (and any `libnyzro_sdk.so` / `libnyzro_sdk.dylib` builds)
- Import Library: `nyzro_sdk.lib`
- C/C++ Headers & Game-Engine VFS Wrappers: `nyzro_sdk.h`, `NyzroGameVfs.hpp`
- .NET / Unity / Godot C# Bindings & Unity UPM Package: `NyzroSdk.cs`, `unity/` (`NyzroVfsManager.cs`, `NyzroAssetBundleLoader.cs`, `NyzroBuildPackerWindow.cs`)
- Python Bindings: `nyzro_sdk.py`
- All FFI, Zero-Disk VFS Mount, Binary Delta Patch (`.nyzd`), In-Memory Buffer (`NYZB`), Profiling, Encryption, and FEC APIs (`nyzro_*`).

## 2. 30-Day Free Local Evaluation & Prototyping (No License Key Required)
Natural persons, studios, and development teams may download, integrate, and test the Nyzro SDK **free of charge for up to 30 calendar days without requesting a license key** on local development machines strictly for **internal evaluation, benchmarking, functional verification, and local prototyping**, provided that:
- all evaluation builds run locally with zero cloud DRM or telemetry (unlicensed evaluation prints a single console/stderr evaluation notice and reports `"sdk_licensed": false` in JSON metadata);
- there is **NO redistribution** of `nyzro_sdk.dll`, `nyzro_sdk.lib`, headers, or bindings/wrappers to third parties or end users;
- the SDK is NOT shipped, published, or deployed in public builds, demos, Early Access releases, storefronts (e.g., Steam, Epic, consoles, mobile app stores), AI production pipelines, or live/production servers.

To extend a local evaluation beyond 30 days or obtain a Commercial SDK License, contact **`info@nyeo.eu`** (licenses are issued offline as cryptographically signed Ed25519 `NYZLIC-1` tokens delivered via email).

## 3. Mandatory Paid Commercial SDK License for Release or Production
Shipping, distributing, deploying, or operating the Nyzro SDK beyond purely local development evaluation requires a **paid Nyzro Commercial SDK License** obtained in advance in writing from **NYEO Digital (`info@nyeo.eu`)**. This expressly includes:

1. **Video Games & Game Engines (Indie / AA / AAA):** Integrating, bundling, or shipping `nyzro_sdk.dll` or Zero-Disk VFS Mount APIs in any commercially or publicly distributed game across PC, Console, or Mobile (Unreal Engine, Unity, Godot, or custom C++/Rust engines).
2. **Commercial Software Applications:** Distributing or embedding the SDK inside commercial or business-used desktop, client, or tool applications.
3. **AI/ML Production Pipelines:** Operating Nyzro tensor/checkpoint/buffer compression (`Safetensors`, `GGUF`, `PyTorch`, `ONNX`) or dataset infrastructures in production training, inference, or dataset serving pipelines.
4. **Enterprise & Server Infrastructure:** Operating the SDK in data centers, cloud backends, CI/CD systems, backup servers, or SaaS platforms.

For Commercial SDK licensing tiers (Indie Per-Title, Studio AA/AAA, Enterprise Server/AI) and custom OEM terms, contact **`info@nyeo.eu`**.

## 4. Strict Prohibitions (§§ 69c et seq. UrhG)
Without a valid Commercial SDK License agreement, you **MUST NOT**:
- publicly provide, distribute, or offer `nyzro_sdk.dll` or derived SDK artifacts as a standalone SDK or competing library/product;
- patch, modify, reverse engineer, or decompile SDK binaries, except solely to the extent mandatorily permitted by statutory law under **Sec. 69e German Copyright Act (UrhG) / EU Directive 2009/24/EC** for interoperability after prior written request to the Licensor;
- provide the VFS or compression APIs as a hosted compression service for third parties;
- remove or obscure NYEO Digital copyright or commercial license headers from `nyzro_sdk.h`, `NyzroGameVfs.hpp`, `NyzroSdk.cs`, `nyzro_sdk.py`, or SDK binaries.

## 5. Warranty, Liability Limitation, Governing Law & Exclusive Venue
1. For free local evaluation, the statutory liability limitations for gratuitous transfer under **§§ 521 et seq. German Civil Code (BGB)** apply (liability solely for intent, gross negligence, injury to life/body/health, and mandatory statutory liability). Commercial licenses are additionally governed by the respective written license agreements.
2. This Agreement is governed exclusively by the **laws of the Federal Republic of Germany**, excluding the UN Convention on Contracts for the International Sale of Goods (UN CISG).
3. Exclusive venue (where legally permissible) is **Papenburg, Germany**.
