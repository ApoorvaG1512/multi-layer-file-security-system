"""Secure File Integrity Verification and Tamper Detection System.

Usage:
    python main.py              start the application
    python main.py --init-db    create the database and exit
"""
import sys


def main():
    if sys.version_info < (3, 9):
        print("Python 3.9 or newer is required.")
        return 1
    try:
        from modules import database
        database.init_db()
        if "--init-db" in sys.argv:
            print("Database initialised.")
            return 0
        from gui.app import App
    except ImportError as error:
        print(f"Missing component: {error}")
        print("Run run.bat, or: python -m pip install -r requirements.txt")
        return 1
    App().mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
