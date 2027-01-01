# Film analizi: yayın öncesi kontrol

Kontrolü, metni yazmamış ayrı bir ajan yapar. Görevi metni savunmak değil, hatasını bulmaktır. Onay dosyası olmayan ya da onaydan sonra değişen analizi `scripts/analiz.py` siteye almaz.

## Adımlar

1. `python3 scripts/kontrol.py liste DOSYA.md` metni numaralı cümlelere ayırır.
2. Kaynakları kendin aç. `kaynakca` alanındaki en az bir sayfayı ve yazarın kullanmadığı bağımsız bir sayfayı oku. Yazarın notlarına ya da kendi belleğine güvenme.
3. Her cümle için karar ver:
   - **olgu**: kişi, tarih, eser, ödül, yapım bilgisi, olay, sahne, diyalog, renk, kamera, müzik, eleştirmenin görüşü. Kaynakta açıkça yazmalı. `kaynak` (adres) ve `kanit` (kaynakta ne yazdığı, kendi sözünle) yazılır.
   - **yorum**: anlam, değerlendirme, soru. Kaynak istemez ama bir olgu içeriyorsa olgudur. Kaynaklarla çelişen yorum da hatadır.
4. Kaynakta yanlış çıkan cümleyi kaynağa göre düzelt. Kaynakta bulunamayan olguyu çıkar ya da kaynağın söylediği kadarına indir. "Muhtemelen doğru" yeterli değildir. Paragrafın akışını koru, yeni olgu ekleme.
5. Özellikle bak: kim kime ne yaptı, sahnelerin sırası, karakter ve oyuncu eşleşmesi, tarih ve ödüller, uyarlamanın kaynağı, siyah beyaz ya da renkli olması, repliğin sözcükleri ve söyleyeni, özetin sonu açık edip etmediği, Türkçe yazım.
   Metinde eleştirmen, araştırmacı ya da yayın adı kalmışsa çıkar, yorumun kendisini koru.
6. Metin değiştiyse listeyi yeniden al, sonra raporu yaz ve onayla:
   `python3 scripts/kontrol.py onay DOSYA.md RAPOR.json`

## Ek kurallar

- WebFetch sayfanın tamamını değil, sorduğun şeye göre bir özetini verir. Bir olguyu "kaynakta yok" diye çıkarmadan önce aynı sayfayı o olguyu adıyla sorarak bir kez daha aç ya da ikinci bir kaynağa bak. Web çağrın yetmiyorsa çıkar.
- Senaryo metni ile filmi anlatan kaynak ayrılırsa film esastır.
- Kaynaklar birbiriyle çelişiyorsa o ayrıntı yazılmaz.
- Replik: sözcükleri bir kaynakta görmelisin (Wikiquote, Vikipedi, senaryo metni, eleştiri). Türkçe çevirinin anlamı kaynaktaki sözle aynı olmalı. Yazarın sildiği replik için aday verildiyse onu da ara, doğrulanırsa `replik` ve `neden` satırlarını geri koy.
- `hazirlik:` satırı olan dosya site sahibinin kendi notudur. Notlarındaki cümleler, kaynakla çelişmedikçe `"tur": "not"` olarak işaretlenir ve değiştirilmez.

## Rapor

```json
{"cumleler": {"1": {"tur": "olgu", "kaynak": "https://...", "kanit": "Kaynağın söylediği"}, "2": {"tur": "yorum"}},
 "degisen": ["Eski ifade -> yeni ifade (neden)"]}
```

Bütün cümleler raporda yer alır. Doğrulanmamış bir cümleye uydurma kaynak yazmak en ağır hatadır; o cümle metinden çıkarılır.
