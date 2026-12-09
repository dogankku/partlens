"""Donanım kimliği (HWID) — kullanıcının bilgisayarına özgü, kararlı bir parmak izi.

Lisans bu kimliğe bağlanır: bir key yalnızca üretildiği makinede çalışır.
Platforma göre birden çok donanım özelliğini toplar, sıralar ve SHA-256 ile
tek bir dizeye indirger. Tek bir özellik değişse bile (ör. ağ kartı) diğerleri
sabit kaldığı için kimlik büyük ölçüde korunur; yine de kimliği birkaç
özelliğin çoğunluğuna göre değil, hepsinin birleşimine göre ürettiğimiz için
donanım büyük ölçüde değişirse yeni lisans gerekir (bu beklenen davranıştır).
"""
from __future__ import annotations
import hashlib
import platform
import subprocess
import sys
import uuid


def _run(cmd: list[str]) -> str:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        return out.stdout.strip()
    except Exception:
        return ""


def _windows_ids() -> list[str]:
    ids = []
    # Anakart seri no
    ids.append(_run(["wmic", "baseboard", "get", "serialnumber"]))
    # BIOS UUID
    ids.append(_run(["wmic", "csproduct", "get", "uuid"]))
    # İşlemci kimliği
    ids.append(_run(["wmic", "cpu", "get", "processorid"]))
    # C: disk seri no
    ids.append(_run(["wmic", "diskdrive", "get", "serialnumber"]))
    return ids


def _linux_ids() -> list[str]:
    ids = []
    for path in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
        try:
            with open(path) as f:
                ids.append(f.read().strip())
        except Exception:
            pass
    ids.append(_run(["cat", "/sys/class/dmi/id/product_uuid"]))
    ids.append(_run(["cat", "/sys/class/dmi/id/board_serial"]))
    return ids


def _macos_ids() -> list[str]:
    out = _run(["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"])
    ids = []
    for line in out.splitlines():
        if "IOPlatformUUID" in line or "IOPlatformSerialNumber" in line:
            ids.append(line.split("=")[-1].strip().strip('"'))
    return ids


def raw_components() -> list[str]:
    """Ham donanım özellikleri (hata ayıklama için)."""
    sysname = platform.system()
    parts: list[str] = [sysname, platform.machine()]
    # MAC adresi (ağ kartı) — her platformda var
    parts.append(hex(uuid.getnode()))
    if sysname == "Windows":
        parts += _windows_ids()
    elif sysname == "Linux":
        parts += _linux_ids()
    elif sysname == "Darwin":
        parts += _macos_ids()
    # Boş ve anlamsız değerleri at
    return [p for p in parts if p and p.strip() and "serialnumber" not in p.lower()]


def get_hwid() -> str:
    """Bu makinenin kararlı donanım kimliği: 32 karakterlik büyük harf hex."""
    parts = sorted(set(raw_components()))
    blob = "|".join(parts).encode("utf-8", "ignore")
    return hashlib.sha256(blob).hexdigest()[:32].upper()


def pretty_hwid() -> str:
    """Kullanıcının okuyup gönderebileceği biçim: XXXX-XXXX-XXXX-XXXX-XXXX-XXXX-XXXX-XXXX."""
    h = get_hwid()
    return "-".join(h[i:i + 4] for i in range(0, len(h), 4))


if __name__ == "__main__":
    print("HWID       :", get_hwid())
    print("Okunur HWID:", pretty_hwid())
    if "-v" in sys.argv:
        print("Bileşenler :", raw_components())
