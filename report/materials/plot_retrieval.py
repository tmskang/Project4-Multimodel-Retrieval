"""Recompute two demo retrieval score vectors and draw the report figure."""
import json
import os
from pathlib import Path
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")
materials = Path(__file__).resolve().parent
report = materials.parent
root = report.parent
sys.path.insert(0, str(root))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from test import Test


def main():
    lab = Test()
    text_query = "a panda"
    row_index = 7  # row 08, zero-based index 7 in cases.json
    image_query = root / "demo_data" / lab.gallery[row_index]["image"]
    text_feature = lab.model.encode_text(text_query)
    image_feature = lab.model.encode_image(image_query)
    t2i = lab.model.similarity(lab.images, text_feature)[:, 0]
    i2t = lab.model.similarity(image_feature, lab.texts)[0]
    row_numbers = np.arange(1, len(lab.gallery) + 1)
    records = []
    for direction, scores in (("text_to_image", t2i), ("image_to_text", i2t)):
        order = lab.model.rank(scores)
        first, second = int(order[0]), int(order[1])
        records.append({
            "direction": direction,
            "candidate_scores": [float(s) for s in scores],
            "top1_row": first + 1,
            "top1_score": float(scores[first]),
            "top2_row": second + 1,
            "top2_score": float(scores[second]),
            "top1_article_id": lab.gallery[first]["article_id"],
            "top1_caption": lab.gallery[first]["caption"],
            "top1_headline": lab.gallery[first]["headline"],
        })
    evidence = {
        "text_query": text_query,
        "image_query": image_query.relative_to(root).as_posix(),
        "row_number_convention": "1-based cases.json gallery order",
        "gallery": [{"row": int(i), "article_id": row["article_id"], "headline": row["headline"]}
                    for i, row in zip(row_numbers, lab.gallery)],
        "image_features_shape": list(lab.images.shape),
        "text_features_shape": list(lab.texts.shape),
        "results": records,
    }
    (materials / "retrieval-scores.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, ensure_ascii=False, indent=2))

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "pdf.fonttype": 42})
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(7.1, 2.45), layout="constrained")
    lower = min(0.0, np.floor(min(float(t2i.min()), float(i2t.min())) * 5) / 5)
    for ax, scores, record, title in zip(axes, (t2i, i2t), records,
                                        ('Text to image: "a panda"', "Image to text: row 08")):
        winner = record["top1_row"] - 1
        colors = ["#BAC8D8"] * len(scores)
        colors[winner] = "#235780"
        ax.bar(row_numbers, scores, width=0.72, color=colors, zorder=3)
        ax.set_title(title, pad=9, fontsize=10.5, fontweight="semibold")
        ax.set_xlabel("Candidate row")
        ax.set_xticks(row_numbers)
        ax.set_xlim(0.35, len(scores) + 0.65)
        ax.set_ylim(lower, 1.0)
        ax.set_yticks(np.arange(lower, 1.01, 0.2))
        ax.grid(axis="y", color="#DEE5EA", linewidth=0.65, zorder=0)
        ax.axhline(0, color="#8B99A8", linewidth=0.7, zorder=2)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#A5ABB2")
        ax.tick_params(length=0)
        ax.annotate(f'{record["top1_score"]:.3f}', (winner + 1, scores[winner]),
                    xytext=(0, 6), textcoords="offset points", ha="center", color="#235780",
                    fontsize=9, fontweight="bold")
    axes[0].set_ylabel("Cosine similarity")
    fig.savefig(report / "figures" / "retrieval.pdf")
    plt.close(fig)


if __name__ == "__main__":
    main()
