"""Oyun ve oyun gorseli gerektirmeyen testler: python -m unittest"""
import ast, os, string, unittest
import cv2
import numpy as np
import i18n
from engine import degisen_yerler, degiyor
from icon_names import DOSYA
from icon_detector import HazirSimgeler, ele
from game_data import ESYALAR, OZEL, SETLER, ihtiyac, karar_ver

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLCU = 0.4976


def simge(no):
    """Saydam zeminli, birbirinden farkli rastgele renkli sekil"""
    r = np.random.default_rng(no)
    h, w = int(r.integers(110, 135)), int(r.integers(70, 135))
    renk = cv2.resize(r.integers(0, 256, (5, 5, 3), dtype=np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
    alfa = np.zeros((h, w), np.uint8)
    cv2.ellipse(alfa, (w // 2, h // 2), (w // 2 - 3, h // 2 - 3), 0, 0, 360, 255, -1)
    return np.dstack([renk, alfa])


def sahne(ham, yerler, W=1600, H=900):
    img = np.full((H, W, 3), 38, np.uint8)
    for ad, (x, y) in yerler.items():
        t = cv2.resize(ham[ad], None, fx=OLCU, fy=OLCU, interpolation=cv2.INTER_AREA)
        a, p = t[:, :, 3:] / 255, img[y:y + t.shape[0], x:x + t.shape[1]]
        p[:] = t[:, :, :3] * a + p * (1 - a)
    return img


def ozet(bul):
    return sorted((b["ad"], b["x"], b["y"]) for b in bul)


class Tanima(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ham = {f"s{i}": simge(i) for i in range(20)}
        cls.h = HazirSimgeler()
        cls.h.kur(cls.ham)
        cls.yer = {f"s{i}": (60 + i % 5 * 200, 50 + i // 5 * 200) for i in range(10)}
        cls.img = sahne(cls.ham, cls.yer)

    def yerinde(self, bul, yer):
        self.assertEqual(sorted(b["ad"] for b in bul), sorted(yer))
        for b in bul:
            self.assertLessEqual(max(abs(b["x"] - yer[b["ad"]][0]), abs(b["y"] - yer[b["ad"]][1])), 2)

    def test_hepsini_dogru_yerde_bulur(self):
        self.yerinde(self.h.tara(self.img, OLCU, 0.85), self.yer)

    def test_bos_ekranda_isaret_yok(self):
        self.assertEqual(self.h.tara(np.full((900, 1600, 3), 38, np.uint8), OLCU, 0.85), [])

    def test_olcuyu_bulur(self):
        self.assertAlmostEqual(self.h.oran_bul(self.img), OLCU, delta=0.01)

    def test_kismi_tarama_tam_taramayla_ayni(self):
        yeni = {**self.yer, "s0": (1200, 600)}
        img2 = sahne(self.ham, yeni)
        gri = [cv2.cvtColor(cv2.resize(i, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
               for i in (img2, self.img)]
        yerler = [tuple(8 * v for v in r) for r in degisen_yerler(*gri)[2]]
        self.assertTrue(yerler)

        def deger(b):
            return any(degiyor(b, r) for r in yerler)
        eski = [b for b in self.h.tara(self.img, OLCU, 0.85) if not deger(b)]
        kismi = ele(eski + [b for b in self.h.tara(img2, OLCU, 0.85, bolge=yerler) if deger(b)])
        self.assertEqual(ozet(kismi), ozet(self.h.tara(img2, OLCU, 0.85)))
        self.yerinde(kismi, yeni)


class Kararlar(unittest.TestCase):
    def setUp(self):
        self.acik = set(SETLER)
        self.ad = next(e for e in ESYALAR if ihtiyac(e, self.acik) == 1)

    def karar(self, n, depo):
        return [b["karar"] for b in karar_ver([dict(ad=self.ad, x=i, y=0) for i in range(n)], self.acik, depo)]

    def test_kararlar(self):
        self.assertEqual(self.karar(2, {}), ["sakla", "fazla"])
        self.assertEqual(self.karar(1, {self.ad: 1}), ["depoda"])

    def test_her_esyanin_simge_adi_var(self):
        self.assertEqual(set(ESYALAR) - set(DOSYA), set())


class Ceviri(unittest.TestCase):
    def test_her_yazinin_ingilizcesi_var(self):
        def alan(t):
            return {a for _, a, _, _ in string.Formatter().parse(t) if a}
        for tr in OZEL:
            self.assertIn(tr, i18n.EN)
        for tr, en in i18n.EN.items():
            self.assertEqual(alan(tr), alan(en), tr)
        for f in ("engine.py", "main.py"):
            with open(os.path.join(KOK, f), encoding="utf-8") as d:
                agac = ast.parse(d.read())
            for n in ast.walk(agac):
                if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "ce" and isinstance(n.args[0], ast.Constant):
                    self.assertIn(n.args[0].value, i18n.EN, f"{f}:{n.lineno}")


if __name__ == "__main__":
    unittest.main()
