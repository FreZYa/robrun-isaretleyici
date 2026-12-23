"""Hazir (saydam arka planli) simgelerle tanima.
Oyun butun simgeleri ayni oranda cizer; bu oran cozunurluge gore bir kez bulunur.
Once sahnenin kucuk gri halinde maskeli korelasyon, sonra renkli dogrulama."""
import os
import cv2
import numpy as np
from eslestirme import HAVUZ

KABA = 0.18        # kaba taramada simge olcegi (1 hucre ~ 27 piksel)
KABA_ESIK = 0.7
RENK = 45
# 1080p'ye gore 0.50 civari; once yakin, bulunmazsa uzak oranlar denenir
ORANLAR = [0.50 * 1.035 ** k for k in sorted(range(-7, 8), key=abs)]
UZAK = [0.50 * 1.035 ** k for k in sorted([*range(-14, -7), *range(8, 20)], key=abs)]


def _hazirla(img, o):
    """BGRA -> (bgr float32, maske float32), o oraninda"""
    t = cv2.resize(img, None, fx=o, fy=o, interpolation=cv2.INTER_AREA)
    return t[:, :, :3].astype(np.float32), (t[:, :, 3] > 225).astype(np.float32)


class HazirSimgeler:
    def __init__(self):
        self.ham, self.kaba, self._tam = {}, [], (None, {})

    def yukle(self, klasor, dosyalar):
        ham = {}
        for ad, kod in dosyalar.items():
            yol = os.path.join(klasor, kod + ".webp")
            if os.path.exists(yol):
                img = cv2.imdecode(np.fromfile(yol, np.uint8), cv2.IMREAD_UNCHANGED)
                if img is not None and img.ndim == 3 and img.shape[2] == 4:
                    ham[ad] = img
        # Oyunda sitedekinden farkli cizilen simgeler: "Ad.png" (ozgun boyda, saydam)
        ek = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ek_simgeler")
        for d in sorted(os.listdir(ek)) if os.path.isdir(ek) and ham else []:
            img = cv2.imdecode(np.fromfile(os.path.join(ek, d), np.uint8), cv2.IMREAD_UNCHANGED)
            if d.endswith(".png") and img is not None and img.ndim == 3 and img.shape[2] == 4:
                ham[d[:-4]] = img
        self.kur(ham)

    def kur(self, ham, dogal=1.0):
        """dogal: verilen resimlerin ozgun boya orani (yalnizca denemede 1'den farkli)"""
        self.dogal = dogal
        kaba, yon = [], {}
        for ad, img in ham.items():
            liste = [img]
            if max(img.shape[:2]) > 140 * dogal:   # birden cok hucre: cevrilmis de durabilir
                liste += [cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE), cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)]
            for i, g in enumerate(liste):
                g = np.ascontiguousarray(g)
                yon[ad, i] = g
                t, m = _hazirla(g, KABA / dogal)
                if m.sum() < 25:
                    m = (cv2.resize(g, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_AREA)[:, :, 3] > 120
                         ).astype(np.float32)
                t = cv2.cvtColor(t, cv2.COLOR_BGR2GRAY)
                n = m.sum()
                tz = (t - (t * m).sum() / n) * m
                kaba.append(((ad, i), tz, m, n, np.sqrt((tz ** 2).sum())))
        self._tam = (None, {})
        self.ham, self.yon, self.kaba = ham, yon, kaba

    def resim(self, ad):
        return self.ham.get(ad)

    def _tam_boy(self, s):
        if self._tam[0] != s:
            self._tam = (s, {})
        return self._tam[1]

    def tara(self, sahne, oran, esik=0.83, renk=RENK, sadece=None, bolge=None):
        """oran: ekrandaki simge / ozgun simge
        bolge: [(x0, y0, x1, y1)] verilirse yalnizca oralara degen esyalar aranir"""
        f = KABA / oran
        k = cv2.cvtColor(cv2.resize(sahne, None, fx=f, fy=f, interpolation=cv2.INTER_AREA),
                         cv2.COLOR_BGR2GRAY).astype(np.float32)
        k -= k.mean()
        kk = k * k
        tam = self._tam_boy(oran)
        cekirdek = np.ones((5, 5), np.uint8)

        def adaylar(kay, x0, y0, x1, y1):
            """Kaba benzerligi yuksek yerel tepeler: [(puan, y, x)]"""
            _, tz, m, n, nt = kay
            h, w = tz.shape
            s, ss = k[y0:y1, x0:x1], kk[y0:y1, x0:x1]
            if h > s.shape[0] or w > s.shape[1]:
                return []
            c = cv2.matchTemplate(s, tz, cv2.TM_CCORR)
            s1 = cv2.matchTemplate(s, m, cv2.TM_CCORR)
            v = cv2.matchTemplate(ss, m, cv2.TM_CCORR)
            v -= cv2.multiply(s1, s1, scale=1 / n)
            # r = c / (kok(v) * nt) > KABA_ESIK; kok yalnizca gecen noktalarda alinir
            ys, xs = np.nonzero((v > n * 9) & (c > 0) & (c * c > v * float((KABA_ESIK * nt) ** 2)))
            if not len(ys):
                return []
            r = np.zeros_like(c)
            p = r[ys, xs] = c[ys, xs] / (np.sqrt(v[ys, xs]) * nt)
            tepe = p == cv2.dilate(r, cekirdek)[ys, xs]
            return sorted(((float(a), int(b) + y0, int(d) + x0)
                           for a, b, d in zip(p[tepe], ys[tepe], xs[tepe])), reverse=True)[:8]

        def tek(kay):
            kim, (h, w) = kay[0], kay[1].shape
            if bolge is None:
                aday = adaylar(kay, 0, 0, k.shape[1], k.shape[0])
            else:
                aday = [a for x0, y0, x1, y1 in bolge for a in adaylar(
                    kay, max(0, int(x0 * f) - w - 2), max(0, int(y0 * f) - h - 2),
                    int(x1 * f) + w + 3, int(y1 * f) + h + 3)]
            if not aday:
                return []
            if kim not in tam:
                tam[kim] = _hazirla(self.yon[kim], oran / self.dogal)
            t, M = tam[kim]
            th, tw = M.shape
            M3 = cv2.merge([M, M, M])
            ort = (t * M3).sum((0, 1)) / M.sum()
            pay = int(1.5 / f) + 2
            cik = []
            for _, y, x in aday:
                x0, y0 = max(0, int(x / f) - pay), max(0, int(y / f) - pay)
                p = sahne[y0:y0 + th + 2 * pay, x0:x0 + tw + 2 * pay]
                if p.shape[0] < th or p.shape[1] < tw:
                    continue
                q = np.nan_to_num(cv2.matchTemplate(p.astype(np.float32), t, cv2.TM_CCOEFF_NORMED, mask=M3),
                                  nan=0, posinf=0, neginf=0)
                q[q > 1.001] = 0
                _, puan, _, (dx, dy) = cv2.minMaxLoc(q)
                if puan < esik:
                    continue
                X, Y = x0 + dx, y0 + dy
                g = sahne[Y:Y + th, X:X + tw].astype(np.float32)
                fark = float(np.abs((g * M3).sum((0, 1)) / M.sum() - ort).max())
                if fark > renk:
                    continue
                cik.append(dict(ad=kim[0], x=X, y=Y, w=tw, h=th, puan=float(puan) - fark / 400, ham=float(puan)))
            return cik
        hepsi = [b for l in HAVUZ.map(tek, [k for k in self.kaba if sadece is None or k[0][0] in sadece]) for b in l]
        return ele(hepsi)

    def oran_bul(self, sahne, dur=lambda: False, uzak=True):
        """Ekrandaki oran; guvenli eslesme yoksa None. uzak=False: yalnizca beklenen olcu civari"""
        return self._oran_bul(sahne, dur, ORANLAR, False) or \
            (self._oran_bul(sahne, dur, UZAK, True) if uzak else None)

    def _oran_bul(self, sahne, dur, oranlar, siki):
        en, H = (0, None), sahne.shape[0]
        for o in oranlar:
            if dur():
                return None
            o *= H / 1080
            p = self._guven(self.tara(sahne, o, 0.76))
            if p > en[0]:
                en = (p, o)
            if en[1] and en[0] >= 2.4 and abs(np.log(o / en[1])) > 0.06:
                break
        if en[1] is None:
            return None
        # Ince ayar: yalnizca guclu adaylarla, hizli
        ad = {b["ad"] for b in self.tara(sahne, en[1], 0.82)}
        if ad:
            en = max((sum(b["ham"] for b in self.tara(sahne, en[1] * k, 0.76, sadece=ad)), en[1] * k)
                     for k in np.arange(0.94, 1.061, 0.005))
        en = (en[0], float(en[1]))
        b = {x["ad"]: x["ham"] for x in self.tara(sahne, en[1], 0.86)}
        g = sum(v >= 0.9 for v in b.values())
        # Uzak oranlarda kucuk simgeler rastgele benzeyebilir: daha cok kanit iste
        return en[1] if (g >= 2 or len(b) >= 4) or (not siki and (g or len(b) >= 2)) else None

    @staticmethod
    def _guven(bul):
        # Ayni simgenin tekrarindan cok, farkli simgelerin guclu eslesmesi sayilir
        en = {}
        for b in bul:
            en[b["ad"]] = max(en.get(b["ad"], 0), b["ham"])
        return sum((v - 0.7) * 4 for v in en.values())


def ele(hepsi):
    """Ust uste binenlerden en yuksek puanli kalir"""
    kalan = []
    for b in sorted(hepsi, key=lambda b: -b["puan"]):
        for c in kalan:
            kw = min(b["x"] + b["w"], c["x"] + c["w"]) - max(b["x"], c["x"])
            kh = min(b["y"] + b["h"], c["y"] + c["h"]) - max(b["y"], c["y"])
            if kw > 0 and kh > 0 and kw * kh > 0.35 * min(b["w"] * b["h"], c["w"] * c["h"]):
                break
        else:
            kalan.append(b)
    return kalan
