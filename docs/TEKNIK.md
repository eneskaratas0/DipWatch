# DipWatch: teknik kılavuz

> Proje tanıtımı ve yöntem için ana [README](../README.md) dosyasına bakın. Bu dosya kurulum, komutlar ve ayarların ayrıntılı kılavuzudur.

Uluslararası siyasetteki gelişmeleri izlemek için haber toplayıcı (2. adım) web sitesi (3. adım) ve Telegram bildirimleri (4. adım).

## Toplayıcı (2. adım)

`sources.yaml` içindeki beslemeleri düzenli aralıkla çeker, aynı olayı anlatan haberleri tek bir
**olay** altında toplar, Claude ile her olaya Türkçe başlık ve özet yazar, kaynak linklerini altında listeler.

## Kurulum ve çalıştırma

### Windows 64 bit ve CPython 3.14

PowerShell'de proje klasöründen çalıştırın. İlk komut yeni kurulum içindir.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: --require-hashes -r requirements-win-py314.lock
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -X utf8 -m collector --help
```

Kilit dosyası bu platform için doğrudan ve dolaylı bağımlılıkların sürümlerini ve SHA-256
özetlerini içerir. Kilitli kurulumu korumak için aynı ortamda tekrar `pip install -r requirements.txt`
çalıştırmayın. Aşağıdaki komutlarda `python` yerine `.\.venv\Scripts\python.exe` kullanın.
Alternatif olarak geçerli oturumda `.\.venv\Scripts\Activate.ps1` ile ortamı etkinleştirin.

### Diğer platformlar ve kullanım

```bash
pip install -r requirements.txt
cp .env.example .env                  # sonra .env içine GEMINI_API_KEY (ücretsiz) ya da ANTHROPIC_API_KEY yaz (yoksa özetler atlanır)
python -m collector tur               # tek tur
python -m collector dongu --aralik 300  # her 5 dakikada bir
python -m collector feed-durum        # hangi besleme çalışıyor, hangisi hata veriyor
python -m collector yeniden-grupla    # mevcut veritabanındaki son 72 saati sıfırdan gruplar (bkz. "Veri kalitesi")
python -m tests.test_collector        # ağsız test (sahte beslemeler + sahte Claude)
python -m web                         # data/events.json -> public/ (site, bkz. aşağısı)
python -m collector dongu --site      # her turdan sonra siteyi de yeniden oluştur
python -m tests.test_telegram         # Telegram bildirimlerinin ağsız testi
python test_feeds.py sonuc.json       # sources.yaml'daki tüm beslemeleri (kapalılar dahil) gerçekten dener
python veri_kalite.py                 # veri kalitesi tanı raporu (bkz. "Veri kalitesi")
```

## API anahtarı

Türkçe özetler için üç sağlayıcıdan biri yeterli; anahtarlar proje kökündeki `.env` dosyasına yazılır.

| Sağlayıcı | Ücret | Anahtar | `.env` satırı |
|---|---|---|---|
| Google Gemini (önerilen) | ücretsiz katman, kart gerekmez | https://aistudio.google.com/apikey | `GEMINI_API_KEY=...` |
| Groq (yedek) | ücretsiz katman, kart gerekmez | https://console.groq.com/keys | `GROQ_API_KEY=...` |
| Claude | ücretli, en iyi kalite | https://console.anthropic.com/settings/keys | `ANTHROPIC_API_KEY=sk-ant-...` |

Birden fazla anahtar varsa öncelik Claude, Gemini, Groq sırasıdır; `DIPWATCH_LLM=gemini` gibi bir satırla
zorlanabilir. Gemini ve Groq ikisi de yazılıysa Gemini'nin günlük kotası dolunca (HTTP 429) o tur Groq ile
devam edilir. Ücretsiz katmanların kotası sınırlı ve Google zaman zaman değiştiriyor; güncel sınırlar
AI Studio'daki proje sayfasında görünür. Kota dolunca kalan olaylar özetsiz listelenir ve bir sonraki turda
yeniden denenir. Ücretsiz kotayı korumak için Gemini/Groq ile diller arası birleştirme yalnızca gömme
modeliyle yapılır (`DIPWATCH_LLM_BIRLESTIRME=1` ile LLM'e de açılabilir). Google ücretsiz katmandaki
istekleri modellerini geliştirmek için kullanabilir. Özetleme için seçilen sağlayıcıya olay başına
en fazla 25 haberin kaynak adı, başlığı ve varsa başlıktan farklı RSS özetinin ilk 400 karakteri
gönderilir. LLM ile olay birleştirme etkinse olay kimlikleri ve örnek başlıklar da gönderilir.
Yedek çeviri servislerine Türkçe olmayan haberin seçilen başlığı ve varsa farklı RSS özetinin
ilk 450 karakteri iletilir. MyMemory kullanıldığında `MYMEMORY_EMAIL`
tanımlıysa bu adres de istek URL'sine eklenir.

**Son yedek: ücretsiz çeviri.** Hiç LLM anahtarı yoksa ya da hepsinin kotası dolduysa, özeti olmayan olaylarda
temsilci haberin başlığı ve kısa açıklaması Türkçeye çevrilir (`collector/ceviri.py`). Servisler sırayla denenir,
kota/engel gelen 1 saat dinlendirilip sıradakine geçilir: Google Translate (anahtarsız; sunuculardan sık engellenir,
ev bağlantısında genelde çalışır), DeepL Free (`DEEPL_API_KEY` varsa, ayda 500.000 karakter), MyMemory (anahtarsız
günde ~5.000 karakter; `.env`'ye `MYMEMORY_EMAIL=...` yazılırsa ~50.000). Olayın Türkçe haberi varsa çeviri
yapılmaz, o haber kullanılır. Bu gerçek bir özet değildir (kaynakları karşılaştırmaz, bölge/önem vermez); sitede
"makine çevirisi" notuyla gösterilir ve LLM yeniden çalışınca gerçek özetle değiştirilir. `DIPWATCH_CEVIRI=0` kapatır.

Toplayıcı `.env` dosyasını kendisi okur. `.env` `.gitignore` içinde
olduğu için GitHub'a gönderilmez; `git status` çıktısında görünmemesi gerekir.

## Çıktılar (`data/`)

- `dipwatch.db`: SQLite (haber, olay, feed_durum tabloları)
- `events.json`: son 72 saatin olayları; 3. adımdaki site bunu okuyacak
- `son_olaylar.md`: aynı listenin okunabilir hâli
- `teknoloji.json`: teknoloji ve siber güvenlik haberleri (bkz. "Teknoloji ve siber güvenlik bölümü")

## Nasıl çalışır

1. **Çekme**: 94 besleme paralel çekilir. Google News üzerinden gelenlerde başlıktaki " - Yayın" eki temizlenir.
   Aynı bağlantı ikinci kez eklenmez. Aynı yayının son 14 günlük kayıtlarında ve geçerli turda
   başlıklar karşılaştırılır. En az altı kelimelik başlıklarda “Breaking:” ve “Son dakika:” gibi
   ön ekler göz ardı edilir. DW, The Hindu, SCMP ve TRT Haber için belirli URL biçimlerinde
   makale kimliği de karşılaştırılır. Bağlantı, makale ve başlık tekrarları ayrı sayılır.
   Farklı yayıncıların aynı başlığı taşıyan haberleri korunur. Özetleme girdisinde aynı başlık
   tek kez yazılır, her yayıncının adı ve farklı açıklamaların ilk 400 karakteri korunur.
   Bu düzenleme kaynak sayısını değiştirmez. Aynı başlık bağımsız teyit anlamına gelmez.
   Kariyer/hakkımızda/abonelik/künye sayfaları gibi haber olmayan satırlar
   (`fetch.gecersiz_baslik_mi`) hiç haber sayılmaz. Kaynağa özel ek kurallar `sources.yaml`'da o kaynağın
   `haric:` listesine regex olarak eklenebilir. Her haber, başlık kalıbından ("Explainer: ...", "... - live")
   `haber` / `analiz` / `canli` içerik türü etiketi de alır (olay sayfasında diğer kaynağın yanında görünür).
2. **Gruplama**: başlık + açıklama TF-IDF vektörüne çevrilir; son 36 saatte güncellenen bir olayla benzerlik
   0.28'i geçerse o olaya eklenir, geçmezse yeni olay açılır (`config.py` içinden ayarlanır). Bir olayın vektörü
   katıldığı SON 15 haberle sınırlıdır (ilk haberin ağırlığı sonsuza kadar sabit kalıp olayı konudan
   uzaklaştırmasın) ve rakam/özel isim olması muhtemel terimler ekstra ağırlıklıdır (kalıp başlıklar -- "...
   Ödülü sahibini buldu" -- genelde yalnızca bu terimlerle ayrışır). "analiz"/"canli" etiketli haberler normalde
   kendi başına yeni bir olay açmasın diye yarı yarıya gevşetilmiş bir eşikle mevcut olaya bağlanmaya çalışılır.
3. **Diller arası ve gecikmiş birleştirme (anahtarsız)**: TF-IDF Türkçe ve İngilizce haberi eşleştiremez. Her
   başlık çok dilli bir gömme modeliyle (`paraphrase-multilingual-MiniLM-L12-v2`, fastembed ile bilgisayarda
   çalışır) anlam vektörüne çevrilir. Yalnızca o turda yeni açılan olaylara değil, son 72 saatte güncellenmiş
   TÜM aktif olaylara her turda yeniden bakılır ("periyodik birleştirme") -- aksi halde aynı olayın saatler/
   günler sonra başka dilde/kaynaktan açılan hali bir daha hiç karşılaştırılmaz. Benzerliği 0.85'i geçen en
   yakın çiftte az kaynaklı/daha yeni olan, köklü olana katılır. (Eşik kasıtlı olarak yüksek: periyodik
   birleştirmeyle bir olayın merkez vektörü büyüyüp genelleşince -- ör. "Houthi/Yemen" gibi -- daha düşük bir
   eşik, o ortak temadaki ilgisiz haberleri de kendine çekip 100+ habere varan sahte mega-olaylar oluşturabiliyordu;
   bkz. "Veri kalitesi".) Model ilk turda indirilir (~220 MB). İlk tur tüm başlıkları işlediği için ~5 dakika,
   sonraki turlar ~35 saniye sürer. Claude anahtarı varsa, kalan olaylar ayrıca tek bir Claude çağrısıyla kontrol edilir.
4. **Türkçe özet** (Claude, Gemini ya da Groq anahtarı gerekir): en az 2 farklı kaynağı olan ve yeni haber almış olaylar özetlenir (tur başına en fazla 40).
   Özet; başlık, 2-4 cümle, bölge, ülkeler, etiketler ve 1-5 önem puanı içerir. Kaynaklar çelişiyorsa özette belirtilir.
   Anahtar yoksa olay başlığı, kümenin merkez (gömme) vektörüne en yakın başlık olur -- "Explainer"/"analysis"/
   "... - live" gibi kalıp başlıklar elenerek, eşitlikte Türkçe tercih edilerek. Gömme hiç çalışmadıysa en son
   Türkçe kaynağın başlığına, o da yoksa ilk haberin başlığına düşülür.
5. **Bölge**: Claude varsa olaya atadığı bölge kullanılır; yoksa `collector/bolge.py` başlık+özetteki ülke,
   şehir ve lider adlarından (TR+EN sözlük) çoğunluk oyuyla bölgeyi çıkarır -- kaynağın (beslemenin) bölgesi
   artık yalnızca içerik oyu eşit kaldığında son çare olarak kullanılır. Konu belirli bir bölgeye ait değilse
   (Nobel ödülleri, BM/WHO/IMF gibi küresel kurumlar, Olimpiyat/Dünya Kupası) ülke adı geçse de `kuresel`
   sayılır. Türkiye gündemi için `sources.yaml`'da ayrıca ayrı bir `turkiye` kaynak grubu var (Daily Sabah,
   Hürriyet Daily News, Bianet English, TRT Haber Türkiye, Anadolu Ajansı Güncel, NTV Gündem, Sözcü Gündem).

## Veri kalitesi

`python veri_kalite.py` (`--kaydet dosya.json` ile sonucu kaydeder, `--karsilastir once.json sonra.json` ile
iki kaydı karşılaştırır) `data/dipwatch.db` üzerinden haber olmayan satır sayısı, aynı kaynak+başlık tekrarı,
tahmini yanlış bölgeli olay oranı, merkezden belirgin uzak (konu dışı olması muhtemel) haber sayısı ve aynı
konunun kaç olaya bölündüğü gibi ölçümleri raporlar.

Düzeltmeler koddaki mantığı değiştirir ama veritabanındaki MEVCUT olayları kendiliğinden düzeltmez;
`python -m collector yeniden-grupla` son 72 saatin (ya da `--saat N` ile farklı bir pencerenin) haberlerini
mevcut olay atamalarından bağımsız olarak sıfırdan gruplar: haber olmayan satırları siler, pencere içindeki tam
tekrarları ayıklar, TF-IDF ile yeniden kümeler, gömme modeliyle (ve varsa Claude ile) birleştirir, özetler,
Telegram bildirim takibini (varsa) yeni kümelemeye göre senkronlar ve siteyi besleyen `events.json`'u yeniden
yazar. Çalışmadan önce veritabanının zaman damgalı bir yedeğini (`dipwatch.<zaman>.bak.db`) alır.

Bu komut aynı veritabanı üzerinde `python -m collector tur`/`dongu` ile **eşzamanlı çalıştırılmamalı** (ikisi
de aynı pencerede olay_id atar/taşır); bir dosya kilidi (`<db>.lock`) bunu zaten engeller ve kilit tutuluyorsa
açık bir hatayla durur -- `dongu` bunu yakalayıp bir sonraki turda yeniden dener, `tur`/`yeniden-grupla` tek
seferlik çalıştırmalarında hata doğrudan görünür. Kilit 30 dakikadan eskiyse (çökmüş bir süreçten kalmışsa)
kendiliğinden temizlenir; daha yeniyse ve eminsen elle silip tekrar deneyebilirsin.

## Ayarlar (ortam değişkenleri)

| Değişken | Varsayılan | Anlamı |
|---|---|---|
| `DIPWATCH_LLM` | (otomatik) | `claude`, `gemini` ya da `groq`: özet sağlayıcısını zorlar |
| `DIPWATCH_MODEL` | `claude-opus-5-5` | Claude özet modeli |
| `DIPWATCH_GEMINI_MODEL` | `gemini-flash-lite-latest` | Gemini modeli (ücretsiz kotası en geniş olan Flash-Lite) |
| `DIPWATCH_GROQ_MODEL` | `openai/gpt-oss-120b` | Groq modeli |
| `DIPWATCH_LLM_BIRLESTIRME` | `0` | Gemini/Groq ile diller arası birleştirme (kota harcar) |
| `DIPWATCH_CEVIRI` | `1` | `0` yapılırsa LLM yokken ücretsiz çeviri yedeği kapanır |
| `DIPWATCH_EFOR` | `low` | düşünme eforu (low/medium/high) |
| `DIPWATCH_OZET_MIN_KAYNAK` | `2` | kaç kaynaklı olaylar özetlensin |
| `DIPWATCH_GOMME` | `1` | `0` yapılırsa gömme ile birleştirme kapanır |
| `DIPWATCH_GOMME_ESIGI` | `0.85` | düşürürsen daha çok, yükseltirsen daha az olay birleşir (düşürmeden önce "Veri kalitesi" bölümündeki mega-olay uyarısını oku) |
| `DIPWATCH_GOMME_PENCERE_SAAT` | `72` | birleştirme adayı aranacak pencere (olay_penceresi_saat'ten ayrı: durgunlaşmış ama hâlâ yakın zamanlı yinelenen olaylar da değerlendirilsin) |

Bozuk bir beslemeyi kapatmak için `sources.yaml` içinde `durum: kapali` yazmak yeterli.

## Web sitesi (3. adım)

`python -m web`, `data/events.json` dosyasından `public/` klasörüne statik bir site üretir. API anahtarı, sunucu
veya ek paket gerekmez (yalnızca Python standart kütüphanesi). `public/index.html` dosyasını tarayıcıda açmak yeterli;
istenirse klasör olduğu gibi GitHub Pages, Netlify vb. bir yere konabilir (linkler göreli).

- **Ana sayfa**: son 72 saatin olayları, son haberin günüyle (İstanbul saati) gruplu. Önemli ve çok kaynaklı olaylar üstte.
- **Bölge sayfaları** (`bolge/orta_dogu.html` …): aynı liste, tek bölge.
- **Olay sayfası** (`olay/<id>.html`): Türkçe özet (yoksa kaynak başlığı), ülke/etiketler, haberlerin zamana göre
  sıralı **zaman çizelgesi** ve yayın kuruluşuna göre gruplu **tüm kaynak linkleri**.
- Listelerde arama kutusu ve "tek kaynaklı olayları da göster" seçeneği var. Varsayılan olarak yalnızca birden fazla
  kaynağın haber yaptığı olaylar görünür (tek kaynaklı haberlerin çoğu gürültü). JavaScript kapalıysa hepsi görünür.

Tasarım `.claude/skills/` altındaki `frontend-design` ve `ui-ux-pro-max` skill'lerine göre yapıldı: kâğıt rengi zemin,
başlıklarda Newsreader, arayüzde Public Sans yazı tipi; renk yalnızca bölgeyi gösterir. Ana sayfadaki renkli şerit,
birden fazla kaynaklı olayların bölgelere dağılımını gösterir ve bölge sayfalarına götürür. Koyu tema ve telefon ekranı desteklenir.
Yazı tipleri Google Fonts'tan gelir; internet yoksa sistem yazı tipleri kullanılır.

Site her çalıştırmada `events.json`'dan baştan üretilir; süresi dolan olayların sayfaları silinir.
`python -m web --girdi baska.json --cikti baska_klasor/` ile yollar değiştirilebilir. Test: `python -m tests.test_web`.

## Telegram bildirimleri (4. adım)

Seçtiğin bölgelerde veya anahtar kelimelerde **yeni bir olay** çıktığında (en az 2 farklı kaynak haber yapınca) ya da
bildirilmiş bir olay **büyüdüğünde** (3 yeni kaynak daha gelince) Telegram'a mesaj gelir. Mesajda Türkçe başlık
(varsa özet), bölge, kaynak sayısı ve kaynak linkleri bulunur. Büyüme mesajı, ilk mesaja yanıt olarak gelir; böylece bir
olayın gelişimi Telegram'da tek bir zincirde görünür. Toplayıcı her turun sonunda bunu kendiliğinden yapar
(`python -m collector dongu`); `.env` içinde bot bilgileri yoksa bu adım sessizce atlanır.

### 1. BotFather ile bot oluştur

1. Telegram'da **@BotFather** hesabını aç (mavi tikli olan) ve **Başlat**'a bas.
2. `/newbot` yaz.
3. Botun görünen adını yaz, ör. `DipWatch`.
4. Kullanıcı adını yaz; `bot` ile bitmeli ve daha önce alınmamış olmalı, ör. `dipwatch_enes_bot`.
5. BotFather `123456789:AAH...` biçiminde bir **anahtar (token)** verir. Bu bir şifredir: kimseyle paylaşma,
   GitHub'a koyma. Proje kökündeki `.env` dosyasına ekle:
   ```
   TELEGRAM_BOT_TOKEN=123456789:AAH...
   ```

### 2. Sohbet kimliğini (chat id) bul

1. Telegram'da yeni botunu aç (BotFather'ın verdiği `t.me/...` linki) ve **Başlat**'a bas ya da herhangi bir mesaj yaz.
   Bildirimler bir gruba gelsin istiyorsan botu gruba ekle ve grupta `/start` yaz.
2. Bilgisayarında şunu çalıştır:
   ```bash
   python -m collector telegram-chat-id
   ```
   Çıktıdaki satırı (ör. `TELEGRAM_CHAT_ID=987654321`) olduğu gibi `.env` dosyasına ekle. Grupların kimliği eksiyle
   başlar (ör. `-100...`), eksi işaretini de yaz.
3. Deneme mesajı gönder:
   ```bash
   python -m collector telegram-test
   ```
   Telegram'da "bağlantı testi" mesajını görüyorsan kurulum tamam.

`.env` dosyası `.gitignore` içinde olduğu için GitHub'a gönderilmez; `git status` çıktısında görünmemesi gerekir.

### 3. Neyin bildirileceğini seç: `bildirim.yaml`

```yaml
bolgeler: [orta_dogu]                 # orta_dogu, rusya_ukrayna_kafkasya, avrupa, asya_pasifik, afrika, amerika, turkiye, kuresel
anahtar_kelimeler: [İran, Iran, Gazze, Gaza, NATO]
min_kaynak: 2                         # kaç farklı kaynak haber yapınca bildirilsin
min_onem: 0                           # 1-5, yalnızca Claude özeti olan olaylarda (0 = dikkate alma)
buyume_esigi: 3                       # kaç yeni kaynakta güncelleme gelsin (0 = kapalı)
tur_basina_en_fazla: 10               # bir turda en fazla kaç mesaj
```

Bölgeye **veya** anahtar kelimeye uyması yeterli; ikisi de boşsa her olay bildirilir. Anahtar kelimeler başlık, özet,
ülkeler, etiketler ve kaynak başlıklarında aranır; büyük/küçük ve Türkçe harf farkı önemsizdir (İran = Iran) ve
kelime başından eşleşir ("İran" → "Iranian" yakalanır, "NATO" → "senator" yakalanmaz). Haberlerin çoğu İngilizce
olduğu için kelimenin İngilizcesini de yazmak iyi olur. Claude anahtarı yoksa olayın bölgesi tahmindir ve bazen
yanılır; önemli konular için anahtar kelime daha güvenilirdir. Dosya her turda yeniden okunur, toplayıcıyı yeniden
başlatmak gerekmez.

**İlk çalıştırma**: son 72 saatin yüzlerce olayını birden göndermemek için ilk turda yalnızca "bildirimler açıldı"
mesajı gelir ve o anki olaylar görüldü sayılır. Bundan sonra çıkan yeni ve büyüyen olaylar bildirilir.

## Teknoloji ve siber güvenlik bölümü

Dünya genelindeki teknoloji ve siber güvenlik haberlerini toplayan ayrı bir modül (`teknoloji/`). Ana toplayıcıdan
bağımsız çalışır; sitede menünün sonundaki **Teknoloji & Siber** sayfasında (`teknoloji.html`) görünür.

```bash
python -m teknoloji tur                  # bir kez çek, tekrarları ayıkla, data/teknoloji.json yaz
python -m teknoloji tur --site           # ayrıca public/teknoloji.html sayfasını yeniden oluştur
python -m teknoloji dongu --aralik 3600  # her saat bir tur
python -m teknoloji durum                # hangi kaynak çalışıyor, hangi yöntemle
python -m tests.test_teknoloji           # ağsız test (sahte beslemeler + sahte HTML)
```

- **Kaynaklar** (`teknoloji/kaynaklar.yaml`): The Hacker News, BleepingComputer, Krebs on Security, The Record,
  CISA, Ars Technica. Önce kaynağın RSS'i denenir; çalışmazsa sırayla `yedekler` (sayfa kazıma: liste sayfasındaki
  haber linkleri, ya da Google News "site:" sorgusu). CISA'nın kendi RSS'i ve sayfası bulut sunucularından 403
  verdiği için CISA şu an Google News üzerinden geliyor; GitHub'ın sunucularında RSS çalışırsa kendiliğinden ona döner.
  Yeni kaynak eklemek için listeye bir satır yazmak yeterli.
- **Her haber için**: başlık, kaynak, yayın tarihi, link (izleme parametreleri temizlenmiş), kısa özet (beslemedeki
  açıklamanın ilk ~280 karakteri, kaynağın dilinde) ve kategori (`teknoloji` / `siber_guvenlik`).
- **Kategori**: CISA, Krebs, The Hacker News, The Record'un tüm haberleri siber güvenlik sayılır. Karışık yayın yapan
  BleepingComputer ve Ars Technica'da beslemenin kendi bölüm etiketine ("Security") bakılır; etiket yoksa başlık ve
  özetteki kelimelere (ransomware, CVE, breach, zero-day…; "national security" sayılmaz).
- **Tekrar ayıklama**: aynı link bir kez eklenir; son 48 saatte başka bir kaynaktan aynı başlık ya da çok benzer başlık
  (ortak kelime oranı, en az ikisi "flaw/patch/security" gibi genel kelimeler dışında) gelirse yeni haber açılmaz, ilk
  yayımlayan kaynağın altına "Ayrıca: …" olarak eklenir. fastembed kuruluysa (ana toplayıcının gömme modeli) farklı
  kelimelerle yazılmış aynı haber de yakalanır. Kelime yöntemi tek başına "Binance probes potential $5.8 billion hack"
  ile "Binance suffers security breach affecting $6.3 billion" gibi çok farklı yazılmış başlıkları kaçırabilir.
- **Sıralama ve filtre**: en yeni en üstte, günlere bölünmüş (İstanbul saati). Kategori düğmeleri, kaynak seçimi ve
  arama kutusu birlikte çalışır; seçim adres çubuğuna yazılır (`teknoloji.html?kategori=siber_guvenlik&kaynak=CISA`).
  Sitede son 7 günün haberleri görünür.
- **Depolama**: ana toplayıcıyla aynı SQLite dosyası (`data/dipwatch.db`), ayrı tablolar: `tekno_haber` (haberler),
  `tekno_tekrar` (tekrar sayılan linkler), `tekno_kaynak_durum` (kaynak sağlığı). Site için `data/teknoloji.json`.
- **Güncelleme**: GitHub Actions'taki 30 dakikalık turda ana toplayıcıdan hemen önce çalışır (yani saatte iki kez).
  Hata verirse ana tur ve yayın etkilenmez.

## Yayın (GitHub Actions + GitHub Pages)

Site ücretsiz olarak https://eneskaratas0.github.io/DipWatch/ adresinde yayınlanır. `.github/workflows/yayin.yml`
her 30 dakikada bir GitHub'ın sunucusunda bir tur çalıştırır (`python -m collector tur --site public`) ve oluşan
siteyi `gh-pages` dalına koyar. Veritabanı turlar arasında Actions önbelleğinde taşınır. Elle çalıştırmak için:
Actions > "Topla ve yayınla" > Run workflow.

- **İlk kurulum (bir kez)**: Settings > Pages > Build and deployment > Source: "Deploy from a branch", Branch: `gh-pages`, `/ (root)`, Save.
- **Anahtarlar**: `.env` yerine Settings > Secrets and variables > Actions > New repository secret. Aynı adlar kullanılır:
  `GEMINI_API_KEY`, `GROQ_API_KEY`, `ANTHROPIC_API_KEY`, `DEEPL_API_KEY`, `MYMEMORY_EMAIL`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
  Hiçbiri zorunlu değil; yoksa ilgili adım atlanır.
- GitHub, 60 gün boyunca depoda hiç değişiklik olmazsa zamanlanmış iş akışlarını durdurur; Actions sekmesinden yeniden açılır.

## Güvenlik

Proje, [OWASP Top 10](https://owasp.org/www-project-top-ten/) esas alınarak tarandı; sonuçlar
[`security-review-2026-10-08.md`](../security-review-2026-10-08.md) dosyasında. Özet: SQL sorguları parametreli,
HTML/Telegram çıktıları `html.escape` ile kaçırılıyor, `.env` dışında hiçbir yerde anahtar yok; yüksek
güvenilirlikli bir açık bulunmadı.

## Günlükler ve hata takibi

Komutlar konsola ve proje kökündeki `logs/` klasörüne UTF-8 olarak yazar.
`collector.log`, `teknoloji.log` ve `web.log` dosyaları komuta göre ayrılır.
`collector tur --site` ile yapılan site üretimi aynı turun kaydında yer alır.
Her dosya 5 MiB sınırında döner ve üç eski kopya saklanır. Dosya açılamazsa
komut konsola yazmayı sürdürür. Bu klasör Git kapsamı dışındadır.

UTC zamanını, modülü, `tur=` kimliğini ve süreyi kullanarak aynı çalışmanın
satırlarını izleyin. `durum=uyarılı` işlem tamamlanırken uyarı veya hata kaydı
oluştuğunu gösterir. Kaynak sayısını ayrıca kontrol edin. `durum=hata` işlenemeyen
bir hata olduğunu gösterir. Tek seferlik komut 1 ile çıkar. Döngü normal aralığı
bekleyip yeni kimlikle devam eder. Kaynak hatalarında HTTP kodu veya hata türü
kaydedilir. Geçmiş veritabanı kayıtları geriye dönük değiştirilmez.

PowerShell ile son 30 satırı ve yeni kayıtları izlemek için

```powershell
Get-Content .\logs\collector.log -Encoding UTF8 -Tail 30 -Wait
```

## Aşama 06 — Otomatik kalite kontrolü

Depo kökünde bağımlılıkları kurduktan sonra Node.js de PATH üzerinde olmalıdır.
Windows PowerShell için tek komut

```powershell
.\.venv\Scripts\python.exe -X utf8 -m tests.kalite
```

Linux ortamında `python -X utf8 -m tests.kalite` çalıştırın. Komut pip paket
uyumunu, Python ve JavaScript sözdizimini, unittest testlerini ve dört modülün
çevrimdışı senaryolarını sırayla çalıştırır. Her adımın süresi en çok beş dakikadır.
Bir hata veya zaman aşımı komutu başarısız bitirir. Canlı RSS taraması yapan
`test_feeds.py` doğrudan çalıştırılmaz. Testler geçici veritabanları kullanır.

GitHub Actions, `gh-pages` dışındaki dallara gönderimlerde ve `main` hedefli
çekme isteklerinde Ubuntu/Python 3.12 ve Windows/Python 3.14 kontrollerini
çalıştırır. Windows kurulumu SHA-256 kilidini kullanır. Zamanlanmış ve elle
başlatılan çalıştırmalar yalnızca Ubuntu üzerinde kontrol edilir.

`tur` işi ancak tüm kalite işleri başarılı olduğunda ve kaynak dal `main`
olduğunda çalışır. Çekme istekleri siteyi yayımlamaz. Kalite işi depo yazma
izni veya servis anahtarı almaz. Anahtarlar ana haber toplama adımına verilir.
Canlı teknoloji toplaması başarısız olursa mevcut davranış korunur ve ana tur
devam eder. Bir kontrol başarısızsa Actions sekmesinde ilgili Kalite işini açın.
