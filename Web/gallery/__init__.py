"""Persistent gallery records and a rebuildable, row-aligned feature cache."""

import json
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile

import numpy as np

from ..model import PROJECT

ROOT = Path(__file__).resolve().parent
RECORDS = ROOT / "records.json"
FEATURES = ROOT / "features.npz"
UPLOADS = ROOT / "images"
DEMO = PROJECT / "demo_data"
ENCODER_FILES = (
    "clip.py", "helpers.py", "image_encoder.py", "text_encoder.py",
    "preprocess_image.py", "preprocess_text.py",
)


@contextmanager
def atomic_write(target):
    with NamedTemporaryFile(dir=target.parent, suffix=".tmp", delete=False) as file:
        temporary = Path(file.name)
    try:
        yield temporary
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def save_records(records):
    with atomic_write(RECORDS) as path:
        path.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def image_path(row):
    path = (PROJECT / row["img"]).resolve()
    if not any(path.is_relative_to(folder) for folder in (DEMO / "images", UPLOADS)):
        raise ValueError("图库图片应保存在 demo_data/images 或 Web/gallery/images 中。")
    if not path.is_file():
        raise FileNotFoundError(path)
    return path


def load_records():
    if RECORDS.exists():
        records = json.loads(RECORDS.read_text(encoding="utf-8"))
    else:
        demo = json.loads((DEMO / "cases.json").read_text(encoding="utf-8"))
        records = [
            {
                "img": "demo_data/" + row["image"],
                "text": row["text"],
                "caption": row["caption"],
                "headline": row["headline"],
            }
            for row in demo["gallery"]
        ]
    if not records:
        raise ValueError("图库至少需要一组图文。")
    for row in records:
        image_path(row)
        if not row["text"].strip():
            raise ValueError("图库中的文字描述不能为空。")
    if not RECORDS.exists():
        save_records(records)
    return records


def file_digest(path):
    """Stream binary inputs so hashing the checkpoint uses bounded memory."""
    digest = sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.digest()


def fingerprint(records):
    """Bind each feature row to the same inputs across checkouts and ZIP extracts."""
    manifest = json.dumps(records, sort_keys=True, separators=(",", ":"))
    digest = sha256(manifest.encode("utf-8"))
    digest.update(file_digest(PROJECT / "openclip.npz"))
    for filename in ENCODER_FILES:
        # Universal newlines make LF and CRLF checkouts equivalent.
        source = (PROJECT / filename).read_text(encoding="utf-8")
        digest.update(sha256(source.encode("utf-8")).digest())
    for row in records:
        digest.update(file_digest(image_path(row)))
    return "content-v1:" + digest.hexdigest()


def save_features(records, images, texts, *, cache_key=None):
    if cache_key is None:
        cache_key = fingerprint(records)
    with atomic_write(FEATURES) as path, path.open("wb") as file:
        np.savez_compressed(file, fingerprint=cache_key,
                            img_feature=images, text_feature=texts)


def load_features(model, records):
    cache_key = fingerprint(records)
    if FEATURES.exists():
        try:
            with np.load(FEATURES, allow_pickle=False) as data:
                if str(data["fingerprint"]) == cache_key:
                    images, texts = data["img_feature"], data["text_feature"]
                    if all(
                        x.shape == (len(records), 512)
                        and x.dtype.kind == "f"
                        and np.allclose(np.linalg.norm(x, axis=1), 1, atol=1e-4)
                        for x in (images, texts)
                    ):
                        return images, texts
        except (ValueError, OSError, KeyError, BadZipFile, EOFError):
            pass  # The JSON and photos are authoritative. A damaged cache can be rebuilt.

    images = np.concatenate([model.encode_image(image_path(row)) for row in records])
    texts = np.concatenate([
        model.encode_text([row["text"] for row in records[start:start + 16]])
        for start in range(0, len(records), 16)
    ])
    save_features(records, images, texts, cache_key=cache_key)
    return images, texts
