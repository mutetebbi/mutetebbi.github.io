# mutetebbi.github.io

mutetebbi'nin film haritası.

- **Her gün** (`akis.yml`): Letterboxd'un herkese açık RSS akışından yeni izlenen filmleri ve `mrt_wl` ile başlayan listelere eklenenleri alır.
- **Film analizleri**: `_analiz/filmler/` içindeki dosyalardan üretilir. Kurallar: `_analiz/KURALLAR.md`.
- **Listeyi baştan sona eşitlemek için**: Letterboxd'dan indirilen liste dosyası (`.csv`) `_gelen/` klasörüne yüklenir.

İstatistikler: `scripts/istatistik.py` her gün yeniler. `istatistik.html` elle değiştirilmez, kalıbı `_istatistik/sablon.html`, yazıları betiğin içindedir. Temalar puan arşiviyle aynı kaynaktan gelir, bakılması gerekenler `veri/gozden.json` dosyasında birikir.

Puan arşivindeki tema ve etiketler: analizi olan filmlerde `_analiz/filmler/`, diğerlerinde `_arsiv/konular.json` (`anahtar: [temalar, etiketler]`, adlar `_analiz/temalar.json` ve `scripts/arsiv.py` içindeki listelerle aynı yazılır). Dosyada olmayan yeni filmin etiketleri TMDB'den kendiliğinden gelir.

Ana sayfada yalnızca profil özeti ve son izlenenler (`#son`) vardır. Diğer bölümler `istatistik.html`, `arsiv.html`, `analiz.html`, `izleme.html` sayfalarındadır (öneriler `izleme.html` içinde bir sekmedir). İzleme listesinin ilk hali `veri/izleme.js`, sonraki değişiklikler `veri/eklenen.json` içindedir.

Ana ekran uygulaması: `manifest.webmanifest`, `uygulama.js` (alt menü, yalnızca uygulama olarak açılınca), `uygulama.css`, `sw.js` (internetsiz okuma), `ikon-*.png`. Saklanan dosya düzeni değişirse `sw.js` içindeki `sayfa-4` adını artırın.
