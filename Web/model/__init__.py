"""Load the original P4 encoders and their shared OpenCLIP checkpoint."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]

# P4 uses sibling imports such as 'from image_encoder import ImageEncoder'.
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from clip import CLIP


def load_model():
    return CLIP(PROJECT / "openclip.npz")
