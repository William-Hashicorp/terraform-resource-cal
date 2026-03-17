import argparse
import json
import os
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Counts:
    managed_blocks: int = 0
    managed_instances: int = 0
    data_blocks: int = 0
    data_instances: int = 0

    def __add__(self, other: "Counts") -> "Counts":
        return Counts(
            managed_blocks=self.managed_blocks + other.managed_blocks,
            managed_instances=self.managed_instances + other.managed_instances,
            data_blocks=self.data_blocks + other.data_blocks,
            data_instances=self.data_instances + other.data_instances,
        )


def iter_tfstate_files(root: Path) -> Iterable[Path]:
    # Fast globbing without following symlinks unless user explicitly points at them.
    yield from root.rglob("*.tfstate")


def count_tfstate(path: Path) -> Counts:
    try:
        with path.open("r", encoding="utf-8") as f:
            state_data = json.load(f)
    except (OSError, json.JSONDecodeError):
        # Skip unreadable/bad state files rather than failing the whole run.
        return Counts()

    resources = state_data.get("resources", [])
    managed_blocks = managed_instances = 0
    data_blocks = data_instances = 0

    for r in resources:
        mode = r.get("mode")
        instances = r.get("instances") or []
        if mode == "managed":
            managed_blocks += 1
            managed_instances += len(instances)
        elif mode == "data":
            data_blocks += 1
            data_instances += len(instances)

    return Counts(
        managed_blocks=managed_blocks,
        managed_instances=managed_instances,
        data_blocks=data_blocks,
        data_instances=data_instances,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Count Terraform resources from .tfstate files (blocks and instances)."
    )
    parser.add_argument(
        "--path",
        default=".",
        help="Root directory to search for .tfstate files (default: current directory).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=min(32, (os.cpu_count() or 4) * 4),
        help="Number of worker threads used to parse files (default: ~4x CPU, max 32).",
    )
    args = parser.parse_args()

    root = Path(args.path)
    tfstates = list(iter_tfstate_files(root))
    if not tfstates:
        print(f"No .tfstate files found under: {root}")
        return 0

    per_folder: dict[str, Counts] = defaultdict(Counts)
    total = Counts()

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        fut_to_path = {ex.submit(count_tfstate, p): p for p in tfstates}
        for fut in as_completed(fut_to_path):
            p = fut_to_path[fut]
            c = fut.result()
            if c == Counts():
                continue
            folder = str(p.parent)
            per_folder[folder] = per_folder[folder] + c
            total = total + c

    for folder in sorted(per_folder.keys()):
        c = per_folder[folder]
        print(
            f"{folder}: "
            f"{c.managed_blocks} managed blocks, {c.managed_instances} managed instances; "
            f"{c.data_blocks} data blocks, {c.data_instances} data instances"
        )

    print(
        "Total: "
        f"{total.managed_blocks} managed blocks, {total.managed_instances} managed instances; "
        f"{total.data_blocks} data blocks, {total.data_instances} data instances"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())