"""Goruntu eslestirme. Yalnizca piksellere bakar; oyuna dokunmaz."""
import json, os, uuid
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np
from game_data import CAPA

cv2.setNumThreads(1)  # paralelligi asagidaki havuz yonetir
HAVUZ = ThreadPoolExecutor(min(3, max(1, (os.cpu_count() or 4) // 4)))  # cekirdekler oyuna kalsin

KUCUK = 0.5      # ilk kaba tarama olcegi
RENK_FARKI = 30  # ortalama renk farki siniri (0-255)


def resim_oku(yol):
    # cv2.imread, yolda Turkce harf varsa Windows'ta calismaz
    return cv2.imdecode(np.fromfile(yol, np.uint8), cv2.IMREAD_COLOR)


def resim_yaz(yol, img):
    ok, b = cv2.imencode(".png", img)
    if not ok:
        raise OSError("PNG yazılamadı")
    b.tofile(yol)


class Kutuphane:
    def __init__(self, klasor):
        self.klasor = klasor
        os.makedirs(klasor, exist_ok=True)
        self.dizin = os.path.join(klasor, "index.json")
        self.kayitlar = []
        if os.path.exists(self.dizin):
            with open(self.dizin, encoding="utf-8") as f:
                self.kayitlar = json.load(f)
        self.resimler = {}
        for k in self.kayitlar:
            yol = os.path.join(klasor, k["dosya"])
            if os.path.exists(yol):
                self.resimler[k["dosya"]] = resim_oku(yol)

    def _kaydet(self):
        gecici = self.dizin + ".tmp"
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(self.kayitlar, f, ensure_ascii=False, indent=1)
        os.replace(gecici, self.dizin)

    def ekle(self, ad, img, ekran_h, x=0, y=0):
        dosya = uuid.uuid4().hex[:12] + ".png"
        resim_yaz(os.path.join(self.klasor, dosya), img)
        self.resimler[dosya] = img.copy()
        self.kayitlar.append({"ad": ad, "dosya": dosya, "ekran_h": ekran_h,
                              "x": int(x), "y": int(y)})
        self._kaydet()

    def sil(self, ad):
        for k in [k for k in self.kayitlar if k["ad"] == ad]:
            self.resimler.pop(k["dosya"], None)
            yol = os.path.join(self.klasor, k["dosya"])
            if os.path.exists(yol):
                os.remove(yol)
        self.kayitlar = [k for k in self.kayitlar if k["ad"] != ad]
        self._kaydet()

    def ogrenilen(self):
        return {k["ad"] for k in self.kayitlar if k["dosya"] in self.resimler}

    def resim(self, ad):
        for k in reversed(self.kayitlar):
            if k["ad"] == ad and k["dosya"] in self.resimler:
                return self.resimler[k["dosya"]]

    def capalar(self):
        return [k for k in list(self.kayitlar) if k["ad"] == CAPA and k["dosya"] in self.resimler]

    def capa_gorunur(self, al, H, esik=0.8):
        """Envanter isareti ogretildigi yerde mi? al(x, y, w, h) kucuk bir bolge dondurur."""
        for k in self.capalar():
            o = H / k["ekran_h"]
            t = self.resimler[k["dosya"]]
            if abs(o - 1) > 0.005:
                t = cv2.resize(t, None, fx=o, fy=o, interpolation=cv2.INTER_AREA)
            h, w = t.shape[:2]
            p = al(round(k["x"] * o) - 6, round(k["y"] * o) - 6, w + 12, h + 12)
            if p is None or p.shape[0] < h or p.shape[1] < w:
                continue
            q = np.nan_to_num(cv2.matchTemplate(p, t, cv2.TM_CCOEFF_NORMED), nan=0, posinf=0, neginf=0)
            if q.max() >= esik:
                return True
        return False

    def tara(self, sahne, esik=0.86):
        """Sahnedeki esyalari bulur: [{ad,x,y,w,h,puan}]"""
        H, W = sahne.shape[:2]
        # Kaba tarama gri ve yari boyda (hizli); dogrulama renkli ve tam boyda
        kucuk = cv2.cvtColor(cv2.resize(sahne, None, fx=KUCUK, fy=KUCUK,
                                        interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)

        def tek(k):
            t = self.resimler.get(k["dosya"])
            if t is None:
                return []
            o = H / k["ekran_h"]
            if abs(o - 1) > 0.005:
                t = cv2.resize(t, None, fx=o, fy=o,
                               interpolation=cv2.INTER_AREA if o < 1 else cv2.INTER_CUBIC)
            h, w = t.shape[:2]
            if h < 12 or w < 12 or h > H or w > W or t.std() < 3:
                return []
            tk = cv2.cvtColor(cv2.resize(t, None, fx=KUCUK, fy=KUCUK,
                                         interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
            r = np.nan_to_num(cv2.matchTemplate(kucuk, tk, cv2.TM_CCOEFF_NORMED),
                              nan=0, posinf=0, neginf=0)
            tepe = (r >= esik - 0.25) & (r <= 1.001) & (r == cv2.dilate(r, np.ones((9, 9))))
            ys, xs = np.nonzero(tepe)
            sira = np.argsort(-r[ys, xs])[:80]
            ort, cikti = t.reshape(-1, 3).mean(0), []
            for y, x in zip(ys[sira], xs[sira]):
                x0, y0 = max(0, int(x / KUCUK) - 3), max(0, int(y / KUCUK) - 3)
                p = sahne[y0:y0 + h + 7, x0:x0 + w + 7]
                if p.shape[0] < h or p.shape[1] < w:
                    continue
                q = np.nan_to_num(cv2.matchTemplate(p, t, cv2.TM_CCOEFF_NORMED),
                                  nan=0, posinf=0, neginf=0)
                _, puan, _, (dx, dy) = cv2.minMaxLoc(q)
                if not esik <= puan <= 1.001:
                    continue
                X, Y = x0 + dx, y0 + dy
                fark = np.abs(sahne[Y:Y + h, X:X + w].reshape(-1, 3).mean(0) - ort).max()
                if fark > RENK_FARKI:
                    continue
                cikti.append(dict(ad=k["ad"], x=X, y=Y, w=w, h=h, puan=float(puan)))
            return cikti

        hepsi = [b for l in HAVUZ.map(tek, [k for k in list(self.kayitlar) if k["ad"] != CAPA]) for b in l]
        # Ayni yerde birden cok aday varsa en yuksek puanli kalir
        hepsi.sort(key=lambda b: -b["puan"])
        kalan = []
        for b in hepsi:
            for c in kalan:
                kw = min(b["x"] + b["w"], c["x"] + c["w"]) - max(b["x"], c["x"])
                kh = min(b["y"] + b["h"], c["y"] + c["h"]) - max(b["y"], c["y"])
                if kw > 0 and kh > 0 and kw * kh > 0.35 * min(b["w"] * b["h"], c["w"] * c["h"]):
                    break
            else:
                kalan.append(b)
        return kalan
