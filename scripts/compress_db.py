"""Compress data/raw/hdfc.db into dashboard/data/hdfc.db.gz for GitHub & Streamlit Cloud."""
from __future__ import annotations

import gzip
import os
import shutil
import sqlite3
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DB = ROOT / "data" / "raw" / "hdfc.db"
OUT_GZ = ROOT / "dashboard" / "data" / "hdfc.db.gz"


def compress_database(src: Path = SRC_DB, dst_gz: Path = OUT_GZ) -> None:
    if not src.exists():
        raise FileNotFoundError(f"Source database not found: {src}")

    dst_gz.parent.mkdir(parents=True, exist_ok=True)
    orig_mb = src.stat().st_size / 1_048_576

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_db = Path(tmpdir) / "hdfc_clean.db"
        shutil.copyfile(src, tmp_db)

        conn = sqlite3.connect(tmp_db)
        try:
            # Verify source tables before optimizing
            tables = [
                r[0]
                for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            ]
            before_counts = {
                t: conn.execute(f"SELECT COUNT(*) FROM [{t}]").fetchone()[0]
                for t in tables
            }

            # Drop secondary indexes (rebuilt lazily in runtime temp DB if needed)
            indexes = [
                r[0]
                for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='index' AND sql IS NOT NULL"
                ).fetchall()
            ]
            for idx in indexes:
                conn.execute(f"DROP INDEX [{idx}]")
            conn.commit()
            conn.execute("VACUUM")
            conn.commit()

            after_counts = {
                t: conn.execute(f"SELECT COUNT(*) FROM [{t}]").fetchone()[0]
                for t in tables
            }
            assert before_counts == after_counts, "Row count mismatch after VACUUM!"
        finally:
            conn.close()

        vacuum_mb = tmp_db.stat().st_size / 1_048_576
        with open(tmp_db, "rb") as f_in, gzip.open(
            dst_gz, "wb", compresslevel=9
        ) as f_out:
            shutil.copyfileobj(f_in, f_out)

    gz_mb = dst_gz.stat().st_size / 1_048_576
    ratio = 100.0 * (1.0 - gz_mb / orig_mb)
    print(f"Original DB : {orig_mb:.2f} MB ({src})")
    print(f"Vacuumed DB : {vacuum_mb:.2f} MB (dropped {len(indexes)} secondary indexes)")
    print(f"Compressed  : {gz_mb:.2f} MB ({dst_gz}) — {ratio:.1f}% smaller")
    print(f"Verified    : {before_counts}")


if __name__ == "__main__":
    compress_database()
