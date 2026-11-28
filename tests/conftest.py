import os
import tempfile
from pathlib import Path

os.environ.setdefault("MASK_COPY_DB", str(Path(tempfile.mkdtemp()) / "test.db"))
