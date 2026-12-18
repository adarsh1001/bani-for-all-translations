#!/usr/bin/env python3
"""Builds one SQLite file per translation from Shabad OS's data.

Reads the line files in a checkout of shabados/shabados
(database/collections/lines) at the commit pinned in shabados.lock.json, the
same pin as the Bani For All app's gurbani.db, so every line ID matches.

The text is copied exactly as Shabad OS has it: nothing is added, removed or
changed. Builds are deterministic: the same commit gives the same bytes.

Usage:
    python3 tools/build.py --checkout ~/.cache/bani-for-all/shabados
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "shabados.lock.json"
OUT = ROOT / "build"

FORMAT = "bani-for-all-translation"
FORMAT_VERSION = 1

# One entry per file we publish. `asset` is Shabad OS's ID for the source.
TRANSLATIONS = [
    {
        "file": "faridkot-teeka.sqlite",
        "asset": "NKFT",
        "language": "pa",
        "name_en": "Faridkot Wala Teeka",
        "name_pa": "ਫਰੀਦਕੋਟ ਵਾਲਾ ਟੀਕਾ",
        "scripture": "Sri Guru Granth Sahib",
        "credit": (
            "Faridkot Wala Teeka, by Giani Badan Singh and the Nirmala scholars "
            "of Faridkot (written 1877-1883). Digital edition by Bhai "
            "Baljinder Singh (Rara Sahib). Text via Shabad OS."
        ),
        "license": "Public domain",
    },
]

SCHEMA = """
CREATE TABLE meta (
    key TEXT PRIMARY KEY NOT NULL,
    value TEXT NOT NULL
) WITHOUT ROWID;
CREATE TABLE lines (
    line_id TEXT PRIMARY KEY NOT NULL,
    text TEXT NOT NULL
) WITHOUT ROWID;
"""


def read_lines(checkout: Path, asset: str, language: str) -> dict[str, str]:
    lines_dir = checkout / "database" / "collections" / "lines"
    found: dict[str, str] = {}
    for dirpath, _, files in os.walk(lines_dir):
        for name in files:
            if not name.endswith(".toml"):
                continue
            with open(os.path.join(dirpath, name), "rb") as f:
                data = tomllib.load(f)
            texts = [
                c["data"]
                for c in data.get("content", [])
                if c.get("type") == "translation"
                and c.get("language") == language
                and asset in c.get("assets", [])
            ]
            if not texts:
                continue
            if len(texts) > 1:
                sys.exit(f"{name}: {len(texts)} {asset} translations, expected 1")
            found[name.removesuffix(".toml")] = texts[0]
    return found


def build_one(t: dict, lines: dict[str, str], lock: dict) -> Path:
    OUT.mkdir(exist_ok=True)
    path = OUT / t["file"]
    path.unlink(missing_ok=True)
    db = sqlite3.connect(path)
    db.execute("PRAGMA page_size = 4096")
    db.executescript(SCHEMA)
    meta = {
        "format": FORMAT,
        "format_version": str(FORMAT_VERSION),
        "id": t["asset"],
        "name_en": t["name_en"],
        "name_pa": t["name_pa"],
        "language": t["language"],
        "scripture": t["scripture"],
        "line_count": str(len(lines)),
        "credit": t["credit"],
        "license": t["license"],
        "shabados_commit": lock["commit"],
        "shabados_date": lock["date"],
    }
    db.executemany("INSERT INTO meta VALUES (?, ?)", sorted(meta.items()))
    db.executemany("INSERT INTO lines VALUES (?, ?)", sorted(lines.items()))
    db.execute(f"PRAGMA user_version = {FORMAT_VERSION}")
    db.commit()
    db.execute("VACUUM")
    db.close()
    return path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkout", type=Path, required=True,
                    help="a checkout of shabados/shabados (sparse is fine)")
    args = ap.parse_args()
    lock = json.loads(LOCK.read_text())
    head = subprocess.run(["git", "-C", str(args.checkout), "rev-parse", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()
    if head != lock["commit"]:
        sys.exit(f"checkout is at {head}, but shabados.lock.json pins {lock['commit']}")

    sums = []
    for t in TRANSLATIONS:
        lines = read_lines(args.checkout, t["asset"], t["language"])
        path = build_one(t, lines, lock)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        sums.append(f"{digest}  {path.name}")
        print(f"{path.name}: {len(lines)} lines, {path.stat().st_size:,} bytes")
    (OUT / "SHA256SUMS").write_text("\n".join(sums) + "\n")


if __name__ == "__main__":
    main()
