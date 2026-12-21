"""Haberleri olaylara gruplar.

Yöntem: başlık (x2) + açıklama üzerinden TF-IDF vektörü; her yeni haber, son
`olay_penceresi_saat` içinde güncellenmiş olayların merkez vektörüyle karşılaştırılır.
Eşiği geçen adaylar için başlık, yayın zamanı ve konu uyumu da aranır.
Kelimeler ilk 6 harfe kırpılır: Türkçe ekleri ve İngilizce çoğulları kabaca toparlar.

Bir olayın vektörü, kümeye katılan SON `PENCERE_N` haberin terimleriyle sınırlıdır (ilk haberin
etkisi sabit kalıp olayı sonsuza kadar çekmesin; konu zamanla kayarsa eski terimler düşsün).
Rakam ve büyük harfle başlayan (özel isim olması muhtemel) terimlere ekstra ağırlık verilir: kalıp
başlıklar ("... Ödülü sahibini buldu") genelde yalnızca bu terimlerle (laureat adı, yıl, kategori)
birbirinden ayrılır, aksi halde IDF'nin düşürdüğü ortak kelimeler üzerinden yanlışlıkla eşleşebilir.

Farklı dillerdeki aynı olay burada birleşmez; bunu embed.py / summarize.birlestir() yapar.
"""
import math
from .zaman_konum import kaza_etiketleri
import re
from collections import Counter, deque
from datetime import datetime, timedelta, timezone

DURAK = set("""
a an and are as at be been but by for from has have he her his in into is it its
not of on or over says said say that the their they this to up was were what when
which who will with after amid new more than about against also could would how
us u.s why after before back first last week year years day news live latest update
ve ile bir bu da de için olarak olan gibi daha çok ama en ise ki mi mı ne şu o
sonra önce kadar yeni dedi açıkladı göre karşı üzerine son dakika haber haberi
""".split())
_KELIME = re.compile(r"[a-zçğıöşüâîû0-9]+")
_KELIME_HAM = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşü0-9]+")

PENCERE_N = 15       # bir olayın vektörü en fazla bu kadar haberin terimlerinden oluşur
AYIRT_CARPAN = 1.8   # rakam / özel isim olması muhtemel terimlere ekstra ağırlık


def kelimeler(metin: str) -> list[str]:
    # İ/I/ı hepsi "i"ye: Türkçe ve İngilizce büyük-küçük harf farkını eşitler
    metin = metin.replace("İ", "i").lower().replace("ı", "i")
    return [w[:6] for w in _KELIME.findall(metin) if len(w) >= 3 and w not in DURAK]


def _normalle(w: str) -> str:
    return w.replace("İ", "i").lower().replace("ı", "i")[:6]


def ayirt_edici(metin: str) -> set[str]:
    """Rakam içeren ya da cümle içinde büyük harfle başlayan (özel isim olması muhtemel) terimler;
    kelimeler() ile aynı normalizasyonla. _tf()'da bunlara ekstra ağırlık verilir."""
    sonuc = set()
    for w in _KELIME_HAM.findall(metin):
        if not (any(c.isdigit() for c in w) or w[0].isupper()):
            continue
        n = _normalle(w)
        if len(n) >= 3 and n not in DURAK:
            sonuc.add(n)
    return sonuc


def _al(h, anahtar, varsayilan=None):
    """h bir dict ya da sqlite3.Row olabilir; ikisi de [] ile erişilir ama eksik anahtarda biri
    KeyError biri IndexError fırlatır, .get() ise yalnızca dict'te var."""
    try:
        v = h[anahtar]
    except (KeyError, IndexError):
        return varsayilan
    return varsayilan if v is None else v


def belge(h) -> list[str]:
    return kelimeler(h["baslik"]) * 2 + kelimeler(h["ozet"] or "")


def belge_ayirt_edici(h) -> set[str]:
    return ayirt_edici(h["baslik"]) | ayirt_edici(h["ozet"] or "")


# Takvim sözcükleri ve tek başına bir yıl olay kanıtı sayılmaz.
_TAKVIM = set(kelimeler("""
January February April June July August September October November December
Jan Feb Mar Apr Jun Jul Aug Sep Oct Nov Dec
Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık
"""))

# Bağlamı farklı olsa da aynı kişi veya kurumu içeren başlıklar yüksek puan alabilir.
# Birden fazla eylemi açıkça ilişkilendiren başlıklarda kesin bir engel koyma.
_KONULAR = (
    re.compile(r"\b(?:sanctions?|sanctioned|yaptırım\w*|ambargo\w*|embargo\w*)\b", re.I),
    re.compile(r"\b(?:drills?|military exercises?|naval exercises?|tatbikat\w*)\b", re.I),
    re.compile(r"\b(?:talks|negotiations?|müzakere\w*|görüşme\w*)\b", re.I),
)
_NOBEL = (
    re.compile(r"\b(?:peace|barış)\b", re.I),
    re.compile(r"\b(?:literature|edebiyat)\b", re.I),
    re.compile(r"\b(?:chemistry|kimya)\b", re.I),
    re.compile(r"\b(?:physics|fizik)\b", re.I),
    re.compile(r"\b(?:medicine|tıp)\b", re.I),
    re.compile(r"\b(?:economics|ekonomi)\b", re.I),
)


# Yalnızca açık adları eşleştir. "US" zamir, "Özel" sıfat da olabilir.
_ADLAR = {
    "ülke": {
        "ABD": r"ABD|US|USA|U\.S\.?|(?i:United States)",
        "Türkiye": r"Türkiye|Turkey",
        "Rusya": r"(?i:Russia|Rusya)",
        "İran": r"(?i:Iran)",
        "Çin": r"(?i:China|Çin)",
        "Güney Kore": r"(?i:South Korea|Güney Kore)",
        "Ukrayna": r"(?i:Ukraine|Ukrayna)",
    },
    "kurum": {
        "AB": r"AB|EU|(?i:Avrupa Birliği|European Union)",
        "AP": r"(?i:Avrupa Parlamentosu|European Parliament)",
        "BM": r"BM|UN|(?i:Birleşmiş Milletler|United Nations)",
        "NATO": r"NATO",
        "İETT": r"İETT|IETT",
    },
    "kişi": {
        "Erdoğan": r"Erdoğan|Erdogan",
        "Trump": r"Trump",
        "Putin": r"Putin",
        "Özel": r"Özgür Özel|Özel(?=['’](?:den|in|e|i)\b)",
    },
}
_DESENLER = [(tur, ad, re.compile(r"(?<!\w)(?:" + desen + r")(?!\w)"))
             for tur, adlar in _ADLAR.items() for ad, desen in adlar.items()]


def varliklar(baslik):
    return {(tur, ad) for tur, ad, desen in _DESENLER if desen.search(baslik)}


def _etiketler(baslik):
    sonuc = kaza_etiketleri(baslik)
    if re.search(r"\bnobel", baslik, re.I):
        sonuc.update(("nobel", i) for i, desen in enumerate(_NOBEL) if desen.search(baslik))
    else:
        sonuc.update(("eylem", i) for i, desen in enumerate(_KONULAR) if desen.search(baslik))
    if re.search(r"\bÖzel['’](?:den|in|e|i)\b|Özgür Özel", baslik):
        sonuc.add(("özel", "kişi"))
    if re.search(r"\bözel\b", baslik):
        sonuc.add(("özel", "sıfat"))
    if re.search(r"\b(?:central asia|orta asya)\b", baslik, re.I):
        sonuc.update(("asya aktörü", ad) for tur, ad in varliklar(baslik) if tur == "ülke")
    return sonuc


def _celiski(a, b):
    # Bir ailedeki ortak etiket başka bir ailedeki çelişkiyi gizlemesin.
    aileler = {t for t, _ in a} & {t for t, _ in b}
    return bool(aileler - {t for t, _ in a & b})


_SAYFA_SONU = re.compile(r"\s+[-–|]\s+latest news, videos and opinion\s*$", re.I)


def _kanit(h):
    baslik = h["baslik"]
    terimler = {t for t in kelimeler(_SAYFA_SONU.sub("", baslik)) if not t.isdigit() and t not in _TAKVIM}
    try:
        zaman = datetime.fromisoformat(h["yayin"]).timestamp()
    except (TypeError, ValueError, OSError, OverflowError):
        zaman = None
    return terimler, _etiketler(baslik), zaman


def _uyumlu(kanit, kayitlar, saniye):
    kelime, etiket, zaman = kanit
    eslesti = False
    for _, _, (diger, etiketler, tarih) in kayitlar:
        if zaman is None or tarih is None or abs(zaman - tarih) > saniye:
            continue
        if _celiski(etiket, etiketler):
            return False
        if not eslesti:
            ortak = len(kelime & diger)
            eslesti = ortak >= 2 and ortak * 4 >= min(len(kelime), len(diger))
    return eslesti


class Gruplayici:
    def __init__(self, con, ayar):
        self.con, self.ayar = con, ayar
        simdi = datetime.now(timezone.utc)
        idf_sinir = (simdi - timedelta(hours=ayar.idf_penceresi_saat)).isoformat()
        olay_sinir = (simdi - timedelta(hours=ayar.olay_penceresi_saat)).isoformat()
        satirlar = con.execute("SELECT baslik, ozet FROM haber WHERE yayin >= ?", (idf_sinir,))
        self.df, self.n = Counter(), 0
        for s in satirlar:
            self._df_ekle(belge(s))
        # Aktif olayların terim kayıtları: her olay için en fazla son PENCERE_N haberin
        # (terimler, ayırt_edici_terimler) çifti; en yeni haberler id DESC ile seçilir.
        gecici: dict[int, list] = {}
        for s in con.execute(
            """SELECT h.olay_id, h.baslik, h.ozet, h.yayin FROM haber h JOIN olay o ON o.id = h.olay_id
               WHERE o.guncelleme >= ? AND o.birlesti IS NULL ORDER BY h.id DESC""", (olay_sinir,)):
            liste = gecici.setdefault(s["olay_id"], [])
            if len(liste) < PENCERE_N:
                liste.append((belge(s), belge_ayirt_edici(s), _kanit(s)))
        self.olaylar: dict[int, deque] = {oid: deque(reversed(kayit), maxlen=PENCERE_N) for oid, kayit in gecici.items()}

        self._olay_tf = {oid: self._tf(kayit) for oid, kayit in self.olaylar.items()}

    def _df_ekle(self, terimler):
        self.n += 1
        self.df.update(set(terimler))

    @staticmethod
    def _tf(kayitlar):
        # Yalnızca olayın haberleri değiştiğinde yenilenir. IDF her haberde değişir.
        sayac = Counter()
        ayirt = set()
        for terimler, ayirt_terimler, _ in kayitlar:
            sayac.update(terimler)
            ayirt |= ayirt_terimler
        return {t: (AYIRT_CARPAN if t in ayirt else 1.0) * (1 + math.log(c))
                for t, c in sayac.items()}

    def _vektor(self, tf, idf):
        v = {}
        for t, agirlik in tf.items():
            if t not in idf:
                idf[t] = math.log((1 + self.n) / (1 + self.df[t]))
            v[t] = agirlik * idf[t]
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {t: x / norm for t, x in v.items()}

    @staticmethod
    def _kos(a: dict, b: dict) -> float:
        if len(a) > len(b):
            a, b = b, a
        return sum(x * b.get(t, 0.0) for t, x in a.items())

    def ata(self, h) -> tuple[int, bool]:
        """Haberi bir olaya atar; (olay_id, yeni_mi) döndürür."""
        terimler = belge(h)
        self._df_ekle(terimler)
        ayirt = belge_ayirt_edici(h)
        idf = {}
        kanit = _kanit(h)
        kayit = (terimler, ayirt, kanit)
        tf = self._tf([kayit])
        hv = self._vektor(tf, idf)
        kelime_seti = set(hv)
        esik = self.ayar.benzerlik_esigi
        if _al(h, "icerik_turu", "haber") != "haber":
            # Explainer/analiz/canlı başlıklar genelde şablon ağırlıklı ve zaten var olan bir olayı
            # konu alır; tek başına yeni bir olay açmasın diye daha gevşek bir eşikle bağlanmaya çalışılır.
            esik *= 0.5
        pencere = self.ayar.olay_penceresi_saat * 3600
        en_iyi, skor = None, 0.0
        for oid, olay_tf in self._olay_tf.items():
            if kelime_seti.isdisjoint(olay_tf):
                continue  # Ortak terim yoksa kosinüs benzerliği sıfırdır.
            s = self._kos(hv, self._vektor(olay_tf, idf))
            if s >= esik and s > skor and _uyumlu(kanit, self.olaylar[oid], pencere):
                en_iyi, skor = oid, s
        if en_iyi is not None:
            self.olaylar[en_iyi].append(kayit)
            self._olay_tf[en_iyi] = self._tf(self.olaylar[en_iyi])
            return en_iyi, False
        oid = self.con.execute("INSERT INTO olay (olusma, guncelleme) VALUES (?, ?)",
                               (h["yayin"], h["yayin"])).lastrowid
        self.olaylar[oid] = deque([kayit], maxlen=PENCERE_N)
        self._olay_tf[oid] = tf
        return oid, True

    def birlestir_ici(self, hedef: int, kaynak: int):
        """DB'de kaynak->hedef birleştirildiğinde (bkz. birlestir()) bellekteki durumu da
        senkronlar: idf istatistiklerini (self.df/self.n) yeniden taramaya gerek kalmadan, yalnızca
        kaynak'ın terim kayıtlarını hedefe taşır. Çağrılmazsa kaynak'ın bellekteki eski vektörü
        yanlışlıkla eşleşmeye devam edebilir ya da haber birleşmiş bir olaya (`birlesti` dolu)
        atanabilir."""
        kayit = self.olaylar.pop(kaynak, None)
        if kayit is None:
            return
        del self._olay_tf[kaynak]
        hedef_kayit = self.olaylar.setdefault(hedef, deque(maxlen=PENCERE_N))
        hedef_kayit.extend(kayit)
        self._olay_tf[hedef] = self._tf(hedef_kayit)


def olay_sayaclarini_guncelle(con, olay_idler):
    if not olay_idler:
        return
    con.executemany(
        """UPDATE olay SET (haber_sayisi, kaynak_sayisi, olusma, guncelleme) = (
               SELECT COUNT(*), COUNT(DISTINCT kaynak), MIN(yayin), MAX(yayin)
               FROM haber WHERE olay_id = :o
           ) WHERE id = :o""",
        ({"o": oid} for oid in olay_idler),
    )


def kok_olay(con, oid: int) -> int:
    """Birleştirilmiş olay zincirini izleyip asıl olayı döndürür."""
    while True:
        r = con.execute("SELECT birlesti FROM olay WHERE id=?", (oid,)).fetchone()
        if not r or r["birlesti"] is None:
            return oid
        oid = r["birlesti"]


def birlestir(con, hedef: int, kaynak: int) -> bool:
    """`kaynak` olayının haberlerini `hedef` olaya taşır."""
    # Öneriler toplu gelir. Önceden taşınmış kaynağı yeni bir hedefe yönlendirme.
    if hedef == kaynak or kok_olay(con, kaynak) != kaynak:
        return False

    def etiketler(oid):
        satirlar = con.execute("SELECT baslik FROM haber WHERE olay_id=? ORDER BY id DESC LIMIT ?",
                               (oid, PENCERE_N)).fetchall()
        if not satirlar:
            return None
        sonuc = set()
        for satir in satirlar:
            sonuc.update(_etiketler(satir[0]))
        return sonuc

    a, b = etiketler(hedef), etiketler(kaynak)
    if a is None or b is None or _celiski(a, b):
        return False
    con.execute("UPDATE haber SET olay_id = ? WHERE olay_id = ?", (hedef, kaynak))
    con.execute("UPDATE olay SET birlesti = ?, haber_sayisi = 0 WHERE id = ?", (hedef, kaynak))
    olay_sayaclarini_guncelle(con, [hedef])
    return True
