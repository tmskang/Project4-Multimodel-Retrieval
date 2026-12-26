"""Build the Web gallery from the course N24News metadata and its image URLs.

Keeps the ten demo rows, then adds a topic-balanced sample of downloaded images.
Images are stored in Web/gallery/images. records.json and features.npz are rebuilt.
"""

import csv
import html
import json
import sys
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import BytesIO
from pathlib import Path

from PIL import Image

WEB = Path(__file__).resolve().parent
PROJECT = WEB.parent
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from Web import gallery
from Web.model import load_model

TARGET_NEW = 400
IMAGES = gallery.UPLOADS
CSV_PATH = PROJECT / "data.csv"
DEMO_CASES = PROJECT / "demo_data" / "cases.json"


def clean(text):
    return html.unescape(text or "").replace("\xa0", " ").strip()


def demo_records():
    demo = json.loads(DEMO_CASES.read_text(encoding="utf-8"))
    records = []
    for row in demo["gallery"]:
        records.append({
            "img": "demo_data/" + row["image"],
            "text": row["text"],
            "caption": row["caption"],
            "headline": row["headline"],
        })
    return records


def demo_ids(records):
    ids = set()
    for row in records:
        ids.add(Path(row["img"]).stem)
    return ids


def candidates():
    rows = list(csv.DictReader(CSV_PATH.open(encoding="utf-8-sig")))
    grouped = defaultdict(list)
    for row in rows:
        caption = clean(row.get("caption"))
        headline = clean(row.get("headline"))
        if not caption and not headline:
            continue
        if not row.get("image_url"):
            continue
        grouped[row.get("topic") or "unknown"].append(row)
    return grouped


def quotas(grouped, total):
    topics = sorted(grouped)
    weights = {topic: len(grouped[topic]) for topic in topics}
    weight_sum = sum(weights.values())
    raw = {topic: total * weights[topic] / weight_sum for topic in topics}
    assigned = {topic: int(raw[topic]) for topic in topics}
    leftover = total - sum(assigned.values())
    for topic in sorted(topics, key=lambda t: raw[t] - assigned[t], reverse=True):
        if leftover <= 0:
            break
        assigned[topic] += 1
        leftover -= 1
    return assigned


def fetch(row):
    article_id = row["article_id"]
    dest = IMAGES / f"{article_id}.jpg"
    if dest.exists() and dest.stat().st_size > 1000:
        return article_id, dest, None
    req = urllib.request.Request(row["image_url"], headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read()
        with Image.open(BytesIO(data)) as image:
            image.load()
            fmt = image.format
        if fmt not in {"JPEG", "PNG", "WEBP"}:
            return article_id, None, f"unsupported {fmt}"
        dest.write_bytes(data)
        return article_id, dest, None
    except Exception as error:
        return article_id, None, f"{type(error).__name__}: {error}"


def main():
    IMAGES.mkdir(parents=True, exist_ok=True)
    base = demo_records()
    skip = demo_ids(base)
    grouped = candidates()
    need = quotas(grouped, TARGET_NEW)
    print("quotas", need, flush=True)

    selected = []
    failures = 0
    for topic, quota in need.items():
        pool = [row for row in grouped[topic] if row["article_id"] not in skip]
        got = 0
        cursor = 0
        batch_size = 12
        while got < quota and cursor < len(pool):
            batch = pool[cursor:cursor + batch_size]
            cursor += batch_size
            with ThreadPoolExecutor(max_workers=8) as pool_exec:
                futures = [pool_exec.submit(fetch, row) for row in batch]
                by_id = {row["article_id"]: row for row in batch}
                for future in as_completed(futures):
                    article_id, dest, error = future.result()
                    if dest is None:
                        failures += 1
                        print("fail", article_id, error, flush=True)
                        continue
                    if got >= quota:
                        continue
                    row = by_id[article_id]
                    caption = clean(row.get("caption"))
                    headline = clean(row.get("headline"))
                    text = " ".join(part for part in (caption, headline) if part)
                    selected.append({
                        "img": dest.relative_to(PROJECT).as_posix(),
                        "text": text,
                        "caption": caption,
                        "headline": headline,
                        "topic": topic,
                        "article_id": article_id,
                    })
                    got += 1
        print(topic, "got", got, "of", quota, flush=True)

    records = base + [
        {k: row[k] for k in ("img", "text", "caption", "headline")}
        for row in selected
    ]
    gallery.save_records(records)
    print("records", len(records), "failures", failures, flush=True)

    t = time.time()
    model = load_model()
    images, texts = gallery.load_features(model, records)
    print("features", images.shape, texts.shape, "seconds", round(time.time() - t, 1), flush=True)


if __name__ == "__main__":
    main()
