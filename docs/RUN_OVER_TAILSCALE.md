# Run ABC Inventory over Tailscale (like the GCS Portal)

The GCS Portal runs on a **local machine** and you reach it through **Tailscale**.
This inventory app works the same way — no public website needed. It already
listens on `0.0.0.0:8000`, so it's reachable across your tailnet.

---

## Option 1 — Quickest: reach it by machine name (MagicDNS)

1. Install **Tailscale** on the PC that runs the app and sign in to your tailnet
   (the same one the GCS Portal uses).
2. Start the app normally (`start.bat`). It listens on port **8000**.
3. From any device **signed in to the same tailnet** (computer, tablet, phone),
   open:
   ```
   http://<this-pc-name>:8000
   ```
   where `<this-pc-name>` is the machine's Tailscale name (see it in the
   Tailscale admin console or `tailscale status`).

That's it — same access model as the portal.

## Option 2 — Cleaner: HTTPS URL with Tailscale Serve (recommended)

1. Run `start.bat` (app on `localhost:8000`).
2. Run **`serve-tailscale.bat`** (included). It runs:
   ```
   tailscale serve --bg 8000
   ```
   and prints a URL like:
   ```
   https://<this-pc-name>.<your-tailnet>.ts.net
   ```
3. Open that **HTTPS** URL on any tailnet device. To stop sharing:
   `tailscale serve reset`.

HTTPS matters for phone-camera scanning and for embedding in the portal.

---

## Put it inside the GCS Portal

- **Link:** add a menu item in the portal pointing to the Tailscale URL above.
- **Embed:** put it in an `<iframe>` on a portal page:
  ```html
  <iframe src="https://<this-pc-name>.<your-tailnet>.ts.net"
          style="width:100%;height:90vh;border:0"></iframe>
  ```
  Use the **Option 2 HTTPS** URL so the portal (if served over HTTPS) doesn't
  block it as mixed content.

## Phones / tablets (for scanning)

1. Install Tailscale on the device, sign in to the tailnet.
2. Open the HTTPS URL. The camera scan pages work over HTTPS.
3. (Store-card flow for the future supplies module works the same way.)

## Notes

- **Data stays local** — the SQLite database lives on that PC. Nothing leaves
  your tailnet. Good for compliance.
- If the PC sleeps or `start.bat` is closed, the app is down; keep it running
  (see `install-autostart.bat`).
- Want it reachable **outside** the tailnet too? `tailscale funnel 8000` exposes
  it publicly on the internet — only if you intend that; keeping it tailnet-only
  is safer for inventory data.
- True "all the data living inside the portal's own database" is a separate,
  deeper integration that needs the portal's stack (see
  `OFFICE_SUPPLIES_LOGISTICS_PLAN.md` §10). Linking/embedding over Tailscale gets
  you running on the portal today.
