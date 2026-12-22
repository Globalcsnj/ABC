"""LAN IP lookup and a self-signed HTTPS certificate.

The certificate lets phones use the camera scanner: phone browsers only allow
camera access on an https:// page. It is self-signed, so each device shows a
one-time "not secure" warning that staff accept once.
"""
import datetime
import ipaddress
import os
import socket

CERT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "certs")
CERT_PATH = os.path.join(CERT_DIR, "cert.pem")
KEY_PATH = os.path.join(CERT_DIR, "key.pem")
# Records which IP the current certificate was built for, so we can rebuild it
# if the PC's address changes.
IP_MARKER = os.path.join(CERT_DIR, "cert-ip.txt")


def get_lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def _read_marker():
    try:
        with open(IP_MARKER) as f:
            return f.read().strip()
    except Exception:
        return ""


def ensure_cert(ip="127.0.0.1"):
    """Return (cert_path, key_path), generating a self-signed cert if needed.

    Returns (None, None) if the 'cryptography' package isn't installed, so the
    app can still run on http only.
    """
    os.makedirs(CERT_DIR, exist_ok=True)

    # Reuse an existing certificate as long as it still matches this PC's IP.
    if os.path.exists(CERT_PATH) and os.path.exists(KEY_PATH) and _read_marker() == ip:
        return CERT_PATH, KEY_PATH

    try:
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
    except ImportError:
        return None, None

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "ABC Inventory")])

    sans = [x509.DNSName("localhost"), x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]
    try:
        if ip and ip != "127.0.0.1":
            sans.append(x509.IPAddress(ipaddress.ip_address(ip)))
    except Exception:
        pass

    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=3650))
        .add_extension(x509.SubjectAlternativeName(sans), critical=False)
        .sign(key, hashes.SHA256())
    )

    with open(CERT_PATH, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    with open(KEY_PATH, "wb") as f:
        f.write(
            key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.TraditionalOpenSSL,
                serialization.NoEncryption(),
            )
        )
    with open(IP_MARKER, "w") as f:
        f.write(ip)

    return CERT_PATH, KEY_PATH
