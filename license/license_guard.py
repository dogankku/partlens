"""PartLens lisans koruması — uygulama tarafı.

Akış:
  1. İlk 10 kullanım ücretsiz. Sayaç 3 gizli yerde tutulur (secure_store).
  2. 10 hak dolunca kullanıcıdan lisans anahtarı istenir.
  3. Lisans anahtarı Ed25519 ile İMZALI'dır. Uygulamada yalnızca AÇIK anahtar
     gömülüdür; key'in geçerliliği onunla doğrulanır. Özel anahtar yalnızca
     üreticide (keygen) olduğu için kimse kendine geçerli key üretemez.
  4. Lisans makinenin HWID'sine bağlıdır: bir key yalnızca üretildiği bilgisayarda
     çalışır.

Deneme sayacı donanıma bağlı bir HMAC ile mühürlenir: kullanıcı dosyayı elle
değiştirirse mühür tutmaz ve o konum "hak dolmuş" sayılır (güvenli taraf).

Entegrasyon (ana programda):
    from license.license_guard import require_license
    require_license(app_name="PartLens")   # gerekirse key sorar, yoksa çıkar
"""
from __future__ import annotations
import base64
import hashlib
import hmac
import struct
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from . import secure_store
from .hwid import get_hwid

# ---- Ayarlar -----------------------------------------------------------------

FREE_USES = 10                      # ücretsiz kullanım hakkı
_COUNTER_KEY = "partlens.trial"     # sayaç depolama anahtarı
_LICENSE_KEY = "partlens.lic"       # lisans depolama anahtarı
_MAGIC = b"PL01"
_SALT = b"PartLens-trial-v1"        # sayaç HMAC tuzu

# Üreticinin AÇIK anahtarı (base64). keygen.py bir çift üretince buraya yapıştır.
PUBLIC_KEY_B64 = "hegyppRcylrj9boWD+iCpSnTPtNaTjAHQ69tP+1VUcE="

# ---- Deneme sayacı -----------------------------------------------------------


def _counter_secret() -> bytes:
    return hashlib.sha256(get_hwid().encode() + _SALT).digest()


def _seal(count: int) -> bytes:
    rec = _MAGIC + struct.pack("<I", count)
    tag = hmac.new(_counter_secret(), rec, hashlib.sha256).digest()[:16]
    blob = rec + tag
    # Basit karıştırma (düz metin görünmesin)
    ks = hashlib.sha256(_counter_secret() + b"ks").digest()
    xored = bytes(b ^ ks[i % len(ks)] for i, b in enumerate(blob))
    return base64.b64encode(xored)


def _unseal(data: bytes) -> int | None:
    try:
        xored = base64.b64decode(data)
        ks = hashlib.sha256(_counter_secret() + b"ks").digest()
        blob = bytes(b ^ ks[i % len(ks)] for i, b in enumerate(xored))
        rec, tag = blob[:8], blob[8:24]
        if rec[:4] != _MAGIC:
            return None
        good = hmac.new(_counter_secret(), rec, hashlib.sha256).digest()[:16]
        if not hmac.compare_digest(tag, good):
            return None
        return struct.unpack("<I", rec[4:8])[0]
    except Exception:
        return None


def uses_so_far() -> int:
    """3 konumdaki en yüksek (en çok kullanılmış) sayaç. Bozuk konum = hak dolmuş."""
    counts = []
    for blob in secure_store.read_blobs(_COUNTER_KEY):
        c = _unseal(blob)
        counts.append(FREE_USES if c is None else c)  # kurcalanmış = dolmuş say
    return max(counts) if counts else 0


def record_use() -> int:
    """Bir kullanımı işler ve yeni toplam kullanım sayısını döndürür."""
    nxt = uses_so_far() + 1
    secure_store.write_blob(_COUNTER_KEY, _seal(nxt))
    return nxt


def remaining_free() -> int:
    return max(0, FREE_USES - uses_so_far())


# ---- Lisans doğrulama --------------------------------------------------------


def _public_key() -> Ed25519PublicKey:
    return Ed25519PublicKey.from_public_bytes(base64.b64decode(PUBLIC_KEY_B64))


def verify_key(license_key: str, hwid: str | None = None) -> bool:
    """Bir lisans anahtarı bu makine için geçerli mi?

    Key biçimi: base64url(payload) + "." + base64url(signature)
    payload = "PLIC|<HWID>|<expiry>"   (expiry: 0 = süresiz, yoksa YYYYMMDD)
    """
    hwid = hwid or get_hwid()
    try:
        payload_b64, sig_b64 = license_key.strip().split(".")
        payload = base64.urlsafe_b64decode(payload_b64 + "==")
        sig = base64.urlsafe_b64decode(sig_b64 + "==")
        _public_key().verify(sig, payload)  # imza geçersizse hata fırlatır
    except (InvalidSignature, ValueError, Exception):
        return False
    try:
        tag, key_hwid, expiry = payload.decode().split("|")
    except Exception:
        return False
    if tag != "PLIC" or key_hwid != hwid:
        return False
    if expiry != "0":
        import datetime
        try:
            end = datetime.datetime.strptime(expiry, "%Y%m%d").date()
            if datetime.date.today() > end:
                return False
        except Exception:
            return False
    return True


def is_licensed() -> bool:
    """Kayıtlı geçerli bir lisans var mı?"""
    for blob in secure_store.read_blobs(_LICENSE_KEY):
        try:
            if verify_key(blob.decode()):
                return True
        except Exception:
            continue
    return False


def activate(license_key: str) -> bool:
    """Lisansı doğrula ve geçerliyse 3 gizli yere kaydet."""
    if verify_key(license_key):
        secure_store.write_blob(_LICENSE_KEY, license_key.strip().encode())
        return True
    return False


# ---- Ana program için tek giriş noktası --------------------------------------


def check(app_name: str = "PartLens") -> tuple[bool, str]:
    """Programın çalışmasına izin var mı? (izin, mesaj) döndürür.

    - Lisanslıysa: (True, "licensed")
    - Deneme hakkı varsa: bir kullanım işler, (True, "trial: kalan N")
    - Hak dolduysa: (False, HWID içeren uyarı)
    """
    if is_licensed():
        return True, "licensed"
    if remaining_free() > 0:
        n = record_use()
        return True, f"trial: {FREE_USES - n} kullanım kaldı"
    from .hwid import pretty_hwid
    return False, (
        f"{app_name}: ücretsiz {FREE_USES} kullanım hakkınız doldu.\n"
        f"Lisans için bu kodu bize gönderin:\n  HWID: {pretty_hwid()}"
    )


def require_license(app_name: str = "PartLens") -> None:
    """Konsol uygulamaları için hazır akış: gerekirse key sorar, yoksa çıkar."""
    ok, msg = check(app_name)
    if ok:
        print(f"[{app_name}] {msg}")
        return
    print(msg)
    try:
        key = input("Lisans anahtarı: ").strip()
    except EOFError:
        key = ""
    if key and activate(key):
        print("Lisans etkinleştirildi. Teşekkürler!")
        return
    print("Geçerli bir lisans bulunamadı. Program kapatılıyor.")
    sys.exit(1)


if __name__ == "__main__":
    from .hwid import pretty_hwid
    print("HWID        :", pretty_hwid())
    print("Lisanslı    :", is_licensed())
    print("Kalan hak   :", remaining_free())
