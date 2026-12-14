#!/usr/bin/env python3
"""将 coursekit-contracts 真源的 schemas 与 fixtures 同步至下游仓库并维护 SHA-256 锁清单。"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parent.parent
MANAGED_DIRS = ("schemas", "fixtures")


def _sha256_bytes(data: bytes) -> str:
    """计算字节序列的十六进制 SHA-256 摘要。"""
    return hashlib.sha256(data).hexdigest()


def collect_contract_files(root: Path) -> dict[str, Path]:
    """收集指定根目录下所有受管契约文件的相对路径映射。"""
    mapping: dict[str, Path] = {}
    for subdir in MANAGED_DIRS:
        base = root / subdir
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if path.is_file():
                rel = path.relative_to(root).as_posix()
                mapping[rel] = path
    return mapping


def sync_to_target(target_repo: Path, source_root: Path = SOURCE_ROOT) -> dict[str, str]:
    """复制契约真源的 schemas 与 fixtures 至下游仓库 contracts/ 并生成 contracts.lock.json。"""
    contracts_dir = target_repo / "contracts"
    contracts_dir.mkdir(parents=True, exist_ok=True)
    for subdir in MANAGED_DIRS:
        dst_sub = contracts_dir / subdir
        if dst_sub.exists():
            shutil.rmtree(dst_sub)

    hashes: dict[str, str] = {}
    for rel, src in collect_contract_files(source_root).items():
        data = src.read_bytes()
        dst = contracts_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        hashes[rel] = _sha256_bytes(data)

    lock_payload = {
        "schema_version": "1.0",
        "files": dict(sorted(hashes.items())),
    }
    lock_path = contracts_dir / "contracts.lock.json"
    lock_path.write_text(json.dumps(lock_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return hashes


def verify_target(target_repo: Path, source_root: Path | None = None) -> list[str]:
    """校验下游仓库 contracts/ 与 contracts.lock.json（以及可选真源）是否逐字节一致。"""
    contracts_dir = target_repo / "contracts"
    lock_path = contracts_dir / "contracts.lock.json"
    if not lock_path.exists():
        return [f"缺少锁文件：{lock_path}"]

    lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
    locked_files: dict[str, str] = lock_data.get("files", {})
    actual_files = collect_contract_files(contracts_dir)
    errors: list[str] = []

    for rel, expected_sha in locked_files.items():
        if rel not in actual_files:
            errors.append(f"缺失受管契约文件：{rel}")
            continue
        actual_sha = _sha256_bytes(actual_files[rel].read_bytes())
        if actual_sha != expected_sha:
            errors.append(f"SHA-256 不一致：{rel} (expected={expected_sha[:12]}, actual={actual_sha[:12]})")

    for rel in actual_files:
        if rel not in locked_files:
            errors.append(f"存在未登记的多余契约文件：{rel}")

    if source_root is not None:
        upstream = collect_contract_files(source_root)
        for rel, src in upstream.items():
            src_sha = _sha256_bytes(src.read_bytes())
            if locked_files.get(rel) != src_sha:
                errors.append(f"锁文件与真源漂移：{rel}")
        for rel in locked_files:
            if rel not in upstream:
                errors.append(f"锁文件含真源已删除文件：{rel}")

    return errors


def main() -> int:
    """命令行入口：同步或校验契约锁文件。"""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="同步或校验 coursekit-contracts 契约目录")
    parser.add_argument("--target", required=True, help="目标仓库根目录路径")
    parser.add_argument("--verify", action="store_true", help="仅校验目标仓库 contracts/ 与 lock 是否一致")
    parser.add_argument("--check-upstream", action="store_true", help="校验时同时比对契约真源仓")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if args.verify:
        errs = verify_target(target, SOURCE_ROOT if args.check_upstream else None)
        if errs:
            for item in errs:
                print(f"[ERR] {item}", file=sys.stderr)
            return 1
        print(f"[OK] {target / 'contracts'} 契约锁定校验通过")
        return 0

    hashes = sync_to_target(target)
    print(f"[OK] 已同步 {len(hashes)} 份契约文件至 {target / 'contracts'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
