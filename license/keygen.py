"""PartLens lisans üretme aracı — YALNIZCA ÜRETİCİ (sen) içindir.

Bu araç özel anahtarı (partlens_private.pem) kullanarak, bir müşterinin HWID'sine
bağlı imzalı lisans anahtarı üretir. Özel anahtar GİZLİDİR: kimseyle paylaşma,
GitHub'a yükleme. Açık anahtar (public) uygulamaya gömülür ve yalnızca doğrulama
yapar; onunla key üretilemez.

Kurulum (bir kez):
    python keygen.py --init
        -> partlens_private.pem (sende kalır) ve açık anahtarı ekrana basar.
           Ekrandaki PUBLIC_KEY_B64 değerini license_guard.py içine yapıştır.

Lisans üretme:
    python keygen.py --hwid XXXX-XXXX-...-XXXX
    python keygen.py --hwid XXXX-... --expiry 2027-12-31   # süreli lisans
        -> Müşteriye göndereceğin lisans anahtarını basar.

Toplu üretim:
    python keygen.py --batch hwids.txt    # her satırda bir HWID
"""
from __future__ import annotations
import argparse
import base64
import datetime
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

PRIV_PATH = Path(__file__).with_name("partlens_private.pem")


def init_keys() -> None:
    if PRIV_PATH.exists():
        print(f"UYARI: {PRIV_PATH.name} zaten var. Üzerine yazmak istersen önce sil.")
        sys.exit(1)
    priv = Ed25519PrivateKey.generate()
    PRIV_PATH.write_bytes(priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ))
    try:
        PRIV_PATH.chmod(0o600)
    except Exception:
        pass
    pub_raw = priv.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    pub_b64 = base64.b64encode(pub_raw).decode()
    print("Özel anahtar yazıldı:", PRIV_PATH)
    print("  -> Bu dosyayı GİZLİ tut, ASLA paylaşma/yükleme.\n")
    print("Aşağıdaki satırı license_guard.py içindeki PUBLIC_KEY_B64 yerine yapıştır:")
    print(f'PUBLIC_KEY_B64 = "{pub_b64}"')


def _load_priv() -> Ed25519PrivateKey:
    if not PRIV_PATH.exists():
        print(f"HATA: {PRIV_PATH.name} yok. Önce: python keygen.py --init")
        sys.exit(1)
    return serialization.load_pem_private_key(PRIV_PATH.read_bytes(), password=None)


def _normalize_hwid(hwid: str) -> str:
    return hwid.replace("-", "").replace(" ", "").strip().upper()


def make_license(hwid: str, expiry: str = "0") -> str:
    """HWID ve bitiş tarihinden imzalı lisans anahtarı üretir."""
    priv = _load_priv()
    hwid = _normalize_hwid(hwid)
    if expiry not in ("0", ""):
        d = datetime.datetime.strptime(expiry, "%Y-%m-%d").date()
        expiry = d.strftime("%Y%m%d")
    else:
        expiry = "0"
    payload = f"PLIC|{hwid}|{expiry}".encode()
    sig = priv.sign(payload)
    p = base64.urlsafe_b64encode(payload).decode().rstrip("=")
    s = base64.urlsafe_b64encode(sig).decode().rstrip("=")
    return f"{p}.{s}"


def main() -> None:
    ap = argparse.ArgumentParser(description="PartLens lisans üretme aracı (üretici)")
    ap.add_argument("--init", action="store_true", help="anahtar çifti oluştur")
    ap.add_argument("--hwid", help="müşterinin HWID'si")
    ap.add_argument("--expiry", default="0", help="bitiş tarihi YYYY-MM-DD (varsayılan: süresiz)")
    ap.add_argument("--batch", help="her satırda bir HWID olan dosya")
    args = ap.parse_args()

    if args.init:
        init_keys()
        return
    if args.batch:
        for line in Path(args.batch).read_text().splitlines():
            h = line.strip()
            if not h or h.startswith("#"):
                continue
            print(f"{h}\t{make_license(h, args.expiry)}")
        return
    if args.hwid:
        key = make_license(args.hwid, args.expiry)
        print("Lisans anahtarı (müşteriye gönder):")
        print(key)
        return
    ap.print_help()


if __name__ == "__main__":
    main()
