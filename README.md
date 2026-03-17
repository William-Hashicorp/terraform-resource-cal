# Terraform resource counter (from `.tfstate`)

This repo contains a small Python script to **count resources in Terraform state files** (`.tfstate`) across a directory tree.

## What it counts

Terraform state files contain a top-level `resources` array. This script reports counts for both:

- **Blocks**: number of entries in `resources[]` (one per resource address in the state)
- **Instances**: total number of items in `resources[].instances[]` (useful when `count` / `for_each` creates multiple instances)

It reports these separately for:

- **managed** resources (`mode == "managed"`)
- **data** resources (`mode == "data"`)

## Requirements

- Python 3 (no third-party dependencies)

## Usage

Search recursively from the current directory (default):

```bash
python3 count_terraform_resources.py
```

Search a specific directory:

```bash
python3 count_terraform_resources.py --path /path/to/states
```

Control parallelism (useful when you have many state files):

```bash
python3 count_terraform_resources.py --path . --workers 8
```

## Example output

```
.: 5 managed blocks, 4 managed instances; 2 data blocks, 2 data instances
temp: 5 managed blocks, 5 managed instances; 1 data blocks, 1 data instances
Total: 10 managed blocks, 9 managed instances; 3 data blocks, 3 data instances
```

## Notes

- The script looks for files ending in `.tfstate` under `--path` (recursive).
- If a `.tfstate` file is unreadable or invalid JSON, it is skipped.

