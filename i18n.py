"""Arayuz dili. Anahtar Turkce metindir; Ingilizcesi EN sozlugunde.
Yeni yazi eklerken ce("...") kullan ve karsiligini buraya yaz."""
DILLER = {"tr": "Türkçe", "en": "English"}
_secili = "tr"


def sec(kod):
    global _secili
    _secili = kod if kod in DILLER else "en"


def ce(metin, **deger):
    """Metni secili dile cevirir, {ad} yerlerini doldurur."""
    if _secili == "en":
        metin = EN.get(metin, metin)
    return metin.format(**deger) if deger else metin


EN = {
    # genel
    "ROB RUN Koleksiyon İşaretleyici": "ROB RUN Collection Marker",
    "Otomatik": "Automatic",
    "Otomatik işaretleme": "Automatic marking",
    "Setler": "Sets",
    "Simgeler": "Icons",
    "Ayarlar": "Settings",
    "Simge öğret ({tus})": "Teach icon ({tus})",
    # kaplama
    "DEPODA": "STORED",
    "FAZLA": "EXTRA",
    "{n} eşya sakla": "Items to keep: {n}",
    "Saklanacak eşya görünmüyor": "Nothing to keep here",
    # ogretme
    "Simge öğret": "Teach icon",
    "Eşyanın resmini çerçevele. Adet yazısı ve kutu kenarı dışarıda kalsın.":
        "Draw a frame around the item's picture. Leave out the quantity text and the cell border.",
    "Bu hangi eşya?": "Which item is this?",
    "Yazarak ara, Enter ile kaydet": "Type to search, Enter to save",
    "Kaydet": "Save",
    "Vazgeç": "Cancel",
    "    Tek tık: son boyutta çerçeve.    Çıkış: Esc": "    Single click: same frame size as last time.    Exit: Esc",
    "Çerçeve çok küçük, resmin tamamına yakınını seç.": "The frame is too small. Select nearly the whole picture.",
    "Bu bölge düz renk, ayırt edilemez. Eşyanın kendisini çerçevele.":
        "This area is a single color and cannot be recognized. Frame the item itself.",
    "Kaydedildi: {ad}. Sıradakini çerçevele.": "Saved: {ad}. Frame the next one.",
    "(Koleksiyon dışı - işaretleme)": "(Not a collection item - do not mark)",
    "(Envanter açık işareti)": "(Inventory open marker)",
    # setler
    "{esya} azalt": "Decrease {esya}",
    "{esya} artır": "Increase {esya}",
    "Depoda olan / açık setler için gereken": "In storage / needed for active sets",
    "Simgesi yok": "No icon",
    "Tanınıyor": "Recognized",
    "Topluyorum": "Collecting",
    "Paketledim": "Packed",
    "Setin parçalarını depo sayımından düşer": "Subtracts the set's items from your storage count",
    "Eşya veya set ara": "Search items or sets",
    "Hepsi": "All",
    "Son bulunanları depoya ekle": "Add last found to storage",
    "Aramana uyan set yok.": "No sets match your search.",
    "{sid} paketlendi, parçaları depodan düşüldü.": "{sid} packed. Its items were subtracted from storage.",
    "{n} eşya depoya eklendi. ×10 malzemeleri + ile elle gir.":
        "Items added to storage: {n}. Enter ×10 materials by hand with +.",
    # simgeler
    "Simgeler robrun.info sitesinden bu bilgisayara iner. Hakları oyunun sahiplerine aittir, paylaşma. Bir eşya "
    "oyunda tanınmıyorsa çantanı aç, {tus} tuşuna bas, resmini çerçevele ve adını seç.":
        "Icons are downloaded from robrun.info to this computer. They belong to the game's owners, so do not share "
        "them. If an item is not recognized in the game, open your bag, press {tus}, frame its picture and pick "
        "its name.",
    "Simgeleri yeniden indir": "Download icons again",
    "Ekran görüntüsünden öğret": "Teach from a screenshot",
    "Öğrettiğimi sil": "Delete what I taught",
    "Ekran görüntüsü seç": "Choose a screenshot",
    "Görüntü": "Images",
    "Bu dosya görüntü olarak açılamadı.": "This file could not be opened as an image.",
    "{top} eşyanın {n} simgesi hazır": "Icons ready: {n} of {top} items",
    "   ({n} resim)": "   ({n} pictures)",
    "   (sen öğrettin)": "   (taught by you)",
    "   simgesi yok": "   no icon",
    "Simgeler indiriliyor: {n} / {top}": "Downloading icons: {n} / {top}",
    "{n} simge hazır. Oyunda envanterini açabilirsin.": "{n} icons ready. You can open your inventory in the game.",
    "{n} / {top} simge indi. Simgeler sayfasından yeniden dene. ({hata})":
        "{n} / {top} icons downloaded. Try again from the Icons page. ({hata})",
    # ayarlar
    "Dil": "Language",
    "Sürüm {no}": "Version {no}",
    "Programın ve kutulardaki yazıların dili.": "Language of the program and of the labels on the boxes.",
    "Oyun penceresi": "Game window",
    "Program oyunu pencere adından tanır. Oyun açıkken hâlâ \"Oyun bekleniyor\" yazıyorsa düğmeye bas ve "
    "5 saniye içinde oyuna geç.":
        "The program recognizes the game by its window title. If it still says \"Waiting for the game\" while the "
        "game is open, press the button and switch to the game within 5 seconds.",
    "Oyunu tanıt": "Detect game",
    "Envanterin açıldığını anlama": "Detecting an open inventory",
    "Program normalde fare imlecinin görünmesine bakar. Kutular envanter açıkken çıkmıyorsa ya da kapalıyken de "
    "kalıyorsa: envanter ekranında hep aynı yerde duran bir yazıyı {tus} ile çerçevele ve \"{ad}\" adıyla kaydet. "
    "Çanta ve bagaj için ayrı ayrı öğretebilirsin.":
        "Normally the program checks whether the mouse cursor is visible. If boxes do not appear while the inventory "
        "is open, or stay after it is closed: use {tus} to frame a piece of text that is always in the same place on "
        "the inventory screen and save it as \"{ad}\". You can teach the bag and the trunk separately.",
    "İşareti sil": "Delete marker",
    "Simge ölçüsü": "Icon size",
    "Simgelerin ekranındaki boyu, envanteri ilk açtığında bir kez ayarlanır. Oyunun arayüz boyutunu "
    "değiştirirsen yeniden ayarla.":
        "The size of the icons on your screen is calibrated once, the first time you open the inventory. "
        "Recalibrate if you change the game's interface size.",
    "Yeniden ayarla": "Recalibrate",
    "Benzerlik sınırı": "Similarity threshold",
    "Yanlış eşya işaretleniyorsa yükselt, öğrettiğin eşya bulunmuyorsa düşür. Başlangıç değeri 0,86.":
        "Raise it if wrong items are marked, lower it if an item you taught is not found. The default is 0.86.",
    "Tara": "Scan",
    "Öğret": "Teach",
    "Yeni tuş, programı kapatıp açınca geçerli olur.": "The new key takes effect after you restart the program.",
    "Kısayol tuşları": "Shortcut keys",
    "Otomatik kapalıyken de tara tuşu çalışır. Oyunda kullandığın bir tuşu seçme.":
        "The scan key also works when automatic mode is off. Do not pick a key you use in the game.",
    "Kayıtlı ad: {ad}": "Saved title: {ad}",
    "Kendiliğinden tanınıyor": "Detected automatically",
    "{n} işaret öğretildi": "Markers taught: {n}",
    "İmleç kullanılıyor": "Using the cursor",
    "Şimdi oyuna geç… {n}": "Switch to the game now… {n}",
    "Oyun penceresi öne gelmedi, tekrar dene.": "The game window did not come to the front, try again.",
    # durum
    "Otomatik kapalı": "Automatic is off",
    "Çantan açıkken {tus} ile işaretle.": "Press {tus} while your bag is open to mark items.",
    "Simge öğretiliyor": "Teaching an icon",
    "Bitince Esc ile çık.": "Press Esc when you are done.",
    "Oyun bekleniyor": "Waiting for the game",
    "ROB RUN öne gelince kendiliğinden başlar.": "Starts by itself when ROB RUN comes to the front.",
    "Oyun açık, ama simge yok": "The game is open, but there are no icons",
    "Simgeler sayfasından indir.": "Download them from the Icons page.",
    "Simge ölçüsü ayarlanıyor": "Calibrating icon size",
    "Yalnızca ilk seferde. Envanteri açık tut, birazdan biter.":
        "First time only. Keep the inventory open, it will be done shortly.",
    "Oyun açık": "The game is open",
    "Envanterini açınca eşyalar işaretlenecek.": "Items will be marked when you open your inventory.",
    "Envanter taranıyor": "Scanning inventory",
    "Önce simgeler gerekli": "Icons are needed first",
    "{sakla} sakla, {depoda} depoda var, {fazla} fazla": "{sakla} to keep, {depoda} already stored, {fazla} extra",
    "Tanıdığım koleksiyon eşyası görünmüyor.": "No collection items recognized.",
    # bildirimler
    "Tarama hatası: {hata}": "Scan error: {hata}",
    "Tanıdığım eşya çıkmadı. Çantanda en az bir koleksiyon eşyası olsun; 20 saniye sonra yine bakarım.":
        "No known items found. Have at least one collection item in your bag. I will look again in 20 seconds.",
    "{tus} tuşunu başka bir program kullanıyor. Ayarlar'dan değiştir.":
        "Another program is using the {tus} key. Change it in Settings.",
    "Envanteri bir sonraki açışında yeniden ayarlanacak.":
        "It will be recalibrated the next time you open the inventory.",
    "Henüz simge yok. Simgeler sayfasından indir.": "No icons yet. Download them from the Icons page.",
    "Eşya tanınmadı. Son görüntü program klasöründeki \"diagnostics\" klasörüne kaydedildi.":
        "No items recognized. The last screenshot was saved to the \"diagnostics\" folder in the program folder.",
    "Oyunun görüntüsü alınamıyor (siyah ekran). Çerçevesiz modu dene.":
        "Cannot capture the game (black screen). Try borderless or windowed mode.",
}
