# dolapctl

Python 3.10+ ile çalışan, bağımlılıksız ikinci el ilan arama prototipi.

```powershell
python dolapctl.py search "erkek mont" --size M --max-price 2000 --top 2
```

Varsayılan demo sentetik beş satır okur. Üç benzersiz M beden ilan eşleşir.
Örneklem medyanı 1.500 TL, bütçedeki iki sonuç 750 ve 1.500 TL'dir.
Medyan, bütçe filtresinden önceki eşleşmelerden hesaplanır ve en az üç ilan gerektirir.
Gösterilen fark, arama örneklemindeki aktif ilan fiyatlarına göredir.

Kendi JSON dosyanı kullanmak için `--input ilanlar.json` ekle. Dosya bir JSON dizisi olmalı.
Her ilanda `title`, sayısal `price` ve `id`, `listingId` veya `url` bulunmalı.
`brand`, `size` ve `currency` isteğe bağlıdır. Varsayılan para birimi TRY'dir.

## Canlı sağlayıcı

Üçüncü taraf [Apify Actor](https://apify.com/tamgadev/dolap-listing-scraper)
için API token'ını yerel oturumda `APIFY_TOKEN` ortam değişkenine tanımla.
Canlı arama açıkça istendiğinde bir Actor çalıştırır, bir sayfa ve 20 ilan ister.
Apify kullanım ücreti doğabilir.

```powershell
python dolapctl.py search "zara mont" --live --top 5
```

Actor meta veri çağrısı canlıda HTTP 200 döndü. Token olmadan çalıştırma endpoint'i
kimlik doğrulaması istedi. Canlı Actor çıktısı henüz doğrulanmadı.
