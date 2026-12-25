# Gym Management API

API sederhana untuk manajemen data member, trainer, dan membership gym. Dibangun dengan **FastAPI** dan **PostgreSQL**, ditujukan untuk tugas kuliah Sistem Informasi Perusahaan.

## Teknologi yang Digunakan

| Komponen | Versi / Keterangan |
|---|---|
| Python | 3.15.2 |
| FastAPI | 0.168.4 |
| Uvicorn | 0.58.0 (ASGI server) |
| PostgreSQL | 19 (database `gym_db`) |
| psycopg 3 | `psycopg` + `psycopg-binary` 3.3.11 (driver) |
| SQLAlchemy | 2.1.10 (ORM) |
| Pydantic | 2.14.4 (validasi request & response) |
| python-dotenv | 1.2.4 (membaca file `.env`) |

## Struktur Folder

```
gym-api/
├── .env                    # Kredensial database (TIDAK diunggah ke GitHub)
├── .env.example            # Contoh nama variabel environment
├── .gitignore              # Daftar file yang diabaikan Git
├── requirements.txt        # Daftar paket Python
├── README.md               # Dokumentasi ini
├── POSTMAN_GUIDE.md        # Contoh request & response JSON
├── Gym_Management_API.postman_collection.json  # Koleksi Postman siap import
└── app/
    ├── main.py             # Entry point FastAPI + pendaftaran router
    ├── database.py         # Koneksi PostgreSQL & dependency get_db()
    ├── models.py           # Model ORM untuk tabel yang sudah ada
    ├── schemas.py          # Schema Pydantic
    └── routers/
        ├── members.py      # CRUD members + endpoint JOIN subscription
        └── trainers.py     # Endpoint trainers
```

## Persyaratan Instalasi

1. **Python 3.15.2** (atau versi 3.11 ke atas) — https://www.python.org/downloads/
2. **PostgreSQL 19** — https://www.postgresql.org/download/
3. Database `gym_db` beserta 5 tabel yang sudah dibuat: `membership_plans`, `trainers`, `members`, `subscriptions`, `attendance`.
4. Git (opsional, untuk mengambil/mengunggah kode).

> Proyek ini **hanya membaca dan mengelola data** pada tabel yang sudah ada. Tidak ada perintah `CREATE TABLE`, `DROP`, atau `TRUNCATE` di kode.

## Cara Instalasi

### 1. Masuk ke folder proyek

```powershell
cd <folder-proyek-gym-api>
```

> Ganti `<folder-proyek-gym-api>` dengan lokasi folder tempat Anda menyimpan proyek ini di komputer Anda.

### 2. Buat dan aktifkan virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Jika PowerShell menolak menjalankan skrip (`running scripts is disabled`), jalankan sekali ini terlebih dahulu lalu ulangi perintah aktivasi:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Alternatif untuk Command Prompt: `.venv\Scripts\activate.bat`.

### 3. Instal requirements

```powershell
pip install -r requirements.txt
```

### 4. Konfigurasi file `.env`

Salin `.env.example` menjadi `.env`:

```powershell
Copy-Item .env.example .env
```

Isi `.env` dengan konfigurasi PostgreSQL Anda (contoh nama variabel, **tanpa nilai asli**):

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=gym_db
DB_USER=<username_postgresql_anda>
DB_PASSWORD=<password_postgresql_anda>
```

> **Penting:** `.env` sudah masuk `.gitignore` dan **tidak boleh diunggah ke GitHub**. Jangan pernah membagikan password database Anda. File `.env.example` sengaja dibiarkan kosong di repository ini; isi variabel di atas langsung pada `.env` lokal Anda.

### 5. Jalankan FastAPI

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Buka di browser:
- API root: http://127.0.0.1:8000/
- Cek koneksi database: http://127.0.0.1:8000/api/health/database
- **Swagger UI (dokumentasi interaktif):** http://127.0.0.1:8000/docs
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json

## Daftar Endpoint

Base URL: `http://127.0.0.1:8000`

| Method | Path | Keterangan |
|---|---|---|
| `GET` | `/` | Cek API berjalan |
| `GET` | `/api/health/database` | Cek koneksi PostgreSQL |
| `GET` | `/api/members` | Ambil semua member |
| `GET` | `/api/members/{member_id}` | Ambil satu member berdasarkan ID |
| `POST` | `/api/members` | Tambah member baru (`201`) |
| `PUT` | `/api/members/{member_id}` | Perbarui member (`200`, hanya field yang dikirim) |
| `DELETE` | `/api/members/{member_id}` | Hapus member (`200`) |
| `GET` | `/api/trainers` | Ambil semua trainer |
| `GET` | `/api/trainers/{trainer_id}` | Ambil satu trainer berdasarkan ID |
| `GET` | `/api/members/with-subscriptions` | Semua member + subscription + membership plan |
| `GET` | `/api/members/{member_id}/subscriptions` | Satu member + subscription + membership plan |

### Contoh Request & Response Singkat

**POST `/api/members`**
```json
{
  "full_name": "Eko Prasetyo",
  "email": "eko.p@email.com",
  "phone": "085688889999",
  "join_date": "2026-04-20",
  "trainer_id": 2
}
```
Response `201`:
```json
{
  "member_id": 5,
  "full_name": "Eko Prasetyo",
  "email": "eko.p@email.com",
  "phone": "085688889999",
  "join_date": "2026-04-20",
  "trainer_id": 2
}
```

**GET `/api/members/2/subscriptions`** — contoh potongan response `200`:
```json
{
  "member_id": 2,
  "full_name": "Budi Santoso",
  "email": "budi.s@email.com",
  "phone": "085633334444",
  "join_date": "2026-02-05",
  "trainer": null,
  "subscriptions": [
    {
      "subscription_id": 3,
      "member_id": 2,
      "plan_id": 2,
      "start_date": "2026-03-06",
      "end_date": "2026-06-06",
      "status": "Active",
      "plan": {
        "plan_id": 2,
        "plan_name": "Triwulan Hemat",
        "duration_months": 3,
        "price": 950000.0,
        "description": "Akses penuh alat gym + gratis 1x sesi konsultasi PT"
      }
    }
  ]
}
```

Kode status error: `404` (ID tidak ditemukan / `trainer_id` tidak ada), `409` (email duplikat atau member masih memiliki subscription/attendance saat dihapus), `422` (validasi input gagal).

Daftar contoh request/response lengkap untuk semua endpoint ada di [`POSTMAN_GUIDE.md`](POSTMAN_GUIDE.md).

## Cara Mengimpor Postman Collection

1. Buka **Postman** → klik **Import**.
2. Pilih file `Gym_Management_API.postman_collection.json` (atau drag-and-drop ke jendela Postman).
3. Pastikan variable `base_url` bernilai `http://127.0.0.1:8000` dan server FastAPI sedang berjalan.
4. Jalankan request per folder: **Health**, **A. CRUD Members**, **B. Trainers**, **C. Member + Subscription + Plan**.
5. Saat menguji `POST /api/members`, gunakan `email` yang belum terdaftar agar tidak mendapat `409`.

Alternatif tanpa Postman: buka http://127.0.0.1:8000/docs lalu klik **Try it out** pada setiap endpoint.

## Catatan Keamanan

- `.env`, `.venv/`, `__pycache__/`, dan file cache lain diabaikan oleh `.gitignore`.
- Tidak ada password, token, atau credential yang disimpan di source code; kredensial dibaca dari environment variable melalui `python-dotenv`.
- Pesan error koneksi database sengaja dibuat umum agar detail koneksi tidak bocor.
