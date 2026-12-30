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

```text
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
