# mutetebbi.github.io

mutetebbi'nin film haritası.

- **Her gün** (`akis.yml`): Letterboxd'un herkese açık RSS akışından yeni izlenen filmleri ve `mrt_wl` ile başlayan listelere eklenenleri alır.
- **Film analizleri**: `_analiz/filmler/` içindeki dosyalardan üretilir. Kurallar: `_analiz/KURALLAR.md`.
- **Listeyi baştan sona eşitlemek için**: Letterboxd'dan indirilen liste dosyası (`.csv`) `_gelen/` klasörüne yüklenir.

İstatistikler ve yıl bölümü: `scripts/istatistik.py` her gün yeniler. `istatistik.html` elle değiştirilmez, kalıbı `_istatistik/sablon.html`, yazıları betiğin içindedir. Yeni filmlerin temaları `_istatistik/temalar.json` dosyasına elle yazılır, bakılması gerekenler `veri/gozden.json` dosyasında birikir.

Ana ekran uygulaması: `manifest.webmanifest`, `uygulama.js` (alt menü, yalnızca uygulama olarak açılınca), `uygulama.css`, `sw.js` (internetsiz okuma), `ikon-*.png`. Saklanan dosya düzeni değişirse `sw.js` içindeki `sayfa-1` adını artırın.
