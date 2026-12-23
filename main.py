"""ROB RUN koleksiyon isaretleyici: arayuz.
Ekrana bakar, taninan esyalarin ustune tiklamayi engellemeyen kutular cizer.
Oyunun dosyalarina, bellegine, agina dokunmaz; oyuna tus/fare gondermez."""
import json, os, sys, threading, time, traceback, urllib.request
import cv2
import numpy as np
from PySide6.QtCore import QLocale, QLockFile, QObject, QPoint, QRect, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QIcon, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QAbstractButton, QApplication, QButtonGroup, QCheckBox, QDoubleSpinBox,
                               QFileDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QMessageBox, QPushButton, QScrollArea, QSizePolicy,
                               QStackedWidget, QVBoxLayout, QWidget, QComboBox)
import i18n
import windows_api
from i18n import ce
from template_library import Kutuphane, resim_oku
from engine import Motor
from icon_names import DOSYA, KAYNAK
from icon_detector import HazirSimgeler
from game_data import CAPA, DIGER, ESYALAR, KADEME, OZEL, SETLER, ihtiyac

SURUM = "1.0.0"
KOK = os.path.dirname(os.path.abspath(__file__))
DURUM, AYAR = os.path.join(KOK, "state.json"), os.path.join(KOK, "settings.json")
VARSAYILAN = {"tara_tusu": "F8", "ogret_tusu": "F9", "esik": 0.86, "ekranda_kalma_sn": 8,
              "otomatik": True, "oyun_basligi": "", "olculer": {}, "dil": ""}
HAZIR = os.path.join(KOK, "icons")
GRI = "#A29C90"
VURGU = "#F2B84B"

STIL = """
* { font-family: 'Segoe UI Variable Text','Segoe UI','Inter','DejaVu Sans'; font-size: 14px; color: #F1ECE2; }
#pencere, #sayfa, QScrollArea, #ic { background: #1C1A17; border: none; }
#ust { background: #26231F; }
#hal { font-size: 22px; font-weight: 600; }
#alt, .soluk { color: #A9A294; }
#sekme { background: transparent; border: none; border-bottom: 3px solid transparent; padding: 10px 4px 9px 4px;
  margin-right: 18px; color: #A9A294; font-weight: 600; }
#sekme:hover { color: #F1ECE2; }
#sekme:checked { color: #F1ECE2; border-bottom-color: #F2B84B; }
#sekme:focus { color: #F2B84B; }
QPushButton { background: #37332D; border: 1px solid transparent; border-radius: 6px; padding: 8px 14px; }
QPushButton:hover { background: #454039; }
QPushButton:pressed { background: #2C2924; }
QPushButton:focus { border-color: #F2B84B; }
QPushButton:disabled { color: #6F6A60; }
#ana { background: #F2B84B; color: #1C1A17; font-weight: 600; }
#ana:hover { background: #FFCB66; }
#adet { padding: 0; font-size: 16px; min-width: 26px; max-width: 26px; min-height: 26px; max-height: 26px; }
#kart { background: #26231F; border-radius: 8px; }
#kart[kapali="true"] { background: #211F1B; }
#kod { font-size: 18px; font-weight: 700; }
#resim { background: #1C1A17; border-radius: 5px; color: #6F6A60; }
QLineEdit, QListWidget, QComboBox, QDoubleSpinBox { background: #1C1A17; border: 1px solid #454039;
  border-radius: 6px; padding: 7px 10px; selection-background-color: #F2B84B; selection-color: #1C1A17; }
QLineEdit:focus, QListWidget:focus, QComboBox:focus, QDoubleSpinBox:focus { border-color: #F2B84B; }
QComboBox QAbstractItemView { background: #26231F; selection-background-color: #454039; }
QListWidget::item { padding: 6px; border-radius: 4px; }
QListWidget::item:selected { background: #F2B84B; color: #1C1A17; }
#suzgec { padding: 6px 12px; background: transparent; border-color: #454039; }
#suzgec:checked { background: #454039; }
#suzgec:focus { border-color: #F2B84B; }
#baslik { font-size: 17px; font-weight: 600; }
QScrollBar:vertical { background: transparent; width: 12px; }
QScrollBar::handle:vertical { background: #454039; border-radius: 4px; min-height: 40px; margin: 2px; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
QComboBox::drop-down { border: none; width: 20px; }
QCheckBox { spacing: 8px; }
QCheckBox::indicator { width: 16px; height: 16px; border: 1px solid #6F6A60; border-radius: 4px; background: #1C1A17; }
QCheckBox::indicator:hover, QCheckBox:focus::indicator { border-color: #F2B84B; }
QCheckBox::indicator:checked { background: #F2B84B; border-color: #F2B84B; image: url(TIK); }
#secici { background: #26231F; border: 1px solid #F2B84B; border-radius: 8px; }
QToolTip { background: #37332D; color: #F1ECE2; border: none; padding: 5px; }
"""


def json_oku(yol, bos):
    try:
        with open(yol, encoding="utf-8-sig") as f:
            return {**bos, **json.load(f)}
    except FileNotFoundError:
        return dict(bos)
    except (ValueError, TypeError):
        os.replace(yol, yol + ".broken")
        return dict(bos)


def json_yaz(yol, veri):
    with open(yol + ".tmp", "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1)
    os.replace(yol + ".tmp", yol)


def pix(img):
    h, w = img.shape[:2]
    if img.shape[2] == 4:
        return QPixmap.fromImage(QImage(cv2.cvtColor(img, cv2.COLOR_BGRA2RGBA).tobytes(), w, h, w * 4,
                                        QImage.Format_RGBA8888).copy())
    return QPixmap.fromImage(QImage(img.tobytes(), w, h, w * 3, QImage.Format_BGR888).copy())


def ekran_bul(sol, ust):
    """Monitorun Qt karsiligi. Windows'ta sol-ust kose fiziksel piksel olarak korunur."""
    for s in QApplication.screens():
        if s.geometry().topLeft() == QPoint(sol, ust):
            return s
    return QApplication.primaryScreen()


def yazi(ad, metin, sar=False):
    l = QLabel(metin)
    l.setObjectName(ad)
    l.setWordWrap(sar)
    return l


def dugme(metin, f, ad=""):
    b = QPushButton(metin)
    b.setObjectName(ad)
    b.setCursor(Qt.PointingHandCursor)
    b.clicked.connect(lambda *_: f())
    return b


class Salter(QAbstractButton):
    def __init__(self, acik):
        super().__init__()
        self.setCheckable(True)
        self.setChecked(acik)
        self.setFixedSize(52, 28)
        self.setCursor(Qt.PointingHandCursor)
        self.setAccessibleName(ce("Otomatik işaretleme"))

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor("#F1ECE2"), 2) if self.hasFocus() else Qt.NoPen)
        p.setBrush(QColor(VURGU if self.isChecked() else "#454039"))
        p.drawRoundedRect(QRectF(1, 1, 50, 26), 13, 13)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#1C1A17" if self.isChecked() else "#A9A294"))
        p.drawEllipse(QRectF(28 if self.isChecked() else 5, 5, 18, 18))


class Kaplama(QWidget):
    """Oyunun ustundeki saydam katman. Tiklamalar altindaki oyuna gecer."""
    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool |
                         Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setWindowTitle("ROB RUN işaretleri")
        self.cizim, self.ozet = [], None

    def goster(self, v):
        e = ekran_bul(v["sol"], v["ust"])
        o = e.size().width() / v["W"]
        self.f = QFont("Segoe UI")
        self.f.setBold(True)
        self.f.setPixelSize(max(11, round(e.size().height() / 95)))
        fm = QFontMetrics(self.f)
        self.cizim, maske = [], []
        kenar = max(2, round(3 * o))

        def ekle(r):
            maske.append(tuple(int(x) for x in ((r.left() - 2) / o, (r.top() - 2) / o,
                                                (r.right() + 3) / o, (r.bottom() + 3) / o)))
        for b in v["bul"]:
            r = QRect(round(b["x"] * o), round(b["y"] * o), round(b["w"] * o), round(b["h"] * o))
            r.adjust(-kenar - 1, -kenar - 1, kenar + 1, kenar + 1)
            if b["karar"] == "sakla":
                renk = KADEME[max((s[0] for s in b["setler"]), key="BASU".index)][1]
                t = "+".join(b["setler"])
            else:
                renk, t = GRI, ce("DEPODA") if b["karar"] == "depoda" else ce("FAZLA")
            er = QRect(r.left(), r.top(), fm.horizontalAdvance(t) + 8, fm.height() + 2)
            self.cizim.append((r, er, t, QColor(renk), kenar))
            ekle(er)
            k = kenar
            for a in (QRect(r.left(), r.top(), r.width(), k), QRect(r.left(), r.bottom() - k + 1, r.width(), k),
                      QRect(r.left(), r.top(), k, r.height()), QRect(r.right() - k + 1, r.top(), k, r.height())):
                ekle(a)
        self.ozet = None
        if not v["oto"]:
            n = sum(b["karar"] == "sakla" for b in v["bul"])
            t = ce("{n} eşya sakla", n=n) if n else ce("Saklanacak eşya görünmüyor")
            w = fm.horizontalAdvance(t) + 28
            self.ozet = (QRect((e.size().width() - w) // 2, 14, w, fm.height() + 12), t)
            ekle(self.ozet[0])
        self.setGeometry(e.geometry())
        if self.cizim or self.ozet:
            self.show()
            self.raise_()
            self.repaint()
        else:
            self.hide()
        return maske

    def paintEvent(self, _):
        p = QPainter(self)
        p.setFont(self.f)
        for r, er, t, renk, k in self.cizim:
            p.fillRect(QRect(r.left(), r.top(), r.width(), k), renk)
            p.fillRect(QRect(r.left(), r.bottom() - k + 1, r.width(), k), renk)
            p.fillRect(QRect(r.left(), r.top(), k, r.height()), renk)
            p.fillRect(QRect(r.right() - k + 1, r.top(), k, r.height()), renk)
            p.fillRect(er, renk)
            p.setPen(QColor("#15130F"))
            p.drawText(er, Qt.AlignCenter, t)
        if self.ozet:
            p.fillRect(self.ozet[0], QColor("#26231F"))
            p.setPen(QColor("#F1ECE2"))
            p.drawText(self.ozet[0], Qt.AlignCenter, self.ozet[1])


class Ogretici(QWidget):
    """Donmus ekran goruntusu uzerinde esya cerceveleme."""
    kapandi = Signal()
    son_boy = None   # tek tikla ayni boy cerceve

    def __init__(self, img, ekran, kut, oneri=None):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setWindowTitle(ce("Simge öğret"))
        self.img, self.kut, self.oneri = img, kut, oneri
        self.pm = pix(img)
        self.setGeometry(ekran.geometry())
        self.o = min(self.width() / img.shape[1], self.height() / img.shape[0])
        self.bas = self.kutu = None
        self.tamamlar = []
        self.mesaj = ce("Eşyanın resmini çerçevele. Adet yazısı ve kutu kenarı dışarıda kalsın.")
        self.setCursor(Qt.CrossCursor)
        self.setMouseTracking(True)
        self.sec = s = QFrame(self)
        s.setObjectName("secici")
        s.setCursor(Qt.ArrowCursor)
        s.setFixedSize(350, 450)
        l = QVBoxLayout(s)
        l.addWidget(yazi("baslik", ce("Bu hangi eşya?")))
        self.ara = QLineEdit(placeholderText=ce("Yazarak ara, Enter ile kaydet"))
        self.ara.textChanged.connect(self.doldur)
        self.ara.returnPressed.connect(self.kaydet)
        self.ara.installEventFilter(self)
        self.lst = QListWidget()
        self.lst.itemDoubleClicked.connect(lambda _: self.kaydet())
        l.addWidget(self.ara)
        l.addWidget(self.lst)
        a = QHBoxLayout()
        a.addWidget(dugme(ce("Kaydet"), self.kaydet, "ana"))
        a.addWidget(dugme(ce("Vazgeç"), self.vazgec))
        l.addLayout(a)
        s.hide()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.fillRect(self.rect(), QColor("black"))
        p.drawPixmap(QRect(0, 0, round(self.img.shape[1] * self.o), round(self.img.shape[0] * self.o)), self.pm)
        p.setPen(QPen(QColor("#6CCB8B"), 2))
        for r in self.tamamlar:
            p.drawRect(r)
        if self.kutu:
            p.setPen(QPen(QColor(VURGU), 2))
            p.drawRect(self.kutu)
        f = QFont("Segoe UI")
        f.setPixelSize(16)
        f.setWeight(QFont.DemiBold)
        p.setFont(f)
        t = self.mesaj + ce("    Tek tık: son boyutta çerçeve.    Çıkış: Esc")
        r = QRect(0, 0, QFontMetrics(f).horizontalAdvance(t) + 40, 40)
        r.moveCenter(QPoint(self.width() // 2, 30))
        p.fillRect(r, QColor("#26231F"))
        p.setPen(QColor("#F1ECE2"))
        p.drawText(r, Qt.AlignCenter, t)

    def mousePressEvent(self, e):
        if e.button() == Qt.RightButton:
            return self.vazgec() if self.sec.isVisible() else self.close()
        if self.sec.isVisible():
            self.vazgec()
        self.bas = e.position().toPoint()
        self.kutu = QRect(self.bas, self.bas)

    def mouseMoveEvent(self, e):
        if self.bas:
            self.kutu = QRect(self.bas, e.position().toPoint()).normalized()
            self.update()

    def mouseReleaseEvent(self, e):
        if not self.bas:
            return
        r, bas, self.bas = self.kutu, self.bas, None
        if max(r.width(), r.height()) < 6 and Ogretici.son_boy:
            r = QRect(QPoint(0, 0), Ogretici.son_boy)
            r.moveCenter(bas)
        r = r.intersected(QRect(0, 0, int(self.img.shape[1] * self.o), int(self.img.shape[0] * self.o)))
        if min(r.width(), r.height()) / self.o < 20:
            self.kutu, self.mesaj = None, ce("Çerçeve çok küçük, resmin tamamına yakınını seç.")
            return self.update()
        self.kutu = r
        x = r.right() + 12 if r.right() + 370 < self.width() else max(8, r.left() - 362)
        self.sec.move(x, max(60, min(r.top(), self.height() - 460)))
        self.ara.setText("")
        self.doldur()
        self.sec.show()
        self.ara.setFocus()
        self.update()

    def doldur(self, *_):
        q = self.ara.text().lower().split()
        ogr = self.kut.ogrenilen()
        # Henuz ogretilmeyenler once
        ad = sorted(ESYALAR, key=lambda e: e in ogr) + list(OZEL)
        if self.oneri:
            ad.remove(self.oneri)
            ad.insert(0, self.oneri)
        self.lst.clear()
        for e in ad:
            if all(w in ce(e).lower() for w in q):
                i = QListWidgetItem(("✓  " if e in ogr else "") + ce(e))
                i.setData(Qt.UserRole, e)
                self.lst.addItem(i)
        self.lst.setCurrentRow(0)

    def eventFilter(self, o, e):
        if e.type() == e.Type.KeyPress and e.key() in (Qt.Key_Down, Qt.Key_Up):
            n = self.lst.currentRow() + (1 if e.key() == Qt.Key_Down else -1)
            if 0 <= n < self.lst.count():
                self.lst.setCurrentRow(n)
            return True
        return False

    def vazgec(self):
        self.sec.hide()
        self.kutu = None
        self.setFocus()
        self.update()

    def kaydet(self):
        i = self.lst.currentItem()
        if not i:
            return
        ad, r = i.data(Qt.UserRole), self.kutu
        x0, y0 = round(r.left() / self.o), round(r.top() / self.o)
        x1, y1 = round((r.right() + 1) / self.o), round((r.bottom() + 1) / self.o)
        parca = self.img[y0:y1, x0:x1]
        if parca.std() < 3:
            self.mesaj = ce("Bu bölge düz renk, ayırt edilemez. Eşyanın kendisini çerçevele.")
            return self.vazgec()
        self.kut.ekle(ad, parca, self.img.shape[0], x0, y0)
        if ad != CAPA:
            Ogretici.son_boy = r.size()
        self.tamamlar.append(QRect(r))
        self.oneri = None
        self.mesaj = ce("Kaydedildi: {ad}. Sıradakini çerçevele.", ad=ce(ad))
        self.vazgec()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.vazgec() if self.sec.isVisible() else self.close()

    def closeEvent(self, e):
        self.kapandi.emit()


class Satir(QWidget):
    def __init__(self, esya, adet, app):
        super().__init__()
        self.esya, self.app = esya, app
        l = QHBoxLayout(self)
        l.setContentsMargins(0, 0, 0, 0)
        l.setSpacing(6)
        self.resim = yazi("resim", "")
        self.resim.setFixedSize(38, 38)
        self.resim.setAlignment(Qt.AlignCenter)
        self.ad = QLabel(esya + (f"  ×{adet}" if adet > 1 else ""))
        self.ad.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.ad.setToolTip(esya)
        self.sayi = QLabel()
        l.addWidget(self.resim)
        l.addSpacing(4)
        l.addWidget(self.ad, 1)
        l.addWidget(self.sayi)
        for t, d, n in (("−", -1, ce("{esya} azalt", esya=esya)), ("+", 1, ce("{esya} artır", esya=esya))):
            b = dugme(t, lambda d=d: app.depo_deg(esya, d), "adet")
            b.setAccessibleName(n)
            l.addWidget(b)

    def yenile(self, resimler=True):
        var, top = self.app.depo.get(self.esya, 0), ihtiyac(self.esya, self.app.acik)
        self.sayi.setText(f"{var} / {top}")
        self.sayi.setToolTip(ce("Depoda olan / açık setler için gereken"))
        self.sayi.setStyleSheet(f"color: {'#6CCB8B' if top and var >= top else '#A9A294'}")
        if resimler:
            r = self.app.resim(self.esya)
            if r is None:
                self.resim.setPixmap(QPixmap())
                self.resim.setText("?")
                self.resim.setToolTip(ce("Simgesi yok"))
            else:
                self.resim.setPixmap(pix(r).scaled(36, 36, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                self.resim.setToolTip(ce("Tanınıyor"))
        self.ad.setStyleSheet("" if self.esya in self.app.ogr else "color: #A9A294")


class Kart(QFrame):
    def __init__(self, sid, app):
        super().__init__()
        self.sid, self.app = sid, app
        self.setObjectName("kart")
        ad, renk = KADEME[sid[0]]
        l = QVBoxLayout(self)
        l.setContentsMargins(14, 10, 12, 12)
        l.setSpacing(6)
        b = QHBoxLayout()
        k = yazi("kod", sid)
        k.setStyleSheet(f"color: {renk}")
        b.addWidget(k)
        a = QLabel(ad)
        a.setStyleSheet("color: #A9A294")
        b.addWidget(a)
        b.addStretch()
        self.top = QCheckBox(ce("Topluyorum"))
        self.top.setChecked(sid in app.acik)
        self.top.toggled.connect(lambda v: app.set_ac(sid, v))
        b.addWidget(self.top)
        l.addLayout(b)
        self.satirlar = [Satir(e, n, app) for e, n in SETLER[sid].items()]
        for s in self.satirlar:
            l.addWidget(s)
        l.addStretch()
        self.pk = dugme(ce("Paketledim"), lambda: app.paketle(sid))
        self.pk.setToolTip(ce("Setin parçalarını depo sayımından düşer"))
        l.addWidget(self.pk, 0, Qt.AlignRight)

    def yenile(self, resimler=True):
        for s in self.satirlar:
            s.yenile(resimler)
        self.pk.setEnabled(all(self.app.depo.get(e, 0) >= n for e, n in SETLER[self.sid].items()))
        k = "false" if self.sid in self.app.acik else "true"
        if self.property("kapali") != k:
            self.setProperty("kapali", k)
            self.style().unpolish(self)
            self.style().polish(self)


class Kopru(QObject):
    tus = Signal(int)
    tus_hata = Signal(str)
    indi = Signal(int, int, str)   # sayi, toplam, hata ('' yoksa); sayi == toplam: bitti


class Uygulama(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("pencere")
        self.setAttribute(Qt.WA_StyledBackground)
        self.resize(1040, 800)
        self.setMinimumSize(780, 560)
        self.ayar = json_oku(AYAR, VARSAYILAN)
        if self.ayar["dil"] not in i18n.DILLER:
            # Ilk acilista Windows'un diline uy
            tr = (QLocale.system().uiLanguages() or [""])[0].startswith("tr")
            self.ayar["dil"] = "tr" if tr else "en"
        i18n.sec(self.ayar["dil"])
        d = json_oku(DURUM, {"acik": list(SETLER), "depo": {}})
        self.acik, self.depo = {k for k in d["acik"] if k in SETLER}, d["depo"]
        self.kut = Kutuphane(os.path.join(KOK, "learned_icons"))
        self.hazir = HazirSimgeler()
        self.hazir.yukle(HAZIR, DOSYA)
        self.indiriyor = False
        self.ogr = self.tanidiklar()
        self.son, self.ogretici, self.not_ = [], None, ""
        self.kaplama = Kaplama()
        self.gizle_z = QTimer(self, singleShot=True, timeout=self.elle_gizle)
        self.gozcu = QTimer(self, interval=120, timeout=self.kapandi_mi)
        self.motor = Motor(self.kut, self.hazir, self.anlik)
        self.motor.oto = bool(self.ayar["otomatik"])
        self.motor.sonuc.connect(self.sonuc_geldi)
        self.motor.temizle.connect(self.temizle)
        self.motor.hal.connect(self.hal_geldi)
        self.motor.hata.connect(lambda t: self.bildir(ce("Tarama hatası: {hata}", hata=t)))
        self.motor.oran.connect(self.oran_geldi)
        self.motor.sorun.connect(lambda t: QTimer.singleShot(50, lambda: self.bildir(t, 20000)))
        self.motor.oran_yok.connect(lambda: self.bildir(
            ce("Tanıdığım eşya çıkmadı. Çantanda en az bir koleksiyon eşyası olsun; 20 saniye sonra yine bakarım.")))
        self.hal_kod = ""
        self.arayuz()
        self.hal_geldi("oyun_yok" if self.motor.oto else "kapali")
        self.kopru = Kopru()
        self.kopru.tus.connect(lambda i: self.f8() if i == 0 else self.ogret())
        self.kopru.tus_hata.connect(lambda t: self.bildir(
            ce("{tus} tuşunu başka bir program kullanıyor. Ayarlar'dan değiştir.", tus=t)))
        windows_api.tuslari_dinle([self.ayar["tara_tusu"], self.ayar["ogret_tusu"]],
                             self.kopru.tus.emit, self.kopru.tus_hata.emit)
        self.kopru.indi.connect(self.indi)
        self.motor.ip.start()
        if len(self.hazir.ham) < len(DOSYA):
            self.indir()

    def tanidiklar(self):
        return self.kut.ogrenilen() | set(self.hazir.ham)

    def resim(self, ad):
        r = self.hazir.resim(ad)
        return r if r is not None else self.kut.resim(ad)

    # ---------- hazir simgeler ----------
    def indir(self, bastan=False):
        if self.indiriyor:
            return
        self.indiriyor = True
        self.indir_d.setEnabled(False)
        self.hal_geldi(self.hal_kod)

        def is_():
            os.makedirs(HAZIR, exist_ok=True)
            n, hata, ust_uste = 0, "", 0
            for kod in DOSYA.values():
                yol = os.path.join(HAZIR, kod + ".webp")
                if bastan or not os.path.exists(yol):
                    try:
                        i = urllib.request.Request(KAYNAK.format(kod), headers={"User-Agent": f"RobRunIsaretleyici/{SURUM}"})
                        with urllib.request.urlopen(i, timeout=15) as y:
                            v = y.read(2_000_000)
                        img = cv2.imdecode(np.frombuffer(v, np.uint8), cv2.IMREAD_UNCHANGED)
                        if img is None or img.ndim != 3 or img.shape[2] != 4:
                            raise ValueError("beklenmeyen resim")
                        with open(yol + ".tmp", "wb") as f:
                            f.write(v)
                        os.replace(yol + ".tmp", yol)
                        ust_uste = 0
                    except Exception as e:
                        hata, ust_uste = str(e), ust_uste + 1
                        if ust_uste >= 4:
                            break
                    time.sleep(0.12)   # siteyi yormayalim
                n += 1
                self.kopru.indi.emit(n, len(DOSYA), "")
            self.kopru.indi.emit(-1, len(DOSYA), hata)
        threading.Thread(target=is_, daemon=True).start()

    def indi(self, n, top, hata):
        if n >= 0:
            self.not_ = ce("Simgeler indiriliyor: {n} / {top}", n=n, top=top)
            return self.hal_geldi(self.hal_kod)
        self.indiriyor = False
        self.indir_d.setEnabled(True)
        self.hazir.yukle(HAZIR, DOSYA)
        self.yenile()
        k = len(self.hazir.ham)
        self.bildir(ce("{n} simge hazır. Oyunda envanterini açabilirsin.", n=k) if k == top else
                    ce("{n} / {top} simge indi. Simgeler sayfasından yeniden dene. ({hata})", n=k, top=top, hata=hata), 15000)

    def oran_geldi(self, anahtar, o):
        self.ayar["olculer"][anahtar] = o
        json_yaz(AYAR, self.ayar)
        self.motor.ciz_bitti(self.motor.maske)

    def oran_sil(self):
        self.ayar["olculer"] = {}
        json_yaz(AYAR, self.ayar)
        self.motor.sonraki_olcek = 0
        self.motor.yeniden()
        self.bildir(ce("Envanteri bir sonraki açışında yeniden ayarlanacak."))

    def anlik(self):
        """Tarama is parcacigi icin degismez kopya."""
        return dict(acik=set(self.acik), depo=dict(self.depo), esik=float(self.ayar["esik"]),
                    oyun_basligi=self.ayar["oyun_basligi"], oranlar=dict(self.ayar["olculer"]))

    # ---------- yerlesim ----------
    def dil_deg(self, kod):
        if kod == self.ayar["dil"] or self.ogretici:
            return
        i18n.sec(kod)
        self.ayar_yaz("dil", kod)
        self.gizle_z.stop()
        self.kaplama.hide()
        self.motor.gizlendi = True   # kutular yeni dilde yeniden cizilsin
        QWidget().setLayout(self.layout())   # eski sayfalari birak
        self.not_ = ""
        self.arayuz()
        self.salter.setChecked(self.motor.oto)
        self.indir_d.setEnabled(not self.indiriyor)
        self.sekmeler[2].click()
        self.hal_geldi(self.hal_kod)

    def arayuz(self):
        self.setWindowTitle(ce("ROB RUN Koleksiyon İşaretleyici"))
        ana = QVBoxLayout(self)
        ana.setContentsMargins(0, 0, 0, 0)
        ana.setSpacing(0)
        ust = QFrame()
        ust.setObjectName("ust")
        ul = QVBoxLayout(ust)
        ul.setContentsMargins(24, 18, 24, 0)
        s = QHBoxLayout()
        m = QVBoxLayout()
        m.setSpacing(2)
        self.hal_l, self.alt_l = yazi("hal", ""), yazi("alt", "", True)
        m.addWidget(self.hal_l)
        m.addWidget(self.alt_l)
        s.addLayout(m, 1)
        s.addSpacing(16)
        s.addWidget(QLabel(ce("Otomatik")))
        self.salter = Salter(self.motor.oto)
        self.salter.toggled.connect(self.oto_deg)
        s.addWidget(self.salter)
        s.addSpacing(12)
        self.ogret_d = dugme(ce("Simge öğret ({tus})", tus=self.ayar["ogret_tusu"]), self.ogret_dugme, "ana")
        s.addWidget(self.ogret_d)
        ul.addLayout(s)
        ul.addSpacing(8)
        t = QHBoxLayout()
        t.setSpacing(0)
        self.sayfa = QStackedWidget()
        g = self.sekme_g = QButtonGroup(self)
        self.sekmeler = []
        for i, (ad, w) in enumerate(((ce("Setler"), self.setler_sayfasi()), (ce("Simgeler"), self.simge_sayfasi()),
                                     (ce("Ayarlar"), self.ayar_sayfasi()))):
            b = dugme(ad, lambda i=i: self.sayfa.setCurrentIndex(i), "sekme")
            b.setCheckable(True)
            b.setChecked(i == 0)
            g.addButton(b)
            self.sekmeler.append(b)
            t.addWidget(b)
            self.sayfa.addWidget(w)
        t.addStretch()
        ul.addLayout(t)
        ana.addWidget(ust)
        ana.addWidget(self.sayfa, 1)
        self.yenile()

    def kaydir(self, ic):
        ic.setObjectName("ic")
        a = QScrollArea()
        a.setWidgetResizable(True)
        a.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        a.setWidget(ic)
        return a

    def setler_sayfasi(self):
        w = QWidget()
        w.setObjectName("sayfa")
        l = QVBoxLayout(w)
        l.setContentsMargins(24, 16, 12, 0)
        h = QHBoxLayout()
        self.ara = QLineEdit(placeholderText=ce("Eşya veya set ara"))
        self.ara.setClearButtonEnabled(True)
        self.ara.setMaximumWidth(280)
        self.ara.textChanged.connect(self.suz)
        h.addWidget(self.ara, 1)
        h.addSpacing(8)
        self.kad = QButtonGroup(self)
        for i, (k, ad) in enumerate([("", ce("Hepsi"))] + [(k, v[0]) for k, v in KADEME.items()]):
            b = dugme(ad, self.suz, "suzgec")
            b.setCheckable(True)
            b.setChecked(i == 0)
            b.setProperty("k", k)
            self.kad.addButton(b)
            h.addWidget(b)
        h.addStretch()
        self.ekle_d = dugme(ce("Son bulunanları depoya ekle"), self.depoya_ekle)
        h.addWidget(self.ekle_d)
        h.addSpacing(12)
        l.addLayout(h)
        l.addSpacing(6)
        ic = QWidget()
        self.izgara = QGridLayout(ic)
        self.izgara.setContentsMargins(0, 0, 8, 20)
        self.izgara.setSpacing(12)
        self.izgara.setColumnStretch(0, 1)
        self.izgara.setColumnStretch(1, 1)
        self.kartlar = [Kart(s, self) for s in SETLER]
        self.bos = yazi("alt", ce("Aramana uyan set yok."))
        l.addWidget(self.bos)
        l.addWidget(self.kaydir(ic), 1)
        self.suz()
        return w

    def suz(self, *_):
        q = self.ara.text().lower().split()
        k = self.kad.checkedButton().property("k")
        n = 0
        for c in self.kartlar:
            metin = (c.sid + " " + " ".join(SETLER[c.sid])).lower()
            uy = c.sid.startswith(k) and all(x in metin for x in q)
            self.izgara.removeWidget(c)
            if uy:
                self.izgara.addWidget(c, n // 2, n % 2)
                n += 1
            c.setVisible(uy)
        for r in range(20):
            self.izgara.setRowStretch(r, 0)
        self.izgara.setRowStretch(n // 2 + 1, 1)
        self.bos.setVisible(n == 0)

    def simge_sayfasi(self):
        w = QWidget()
        w.setObjectName("sayfa")
        l = QVBoxLayout(w)
        l.setContentsMargins(24, 18, 24, 20)
        l.setSpacing(10)
        self.simge_b = yazi("baslik", "")
        l.addWidget(self.simge_b)
        l.addWidget(yazi("alt", ce(
            "Simgeler robrun.info sitesinden bu bilgisayara iner. Hakları oyunun sahiplerine aittir, paylaşma. Bir eşya "
            "oyunda tanınmıyorsa çantanı aç, {tus} tuşuna bas, resmini çerçevele ve adını seç.",
            tus=self.ayar["ogret_tusu"]), True))
        h = QHBoxLayout()
        self.indir_d = dugme(ce("Simgeleri yeniden indir"), lambda: self.indir(True))
        h.addWidget(self.indir_d)
        h.addWidget(dugme(ce("Ekran görüntüsünden öğret"), self.ogret_dosya))
        self.unut_d = dugme(ce("Öğrettiğimi sil"), self.unut)
        h.addWidget(self.unut_d)
        h.addStretch()
        l.addLayout(h)
        self.simge_l = QListWidget()
        self.simge_l.itemSelectionChanged.connect(self.unut_yenile)
        l.addWidget(self.simge_l, 1)
        return w

    def ayar_sayfasi(self):
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(24, 18, 24, 20)
        l.setSpacing(8)

        def bolum(b, a, *ws):
            l.addWidget(yazi("baslik", b))
            x = yazi("alt", a, True)
            x.setFixedWidth(680)
            x.ensurePolished()
            x.setMinimumHeight(x.heightForWidth(680))   # uzun aciklamanin sonu kesilmesin
            l.addWidget(x)
            h = QHBoxLayout()
            for y in ws:
                h.addWidget(y)
            h.addStretch()
            l.addLayout(h)
            l.addSpacing(18)
        self.dil_k = QComboBox()
        for kod, ad in i18n.DILLER.items():
            self.dil_k.addItem(ad, kod)
        self.dil_k.setCurrentIndex(self.dil_k.findData(self.ayar["dil"]))
        # Sayfa yeniden kuruldugu icin secim kutusunun isi bitsin
        self.dil_k.activated.connect(lambda i: QTimer.singleShot(0, lambda: self.dil_deg(list(i18n.DILLER)[i])))
        bolum(ce("Dil") if self.ayar["dil"] == "en" else "Dil / Language", ce("Programın ve kutulardaki yazıların dili."), self.dil_k)
        self.oyun_l = QLabel()
        self.oyun_d = dugme(ce("Oyunu tanıt"), self.oyun_tanit)
        bolum(ce("Oyun penceresi"), ce(
            "Program oyunu pencere adından tanır. Oyun açıkken hâlâ \"Oyun bekleniyor\" yazıyorsa düğmeye bas ve "
            "5 saniye içinde oyuna geç."), self.oyun_d, self.oyun_l)
        self.capa_l = QLabel()
        self.capa_d = dugme(ce("İşareti sil"), self.capa_sil)
        bolum(ce("Envanterin açıldığını anlama"), ce(
            "Program normalde fare imlecinin görünmesine bakar. Kutular envanter açıkken çıkmıyorsa ya da kapalıyken de "
            "kalıyorsa: envanter ekranında hep aynı yerde duran bir yazıyı {tus} ile çerçevele ve \"{ad}\" adıyla kaydet. "
            "Çanta ve bagaj için ayrı ayrı öğretebilirsin.", tus=self.ayar["ogret_tusu"], ad=ce(CAPA)), self.capa_d, self.capa_l)
        bolum(ce("Simge ölçüsü"), ce(
            "Simgelerin ekranındaki boyu, envanteri ilk açtığında bir kez ayarlanır. Oyunun arayüz boyutunu "
            "değiştirirsen yeniden ayarla."), dugme(ce("Yeniden ayarla"), self.oran_sil))
        self.esik = QDoubleSpinBox(minimum=0.6, maximum=0.98, singleStep=0.01, decimals=2)
        self.esik.setButtonSymbols(QDoubleSpinBox.NoButtons)
        self.esik.setMinimumWidth(80)
        self.esik.setValue(float(self.ayar["esik"]))
        self.esik.valueChanged.connect(lambda v: self.ayar_yaz("esik", round(v, 2)))
        bolum(ce("Benzerlik sınırı"), ce(
            "Yanlış eşya işaretleniyorsa yükselt, öğrettiğin eşya bulunmuyorsa düşür. Başlangıç değeri 0,86."), self.esik)
        ks = []
        for a, ad in (("tara_tusu", ce("Tara")), ("ogret_tusu", ce("Öğret"))):
            c = QComboBox()
            c.addItems([f"F{i}" for i in range(1, 13)])
            c.setCurrentText(self.ayar[a])
            c.currentTextChanged.connect(lambda t, a=a: (self.ayar_yaz(a, t),
                                         self.bildir(ce("Yeni tuş, programı kapatıp açınca geçerli olur."))))
            ks += [QLabel(ad), c]
        bolum(ce("Kısayol tuşları"), ce("Otomatik kapalıyken de tara tuşu çalışır. Oyunda kullandığın bir tuşu seçme."), *ks)
        l.addWidget(yazi("alt", ce("Sürüm {no}", no=SURUM)))
        l.addStretch()
        return self.kaydir(w)

    # ---------- durum ----------
    def hal_geldi(self, kod):
        self.hal_kod = kod
        t, o = self.ayar["tara_tusu"], self.ayar["ogret_tusu"]
        b, a = {
            "kapali": (ce("Otomatik kapalı"), ce("Çantan açıkken {tus} ile işaretle.", tus=t)),
            "durakladi": (ce("Simge öğretiliyor"), ce("Bitince Esc ile çık.")),
            "oyun_yok": (ce("Oyun bekleniyor"), ce("ROB RUN öne gelince kendiliğinden başlar.")),
            "simge_yok": (ce("Oyun açık, ama simge yok"), ce("Simgeler sayfasından indir.")),
            "olcek": (ce("Simge ölçüsü ayarlanıyor"), ce("Yalnızca ilk seferde. Envanteri açık tut, birazdan biter.")),
            "bekliyor": (ce("Oyun açık"), ce("Envanterini açınca eşyalar işaretlenecek.")),
            "tariyor": (ce("Envanter taranıyor"), ""),
        }[kod]
        if kod == "oyun_yok" and not self.ogr:
            b, a = ce("Önce simgeler gerekli"), ce("Simgeler sayfasından indir.")
        if kod == "tariyor":
            a = self.ozet()
        self.hal_l.setText(b)
        self.alt_l.setText(self.not_ or a)

    def bildir(self, t, ms=9000):
        self.not_ = t
        self.hal_geldi(self.hal_kod)
        QTimer.singleShot(ms, lambda: self.not_ == t and (setattr(self, "not_", ""),
                                                          self.hal_geldi(self.hal_kod)))

    def ozet(self):
        s = {k: sum(b["karar"] == k for b in self.son) for k in ("sakla", "depoda", "fazla")}
        return ce("{sakla} sakla, {depoda} depoda var, {fazla} fazla", **s) if self.son \
            else ce("Tanıdığım koleksiyon eşyası görünmüyor.")

    def yenile(self, resimler=True):
        self.ogr = self.tanidiklar()
        for c in self.kartlar:
            c.yenile(resimler)
        self.motor.yeniden()
        if resimler:
            n = len(self.ogr - set(OZEL))
            self.simge_b.setText(ce("{top} eşyanın {n} simgesi hazır", top=len(ESYALAR), n=n))
            self.simge_l.clear()
            for e in sorted(ESYALAR + list(OZEL), key=lambda e: e not in self.ogr):
                if e in OZEL and e not in self.ogr:
                    continue
                kac = sum(k["ad"] == e for k in self.kut.kayitlar)
                i = QListWidgetItem(ce(e) + (ce("   ({n} resim)", n=kac) if kac > 1 else ce("   (sen öğrettin)") if kac else "" if e in self.ogr else ce("   simgesi yok")))
                i.setData(Qt.UserRole, e)
                r = self.resim(e)
                if r is not None:
                    i.setIcon(QIcon(pix(r)))
                else:
                    i.setForeground(QColor("#A9A294"))
                self.simge_l.addItem(i)
            self.unut_yenile()
        self.oyun_l.setText(ce("Kayıtlı ad: {ad}", ad=self.ayar["oyun_basligi"]) if self.ayar["oyun_basligi"]
                            else ce("Kendiliğinden tanınıyor"))
        nc = len(self.kut.capalar())
        self.capa_l.setText(ce("{n} işaret öğretildi", n=nc) if nc else ce("İmleç kullanılıyor"))
        self.capa_d.setEnabled(bool(nc))
        self.ekle_d.setEnabled(any(b["karar"] == "sakla" and not b["yigin"] for b in self.son))

    def ayar_yaz(self, a, v):
        self.ayar[a] = v
        json_yaz(AYAR, self.ayar)
        self.motor.yeniden()

    def kaydet(self):
        json_yaz(DURUM, {"acik": [k for k in SETLER if k in self.acik], "depo": self.depo})
        self.yenile(False)

    def set_ac(self, sid, v):
        (self.acik.add if v else self.acik.discard)(sid)
        self.kaydet()

    def depo_deg(self, e, d):
        self.depo[e] = max(0, self.depo.get(e, 0) + d)
        self.kaydet()

    def paketle(self, sid):
        for e, n in SETLER[sid].items():
            self.depo[e] = max(0, self.depo.get(e, 0) - n)
        self.kaydet()
        self.bildir(ce("{sid} paketlendi, parçaları depodan düşüldü.", sid=sid))

    def depoya_ekle(self):
        al = [b for b in self.son if b["karar"] == "sakla" and not b["yigin"]]
        for b in al:
            self.depo[b["ad"]] = self.depo.get(b["ad"], 0) + 1
        self.son = []
        self.kaydet()
        self.bildir(ce("{n} eşya depoya eklendi. ×10 malzemeleri + ile elle gir.", n=len(al)))

    # ---------- tarama ----------
    def oto_deg(self, v):
        self.motor.oto = v
        self.ayar_yaz("otomatik", v)
        self.motor.uyan.set()

    def f8(self):
        if self.gizle_z.isActive():
            self.gizle_z.stop()
            return self.elle_gizle()
        if not self.ogr:
            return self.bildir(ce("Henüz simge yok. Simgeler sayfasından indir."))
        self.motor.tara()

    def sonuc_geldi(self, v):
        if self.ogretici:
            return self.temizle()
        self.motor.ciz_bitti(self.kaplama.goster(v))
        if v["bul"] or not v["oto"]:
            self.son = v["bul"]
        self.ekle_d.setEnabled(any(b["karar"] == "sakla" and not b["yigin"] for b in self.son))
        if v["oto"]:
            self.gizle_z.stop()
            self.gozcu.start()
        else:
            self.gizle_z.start(int(float(self.ayar["ekranda_kalma_sn"]) * 1000))
            self.bildir(self.ozet())
        self.hal_geldi(self.hal_kod)

    def kapandi_mi(self):
        """Envanter kapaninca suren taramayi beklemeden kutulari kaldirir."""
        if not self.kaplama.isVisible() or self.gizle_z.isActive():
            return self.gozcu.stop()
        if not windows_api.oyun_onde(self.ayar["oyun_basligi"]) or not self.motor._envanter_acik():
            self.gozcu.stop()
            self.kaplama.hide()
            self.motor.gizlendi = True
            self.motor.uyan.set()

    def elle_gizle(self):
        self.kaplama.hide()

    def temizle(self):
        self.gizle_z.stop()
        self.kaplama.hide()
        self.motor.ciz_bitti([])

    # ---------- ogretme ----------
    def ogret_dugme(self):
        self.showMinimized()
        QTimer.singleShot(500, self.ogret)

    def ogret(self):
        if self.ogretici:
            return
        self.motor.durakla = True
        self.gizle_z.stop()
        self.kaplama.hide()
        QTimer.singleShot(150, self.ogret_yakala)

    def ogret_yakala(self):
        m = windows_api.monitor()
        self.ogret_ac(windows_api.yakala(m), ekran_bul(m["left"], m["top"]))

    def ogret_dosya(self):
        yol, _ = QFileDialog.getOpenFileName(self, ce("Ekran görüntüsü seç"), "", ce("Görüntü") + " (*.png *.jpg *.jpeg *.bmp)")
        if not yol:
            return
        img = resim_oku(yol)
        if img is None:
            return self.bildir(ce("Bu dosya görüntü olarak açılamadı."))
        self.motor.durakla = True
        self.ogret_ac(img, self.screen())

    def ogret_ac(self, img, ekran):
        self.ogretici = o = Ogretici(img, ekran, self.kut)
        o.kapandi.connect(self.ogret_bitti)
        o.show()
        o.raise_()
        o.activateWindow()

    def ogret_bitti(self):
        self.ogretici = None
        self.motor.durakla = False
        self.yenile()
        self.hal_geldi(self.hal_kod)

    def unut_yenile(self):
        i = self.simge_l.currentItem()
        self.unut_d.setEnabled(bool(i and i.isSelected() and i.data(Qt.UserRole) in self.kut.ogrenilen()))

    def unut(self):
        i = self.simge_l.currentItem()
        if i:
            self.kut.sil(i.data(Qt.UserRole))
            self.yenile()

    def capa_sil(self):
        self.kut.sil(CAPA)
        self.yenile()

    def oyun_tanit(self, kalan=5):
        if kalan:
            self.oyun_d.setEnabled(False)
            self.oyun_l.setText(ce("Şimdi oyuna geç… {n}", n=kalan))
            return QTimer.singleShot(1000, lambda: self.oyun_tanit(kalan - 1))
        t, biz = windows_api.on_pencere()
        self.oyun_d.setEnabled(True)
        if t.strip() and not biz:
            self.ayar_yaz("oyun_basligi", t)
            self.oyun_l.setText(ce("Kayıtlı ad: {ad}", ad=t))
        else:
            self.oyun_l.setText(ce("Oyun penceresi öne gelmedi, tekrar dene."))

    def closeEvent(self, e):
        self.motor.kapat()
        self.motor.ciz_bitti([])
        self.motor.ip.join(3)   # suren tarama bitsin
        self.kaplama.close()
        QApplication.quit()


def beklenmedik(tur, e, iz):
    m = "".join(traceback.format_exception(tur, e, iz))
    with open(os.path.join(KOK, "error.log"), "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S\n") + m + "\n")


def main():
    if sys.stdout is None:   # pythonw: konsol yok
        sys.stdout = sys.stderr = open(os.path.join(KOK, "error.log"), "a", encoding="utf-8", buffering=1)
    sys.excepthook = beklenmedik
    if windows_api.WIN:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("RobRun.Isaretleyici")
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STIL.replace("TIK", os.path.join(KOK, "assets", "check.png").replace("\\", "/")))
    app.setWindowIcon(QIcon(os.path.join(KOK, "assets", "icon.ico")))
    app.setQuitOnLastWindowClosed(False)
    kilit = QLockFile(os.path.join(KOK, "app.lock"))
    if not kilit.tryLock(100):
        QMessageBox.information(None, "ROB RUN", "Program zaten açık. / The program is already running.")
        return
    windows_api.oncelik_dusur()
    u = Uygulama()
    u.show()
    app.exec()


if __name__ == "__main__":
    main()
