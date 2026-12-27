#!/usr/bin/env python3
"""Check that manually collected prices are still fresh.

`pembanding.py` summarizes prices but never validates `tanggal_cek`,
so a months-old price list looks the same as a current one. This tool
reads the same JSON/CSV records and reports, per record:

- a `tanggal_cek` that is not a valid ISO date (YYYY-MM-DD),
- a check date in the future,
- a price older than `--maks-hari` days (default 30),
- duplicate name+source pairs (case-insensitive), which usually mean
  the same price was entered twice instead of updated.

Exit code is 1 when any problem is found, 0 when the data is clean.
Standard library only; nothing is fetched from the network.
"""
import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path


def muat_catatan(teks, akhiran):
    """Load records from JSON or CSV text (semicolon/BOM tolerated)."""
    if akhiran == ".json":
        data = json.loads(teks)
        if not isinstance(data, list):
            raise ValueError("JSON harus berupa daftar catatan")
        return data
    if akhiran == ".csv":
        teks = teks.lstrip("\ufeff")
        baris_pertama = next((b for b in teks.splitlines() if b.strip()), "")
        pemisah = ";" if baris_pertama.count(";") > baris_pertama.count(",") else ","
        return list(csv.DictReader(teks.splitlines(), delimiter=pemisah))
    raise ValueError("format file harus .json atau .csv")


def periksa(catatan, hari_ini, maks_hari):
    """Return a list of problem strings, one per problem found."""
    masalah = []
    terlihat = {}
    for i, c in enumerate(catatan, start=1):
        nama = str(c.get("nama", "")).strip() or f"catatan {i}"
        kunci = (nama.lower(), str(c.get("sumber", "")).strip().lower())
        if kunci in terlihat:
            masalah.append(
                f"{nama}: duplikat nama+sumber dengan catatan {terlihat[kunci]}"
            )
        else:
            terlihat[kunci] = i
        mentah = str(c.get("tanggal_cek", "")).strip()
        try:
            tanggal = date.fromisoformat(mentah)
        except ValueError:
            masalah.append(f"{nama}: tanggal_cek bukan tanggal ISO: {mentah!r}")
            continue
        umur = (hari_ini - tanggal).days
        if umur < 0:
            masalah.append(f"{nama}: tanggal_cek di masa depan ({mentah})")
        elif umur > maks_hari:
            masalah.append(
                f"{nama}: harga basi, dicek {umur} hari lalu ({mentah}), "
                f"batas {maks_hari} hari"
            )
    return masalah


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("file", help="file .json atau .csv berisi catatan harga")
    p.add_argument("--maks-hari", type=int, default=30,
                   help="umur maksimum harga dalam hari (default 30)")
    p.add_argument("--hari-ini", default=None,
                   help="tanggal acuan YYYY-MM-DD (default hari ini)")
    args = p.parse_args(argv)
    hari_ini = date.fromisoformat(args.hari_ini) if args.hari_ini else date.today()
    try:
        teks = Path(args.file).read_text(encoding="utf-8-sig")
        catatan = muat_catatan(teks, Path(args.file).suffix.lower())
    except (OSError, ValueError) as e:
        print(f"Gagal: {e}")
        return 1
    masalah = periksa(catatan, hari_ini, args.maks_hari)
    print(f"Diperiksa: {len(catatan)} catatan, acuan {hari_ini.isoformat()}, "
          f"batas {args.maks_hari} hari")
    if masalah:
        for m in masalah:
            print(f"- {m}")
        print(f"Ditemukan {len(masalah)} masalah kesegaran data.")
        return 1
    print("Semua harga masih segar dan tidak ada duplikat.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
