#!/usr/bin/env python3
"""Generate product-dates.json for products-new.html from Git history.

Keeps each product's first-added date stable. Handles both single- and
double-quoted HTML id attributes. Does not use Excel.
"""
import json
import re
import subprocess
from pathlib import Path

PRODUCT_FILE = "products-new.html"
OUTPUT_FILE = Path("product-dates.json")


def git_dates_for_id(product_id):
    """Return earliest commit date that added this ID, supporting both quotes."""
    dates = []
    for quote in ('"', "'"):
        needle = f"id={quote}{product_id}{quote}"
        try:
            result = subprocess.check_output(
                [
                    "git", "log", "--reverse", "--format=%cs",
                    f"-S{needle}", "--", PRODUCT_FILE
                ],
                text=True,
                encoding="utf-8",
                errors="replace",
            ).strip()
            if result:
                dates.extend(result.splitlines())
        except subprocess.CalledProcessError:
            pass
    return min(dates) if dates else None


def main():
    content = Path(PRODUCT_FILE).read_text(encoding="utf-8")

    # Capture input IDs regardless of whether id is single/double quoted
    # or appears before/after other input attributes.
    product_ids = re.findall(
        r"<input\b[^>]*?\bid\s*=\s*(['\"])(.*?)\1",
        content,
        flags=re.IGNORECASE | re.DOTALL,
    )
    product_ids = [value for _, value in product_ids if value.strip()]

    dates = {}
    missing = []
    for product_id in dict.fromkeys(product_ids):
        added_date = git_dates_for_id(product_id)
        if added_date:
            dates[product_id] = added_date
        else:
            missing.append(product_id)

    OUTPUT_FILE.write_text(
        json.dumps(dates, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Found {len(product_ids)} product IDs in {PRODUCT_FILE}.")
    print(f"Wrote dates for {len(dates)} products to {OUTPUT_FILE}.")
    if missing:
        print("WARNING: No matching Git history found for these IDs:")
        for product_id in missing:
            print(f" - {product_id}")
        print("Check whether these IDs are new and committed in products-new.html.")


if __name__ == "__main__":
    main()
