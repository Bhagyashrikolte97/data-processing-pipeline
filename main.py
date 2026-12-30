"""Command-line entry point for the data processing pipeline."""
import argparse
import logging
from pathlib import Path

import pandas as pd

from data_cleaning import clean_data, load_data, save_data
from config import DEFAULT_INPUT, DEFAULT_OUTPUT, LOG_FILE


def setup_logging():
    Path(LOG_FILE).parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler()
        ],
        force=True,
    )


def main():
    parser = argparse.ArgumentParser(description="Clean CSV or JSON data files.")
    parser.add_argument("--input", default=DEFAULT_INPUT, help="Path to input CSV/JSON file")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help="Path to output CSV/JSON file")
    args = parser.parse_args()

    setup_logging()
    try:
        logging.info("Pipeline started")
        df = load_data(args.input)
        cleaned = clean_data(df)
        save_data(cleaned, args.output)
        logging.info("Pipeline completed successfully")
        print(f"Success: cleaned data saved to {args.output}")
        print(f"Rows: {len(df)} -> {len(cleaned)}")
    except Exception as exc:
        logging.exception("Pipeline failed: %s", exc)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
