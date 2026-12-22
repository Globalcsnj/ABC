// Phone/webcam barcode scanning using the ZXing library.
// Works on iPhone Safari and Android Chrome (both need an https:// page).
// Calls window.onCameraScan(code) for each new barcode read.
(function () {
    let reader = null, running = false, lastCode = '', lastTime = 0, modalEl = null;

    async function start() {
        if (typeof ZXing === 'undefined') {
            alert("The scanner didn't load. Reload the page and try again.");
            return;
        }
        // The camera is only available on a secure (https) page.
        if (!window.isSecureContext || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            alert("To scan with the camera, open this page using its secure address " +
                  "(it starts with https:// — ask for the https link). The camera cannot " +
                  "be used on a plain http:// address. You can still tap 'Enter Manually'.");
            return;
        }

        modalEl = document.createElement('div');
        modalEl.className = 'camera-modal';
        modalEl.innerHTML =
            '<div class="camera-box">' +
            '  <video autoplay playsinline muted class="camera-video"></video>' +
            '  <div class="scan-reticle"></div>' +
            '  <div class="camera-scan-status" id="camScanStatus">Point the camera at a barcode…</div>' +
            '  <div class="camera-actions">' +
            '    <button type="button" class="btn btn-outline" data-act="close">Done</button>' +
            '  </div>' +
            '</div>';
        document.body.appendChild(modalEl);
        const video = modalEl.querySelector('video');
        const status = modalEl.querySelector('#camScanStatus');

        const hints = new Map();
        hints.set(ZXing.DecodeHintType.POSSIBLE_FORMATS, [
            ZXing.BarcodeFormat.CODE_128, ZXing.BarcodeFormat.CODE_39,
            ZXing.BarcodeFormat.EAN_13, ZXing.BarcodeFormat.EAN_8,
            ZXing.BarcodeFormat.UPC_A, ZXing.BarcodeFormat.UPC_E,
            ZXing.BarcodeFormat.ITF, ZXing.BarcodeFormat.CODABAR
        ]);
        hints.set(ZXing.DecodeHintType.TRY_HARDER, true);
        reader = new ZXing.BrowserMultiFormatReader(hints);
        running = true;

        try {
            // Prefer the rear camera; fall back to any camera if there isn't one.
            await reader.decodeFromConstraints(
                { video: { facingMode: { ideal: 'environment' } } },
                video,
                (result, err) => {
                    if (!running || !result) return;
                    const code = result.getText();
                    const now = Date.now();
                    // Ignore repeats of the same code within 2.5s
                    if (code && (code !== lastCode || now - lastTime > 2500)) {
                        lastCode = code; lastTime = now;
                        status.textContent = '✓ ' + code;
                        if (navigator.vibrate) navigator.vibrate(80);
                        if (window.onCameraScan) window.onCameraScan(code);
                    }
                }
            );
        } catch (err) {
            status.textContent = 'Could not open the camera: ' +
                (err && err.message ? err.message : err);
            return;
        }

        modalEl.addEventListener('click', (e) => {
            if (e.target.dataset.act === 'close' || e.target === modalEl) stop();
        });
    }

    function stop() {
        running = false;
        if (reader) { try { reader.reset(); } catch (e) { /* ignore */ } reader = null; }
        if (modalEl) { modalEl.remove(); modalEl = null; }
    }

    window.startCameraScan = start;
})();
