# Gym Management API — Panduan Pengujian Postman

**Base URL:** `http://127.0.0.1:8000`  
**Swagger UI:** `http://127.0.0.1:8000/docs`  
**OpenAPI JSON:** `http://127.0.0.1:8000/openapi.json`  
**Koleksi Postman siap import:** `Gym_Management_API.postman_collection.json`

> Cara menjalankan server (jika belum aktif):
> ```powershell
> cd <folder-proyek-gym-api>
> .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
> ```

## Daftar Endpoint

| No | Method | Path | Keterangan |
|----|--------|------|------------|
| 1 | `GET` | `/` | Cek API berjalan |
| 2 | `GET` | `/api/health/database` | Cek koneksi PostgreSQL |
| 3 | `GET` | `/api/members` | A. Ambil semua members |
| 4 | `GET` | `/api/members/{member_id}` | A. Ambil 1 member berdasarkan ID |
| 5 | `POST` | `/api/members` | A. Tambah member baru (`201`) |
| 6 | `PUT` | `/api/members/{member_id}` | A. Perbarui member (`200`) |
| 7 | `DELETE` | `/api/members/{member_id}` | A. Hapus member (`200`) |
| 8 | `GET` | `/api/trainers` | B. Ambil semua trainers |
| 9 | `GET` | `/api/trainers/{trainer_id}` | B. Ambil 1 trainer berdasarkan ID |
| 10 | `GET` | `/api/members/with-subscriptions` | C. Semua member + subscription + membership plan (`LEFT JOIN`) |
| 11 | `GET` | `/api/members/{member_id}/subscriptions` | C. 1 member + subscription + membership plan (`LEFT JOIN`) |

Kode status error yang digunakan: `404` (ID tidak ditemukan), `409` (email duplikat / relasi masih ada saat hapus), `422` (validasi input gagal).

---

## A. CRUD Members

### 1. GET `/api/members`
**Response `200`**
```json
[
  {
    "member_id": 1,
    "full_name": "Andi Wijaya",
    "email": "andi.w@email.com",
    "phone": "085611112222",
    "join_date": "2026-01-10",
    "trainer_id": 1
  },
  {
    "member_id": 2,
    "full_name": "Budi Santoso",
    "email": "budi.s@email.com",
    "phone": "085633334444",
    "join_date": "2026-02-05",
    "trainer_id": null
  }
]
```

### 2. GET `/api/members/1`
**Response `200`**
```json
{
  "member_id": 1,
  "full_name": "Andi Wijaya",
  "email": "andi.w@email.com",
  "phone": "085611112222",
  "join_date": "2026-01-10",
  "trainer_id": 1
}
```
Jika ID tidak ada (`GET /api/members/999`) → **404**
```json
{
  "detail": "Member dengan member_id 999 tidak ditemukan"
}
```

### 3. POST `/api/members`
Headers: `Content-Type: application/json`  
**Request Body** (email harus unik; `phone`, `join_date`, `trainer_id` opsional):
```json
{
  "full_name": "Eko Prasetyo",
  "email": "eko.p@email.com",
  "phone": "085688889999",
  "join_date": "2026-04-20",
  "trainer_id": 2
}
```
**Response `201 Created`**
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
> `member_id` ditentukan otomatis oleh sequence PostgreSQL, jadi angkanya bisa berbeda.  
> Jika `join_date` tidak dikirim, database mengisi `CURRENT_DATE`.  
> Jika `email` sudah dipakai → `409`: `{"detail": "Gagal menambahkan member: email sudah terdaftar atau data tidak valid"}`.  
> Jika `trainer_id` tidak ada di tabel trainers → `404`: `{"detail": "Trainer dengan trainer_id 999 tidak ditemukan"}`.  
> Jika email tidak valid / `full_name` kosong → `422 Unprocessable Entity` dari Pydantic.

### 4. PUT `/api/members/{member_id}`
Contoh: `PUT /api/members/5`  
**Request Body** (cukup kirim field yang ingin diubah):
```json
{
  "full_name": "Eko Prasetyo Jaya",
  "phone": "085700001111"
}
```
**Response `200`**
```json
{
  "member_id": 5,
  "full_name": "Eko Prasetyo Jaya",
  "email": "eko.p@email.com",
  "phone": "085700001111",
  "join_date": "2026-04-20",
  "trainer_id": 2
}
```

### 5. DELETE `/api/members/{member_id}`
Contoh: `DELETE /api/members/5`  
**Response `200`**
```json
{
  "message": "Member berhasil dihapus",
  "member_id": 5
}
```
> Member yang masih memiliki data di `subscriptions` atau `attendance` tidak dapat dihapus → `409`:
> `{"detail": "Gagal menghapus member: member masih memiliki subscription atau attendance"}`.

---

## B. Trainers

### 6. GET `/api/trainers`
**Response `200`**
```json
[
  {
    "trainer_id": 1,
    "full_name": "Rizky Pratama",
    "specialty": "Bodybuilding & Hypertrophy",
    "phone": "081234567890",
    "hire_date": "2024-01-15"
  },
  {
    "trainer_id": 2,
    "full_name": "Sinta Maharani",
    "specialty": "Weight Loss & Cardio",
    "phone": "081298765432",
    "hire_date": "2024-06-01"
  },
  {
    "trainer_id": 3,
    "full_name": "Dimas Anggara",
    "specialty": "Powerlifting & Strength",
    "phone": "081311223344",
    "hire_date": "2025-02-10"
  }
]
```

### 7. GET `/api/trainers/1`
**Response `200`**
```json
{
  "trainer_id": 1,
  "full_name": "Rizky Pratama",
  "specialty": "Bodybuilding & Hypertrophy",
  "phone": "081234567890",
  "hire_date": "2024-01-15"
}
```
Jika ID tidak ada → **404** `{"detail": "Trainer dengan trainer_id 999 tidak ditemukan"}`.

---

## C. Member + Subscription + Membership Plan

Kedua endpoint ini menggunakan `LEFT JOIN`:
`members → trainers`, `members → subscriptions → membership_plans`.  
Member tanpa subscription tetap muncul dengan `"subscriptions": []`.

### 8. GET `/api/members/with-subscriptions`
**Response `200`** (contoh potongan)
```json
[
  {
    "member_id": 1,
    "full_name": "Andi Wijaya",
    "email": "andi.w@email.com",
    "phone": "085611112222",
    "join_date": "2026-01-10",
    "trainer": {
      "trainer_id": 1,
      "full_name": "Rizky Pratama",
      "specialty": "Bodybuilding & Hypertrophy",
      "phone": "081234567890",
      "hire_date": "2024-01-15"
    },
    "subscriptions": [
      {
        "subscription_id": 1,
        "member_id": 1,
        "plan_id": 3,
        "start_date": "2026-01-10",
        "end_date": "2027-01-10",
        "status": "Active",
        "plan": {
          "plan_id": 3,
          "plan_name": "Tahunan VIP",
          "duration_months": 12,
          "price": 3200000.0,
          "description": "Akses penuh 24 jam + loker pribadi + handuk"
        }
      }
    ]
  }
]
```

### 9. GET `/api/members/2/subscriptions`
**Response `200`** (member dengan 2 subscription, contoh lengkap sesuai data saat pengujian)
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
      "subscription_id": 2,
      "member_id": 2,
      "plan_id": 1,
      "start_date": "2026-02-05",
      "end_date": "2026-03-05",
      "status": "Expired",
      "plan": {
        "plan_id": 1,
        "plan_name": "Bulanan Reguler",
        "duration_months": 1,
        "price": 350000.0,
        "description": "Akses penuh alat gym selama 1 bulan"
      }
    },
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
Jika ID tidak ada → **404** `{"detail": "Member dengan member_id 999 tidak ditemukan"}`.

---

## Cara Import ke Postman
1. Buka Postman → **Import** → pilih file `Gym_Management_API.postman_collection.json` di folder proyek `gym-api`.
2. Variable `base_url` sudah diset ke `http://127.0.0.1:8000`.
3. Jalankan request satu per satu. Untuk menguji `POST`, ubah nilai `email` agar belum terdaftar di database.
