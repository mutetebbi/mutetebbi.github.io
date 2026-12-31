# Film analizi: yazım ve yayımlama kuralları

Her film `_analiz/filmler/<kisa-ad>.md` dosyasıdır. `python3 scripts/analiz.py` bu dosyalardan `analiz.html` sayfasını üretir. `analiz.html` elle değiştirilmez.

## Hangi filmler

`python3 scripts/analiz.py --bekleyen` komutu, 4,5 ve 5 yıldız almış ama analizi olmayan filmleri yazar. Satırın ilk parçası `film:` alanına girecek anahtardır.

## Dosya biçimi

`_analiz/filmler/rebecca.md` ve `_analiz/filmler/paths-of-glory.md` örnek alınır. Üstte alanlar, sonra bir boş satır, sonra bölümler gelir.

```
film: anahtar | Filmin adı | yıl
ad: Türkçe adı (bilinmiyorsa satır yazılmaz)
tema: 4-6 tema kelimesi, virgülle. En az biri temalar.json içindeki kelimelerden olmalı
etiket: yalnızca temalar.json içindeki etiketler (5 yıldız kendiliğinden eklenir)
kaynak: uyarlamaysa kaynak eser ve yazarı, değilse satır yazılmaz
replik: özgün cümle | Türkçe çevirisi | söyleyen
neden: bu repliğin filmin mesajıyla ilişkisi, 1-2 cümle
soru: filmin izleyiciye sorduğu soru, 1-2 cümle
ozet: filmin ne söylediği, 1-2 cümle

## Yönetmen ve bağlam
- 3-4 madde
## Anlatım
- 3 madde: kamera, kurgu, ses, renk, oyunculuk
## Film analizi
### 4-6 alt başlık
- her birinde 2-4 madde
## Hatırla
- 4 kısa madde
```

## Dil

- Türkçe, sade ve anlaşılır, üçüncü kişi. Bir maddede en çok iki kısa cümle. Sayı, ödül listesi ve övgü sıfatı yığılmaz.
- Olay özeti değil çözümleme yazılır: sahne, sahnenin anlamı, filmin geneliyle bağı. Filmin sonu anlatılabilir.
- Başka yazılardan cümle alınmaz, düşünceler yeniden kurulur.

## Doğruluk

- Yönetmen, yıl, kaynak eser, oyuncu ve karakter adları en az bir güvenilir kaynaktan denetlenir.
- Yalnızca kaynaklarda geçen ya da kesin bilinen sahneler yazılır. Sahne, olay ve son uydurulmaz. Yeni bir filmde kaynak azsa metin kısa tutulur: alt başlık sayısı 3'e, madde sayısı 1-2'ye inebilir.
- Eleştirmene ya da yönetmene ait bir görüş kullanılırsa kime ait olduğu maddede söylenir.

## Replik

- Filmin mesajını taşıyan ya da filmle özdeşleşmiş tek kısa cümle, en çok 14 kelime.
- Sözcükleri bağımsız bir kaynakta (Wikiquote, Vikipedi, söyleşi, eleştiri) aynen doğrulanır. IMDb'nin replik sayfaları otomatik okumaya kapalıdır, denenmez.
- İngilizce filmde özgün cümle ve çevirisi, başka dildeki filmde yalnızca Türkçe çeviri yazılır (`replik:  | çeviri | söyleyen`).
- Doğrulanamazsa `replik` ve `neden` satırları hiç yazılmaz. Boş bırakmak, yanlış replikten iyidir.

## Yayımlamadan önce

1. `python3 scripts/analiz.py` hatasız bitmeli. Bitmezse yazdığı hata düzeltilir.
2. `git diff --stat` yalnızca `_analiz/filmler/`, `analiz.html` ve `veri/analizler.json` göstermeli.
3. Kayıt mesajı: `Film analizi: <film adı>`.
