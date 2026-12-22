import os
import sqlite3
import sys
import threading

import uvicorn

from app.certs import ensure_cert, get_lan_ip
from app.database import DB_PATH

# Phones can be turned off (no https server) by running `python run.py --no-phone`
# or by double-clicking start-no-phone.bat. The computers on http keep working.
PHONES_OFF = "--no-phone" in sys.argv or os.environ.get("ABC_DISABLE_PHONE") == "1"

HTTP_PORT = 8000
HTTPS_PORT = 8443


def _run_http():
    # Plain HTTP for the computers with USB scanners (no certificate warning).
    uvicorn.run("app.main:app", host="0.0.0.0", port=HTTP_PORT, log_level="info")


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
    if PHONES_OFF:
        cert_path, key_path = None, None
    else:
        cert_path, key_path = ensure_cert(ip)
    https_ok = bool(cert_path and key_path)

    print("=" * 62)
    print("  ABC Inventory running")
    print(f"  Computers (USB scanner):  http://{ip}:{HTTP_PORT}")
    if https_ok:
        print(f"  Phones / iPhone (camera): https://{ip}:{HTTPS_PORT}")
    print(f"  On this PC:               http://localhost:{HTTP_PORT}")
    print("")
    if PHONES_OFF:
        print("  Phones are OFF for this run (no https). Only computers on the")
        print("  http address above can connect. To allow phones again, start")
        print("  with start.bat instead of start-no-phone.bat.")
    elif https_ok:
        print("  Phone camera scanning needs the https address above.")
        print("  The phone shows a one-time 'Not Secure' warning the first")
        print("  time: tap Show Details / Advanced, then Visit / Proceed,")
        print("  then allow the camera. After that it just works.")
    else:
        print("  (https is off because the 'cryptography' package is missing;")
        print("   run: pip install -r requirements.txt  to enable phone camera)")
    print("")
    print("  Leave this window open; close it to stop.")
    print("=" * 62)

    if https_ok:
        # HTTP in a background thread, HTTPS in the main thread.
        threading.Thread(target=_run_http, daemon=True).start()
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=HTTPS_PORT,
            ssl_certfile=cert_path,
            ssl_keyfile=key_path,
            log_level="info",
        )
    else:
        uvicorn.run("app.main:app", host="0.0.0.0", port=HTTP_PORT, log_level="info")
