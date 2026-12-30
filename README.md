# Media Tracker API

Kitap, film ve dizileri tek bir yerde takip edip puanlamaya, verilen puanlara göre de yeni öneriler almaya yarayan sade bir REST API. FastAPI ve PostgreSQL üzerine kurulu. Öneri tarafında Gemini API kullanılıyor ama dış servise ulaşılamadığında ya da API anahtarı girilmediğinde sistemin çökmemesi için içinde yedek (fallback) bir mekanizma da bulunuyor.

## Neler Yapabiliyor?

- **İçerik yönetimi (CRUD):** Kitap (`book`), film (`movie`) ve dizi (`series`) ekleme, listeleme, güncelleme ve silme. Listelerken türe göre filtreleme yapılabiliyor.
- **Kişisel öneri motoru:** `POST /recommendations` endpoint'i veritabanında 8 ve üzeri puan verilmiş içerikleri alıyor, tür ve puan bilgisiyle Gemini API'ye (`gemini-3.5-flash-lite`) gönderip yapılandırılmış JSON formatında 3 yeni öneri döndürüyor. İstenirse `target_type` parametresiyle sadece kitap, sadece film ya da sadece dizi istenebiliyor.
- **Fallback (yedek) yapı:** `GEMINI_API_KEY` tanımlı değilse, kota dolarsa ya da zaman aşımı yaşanırsa sunucu 500 hatası vermiyor. Bunun yerine yerel öneri havuzundan uygun önerileri seçip `"source": "fallback"` bilgisiyle dönüyor. Canlı API çalıştığında cevapta `"source": "gemini"` görünüyor.
- **API dokümantasyonu:** FastAPI sayesinde tüm endpoint'ler `/docs` adresinde Swagger arayüzüyle doğrudan denenebiliyor.
- **Otomatik test:** GitHub Actions üzerinden her push işleminde testler koşuyor.

## Kullanılan Teknolojiler

- **Python & FastAPI:** API katmanı ve otomatik OpenAPI/Swagger dokümantasyonu
- **SQLAlchemy & PostgreSQL:** Veritabanı modelleme ve ilişkisel veri saklama
- **Docker:** PostgreSQL'i yerelde uğraşmadan ayağa kaldırmak için
- **Gemini API & httpx:** Dış API çağrıları ve JSON formatında AI yanıtı alma
- **python-dotenv:** API anahtarı ve veritabanı bağlantısı gibi hassas bilgileri koddan ayırmak için
- **Pytest & GitHub Actions:** Testler ve temel CI akışı

## Proje Yapısı

media-tracker-api/
├── .github/workflows/ci.yml   # GitHub Actions CI akışı
├── app/
│   ├── database.py            # SQLAlchemy ve veritabanı oturum ayarları
│   ├── main.py                # FastAPI uygulaması ve tüm endpoint'ler
│   ├── models.py              # Veritabanı tabloları
│   └── schemas.py             # Pydantic doğrulama şemaları
├── .env.example               # Ortam değişkenleri şablonu
├── docker-compose.yml         # PostgreSQL konteyner ayarı
├── requirements.txt           # Proje bağımlılıkları
└── README.md

## Kurulum ve Çalıştırma

1. Repoyu klonlayıp klasöre girin:
   git clone https://github.com/fzghra/media-tracker-api.git
   cd media-tracker-api

2. Gerekli paketleri kurun:
   pip install -r requirements.txt

3. Proje ana dizinindeki `.env.example` dosyasını `.env` olarak kopyalayıp kendi bilgilerinizi girin (`GEMINI_API_KEY` boş bırakılırsa proje çalışmaya devam eder, öneriler yedek havuzdan döner):
   DATABASE_URL=postgresql+psycopg2://postgres:password@localhost:5434/media_tracker
   GEMINI_API_KEY=buraya_api_anahtarin

4. PostgreSQL'i Docker ile başlatıp sunucuyu ayağa kaldırın:
   docker-compose up -d
   uvicorn app.main:app --reload

5. Tarayıcıda `http://127.0.0.1:8000/docs` adresini açarak tüm endpoint'leri test edin.

## Örnek Endpoint'ler

| Method | Endpoint | Ne yapıyor? |
|---|---|---|
| `GET` | `/` | Sunucunun ayakta olduğunu kontrol eder |
| `POST` | `/items` | Yeni kitap, film veya dizi ekler |
| `GET` | `/items` | Tüm içerikleri listeler (`?media_type=book` ile filtrelenebilir) |
| `GET` | `/items/{item_id}` | Tek bir içeriğin detayını getirir |
| `PUT` | `/items/{item_id}` | Var olan içeriği günceller |
| `DELETE` | `/items/{item_id}` | İçeriği siler |
| `POST` | `/recommendations` | 8+ puanlı içeriklere göre 3 öneri üretir (`?target_type=movie` isteğe bağlı) |

## Örnek Öneri Yanıtı

{
  "based_on": [
    "Inception (Bilim Kurgu, 9.5/10)",
    "Anayurt Oteli (Psikolojik Roman, 9.0/10)"
  ],
  "source": "gemini",
  "recommendations": [
    {
      "title": "Suç ve Ceza",
      "media_type": "book",
      "genre": "Psikolojik Roman",
      "reason": "Anayurt Oteli'ndeki derin içsel yalnızlığı ve suçluluk psikolojisini benzer bir ustalıkla ele alır."
    },
    {
      "title": "Interstellar",
      "media_type": "movie",
      "genre": "Bilim Kurgu",
      "reason": "Inception'ın zihin bükücü kurgusu ve bilimsel derinliği gibi izleyiciyi düşündüren bir evren sunar."
    },
    {
      "title": "Dark",
      "media_type": "series",
      "genre": "Bilim Kurgu",
      "reason": "Komplike zaman döngüleri ve karakterlerin psikolojik çıkmazlarıyla Inception sevenlerin favorisi olacaktır."
    }
  ]
}

