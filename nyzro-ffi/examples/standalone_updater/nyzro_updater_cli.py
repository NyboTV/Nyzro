"""Minimal cross-platform Nyzro Standalone Game Updater / Release Manifest Builder."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "python"))
from nyzro_sdk import NyzroSDK  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser(description="Nyzro Standalone Game Updater")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("keygen", help="Generate Ed25519 manifest signing keypair")
    c = sub.add_parser("apply-online", help="Check manifest & apply delta/full update")
    c.add_argument("--manifest", required=True)
    c.add_argument("--current-version", required=True)
    c.add_argument("--target", required=True)
    c.add_argument("--pubkey", default=None)
    lp = sub.add_parser("apply-local", help="Apply offline .nyzd patch file or folder")
    lp.add_argument("--target", required=True)
    lp.add_argument("--patch", required=True)
    args = p.parse_args()

    sdk = NyzroSDK()
    if args.cmd == "keygen":
        print(json.dumps(sdk.updater_keygen(), indent=2))
    elif args.cmd == "apply-online":
        plan = sdk.updater_check(args.manifest, args.current_version, public_key_b64=args.pubkey)
        print("Plan:", json.dumps(plan, indent=2))
        if plan.get("update_available"):
            rep = sdk.updater_apply(
                args.manifest,
                args.current_version,
                args.target,
                public_key_b64=args.pubkey,
                on_progress=lambda ev: print(f"  {ev.get('phase')}: {ev.get('bytes_done')}/{ev.get('bytes_total')} ({ev.get('speed_mb_s')} MiB/s)"),
            )
            print("Applied:", json.dumps(rep, indent=2))
    elif args.cmd == "apply-local":
        rep = sdk.updater_apply_local_patch(args.target, args.patch)
        print("Patched:", json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
