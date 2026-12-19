"""Generate a local self-signed certificate for the dummy Nike API.

The private key is intentionally local-only. Do not commit certs/*.key.
"""
import datetime
import ipaddress
import pathlib

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

ROOT = pathlib.Path(__file__).resolve().parents[1]
CERT_DIR = ROOT / "certs"
CERT_DIR.mkdir(parents=True, exist_ok=True)
CRT_PATH = CERT_DIR / "local.crt"
KEY_PATH = CERT_DIR / "local.key"

DNS_NAMES = [
    "nike.com",
    "*.nike.com",
    "api.nike.com",
    "nikeplus.nike.com",
    "plus.nike.com",
    "prd-msp-keryx.nike.com",
]

key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
subject = issuer = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "*.nike.com")])

cert = (
    x509.CertificateBuilder()
    .subject_name(subject)
    .issuer_name(issuer)
    .public_key(key.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(datetime.datetime.utcnow() - datetime.timedelta(days=1))
    .not_valid_after(datetime.datetime.utcnow() + datetime.timedelta(days=3650))
    .add_extension(
        x509.SubjectAlternativeName(
            [x509.DNSName(name) for name in DNS_NAMES]
            + [x509.IPAddress(ipaddress.IPv4Address("127.0.0.1"))]
        ),
        critical=False,
    )
    .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
    .sign(key, hashes.SHA256())
)

KEY_PATH.write_bytes(
    key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
)
CRT_PATH.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
print(f"wrote {CRT_PATH} ({CRT_PATH.stat().st_size} bytes)")
print(f"wrote {KEY_PATH} ({KEY_PATH.stat().st_size} bytes)")
