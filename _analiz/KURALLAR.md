# Film analizi: yazım kuralları

Her film `_analiz/filmler/<kısa-ad>.md` dosyasıdır. `python3 scripts/analiz.py` bu dosyalardan `analiz.html` sayfasını üretir, sayfa elle değiştirilmez. `python3 scripts/analiz.py --bekleyen`, 4,5 ve 5 yıldız almış ama analizi olmayan filmleri yazar. Satırın ilk parçası `film:` alanına girecek anahtardır.

**En önemli kural: hata olmayacak.** Kaynakta görmediğin hiçbir olguyu yazma. Emin değilsen o cümleyi çıkar. Kısa ve doğru, uzun ve şüpheliden iyidir. Yazan ajan kendi metnini onaylayamaz, her analiz `_analiz/KONTROL.md` kontrolünden geçer.

## Dosya biçimi

Örnekler: `_analiz/filmler/cache.md` (site sahibinin kendi analizi, ölçü budur) ve `_analiz/filmler/el-sur.md`. Üstte alanlar, bir boş satır, sonra bölümler.

```
film: anahtar | Filmin adı | yıl
duzen: yeni
ad: Türkçe adı (bilinmiyorsa satır yazılmaz)
tema: 4-6 kelime, virgülle. En az biri temalar.json içindeki kelimelerden
etiket: yalnızca temalar.json içindeki etiketler ("5 yıldız" yazılmaz, kendiliğinden eklenir)
kaynak: uyarlamaysa kaynak eser ve yazarı, değilse satır yazılmaz
replik: özgün cümle | Türkçe çevirisi | söyleyen (İngilizce değilse başında dil kodu: [fr] ...)
ozet: 2-3 cümlelik giriş. Filmin sonunu ve sürprizlerini açık etmez
kaynakca: Kaynağın adı | https://adres ; Kaynağın adı | https://adres

## Yönetmen: Adı Soyadı
- 4-5 madde
## Anlatım
- 3-5 madde
## Film analizi
### 5-7 alt başlık
- her birinde 2-4 madde
## Hatırla
- Anahtar: kısa bilgi
```

Hatırla'dan önceki metin 380-560 kelimedir. Her şey maddedir, paragraf yazılmaz. Bir madde 1-3 kısa cümledir.

- **Yönetmen** bölümü yönetmenin sinemasını anlatır: kimdir, dünyaya nasıl bakar, hangi konulara döner, izleyiciden ne bekler, filmlerinde ne tekrar eder. Yapım hikâyesi buraya girmez. Yapımla ilgili bir bilgi filmi anlamaya yarıyorsa Anlatım'da tek maddeyle verilir. Aynı yönetmenin filmlerinde bu bölüm aynı temel bilgiyi verir, son maddesi bu filme bağlanabilir.
- **Anlatım** filmin dilini anlatır: görüntü, kurgu, ses, müzik, oyunculuk, anlatının kuruluşu. Her madde bunun ne işe yaradığını da söyler.
- **Film analizi** kavramdan başlar, sahne kanıt olarak gelir. Alt başlık kısa bir kavramdır (en çok 5 kelime): "Bakmak ve görmek", "Öteki", "Bölünmüş aile, bölünmüş ülke". Olay özeti yazılmaz. İlk madde düşünceyi söyler, sonrakiler sahneyle gösterir ya da genişletir.
- Film birden çok okumaya açıksa okumalar yan yana verilir. Simgenin ne anlama geldiği açıkça söylenir.
- Film kişiden topluma, tarihe ya da düşünceye açılıyorsa bu bağ kurulur: tarihsel olay, toplumsal düzen, felsefi ya da dinsel arka plan.
- Son alt başlık son sahneleri okur ve filmin düşüncesini söyleyerek biter.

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

- Replik ancak iki şart birden sağlanırsa yazılır, yoksa `replik` satırı hiç yazılmaz:
  1. Filmin özgün dilindeki sözcükleri güvenilir bir kaynakta görülmüştür ve söyleyeni bellidir. İngilizce altyazıdan Türkçeye çevirmek yetmez.
  2. Filmle özdeşleşmiş ya da filmin ana düşüncesini taşıyan, önemli bir sözdür. Filmin adı, alt başlığı ya da hoş bir şaka replik sayılmaz.
- Tek kısa cümle, en çok 14 kelime. Biçimi `özgün | çeviri | söyleyen`. Özgün cümle İngilizce değilse başına dil kodu yazılır: `[fr] Tu n'as rien vu à Hiroshima. | ...`. Türkçe filmde ilk bölüm boş kalır.
- Replik son sahnelerdense ya da filmin sonunu, sürprizini açık ediyorsa filmin kısa adı temalar.json içindeki `replik_uyaridan_sonra` listesine eklenir, replik uyarının altında gösterilir.
