from __future__ import annotations

import argparse
import csv
import os
import sys
from pathlib import Path

from .config import ConfigError, load_config
from .journal import EntryError, parse, summarize


def check(config_path: Path) -> int:
    try:
        cfg = load_config(config_path)
    except ConfigError as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1
    cfg.data_dir.mkdir(parents=True, exist_ok=True)
    print(f"[ok] config valid, data directory ready: {cfg.data_dir}")
    return 0


def run_screen(config_path: Path, input_path: Path, out_path: Path) -> int:
    if os.name == "nt":
        # Le tampon de session est pose par le script vendore ; sans lui le
        # journal refuse d'ecrire (comme l'ecran memecoin).
        from . import session
        worked, note = session.run()
        if not worked:
            print(f"[error] session stamp missing ({note}): run bootstrap once", file=sys.stderr)
            return 1
    cfg = load_config(config_path)
    cfg.data_dir.mkdir(parents=True, exist_ok=True)
    try:
        entries = parse(input_path.read_text(encoding="utf-8").splitlines())
    except (OSError, EntryError) as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1
    row = summarize(entries)
    new = not out_path.exists()
    with out_path.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["date", "markets", "top", "note"])
        if new:
            w.writeheader()
        w.writerow(row)
    print(f"[ok] {row['markets']} markets -> {out_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="polymarket-odds")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("config-check")
    c.add_argument("--config", default="config.yaml")
    s = sub.add_parser("screen")
    s.add_argument("--config", default="config.yaml")
    s.add_argument("--input", default="markets.csv")
    s.add_argument("--out", default="journal.csv")
    args = p.parse_args(argv)
    if args.cmd == "config-check":
        return check(Path(args.config))
    return run_screen(Path(args.config), Path(args.input), Path(args.out))
