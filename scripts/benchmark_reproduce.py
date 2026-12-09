"""
Reproducible Public Benchmark Harness for Nyzro (.nzo) & Game VFS SDK.

Compares Nyzro (`fast`, `optimal`, `max`, `game-vfs`) with `--no-calibration` against native
competitors installed on your system:
  - 7-Zip (`7z.exe` / `7za.exe` with `-t7z -mx=5` and `-t7z -mx=9`)
  - Zstandard (`zstd.exe` with `-3`, `-9`, `-12`, `-19`, and `--ultra -22` over `tar`)
  - LZ4 (`lz4.exe` with `-1` and `-9` over `tar` as Unity-style LZ4 baseline)
  - WinRAR (`Rar.exe` with `-m3` and `-m5 -s`, optional proprietary baseline)

Also optionally measures Zero-Disk Game VFS mount latency, cold single-thread reads,
and warm 8-thread concurrent reads via `nyzro_sdk.dll` (`use_gpu=False`).
(Binary `.nyzd` delta patches are measured separately via `nyzro diff` / `nyzro apply-patch`.)

Example:
  python scripts/benchmark_reproduce.py --corpus C:/path/to/Silesia --json-out bench.json
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Optional


def find_exe(explicit: Optional[str], candidates: list[str]) -> Optional[Path]:
    if explicit is not None:
        raw = explicit.strip()
        if not raw or raw.lower() == "none":
            return None
        p = Path(raw)
        return p if p.is_file() else None
    for cand in candidates:
        p = Path(cand)
        if p.is_file():
            return p
        resolved = shutil.which(cand)
        if resolved:
            return Path(resolved)
    return None


def corpus_raw_bytes(src: Path) -> int:
    if src.is_file():
        return src.stat().st_size
    return sum(p.stat().st_size for p in src.rglob("*") if p.is_file())


def run_timed(cmd: list[str], cwd: Optional[Path] = None) -> float:
    t0 = time.perf_counter()
    proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    dt = time.perf_counter() - t0
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{err}")
    return dt


def run_pipe_timed(cmd1: list[str], cmd2: list[str], cwd: Optional[Path] = None) -> float:
    t0 = time.perf_counter()
    p1 = subprocess.Popen(cmd1, cwd=str(cwd) if cwd else None, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p2 = subprocess.Popen(cmd2, cwd=str(cwd) if cwd else None, stdin=p1.stdout, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert p1.stdout is not None
    p1.stdout.close()
    _, err2 = p2.communicate()
    err1 = p1.stderr.read() if p1.stderr is not None else b""
    rc1 = p1.wait()
    dt = time.perf_counter() - t0
    if rc1 != 0 or p2.returncode != 0:
        raise RuntimeError(
            f"Pipeline failed ({rc1}/{p2.returncode}): {err1.decode(errors='replace')} | {err2.decode(errors='replace')}"
        )
    return dt


def tar_zstd_pack_cmd_pipe(tar_exe: Path, src: Path, zstd_exe: Path, args: list[str], out_path: Path, cwd: Path) -> float:
    return run_pipe_timed(
        [str(tar_exe), "-cf", "-", src.name],
        [str(zstd_exe), *args, "-T0", "-f", "-q", "-o", str(out_path)],
        cwd=cwd,
    )


def zstd_tar_unpack_pipe(zstd_exe: Path, arch: Path, tar_exe: Path, out_dir: Path) -> float:
    return run_pipe_timed(
        [str(zstd_exe), "-d", "-c", str(arch)],
        [str(tar_exe), "-xf", "-", "-C", str(out_dir)],
    )


def lz4_pack_pipe(tar_exe: Path, src: Path, lz4_exe: Path, level_flag: str, out_path: Path, cwd: Path) -> float:
    return run_pipe_timed(
        [str(tar_exe), "-cf", "-", src.name],
        [str(lz4_exe), level_flag, "-f", "-q", "-", str(out_path)],
        cwd=cwd,
    )


def lz4_unpack_pipe(lz4_exe: Path, arch: Path, tar_exe: Path, out_dir: Path) -> float:
    return run_pipe_timed(
        [str(lz4_exe), "-d", "-c", str(arch)],
        [str(tar_exe), "-xf", "-", "-C", str(out_dir)],
    )


def measure_vfs_sdk(sdk_py_dir: Path, sdk_dll: Path, archive_path: Path, threads: int = 8) -> dict[str, Any]:
    sys.path.insert(0, str(sdk_py_dir))
    from nyzro_sdk import NyzroSDK  # type: ignore

    sdk = NyzroSDK(str(sdk_dll))
    t0 = time.perf_counter()
    with sdk.mount(str(archive_path), use_gpu=False, cache_mb=256) as m:
        mount_ms = (time.perf_counter() - t0) * 1000.0
        entries: list[tuple[str, int]] = []
        for i in range(m.entry_count()):
            p = m.entry_path_at(i)
            if p.endswith("/"):
                continue
            info = m.entry_info(p)
            if info.get("entry_kind", "File") == "File":
                entries.append((p, int(info.get("original_size", m.entry_size(p)))))

        cold_bufs = {rel: bytearray(sz) for rel, sz in entries if sz > 0}
        cold_bytes = 0
        t1 = time.perf_counter()
        for rel, sz in entries:
            if sz > 0:
                cold_bytes += m.read_into(rel, cold_bufs[rel])
        cold_dt = max(time.perf_counter() - t1, 1e-6)
        del cold_bufs

        def worker(_idx: int) -> int:
            lb = {rel: bytearray(sz) for rel, sz in entries if sz > 0}
            tot = 0
            for rel, sz in entries:
                if sz > 0:
                    tot += m.read_into(rel, lb[rel])
            return tot

        t2 = time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=threads) as pool:
            warm_bytes = sum(pool.map(worker, range(threads)))
        warm_dt = max(time.perf_counter() - t2, 1e-6)

    return {
        "mount_ms": round(mount_ms, 2),
        "cold_mib_s": round((cold_bytes / (1024 * 1024)) / cold_dt, 1),
        f"warm{threads}_mib_s": round((warm_bytes / (1024 * 1024)) / warm_dt, 1),
        "raw_bytes_read": cold_bytes,
    }


def make_record(
    raw_bytes: int,
    size_bytes: int,
    pack_samples: list[float],
    unpack_samples: list[float],
    verify_samples: Optional[list[float]] = None,
) -> dict[str, Any]:
    raw_mib = raw_bytes / (1024 * 1024)
    pack_s = float(statistics.median(pack_samples))
    unpack_s = float(statistics.median(unpack_samples))
    rec: dict[str, Any] = {
        "size_bytes": size_bytes,
        "size_mib": round(size_bytes / (1024 * 1024), 2),
        "ratio_pct": round(size_bytes * 100.0 / raw_bytes, 2),
        "pack_s": round(pack_s, 2),
        "unpack_s": round(unpack_s, 2),
        "unpack_mib_s": round(raw_mib / max(unpack_s, 1e-6), 1),
    }
    if len(pack_samples) > 1:
        rec["runs"] = len(pack_samples)
        rec["pack_s_range"] = [round(min(pack_samples), 2), round(max(pack_samples), 2)]
        rec["unpack_s_range"] = [round(min(unpack_samples), 2), round(max(unpack_samples), 2)]
    if verify_samples:
        verify_s = float(statistics.median(verify_samples))
        rec["verify_s"] = round(verify_s, 2)
        rec["verify_mib_s"] = round(raw_mib / max(verify_s, 1e-6), 1)
    return rec


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Reproducible Nyzro vs native archiver benchmark harness.")
    parser.add_argument("--corpus", type=Path, required=True, help="File or directory to benchmark")
    parser.add_argument("--nyzro", type=str, default=None, help="Path to nyzro.exe")
    parser.add_argument("--sdk-dll", type=str, default=None, help="Optional path to nyzro_sdk.dll for Game VFS benchmark")
    parser.add_argument("--sevenzip", type=str, default=None, help="Optional path to 7za.exe / 7z.exe (or 'none' to skip)")
    parser.add_argument("--zstd", type=str, default=None, help="Optional path to zstd.exe (or 'none' to skip)")
    parser.add_argument("--lz4", type=str, default=None, help="Optional path to lz4.exe (or 'none' to skip)")
    parser.add_argument("--rar", type=str, default=None, help="Optional path to Rar.exe (or 'none' to skip)")
    parser.add_argument("--profiles", default="fast,optimal,max,game-vfs", help="Comma-separated Nyzro profiles")
    parser.add_argument("--sevenzip-levels", default="5,9", help="Comma-separated 7-Zip -mx levels (e.g. '5,9' or '5' or '')")
    parser.add_argument("--runs", type=int, default=1, help="Number of timed repetitions per benchmark entry (reports median when > 1)")
    parser.add_argument("--verify-mode", default="full", choices=["skip", "ram", "full"], help="Nyzro write verify mode")
    parser.add_argument("--include-fast-skip", action="store_true", help="Also benchmark `fast --verify skip`")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON output file path")
    args = parser.parse_args()

    src = args.corpus.resolve()
    if not src.exists():
        print(f"ERROR: Corpus path not found: {src}", file=sys.stderr)
        return 2
    if args.runs < 1:
        print("ERROR: --runs must be >= 1", file=sys.stderr)
        return 2

    nyzro_exe = find_exe(
        args.nyzro,
        [str(repo_root / "target" / "release" / "nyzro.exe"), str(repo_root / "nyzro.exe"), "nyzro.exe", "nyzro"],
    )
    if nyzro_exe is None:
        print("ERROR: Could not locate nyzro executable (pass --nyzro).", file=sys.stderr)
        return 2

    sdk_dll = find_exe(args.sdk_dll, [str(repo_root / "target" / "release" / "nyzro_sdk.dll"), str(repo_root / "nyzro_sdk.dll")])
    sevenzip_exe = find_exe(
        args.sevenzip,
        [
            "7z.exe",
            "7za.exe",
            r"C:\Program Files\7-Zip\7z.exe",
            r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe",
        ],
    )
    zstd_exe = find_exe(args.zstd, ["zstd.exe"])
    lz4_exe = find_exe(args.lz4, ["lz4.exe"])
    rar_exe = find_exe(args.rar, ["Rar.exe", r"C:\Program Files\WinRAR\Rar.exe"])
    tar_exe = find_exe(None, [r"C:\Windows\System32\tar.exe", "tar.exe", "tar"])

    raw_bytes = corpus_raw_bytes(src)
    raw_mib = raw_bytes / (1024 * 1024)
    nyzro_ver = subprocess.check_output([str(nyzro_exe), "--version"], text=True).strip()

    report: dict[str, Any] = {
        "system": {
            "os": platform.platform(),
            "cpu_count": os.cpu_count(),
            "nyzro_version": nyzro_ver,
            "verify_mode": args.verify_mode,
            "runs": args.runs,
        },
        "corpus": src.name,
        "raw_bytes": raw_bytes,
        "raw_mib": round(raw_mib, 2),
        "runs": {},
    }

    runs_note = f", {args.runs}x median" if args.runs > 1 else ""
    print(f"# Nyzro Benchmark ({nyzro_ver}) — {src.name} ({raw_mib:.2f} MiB, {raw_bytes:,} B{runs_note})")
    print(f"Tools: nyzro={nyzro_exe.name}, 7z={sevenzip_exe}, zstd={zstd_exe}, lz4={lz4_exe}, rar={rar_exe}\n")

    with tempfile.TemporaryDirectory(prefix="nyzro_bench_") as tmp_str:
        tmp = Path(tmp_str)
        profiles = [p.strip() for p in args.profiles.split(",") if p.strip()]
        specs: list[tuple[str, str, str]] = [(p, args.verify_mode, f"nyzro_{p.replace('-', '_')}") for p in profiles]
        if args.include_fast_skip and "fast" in profiles and args.verify_mode != "skip":
            specs.insert(1, ("fast", "skip", "nyzro_fast_skip"))

        for prof, vmode, label in specs:
            arch = tmp / f"{label}.nzo"
            out_dir = tmp / f"out_{label}"
            pack_samples: list[float] = []
            unpack_samples: list[float] = []
            verify_samples: list[float] = []
            vfs_samples: list[dict[str, Any]] = []
            sz = 0
            for _rep in range(args.runs):
                arch.unlink(missing_ok=True)
                shutil.rmtree(out_dir, ignore_errors=True)
                pack_s = run_timed([
                    str(nyzro_exe), "pack", str(src), "-o", str(arch),
                    "-p", prof, "--verify", vmode, "--no-calibration", "--json"
                ])
                sz = arch.stat().st_size
                unpack_s = run_timed([str(nyzro_exe), "unpack", str(arch), "-o", str(out_dir), "--overwrite", "overwrite", "--json"])
                verify_s = run_timed([str(nyzro_exe), "verify", str(arch), "--json"])
                pack_samples.append(pack_s)
                unpack_samples.append(unpack_s)
                verify_samples.append(verify_s)
                if prof == "game-vfs" and sdk_dll is not None:
                    sdk_py_dir = repo_root / "nyzro-ffi" / "python"
                    if (sdk_py_dir / "nyzro_sdk.py").is_file():
                        vfs_samples.append(measure_vfs_sdk(sdk_py_dir, sdk_dll, arch))
                shutil.rmtree(out_dir, ignore_errors=True)
                arch.unlink(missing_ok=True)
            rec = make_record(raw_bytes, sz, pack_samples, unpack_samples, verify_samples)
            if vfs_samples:
                rec["vfs"] = {
                    "mount_ms": round(float(statistics.median(v["mount_ms"] for v in vfs_samples)), 2),
                    "cold_mib_s": round(float(statistics.median(v["cold_mib_s"] for v in vfs_samples)), 1),
                    "warm8_mib_s": round(float(statistics.median(v["warm8_mib_s"] for v in vfs_samples)), 1),
                    "raw_bytes_read": vfs_samples[0]["raw_bytes_read"],
                }
            report["runs"][label] = rec

        mx_levels = [x.strip() for x in args.sevenzip_levels.split(",") if x.strip()]
        if sevenzip_exe is not None and mx_levels:
            for mx in mx_levels:
                label = f"7z_mx{mx}"
                arch = tmp / f"{label}.7z"
                out_dir = tmp / f"out_{label}"
                pack_samples = []
                unpack_samples = []
                sz = 0
                for _rep in range(args.runs):
                    arch.unlink(missing_ok=True)
                    shutil.rmtree(out_dir, ignore_errors=True)
                    out_dir.mkdir(parents=True, exist_ok=True)
                    pack_s = run_timed([str(sevenzip_exe), "a", "-t7z", f"-mx={mx}", "-mmt=on", str(arch), src.name], cwd=src.parent)
                    sz = arch.stat().st_size
                    unpack_s = run_timed([str(sevenzip_exe), "x", str(arch), f"-o{out_dir}", "-y"])
                    pack_samples.append(pack_s)
                    unpack_samples.append(unpack_s)
                    shutil.rmtree(out_dir, ignore_errors=True)
                    arch.unlink(missing_ok=True)
                report["runs"][label] = make_record(raw_bytes, sz, pack_samples, unpack_samples)

        if zstd_exe is not None and tar_exe is not None:
            for zargs, label in [
                (["-3"], "zstd_3"),
                (["-9"], "zstd_9"),
                (["-12"], "zstd_12"),
                (["-19"], "zstd_19"),
                (["--ultra", "-22"], "zstd_ultra22"),
            ]:
                arch = tmp / f"{label}.tar.zst"
                out_dir = tmp / f"out_{label}"
                pack_samples = []
                unpack_samples = []
                sz = 0
                for _rep in range(args.runs):
                    arch.unlink(missing_ok=True)
                    shutil.rmtree(out_dir, ignore_errors=True)
                    out_dir.mkdir(parents=True, exist_ok=True)
                    pack_s = tar_zstd_pack_cmd_pipe(tar_exe, src, zstd_exe, zargs, arch, src.parent)
                    sz = arch.stat().st_size
                    unpack_s = zstd_tar_unpack_pipe(zstd_exe, arch, tar_exe, out_dir)
                    pack_samples.append(pack_s)
                    unpack_samples.append(unpack_s)
                    shutil.rmtree(out_dir, ignore_errors=True)
                    arch.unlink(missing_ok=True)
                report["runs"][label] = make_record(raw_bytes, sz, pack_samples, unpack_samples)

        if lz4_exe is not None and tar_exe is not None:
            for lflag, label in [("-1", "lz4_1"), ("-9", "lz4_9")]:
                arch = tmp / f"{label}.tar.lz4"
                out_dir = tmp / f"out_{label}"
                pack_samples = []
                unpack_samples = []
                sz = 0
                for _rep in range(args.runs):
                    arch.unlink(missing_ok=True)
                    shutil.rmtree(out_dir, ignore_errors=True)
                    out_dir.mkdir(parents=True, exist_ok=True)
                    pack_s = lz4_pack_pipe(tar_exe, src, lz4_exe, lflag, arch, src.parent)
                    sz = arch.stat().st_size
                    unpack_s = lz4_unpack_pipe(lz4_exe, arch, tar_exe, out_dir)
                    pack_samples.append(pack_s)
                    unpack_samples.append(unpack_s)
                    shutil.rmtree(out_dir, ignore_errors=True)
                    arch.unlink(missing_ok=True)
                report["runs"][label] = make_record(raw_bytes, sz, pack_samples, unpack_samples)

        if rar_exe is not None:
            for rflags, label in [(["-m3"], "winrar_m3"), (["-m5", "-s"], "winrar_m5s")]:
                arch = tmp / f"{label}.rar"
                out_dir = tmp / f"out_{label}"
                pack_samples = []
                unpack_samples = []
                sz = 0
                for _rep in range(args.runs):
                    arch.unlink(missing_ok=True)
                    shutil.rmtree(out_dir, ignore_errors=True)
                    out_dir.mkdir(parents=True, exist_ok=True)
                    cmd = ["a", *(["-r"] if src.is_dir() else []), *rflags, "-idq", str(arch), src.name]
                    pack_s = run_timed([str(rar_exe), *cmd], cwd=src.parent)
                    sz = arch.stat().st_size
                    unpack_s = run_timed([str(rar_exe), "x", "-y", "-idq", str(arch), str(out_dir) + "\\"])
                    pack_samples.append(pack_s)
                    unpack_samples.append(unpack_s)
                    shutil.rmtree(out_dir, ignore_errors=True)
                    arch.unlink(missing_ok=True)
                report["runs"][label] = make_record(raw_bytes, sz, pack_samples, unpack_samples)
                arch.unlink(missing_ok=True)

    print("| Tool / Profile | Size (MiB) | Ratio % | Pack (s) | Unpack (s) | Unpack MiB/s | Verify MiB/s |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for k, r in report["runs"].items():
        vcol = f"{r['verify_mib_s']:.1f}" if "verify_mib_s" in r else "-"
        print(f"| `{k}` | {r['size_mib']:.2f} | {r['ratio_pct']:.2f}% | {r['pack_s']:.2f} | {r['unpack_s']:.2f} | {r['unpack_mib_s']:.1f} | {vcol} |")
        if "vfs" in r:
            v = r["vfs"]
            print(f"  *Game VFS SDK*: mount `{v['mount_ms']} ms`, cold `{v['cold_mib_s']} MiB/s`, warm-8 `{v['warm8_mib_s']} MiB/s`")

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"\nSaved JSON report to {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
