"""Manual database initialisation:  python database/init_db.py

The application also does this automatically on every start.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules import config, database  # noqa: E402

if __name__ == "__main__":
    database.init_db()
    print(f"Database ready: {config.DB_PATH}")
