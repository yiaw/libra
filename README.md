<p align="center"><img src="assets/logo.svg" alt="AI Service Price Compare logo" width="96"></p>

# AI Service Price Compare

Compare manually collected AI service prices and spot the outliers before you quote or buy.

![License: MIT](https://img.shields.io/badge/license-MIT-2A9D8F?style=flat-square) ![Python 3](https://img.shields.io/badge/Python-3-16324F?style=flat-square) ![No dependencies](https://img.shields.io/badge/dependencies-none-2A9D8F?style=flat-square)

## Features

- Reads price lists from JSON or CSV, including Indonesian-locale Excel CSV files (semicolon separator, BOM tolerated).
- Computes the median, mean, lowest and highest price.
- Reports an interquartile range (IQR) as the reasonable price band and flags prices that deviate far from it.
- Parses Indonesian price formats copied by hand, such as `Rp1.500.000` and `1.500.000,50`.
- Python 3 standard library only, with unit tests.

## Usage

```bash
python3 pembanding.py contoh_data.json
python3 pembanding.py contoh_data.csv
python3 -m unittest -v
```

Each record has `nama` (name), `harga` (price), `sumber` (source), and `tanggal_cek` (date checked). Prices may be plain numbers (`1500000`) or Indonesian-formatted text. The bundled `contoh_data.json` and `contoh_data.csv` files contain fictional sample data, labeled as examples.

## How it works

The tool loads every record, normalizes each price to a number, then summarizes the set: median and mean for the center, minimum and maximum for the spread, and the IQR fence to mark outliers. Nothing is fetched from the network; the input file is the single source of truth.

## Limitations

Prices are never scraped or fetched from the internet. Summary quality depends entirely on the manually entered data, so record the source and check date for every price.

## License

MIT. See [LICENSE](LICENSE).

## Data freshness check

`pembanding.py` summarizes prices but does not validate `tanggal_cek`, so stale prices look current. Check a price list before quoting from it:

```bash
python3 tools/cek_kesegaran.py contoh_data.json            # default limit: 30 days
python3 tools/cek_kesegaran.py contoh_data.csv --maks-hari 14
cd tools && python3 -m unittest -v
```

It flags invalid or future check dates, prices older than the limit, and duplicate name+source pairs, exiting non-zero when anything is found.
