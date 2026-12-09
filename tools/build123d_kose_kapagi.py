"""Fotoğraftan parça — deneme 1: üçgen köşe profil kapağı (parametrik).

Tüm ölçüler mm. "TAHMIN" yazanlar fotoğraftan çıkarıldı (ölçek: klavye tuşu ≈ 18 mm),
"KUMPAS" yazanlar kullanıcıdan ölçülmesi istenecek kritik ölçüler.
"""
from build123d import *
import json, math, sys

P = dict(
    hipotenus=165.0,      # KUMPAS 1 — uzun kenar (fotoğrafta ~1420 px)
    derinlik=46.0,        # KUMPAS 2 — kapağın yüksekliği (yan yüz genişliği)
    et=3.0,               # KUMPAS 3 — duvar kalınlığı (tahmin 2.5–3)
    taban=3.0,            # TAHMIN — dış yüz (taban) kalınlığı
    uc_radyus=2.0,        # TAHMIN — 90° ucun hafif yuvarlatması
    delik_dis=12.0,       # KUMPAS 4 — dış yüzdeki havşa/kademe çapı (~12.9)
    delik_ic=5.0,         # KUMPAS 5 — vida deliği çapı (~5)
    kademe_derin=6.0,     # TAHMIN — dış kademenin derinliği
    boss_alt=16.0,        # TAHMIN — iç boss alt çapı
    boss_ust=13.5,        # TAHMIN — iç boss üst çapı
    boss_boy=26.0,        # TAHMIN — boss yüksekliği (tabandan)
    boss_kademe=14.0,     # TAHMIN — kalın kısmın boyu
    # Delik merkezleri (x: hipotenüsten uca doğru, y: simetri ekseninden)
    yan_delik_x=17.5, yan_delik_y=40.0,   # 1 ve 3: kenarlara eşit uzaklıkta (~17.5)
    orta_delik_x=48.0,                    # 2: simetri ekseninde
)
if len(sys.argv) > 1:
    P.update(json.load(open(sys.argv[1])))

H, D = P["hipotenus"], P["derinlik"]
A = H / 2  # dik ikizkenar üçgende uç yüksekliği = hipotenüs/2

with BuildPart() as kapak:
    # 1) Dolu üçgen gövde
    with BuildSketch():
        Polygon((0, -H / 2), (A, 0), (0, H / 2), align=None)
    extrude(amount=D)
    # 2) 90° ucu yuvarlat (dikey kenar)
    uc = kapak.edges().filter_by(Axis.Z).sort_by(Axis.X)[-1]
    fillet(uc, radius=P["uc_radyus"])
    # 3) İçini boşalt: üst yüz açık, et kalınlığı kadar duvar
    offset(amount=-P["et"], openings=kapak.faces().sort_by(Axis.Z)[-1])

    delikler = [(P["yan_delik_x"], P["yan_delik_y"]),
                (P["orta_delik_x"], 0.0),
                (P["yan_delik_x"], -P["yan_delik_y"])]
    # 4) Kademeli bosslar (tabandan yukarı)
    with Locations(*[(x, y, P["taban"]) for x, y in delikler]):
        Cylinder(P["boss_alt"] / 2, P["boss_kademe"],
                 align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations(*[(x, y, P["taban"]) for x, y in delikler]):
        Cylinder(P["boss_ust"] / 2, P["boss_boy"],
                 align=(Align.CENTER, Align.CENTER, Align.MIN))
    # 5) Vida deliği (boydan boya) + dış yüzde kademe
    with Locations(*[(x, y, 0) for x, y in delikler]):
        Cylinder(P["delik_ic"] / 2, P["taban"] + P["boss_boy"],
                 align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        Cylinder(P["delik_dis"] / 2, P["kademe_derin"],
                 align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

parca = kapak.part
export_step(parca, "kose_kapagi.step")
export_stl(parca, "kose_kapagi.stl", tolerance=0.05)
bb = parca.bounding_box()
print(json.dumps({"hacim_cm3": round(parca.volume / 1000, 2),
                  "kutu_mm": [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)],
                  "agirlik_g_ABS": round(parca.volume / 1000 * 1.05, 1),
                  "gecerli": parca.is_valid}, ensure_ascii=False))
