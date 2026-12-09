"""Gizli, çok konumlu depolama — deneme sayacını ve lisansı 3 ayrı gizli yerde tutar.

Amaç: kullanıcının programı silip yeniden kurarak ya da tek bir dosyayı silerek
deneme hakkını sıfırlamasını zorlaştırmak. Veri 3 konuma yazılır; okurken en
"ileri" (en çok kullanılmış) değer esas alınır, böylece 1-2 konumu silmek işe
yaramaz. Konumlar işletim sistemine göre gizli klasör/dosya olarak oluşturulur
(Windows'ta gizli+sistem özniteliği, Unix'te nokta ile başlayan adlar).

Bu bir güvenlik duvarı değil, caydırıcıdır: kararlı bir saldırgan yine aşabilir.
Asıl güvenlik, lisansın özel anahtarla imzalanmasıdır (bkz. license_guard.py).
"""
from __future__ import annotations
import base64
import ctypes
import os
import platform
from pathlib import Path

_SYS = platform.system()


def _hide(path: Path) -> None:
    """Dosya/klasörü mümkünse gizle."""
    try:
        if _SYS == "Windows":
            FILE_ATTRIBUTE_HIDDEN = 0x02
            FILE_ATTRIBUTE_SYSTEM = 0x04
            ctypes.windll.kernel32.SetFileAttributesW(
                str(path), FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM
            )
        # Unix'te nokta ile başlayan ad zaten gizlidir.
    except Exception:
        pass


def _slot_paths(key: str) -> list[Path]:
    """Bir anahtar için 3 gizli konum. Adlar sıradan görünür (şüphe çekmez)."""
    b = base64.urlsafe_b64encode(key.encode()).decode().strip("=").lower()
    home = Path.home()
    paths: list[Path] = []
    if _SYS == "Windows":
        appdata = Path(os.environ.get("APPDATA", home / "AppData/Roaming"))
        local = Path(os.environ.get("LOCALAPPDATA", home / "AppData/Local"))
        progdata = Path(os.environ.get("PROGRAMDATA", "C:/ProgramData"))
        paths = [
            appdata / "Microsoft" / "Windows" / "Themes" / f".{b}.dat",
            local / "Temp" / ".cache" / f"{b}.bin",
            progdata / "Microsoft" / "Crypto" / f".{b}",
        ]
    elif _SYS == "Darwin":
        paths = [
            home / "Library" / "Application Support" / ".cfprefs" / f".{b}",
            home / "Library" / "Caches" / ".sys" / f"{b}.dat",
            home / f".{b}.cfg",
        ]
    else:  # Linux ve diğerleri
        xdg = Path(os.environ.get("XDG_CONFIG_HOME", home / ".config"))
        cache = Path(os.environ.get("XDG_CACHE_HOME", home / ".cache"))
        paths = [
            xdg / ".fontconfig" / f".{b}",
            cache / ".gstreamer" / f"{b}.dat",
            home / f".{b}.cfg",
        ]
    return paths


def write_blob(key: str, data: bytes) -> int:
    """Veriyi 3 konuma yazar. Kaç konuma yazılabildiğini döndürür."""
    ok = 0
    for p in _slot_paths(key):
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            _hide(p.parent)
            p.write_bytes(data)
            _hide(p)
            ok += 1
        except Exception:
            continue
    return ok


def read_blobs(key: str) -> list[bytes]:
    """Tüm konumlardaki okunabilen verileri döndürür (0-3 adet)."""
    out: list[bytes] = []
    for p in _slot_paths(key):
        try:
            out.append(p.read_bytes())
        except Exception:
            continue
    return out


def erase(key: str) -> None:
    """Tüm konumları siler (test/temizlik için)."""
    for p in _slot_paths(key):
        try:
            p.unlink()
        except Exception:
            continue
