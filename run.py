import sqlite3

import uvicorn

from app.certs import get_lan_ip
from app.database import DB_PATH

HTTP_PORT = 8000


def _ensure_not_wal():
    # A previous version switched the database into WAL mode, which can block
    # writes on some Windows setups. Switch it back to the standard rollback
    # journal here, while nothing else has the file open, so the change sticks
    # and any leftover -wal/-shm files are cleared.
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("PRAGMA journal_mode=DELETE")
        conn.close()
    except Exception:
        pass


if __name__ == "__main__":
    _ensure_not_wal()
    ip = get_lan_ip()

    print("=" * 60)
    print("  ABC Inventory running")
    print(f"  On this PC:        http://localhost:{HTTP_PORT}")
    print(f"  Other computers:   http://{ip}:{HTTP_PORT}   (same WiFi)")
    print("")
    print("  Use a USB barcode scanner on each computer. On a phone, open")
    print("  the address above and use the 'Enter Manually' option.")
    print("  Leave this window open; close it to stop.")
    print("=" * 60)

    uvicorn.run("app.main:app", host="0.0.0.0", port=HTTP_PORT, log_level="info")
