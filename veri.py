"""ROB RUN Koleksiyon Masasi: 34 set (Aralik 2026 listesi).
Oyun guncellenirse buraya satir ekleyip degistirebilirsin. 'Ad*4' = 4 adet."""
_HAM = """
B1|Black Pirate Bottle, Severka Bottle, Happy Forester Bottle, Alcohol*10
B2|Spark Plugs, Car Headlight, DW-04, Car Parts*10
B3|Field Ration, Laser Rangefinder, Binoculars, Carabiner Set*10
B4|Gun Cleaning Kit, Gun Grease, Basic Gunpowder Kit, Weapon Parts*10
B5|SUGI Earrings, PEGIUET Watch, CHIPARDI Necklace, Costume Jewelry*10
B6|Vial With Supplements, Vial With Vaccine, Ophthalmoscope, Medications*10
B7|AIR-P Laptop, G-FLOW Smartphone, AIRHEADS Headphones, Electronics*10
A1|Fine Wine Bottle, Diamond Breeze Bottle, Omega Bottle, Alcohol*10
A2|Cheap Car Stereo, Affordable Dashcam, Hanging Dice, Car Parts*10
A3|Camping Stove, Snap-Snap Lighter, Steel Carabiner, Carabiner Set*10
A4|Gyroscope, Modern Compass, Imperial Collectible Knife, Weapon Parts*10
A5|MAFFI Earrings, ALON GIA Ring, ALON GIA Necklace, Costume Jewelry*10
A6|Thermometer, Vial With Illegal Drug, Burex Condoms, Medications*10
A7|Key-Ten-Do Console, MS MIC Headphones, D-MAX Smartphone, Electronics*10
S1|CollectiToy #3 Figure, Old Huba Cigars, Mystic Card Chronicles Deck
S2|Eclipse Bottle, PENARAI Watch, REFIER Necklace
S3|Cyber Collectible Knife, Standard Gunpowder Kit, Reinforced Carabiner
S4|Steering Wheel, Dashcam, HUBRID Laptop
S5|Deity Statue, Vial With Liquid, Glucometer
S6|ZTX Console, DS MAX Headphones, MAFFI Ring
S7|DIGITAL SOUL Comic Book, LACROCAS Perfume, Zipit Condoms
S8|Deity Statue, Car Perfume, Racer Keychain
S9|Old Pocket Bottle*4, Premium Multitool, RedOlive Lighter*2
S10|Professional Gun Cleaning Kit, Professional Gun Grease, Ballistic Chronograph
U1|Nightfall Collectible Knife, SkyDragon Lighter, DUCHEE Perfume
U2|PD STATION Laptop, Pit Bull Bobblehead, PRIDE Ring
U3|High-precision Stove, Joker's Choice Deck, Refined Gunpowder Kit
U4|Premium Car Compressor, Tuver Phone, Modern Tactical Binoculars
U5|Krystal Authority Bottle, POLEX Watch, Playgirl Condoms
U6|Beat Head Headphones, Tactical Carabiner, Drone Controller
U7|MASK Comic Book, PENARAI Necklace, Royal Motors Emblem
U8|OPALINE Magazine, AMINA Earrings, Cosmetic Ampule
U9|Dental Loupes, Synthetic Gun Grease, Collectible Multitool
U10|CollectiToy x TA, Premium Dashcam, Eason McKinley Card
"""
SETLER = {}
for _s in _HAM.strip().splitlines():
    _id, _p = _s.split("|")
    SETLER[_id] = {}
    for _x in _p.split(", "):
        _ad, _, _n = _x.partition("*")
        SETLER[_id][_ad] = int(_n or 1)

KADEME = {"B": ("Basic", "#6FB1E8"), "A": ("Additional", "#6CCB8B"),
          "S": ("Special", "#C79BF2"), "U": ("Unique", "#F2B84B")}
ESYALAR = sorted({e for s in SETLER.values() for e in s}, key=str.lower)
DIGER = "(Koleksiyon dışı - işaretleme)"
CAPA = "(Envanter açık işareti)"
OZEL = (DIGER, CAPA)


def setleri(esya, acik):
    return [k for k in SETLER if k in acik and esya in SETLER[k]]


def ihtiyac(esya, acik):
    return sum(SETLER[k][esya] for k in setleri(esya, acik))


def karar_ver(bulunanlar, acik, depo):
    """Her koleksiyon esyasina karar ekler.
    sakla : gerekli, depoda yok
    depoda: gereken adet depoda kayitli (baktigin sey depodaki de olabilir)
    fazla : ekranda, acik setlerin toplam ihtiyacindan cok var"""
    sayac, sonuc = {}, []
    for b in sorted(bulunanlar, key=lambda b: (b["y"], b["x"])):
        ad = b["ad"]
        if ad not in ESYALAR:
            continue
        gerek = ihtiyac(ad, acik)
        kalan = gerek - depo.get(ad, 0)
        sira = sayac.get(ad, 0)
        sayac[ad] = sira + 1
        # 10'luk malzemeler yigin halinde durur; adedi okunmadigi icin sayilmaz
        yigin = any(s.get(ad, 0) >= 10 for s in SETLER.values())
        if yigin:
            sira = 0
        karar = "sakla" if sira < kalan else "depoda" if sira < gerek else "fazla"
        sonuc.append({**b, "karar": karar, "setler": setleri(ad, acik), "yigin": yigin})
    return sonuc
