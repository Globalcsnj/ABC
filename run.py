import threading

import uvicorn

from app.certs import ensure_cert, get_lan_ip

HTTP_PORT = 8000
HTTPS_PORT = 8443


def _run_http():
    # Plain HTTP for the computers with USB scanners (no certificate warning).
    uvicorn.run("app.main:app", host="0.0.0.0", port=HTTP_PORT, log_level="warning")


if __name__ == "__main__":
    ip = get_lan_ip()
    cert_path, key_path = ensure_cert(ip)
    https_ok = bool(cert_path and key_path)

    print("=" * 62)
    print("  ABC Inventory running")
    print(f"  Computers (USB scanner):  http://{ip}:{HTTP_PORT}")
    if https_ok:
        print(f"  Phones / iPhone (camera): https://{ip}:{HTTPS_PORT}")
    print(f"  On this PC:               http://localhost:{HTTP_PORT}")
    print("")
    if https_ok:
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
            log_level="warning",
        )
    else:
        uvicorn.run("app.main:app", host="0.0.0.0", port=HTTP_PORT, log_level="warning")
