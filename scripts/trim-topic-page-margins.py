from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def crop_bounds(image: Image.Image, padding: int = 22) -> tuple[int, int, int, int]:
    rgb = np.asarray(image.convert("RGB"))
    darkest = rgb.min(axis=2)
    chroma = rgb.max(axis=2).astype(np.int16) - darkest.astype(np.int16)
    ink = (darkest < 233) | ((chroma > 30) & (darkest < 250))
    rows = np.flatnonzero(ink.sum(axis=1) >= max(7, round(image.width * 0.001)))
    if not len(rows):
        return (0, 0, image.width, image.height)
    top, bottom = int(rows[0]), int(rows[-1]) + 1
    columns = np.flatnonzero(ink[top:bottom].sum(axis=0) >= max(4, round((bottom - top) * 0.0008)))
    if not len(columns):
        return (0, 0, image.width, image.height)
    left, right = int(columns[0]), int(columns[-1]) + 1
    return (max(0, left - padding), max(0, top - padding), min(image.width, right + padding), min(image.height, bottom + padding))


def main() -> None:
    parser = argparse.ArgumentParser(description="Trim blank outer page margins from StudyBase's generated question and memo images.")
    parser.add_argument("files", nargs="*", help="Optional image paths, relative to the project root.")
    parser.add_argument("--dry-run", action="store_true", help="Report likely crops without changing image files.")
    parser.add_argument("--limit", type=int, help="Inspect or process only the first N images.")
    args = parser.parse_args()

    if args.files:
        paths = [ROOT / path for path in args.files]
    else:
        paths = sorted((ROOT / "assets" / "topic-practice").rglob("*.jpg"))
        paths.extend(sorted((ROOT / "assets" / "recolored").rglob("*.jpg")))
    if args.limit:
        paths = paths[:args.limit]

    def process(path: Path):
        with Image.open(path) as source:
            quantization = getattr(source, "quantization", None)
            image = source.convert("RGB")
            bounds = crop_bounds(image)
            width, height = image.size
            cropped = image.crop(bounds)
            if cropped.size == image.size:
                return None
            if not args.dry_run:
                temporary = path.with_name(path.stem + ".trimmed.tmp.jpg")
                cropped.format = "JPEG"
                if quantization:
                    cropped.quantization = quantization
                cropped.save(temporary, "JPEG", quality="keep", optimize=True)
                temporary.replace(path)
            return (path, width, height, cropped.width, cropped.height)

    changed = 0
    old_area = 0
    new_area = 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(process, path) for path in paths]
        for index, future in enumerate(as_completed(futures), 1):
            result = future.result()
            if result:
                path, width, height, new_width, new_height = result
                changed += 1
                old_area += width * height
                new_area += new_width * new_height
                if changed <= 8:
                    print(f"{path.relative_to(ROOT)}: {width}x{height} -> {new_width}x{new_height}", flush=True)
            if index % 500 == 0:
                print(f"Processed {index}/{len(paths)} images; {changed} trimmed so far", flush=True)

    savings = 100 * (1 - new_area / old_area) if old_area else 0
    verb = "would trim" if args.dry_run else "trimmed"
    print(f"{verb} {changed} of {len(paths)} images; {savings:.1f}% less total pixel area in changed images")


if __name__ == "__main__":
    main()
