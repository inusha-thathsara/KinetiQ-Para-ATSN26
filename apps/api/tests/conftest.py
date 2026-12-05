from __future__ import annotations

import os
from pathlib import Path

# Isolate pytest runs from the developer's local data/kinetiq.db
TEST_DB = Path(__file__).resolve().parent / ".test_kinetiq.db"
if TEST_DB.exists():
    TEST_DB.unlink()

os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
