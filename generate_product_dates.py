#!/usr/bin/env python3
"""Tao product-dates.json tu lich su Git cua rieng products-new.html.

Ngay cua moi san pham la ngay commit dau tien them ID san pham vao file.
Cac commit sua gia, anh, video khong lam thay doi ngay nay.
"""
import json
import re
import subprocess
from pathlib import Path

PRODUCT_FILE = "products-new.html"
OUTPUT_FILE = Path("product-dates.json")


def git_output(args):
    return subprocess.check_output(
        ["git", *args], text=True, encoding="utf-8", errors="replace"
    ).strip()


def main():
    content = Path(PRODUCT_FILE).read_text(encoding="utf-8")
    product_ids = re.findall(
        r"<input\b[^>]*\bid=['\"]([^'\"]+)['\"]",
        content,
        flags=re.IGNORECASE | re.DOTALL,
    )

    dates = {}
    for product_id in dict.fromkeys(product_ids):
        needle = f'id="{product_id}"'
        try:
            history = git_output([
                "log", "--reverse", "--format=%cs", f"-S{needle}",
                "--", PRODUCT_FILE
            ])
            if history:
                dates[product_id] = history.splitlines()[0]
        except subprocess.CalledProcessError:
            continue

    OUTPUT_FILE.write_text(
        json.dumps(dates, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Đã ghi ngày thêm cho {len(dates)} sản phẩm vào {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
