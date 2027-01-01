# Film analizi: yazım kuralları

Her film `_analiz/filmler/<kısa-ad>.md` dosyasıdır. `python3 scripts/analiz.py` bu dosyalardan `analiz.html` sayfasını üretir, sayfa elle değiştirilmez. `python3 scripts/analiz.py --bekleyen`, 4,5 ve 5 yıldız almış ama analizi olmayan filmleri yazar. Satırın ilk parçası `film:` alanına girecek anahtardır.

**En önemli kural: hata olmayacak.** Kaynakta görmediğin hiçbir olguyu yazma. Emin değilsen o cümleyi çıkar. Kısa ve doğru, uzun ve şüpheliden iyidir. Yazan ajan kendi metnini onaylayamaz, her analiz `_analiz/KONTROL.md` kontrolünden geçer.

## Dosya biçimi

Örnek: `_analiz/filmler/the-seventh-seal.md`. Üstte alanlar, bir boş satır, sonra bölümler.

```
film: anahtar | Filmin adı | yıl
duzen: yeni
ad: Türkçe adı (bilinmiyorsa satır yazılmaz)
tema: 4-6 kelime, virgülle. En az biri temalar.json içindeki kelimelerden
etiket: yalnızca temalar.json içindeki etiketler ("5 yıldız" yazılmaz, kendiliğinden eklenir)
kaynak: uyarlamaysa kaynak eser ve yazarı, değilse satır yazılmaz
replik: özgün cümle | Türkçe çevirisi | söyleyen
neden: repliğin filmin mesajıyla ilişkisi, 1-2 cümle
soru: filmin izleyiciye sorduğu tek soru
ozet: 2-3 cümlelik giriş. Filmin sonunu ve sürprizlerini açık etmez
kaynakca: Kaynağın adı | https://adres ; Kaynağın adı | https://adres

## Yönetmen ve bağlam
> 2-3 paragraf
## Anlatım
> 2 paragraf: görüntü, kurgu, ses, oyunculuk
## Film analizi
### 4-6 alt başlık
> her birinde 1-3 paragraf
## Hatırla
- Anahtar: kısa bilgi
```

- Paragraflar `> ` ile başlar ve tek satırdır. Gövde 400-650 kelimedir. Kaynağı az filmde daha kısa olabilir.
- Alt başlık bir düşünce söyler: "Satranç bir mühlettir" gibi. "Okul", "Final" gibi tek kelimelik etiket olmaz.
- Paragraf bir sahneden yola çıkar, anlamını söyler ve filmin sorusuna bağlar. Paragraflar birbirini izleyen tek bir düşünce kurar.

## Hatırla kartı

Filmle ilgili bilinmesi gereken bilgiler, anahtar sözcüklerle. 10-13 satır, cümle değil. İlk satır `Yönetmen: ad, ülke, yıl`. Sonra filme uyanlar: Oyuncular (rolleriyle), Görüntü, Müzik, Başlık (adın anlamı), Kaynak eser, Dönem, Gerçek olay, Arka plan, Çıkış noktası, Ana tema, Unutulmaz sahneler, Simgeler, Karşıtlık, Son, Yeri. Bilgi büyük harfle başlar, sonunda nokta olmaz.

## Dil

- Türkçe, sade, üçüncü kişi, kısa cümleler. Sayı, ödül listesi ve övgü sıfatı yığılmaz.
- "X değil, Y" kalıbı bir metinde en çok bir kez kullanılır. Uzun tire ve üç nokta kullanılmaz.
- Olay özeti yazılmaz, çözümleme yazılır. Başka yazılardan cümle alınmaz ya da çevrilmez.
- Eleştirmen, araştırmacı ve yayın adı metinde geçmez. Okunan yorum filmin bilgisi olarak verilir: "Film, bölünmüş bir İspanya'nın metaforudur." Adlar yalnızca `kaynakca` alanında kalır. Kişisel beğeni ("şu sahneyi zayıf bulur") hiç yazılmaz.
- Yönetmenin, senaristin ya da oyuncunun kendi sözü adıyla verilebilir, yalnızca o söyleşi gerçekten okunduysa. Düşünür ve sanatçı adı (Adorno, Caravaggio) bir fikri açıklıyorsa kalabilir.

## Kaynaklar

- Her film için en az iki kaynak okunur: biri olay örgüsünü ve yapımı ayrıntılı veren (çoğu film için Vikipedi), biri nitelikli bir eleştiri ya da yönetmen söyleşisi.
- Arama sonucundaki parça okunmuş kaynak sayılmaz. `kaynakca` alanına yalnızca açılıp okunan sayfalar girer.
- IMDb ve Letterboxd sayfaları açılmaz.

## Replik

- Filmin mesajını taşıyan ya da filmle özdeşleşmiş tek kısa cümle, en çok 14 kelime.
- İngilizce filmde özgün cümle ve çevirisi, başka dildeki filmde yalnızca Türkçe çeviri (`replik:  | çeviri | söyleyen`).
- Sözcükleri ve söyleyeni bir kaynakta doğrulanamıyorsa `replik` ve `neden` satırları hiç yazılmaz.
- Replik filmin sonunu ya da sürprizini açık ediyorsa filmin kısa adı temalar.json içindeki `replik_uyaridan_sonra` listesine eklenir, replik uyarının altında gösterilir.
