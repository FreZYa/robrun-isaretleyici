"""Arka planda calisan tarama dongusu."""
import os, threading, time, traceback
import cv2
import numpy as np
from PySide6.QtCore import QObject, Signal
import windows_api
from i18n import ce
from icon_detector import ele
from game_data import karar_ver


def imza(bul):
    return sorted((b["ad"], b["x"] // 4, b["y"] // 4, b["karar"], tuple(b["setler"])) for b in bul)


def degisen_yerler(k, eski):
    """1/8 boy iki gri goruntunun farki: (degisen nokta sayisi, maske, [(x0, y0, x1, y1)] kucuk boyda)"""
    fark = (cv2.absdiff(k, eski) > 10).astype(np.uint8)
    n = int(fark.sum())
    if n < 4:
        return n, fark, []
    fark = cv2.dilate(fark, np.ones((5, 5), np.uint8))
    _, _, ist, _ = cv2.connectedComponentsWithStats(fark)
    return n, fark, [(int(x), int(y), int(x + w), int(y + h)) for x, y, w, h, _ in ist[1:]]


def degiyor(b, r):
    return b["x"] < r[2] and b["x"] + b["w"] > r[0] and b["y"] < r[3] and b["y"] + b["h"] > r[1]


class Motor(QObject):
    sonuc = Signal(object)   # {bul, sol, ust, W, H, oto}
    temizle = Signal()
    hal = Signal(str)
    hata = Signal(str)
    oran = Signal(str, float)
    oran_yok = Signal()
    sorun = Signal(str)

    def __init__(self, kut, hazir, durum_al):
        super().__init__()
        self.kut, self.hazir, self.durum_al = kut, hazir, durum_al
        self.son_hal, self.sonraki_olcek = None, 0
        self.saglam = set()   # bu acilista guclu eslesmeyle dogrulanan (ekran boyu, olcu)
        self.yeniden_ara = 3  # dogrulanmamis olcu icin otomatik arama hakki
        self.oto = True
        self.durakla = self.bitti = self.elle = self.gizlendi = False
        self.uyan = threading.Event()
        self.cizildi = threading.Event()
        self.maske = []       # kaplamanin ortugu dikdortgenler (ekran pikseli)
        self._sifirla()
        self.ip = threading.Thread(target=self._dongu, daemon=True)

    def _sifirla(self):
        self.temiz = self.eski_kucuk = self.eski_imza = None
        self.son_ham = None   # (olcu, oyun alani, bulunanlar): degismeyen yerler yeniden taranmaz
        self.kismi = False

    def tara(self):
        self.elle = True
        self.uyan.set()

    def yeniden(self):
        """Set/depo/simge degisti: ayni goruntu yeniden degerlendirilsin."""
        self.eski_kucuk = None

    def kapat(self):
        self.bitti = True
        self.uyan.set()

    def ciz_bitti(self, maske):
        self.maske = maske
        self.cizildi.set()

    def _yolla(self, sinyal, *a):
        """Arayuz cizene kadar bekler; yoksa yakalanan goruntuyle maske uyusmaz."""
        self.cizildi.clear()
        sinyal.emit(*a)
        self.cizildi.wait(1)
        time.sleep(0.07)

    def _dongu(self):
        acik_mi = False
        while not self.bitti:
            bekle = 0.15
            try:
                if self.elle:
                    self.elle = self.denendi = False
                    self._yolla(self.temizle)
                    self._sifirla()
                    acik_mi = self._tara(False) and self.oto
                    if not self.oto or not acik_mi:
                        # elle sonuc ekranda kalsin; suresi arayuzde
                        self.uyan.wait(1.5)
                        self.uyan.clear()
                    continue
                d = self.durum_al()
                if self.durakla or not self.oto:
                    h = "kapali" if not self.oto else "durakladi"
                    aktif = False
                elif not windows_api.oyun_onde(d["oyun_basligi"]):
                    h, aktif = "oyun_yok", False
                elif not self.kut.ogrenilen() and not self.hazir.ham:
                    h, aktif = "simge_yok", False
                else:
                    aktif = self._envanter_acik()
                    h = "tariyor" if aktif else "bekliyor"
                self._hal(h)
                if aktif:
                    t = time.time()
                    var = self._tara(True)
                    acik_mi = True
                    # Surenin en cok ucte birinde calis; bos menude seyrek bak
                    bekle = min(1.0, max(0.25 if var else 0.8, 2 * (time.time() - t)))
                elif acik_mi:
                    acik_mi = False
                    self._yolla(self.temizle)
                    self._sifirla()
            except Exception as e:
                if self.bitti:
                    return
                traceback.print_exc()
                self.hata.emit(str(e))
                bekle = 2
            bit = time.time() + bekle
            while time.time() < bit and not self.uyan.wait(0.1):
                if acik_mi and not self.gizlendi and not self._envanter_acik():
                    break
            self.uyan.clear()

    def _tani(self, img, alan, oran):
        """Elle taramada hicbir sey bulunmazsa inceleme icin son goruntuyu yerel klasore yazar."""
        k = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagnostics")
        os.makedirs(k, exist_ok=True)
        cv2.imencode(".png", img)[1].tofile(os.path.join(k, "last_scan.png"))
        en = []
        for o in {oran, 0.5 * alan[3] / 1080} - {None}:
            b = self.hazir.tara(img[alan[1]:alan[1] + alan[3], alan[0]:alan[0] + alan[2]], o, 0.6, renk=300)
            en.append(f"oran {o:.4f}: " + ", ".join(
                f"{x['ad']} {x['ham']:.2f}" for x in sorted(b, key=lambda x: -x["ham"])[:12]))
        with open(os.path.join(k, "report.txt"), "w", encoding="utf-8") as f:
            f.write(f"goruntu {img.shape} ortalama {img.mean():.1f}\nalan {alan}\npencere {windows_api.on_pencere()}\n"
                    f"simge {len(self.hazir.ham)}\nkayitli {self.durum_al()['oranlar']}\n" + "\n".join(en))
        self.sorun.emit(ce("Eşya tanınmadı. Son görüntü program klasöründeki \"diagnostics\" klasörüne kaydedildi."))

    def _hal(self, h):
        if h != self.son_hal:
            self.son_hal = h
            self.hal.emit(h)

    def _oran_al(self, img, oto, oranlar, uzak=True):
        """Hazir simgelerin bu ekrandaki olcegi. (oran, yeni mi)"""
        anahtar = f"{img.shape[1]}x{img.shape[0]}"
        if anahtar in oranlar:
            return oranlar[anahtar], False
        if oto and time.time() < self.sonraki_olcek:
            return None, False
        self._hal("olcek")
        # Otomatik arama F8'i bekletmesin: basilirsa birakilir, elle tarama devralir
        dur = lambda: self.bitti or self.durakla or (oto and (self.elle or not self._envanter_acik()))
        o = self.hazir.oran_bul(img, dur, uzak)
        if o is None and dur():
            return None, False
        if o is None:
            self.sonraki_olcek = time.time() + 20   # bos menude islemciyi yorma
            self.oran_yok.emit()
            return None, False
        self._yolla(self.oran, anahtar, o)
        return o, True

    def _envanter_acik(self):
        if self.kut.capalar():
            m = windows_api.monitor()
            return self.kut.capa_gorunur(lambda *a: windows_api.yakala(m, *a), m["height"])
        return windows_api.imlec()[2]

    def _tara(self, oto):
        if self.gizlendi:   # arayuz kutulari hemen kaldirmis
            self.gizlendi = False
            self.maske = []
            self._sifirla()
        m = windows_api.monitor()
        img = windows_api.yakala(m)
        # Kendi kutularimizin altini son temiz goruntuyle doldur
        if self.temiz is not None and self.temiz.shape == img.shape:
            for x0, y0, x1, y1 in self.maske:
                x0, y0 = max(0, x0), max(0, y0)
                img[y0:y1, x0:x1] = self.temiz[y0:y1, x0:x1]
        self.temiz = img
        k = cv2.cvtColor(cv2.resize(img, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA),
                         cv2.COLOR_BGR2GRAY)
        onceki, self.son_ham, yerler = self.son_ham, None, None
        if oto and self.eski_kucuk is not None and self.eski_kucuk.shape == k.shape:
            n, fark, kutular = degisen_yerler(k, self.eski_kucuk)
            if n < 4 and not self.kismi:
                self.son_ham = onceki
                return bool(self.eski_imza)
            # Az yer degistiyse yalnizca orasi; goruntu durulunca bir kez de tamami taranir
            if n >= 4 and onceki and len(kutular) <= 6 and fark.mean() < 0.35:
                yerler = [tuple(8 * t for t in r) for r in kutular]
                k = np.where(fark > 0, k, self.eski_kucuk)
        self.kismi = yerler is not None
        self.eski_kucuk = k
        d = self.durum_al()
        # Elle ogretilenler oncelikli: ayni yerde hazir simgeyi gecer
        hepsi = [{**b, "puan": b["puan"] + 1} for b in self.kut.tara(img, d["esik"])]
        if self.hazir.ham:
            ax, ay, aw, ah = windows_api.oyun_alani(m)
            oyun = img[ay:ay + ah, ax:ax + aw]
            if oyun.std() < 3:
                if not oto:
                    self.sorun.emit(ce("Oyunun görüntüsü alınamıyor (siyah ekran). Çerçevesiz modu dene."))
                return False
            o, yeni = self._oran_al(oyun, oto, d["oranlar"])
            if yeni:   # olcu ararken goruntu eskidi
                self.temiz = self.eski_kucuk = None
                return self._tara(oto)
            if o is None:
                self.eski_kucuk = None   # goruntu degismese de sure dolunca yeniden ara
            else:
                sinir, olcu = d["esik"] - 0.01, (aw, ah, o)
                durum = (olcu, ax, ay, sinir)
                if yerler and onceki[0] == durum:
                    yerler = [(x0 - ax, y0 - ay, x1 - ax, y1 - ay) for x0, y0, x1, y1 in yerler]
                    yerler = [r for r in yerler if r[2] > 0 and r[3] > 0 and r[0] < aw and r[1] < ah]
                    b = [x for x in onceki[1] if not any(degiyor(x, r) for r in yerler)]
                    if yerler:
                        b = ele(b + [x for x in self.hazir.tara(oyun, o, sinir, bolge=yerler)
                                     if any(degiyor(x, r) for r in yerler)])
                else:
                    self.kismi = False
                    b = self.hazir.tara(oyun, o, sinir)
                self.son_ham = (durum, b)
                if any(x["ham"] >= 0.9 for x in b):
                    self.saglam.add(olcu)
                supheli = olcu not in self.saglam
                if oto:
                    ara = supheli and self.yeniden_ara > 0 and time.time() >= self.sonraki_olcek
                    self.yeniden_ara -= ara
                else:
                    ara = (supheli or not b) and not self.denendi
                    self.denendi = True
                if ara:   # kayitli olcu bu ekrana uymuyor olabilir: bastan ara
                    _, yeni = self._oran_al(oyun, oto, {}, uzak=not oto)
                    if yeni:
                        self.temiz = self.eski_kucuk = None
                        return self._tara(oto)
                hepsi += [{**x, "x": x["x"] + ax, "y": x["y"] + ay} for x in b]
            if not oto and not hepsi:
                self._tani(img, (ax, ay, aw, ah), o)
        bul = karar_ver(ele(hepsi), d["acik"], d["depo"])
        if self.durakla:
            return False
        if oto and not self._envanter_acik():   # tarama surerken kapandi
            self.eski_kucuk = None
            return False
        i = imza(bul)
        if not oto or i != self.eski_imza:
            self.eski_imza = i
            self._yolla(self.sonuc, dict(bul=bul, sol=m["left"], ust=m["top"], W=img.shape[1],
                                         H=img.shape[0], oto=oto))
        return bool(bul)
