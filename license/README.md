# PartLens lisans sistemi

İmzalı (Ed25519), donanıma bağlı (HWID) lisanslama. İlk **10 kullanım ücretsiz**;
sonrasında lisans anahtarı gerekir.

## Parçalar

| Dosya | Kim kullanır | Ne yapar |
|---|---|---|
| `hwid.py` | uygulama | Makineye özgü kararlı donanım kimliği üretir |
| `secure_store.py` | uygulama | Veriyi 3 gizli konuma yazar/okur |
| `license_guard.py` | uygulama | Deneme sayacı + imza doğrulama. **Açık anahtar** burada gömülü |
| `keygen.py` | **yalnızca üretici** | Özel anahtarla lisans üretir |
| `partlens_private.pem` | **yalnızca üretici** | GİZLİ özel anahtar — paylaşma, yükleme |

## Neden güvenli?

- Lisans **asimetrik imza** ile korunur. Uygulamada yalnızca açık anahtar vardır;
  onunla key **doğrulanır ama üretilemez**. Biri programı tersine mühendislikle
  açsa bile kendine geçerli key yapamaz; çünkü özel anahtar yalnızca sende.
- Her lisans bir HWID'ye bağlıdır: key başka bilgisayarda çalışmaz.
- Deneme sayacı 3 gizli yerde ve donanıma bağlı HMAC ile mühürlüdür; elle
  değiştirilen ya da silinen konum "hak dolmuş" sayılır.

> Not: Gizli depolama ve HWID caydırıcıdır, mutlak değildir. Asıl güvenlik imzadır.

## Kurulum (bir kez, üretici)

```bash
pip install cryptography
python license/keygen.py --init
```

Bu, `partlens_private.pem` dosyasını oluşturur (sende kalır) ve bir `PUBLIC_KEY_B64`
satırı basar. O satırı `license_guard.py` içine yapıştır. **Bu depodaki açık anahtar
örnektir; kendi çiftini üret ve özel anahtarı asla paylaşma.**

## Lisans üretme (üretici)

Müşteri sana HWID'sini gönderir (program hak dolunca ekranda gösterir):

```bash
python license/keygen.py --hwid F428-4C70-4FF8-3870-CF1E-29CA-FECB-93BD
python license/keygen.py --hwid <HWID> --expiry 2027-12-31   # süreli
python license/keygen.py --batch hwids.txt                   # toplu
```

Çıkan anahtarı müşteriye gönderirsin.

## Ana programa ekleme

Programın en başına:

```python
from license.license_guard import require_license
require_license(app_name="PartLens")   # hak doluysa key sorar, yoksa kapatır
```

ya da kendi arayüzünle:

```python
from license import license_guard as lg
ok, msg = lg.check("PartLens")
if not ok:
    show_dialog(msg)                   # HWID'yi gösterir
    if lg.activate(user_entered_key):
        continue_app()
```
