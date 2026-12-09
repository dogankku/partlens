# PartLens yol haritası

## Akış

1. **Fotoğraf:** Kullanıcı parçanın 3–6 fotoğrafını çeker. Ölçek için isteğe bağlı olarak yazdırılabilir bir kalibrasyon kartı kullanılır.
2. **Yapı çıkarma (yapay zekâ):** Yapay zekâ özellikleri (gövde, boşaltma, delik, kademe, boss, radyus), simetriyi ve oranları bir *özellik listesi* olarak çıkarır.
3. **Standartlara yaslanma:** Yaklaşık ölçüler en yakın standart değerlere yuvarlanır (metrik vida, rulman, kama, diş adımı).
4. **Kumpas rehberi:** Uygulama, parça üzerinde işaretleyerek 3–5 kritik ölçüyü ister. Ölçü elle yazılır ya da Bluetooth kumpastan otomatik gelir.
5. **Parametrik model:** Özellik listesi ve ölçüler bir SolidCraft komut dosyasına (`*.json`) çevrilir; SolidCraft modeli kurar ve hacmi kontrol eder.
6. **Çıktı:** `.sc` (düzenlenebilir), `.step` (CAD), `.stl`/`.3mf` (3D baskı).

## Kilometre taşları

- [x] **Kavram kanıtı:** Üç fotoğraf ve 5 kumpas ölçüsünden SolidCraft'ta parametrik parça (`examples/kose-kapagi`).
- [ ] **Özellik listesi şeması:** Fotoğraftan çıkan yapının standart JSON biçimi (gövde tipi, özellikler, simetri, güven skorları).
- [ ] **Şemadan SolidCraft komut dosyasına derleyici:** Özellik listesini otomatik olarak `solidcraft-cli` komutlarına çeviren modül.
- [ ] **Fotoğraftan yapı çıkarma:** Görüntü modeliyle özellik listesinin otomatik üretilmesi.
- [ ] **Standart kütüphanesi:** ISO metrik vida, havşa/kademe, rulman yatakları, profil kapakları.
- [ ] **Kumpas rehberi arayüzü:** Hangi ölçünün nereden alınacağını fotoğraf üzerinde gösteren web/mobil ekran.
- [ ] **Kalibrasyon kartı:** Yazdırılabilir desen kartı ve fotoğraftan ölçek okuma.
- [ ] **Web uygulaması:** Fotoğraf yükle → ölçüleri gir → 3D önizleme → STEP/STL indir.
- [ ] **Örnek kütüphanesi:** Braket, klips, düğme, kapak, flanş gibi 20+ farklı parça ile doğruluk testleri.

## Bilinen sınırlar

- Yalnızca fotoğrafa dayalı ölçek tahmini güvenilir değildir (ilk örnekte %55 sapma). Kumpas ölçüsü olmadan model "üretime hazır" sayılmaz.
- İçeride görünmeyen özellikler (boss yüksekliği, gizli kanallar) ek ölçü ya da ek fotoğraf ister.
