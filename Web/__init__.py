"""图寻 · P4 图文检索网页。"""

import os

# Match the CPU budget used by test.py, before NumPy is imported.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
