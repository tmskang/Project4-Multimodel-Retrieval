"""Search both directions with the P4 model and keep one shared gallery in memory."""

from hashlib import sha256
from io import BytesIO
from threading import Lock

import numpy as np

from . import gallery
from .model import PROJECT, load_model
from .visualization import score_chart


class Retrieval:
    def __init__(self):
        self.records = gallery.load_records()
        self.model = load_model()
        self.images, self.texts = gallery.load_features(self.model, self.records)
        # The tokenizer has a mutable cache. Serialize model and Matplotlib operations.
        self.lock = Lock()

    def items(self):
        return [
            {
                "id": i,
                "image": f"/api/gallery/{i}/image",
                "caption": row.get("caption", row["text"]),
                "headline": row.get("headline", ""),
                "text": row["text"],
            }
            for i, row in enumerate(self.records, 1)
        ]

    def add(self, data, extension, text):
        with self.lock:
            path = gallery.UPLOADS / (sha256(data).hexdigest() + extension)
            row = {"img": path.relative_to(PROJECT).as_posix(), "text": text}
            if row in self.records:
                return self.items()[self.records.index(row)]

            images = np.concatenate([self.images, self.model.encode_image(BytesIO(data))])
            texts = np.concatenate([self.texts, self.model.encode_text(text)])
            records = [*self.records, row]

            gallery.UPLOADS.mkdir(exist_ok=True)
            if not path.exists():
                with gallery.atomic_write(path) as temp:
                    temp.write_bytes(data)
            # Commit the JSON last. If interrupted earlier, the old rows remain usable.
            gallery.save_features(records, images, texts)
            gallery.save_records(records)
            self.images, self.texts, self.records = images, texts, records
            return self.items()[-1]

    def text_to_image(self, query):
        with self.lock:
            text = self.model.encode_text(query)
            scores = self.model.similarity(self.images, text)[:, 0]
            return self.results(scores)

    def image_to_text(self, data):
        with self.lock:
            image = self.model.encode_image(BytesIO(data))
            scores = self.model.similarity(image, self.texts)[0]
            return self.results(scores)

    def results(self, scores):
        order = self.model.rank(scores)
        items = self.items()
        return {
            "matches": [dict(items[i], score=float(scores[i])) for i in order],
            "chart": score_chart(scores, int(order[0])),
        }
