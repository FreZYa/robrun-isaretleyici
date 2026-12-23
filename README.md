# ROB RUN Koleksiyon İşaretleyici

ROB RUN oyununda envanteri açınca Koleksiyon Masası setlerine ait eşyaları ekranda kutuyla işaretler.
Neyi saklayacağını, neyin fazla olduğunu bir bakışta görürsün.

Bu bir hayran projesidir. Kefir, Steam veya robrun.info ile bağlantısı yoktur.

## Ban riski

Program yalnızca ekran görüntüsüne bakar ve ayrı bir pencerede kutu çizer. Oyunun belleğini okumaz, dosyalarını
değiştirmez, oyuna tuş veya fare göndermez. Yine de oyunda Easy Anti-Cheat var ve Kefir onaylı araç listesi
yayımlamadı. **Risk sıfır değildir, kullanım kararı sana aittir.**

## Kurulum

Windows ve [Python](https://www.python.org/downloads/) 3.10 veya üstü gerekir. Python'u kurarken
"Add python.exe to PATH" kutusunu işaretle.

1. Projeyi indir ve kalıcı bir klasöre çıkar.
2. `baslat.bat` dosyasına çift tıkla. İlk açılışta gerekli parçaları indirir (yaklaşık 150 MB).
3. Program ilk açılışta eşya simgelerini robrun.info sitesinden indirir.

Sonraki açılışlarda da `baslat.bat` kullanılır, yeniden kurulum yapmaz.

## Kullanım

Çantanda birkaç koleksiyon eşyası varken envanteri aç ve ilk seferde birkaç saniye bekle. Program simge boyutunu
ekranına göre bir kez ayarlar.

| Kutu | Anlamı |
|---|---|
| Renkli, set kodlu | Sakla (B mavi, A yeşil, S mor, U turuncu) |
| Gri DEPODA | Gereken adet depo sayımında kayıtlı |
| Gri FAZLA | Açık setlerin ihtiyacından fazla |
| Kutusuz | Koleksiyon eşyası değil ya da tanınmadı. Satmadan önce listeden kontrol et |

- **F8** elle tarar.
- **F9** tanınmayan eşyayı öğretir: resmini çerçevele, adını yaz, Enter.

Kutular tam ekranda görünmezse oyunu pencereli modda çalıştır.

## Gizlilik

Program ekran görüntüsünü bilgisayarından dışarı göndermez. İnternete yalnızca simgeleri indirmek için bağlanır.
F8 hiçbir eşya bulamazsa son ekran görüntüsü yalnızca senin bilgisayarındaki `tani` klasörüne yazılır. O klasörü
paylaşmadan önce içine bak.

## Lisans

Kod [MIT](LICENSE) lisanslıdır. Oyunun adı ve görselleri sahiplerine aittir, bu depoda oyun görseli yoktur.
