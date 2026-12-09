# PartLens

**Fotoğrafını çek, kumpasla birkaç ölçü al, parçan üretime hazır.**

PartLens, elindeki fiziksel bir parçanın birkaç telefon fotoğrafından **düzenlenebilir, parametrik bir 3D CAD modeli** çıkarır. Fotoğraf parçanın *yapısını* verir (delikler, kademeler, simetri, oranlar); kumpasla alınan 3–5 kritik ölçü ise *ölçeği ve hassasiyeti* verir. Sonuç, ölçüleri sonradan değiştirilebilen bir tasarım dosyası, STEP (CAD) ve STL (3D baskı) olur.

> *Take a few photos, measure 3–5 dimensions with a caliper, get a parametric CAD part.* PartLens turns photos of a physical part into an editable, parametric 3D model. Photos give the structure; a caliper gives the scale.

## Neden fotoğraf + kumpas?

Sadece fotoğrafla yapılan 3D tarama milimetre mertebesinde hata verir; bir rulman yatağı ya da sıkı geçme ise 0,01–0,05 mm ister. PartLens bu yüzden işi ikiye böler:

| Kaynak | Neyi verir | Güvenilirlik |
|---|---|---|
| Fotoğraf | Özellikler, simetri, oranlar | Yüksek |
| Standartlara yaslanma | Cıvata, rulman, delik çapları (ör. Ø8 kademe + Ø4 → M4) | Yüksek |
| Kumpas (3–5 ölçü) | Mutlak ölçek ve kritik ölçüler | 0,02 mm |

## İlk örnek: üçgen köşe kapağı

`examples/kose-kapagi/` klasöründe, üç telefon fotoğrafından baştan sona yapılmış ilk deneme var.

| | |
|---|---|
| ![Fotoğraf](examples/kose-kapagi/fotograflar/2_ic_taraf.jpg) | ![SolidCraft modeli](examples/kose-kapagi/solidcraft_ustten.png) |
| Girdi: telefon fotoğrafı | Çıktı: SolidCraft'ta parametrik model |

- **Yapı (fotoğraftan):** dik ikizkenar üçgen, içi boş kapak, 3 kademeli vida bossu, dış yüzde kademeli delikler, yuvarlatılmış uç.
- **Kumpas ölçüleri:** uzun kenar 106 mm, yükseklik 30 mm, et 2 mm, dış delik Ø8, vida deliği Ø4.
- **Ders:** Fotoğraftan çıkan oranlar doğru çıktı (yükseklik/uzunluk 0,28 → gerçek 0,283), ama yalnızca fotoğrafa dayalı ölçek tahmini %55 saptı. Tek bir kumpas ölçüsü modeli doğru ölçeğe oturttu.
- **Doğrulama:** SolidCraft ve bağımsız bir OpenCascade modeli aynı hacmi verdi (21.826 / 21.830 mm³, fark %0,02).

| Dosya | Ne işe yarar |
|---|---|
| `kose_kapagi.json` | Parçayı adım adım kuran SolidCraft komut dosyası (14 parametre) |
| `kose_kapagi.sc` | SolidCraft tasarım dosyası; parametreler panelinden ölçüler değiştirilebilir |
| `kose_kapagi.step` | Diğer CAD programları için |
| `kose_kapagi.stl` | 3D baskı için |
| `kumpas_olculeri.json` | Kullanılan ölçü seti |

## Çalıştırma

PartLens, CAD motoru olarak açık kaynak [SolidCraft](https://github.com/tangency-labs/solidcraft)'ı kullanır.

```bash
# Modeli kur ve ölç (dosya yazmadan)
solidcraft-cli eval examples/kose-kapagi/kose_kapagi.json

# Kur, kaydet ve dışa aktar
solidcraft-cli run examples/kose-kapagi/kose_kapagi.json \
  --save kose_kapagi.sc --out kose_kapagi.step --out kose_kapagi.stl

# Kayıtlı tasarımı başka ölçülerle yeniden üret
solidcraft-cli run --in examples/kose-kapagi/kose_kapagi.sc \
  --param hipotenus=120 --param derinlik=40 --out buyuk.step
```

`tools/` klasöründe SolidCraft olmadan da çalışan bağımsız bir doğrulama modeli (`build123d`, OpenCascade) ve önizleme çizici var:

```bash
pip install build123d pyvista
python tools/build123d_kose_kapagi.py examples/kose-kapagi/kumpas_olculeri.json
python tools/onizleme.py kose_kapagi.stl onizleme.png
```

## Yol haritası

Bkz. [docs/yol-haritasi.md](docs/yol-haritasi.md).

## Lisans ve atıf

PartLens'in kendi kodu ve örnekleri MIT lisanslıdır (bkz. [LICENSE](LICENSE)).

PartLens, SolidCraft altyapısı üzerine kurulmuştur. SolidCraft, SolidCraft geliştiricilerinin projesidir ve MIT veya Apache-2.0 lisanslıdır. PartLens bağımsız bir projedir; SolidCraft ile bağlantılı değildir ve SolidCraft tarafından desteklenmez. SolidCraft adı, logosu ve ikonları SolidCraft Brand Licence kapsamındadır ve bu repoda kullanılmaz. Ayrıntılar için [NOTICE](NOTICE) dosyasına bakın.
