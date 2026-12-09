#!/usr/bin/env python3
"""PartLens'i lisans korumasıyla çalıştırma örneği.

İlk 10 çalıştırma ücretsiz; sonra lisans anahtarı sorar.
"""
import sys
from pathlib import Path

# license paketini bul (depo kökü)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from license.license_guard import require_license  # noqa: E402

require_license(app_name="PartLens")

# Buradan sonrası asıl programdır. Örnek:
print("PartLens çalışıyor — köşe kapağı modeli kuruluyor...")
print("(gerçek işlem: solidcraft-cli run kose_kapagi.json ...)")
