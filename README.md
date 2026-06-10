# Web CSIRT 🛡️

Portal CSIRT berbasis Django untuk publikasi berita/advisori keamanan siber, profil CSIRT, layanan, panduan, file RFC 2350, public key, kontak, dan tombol pelaporan insiden ke helpdesk eksternal.

## Setup

1. Install Python 3.12+ dan MySQL/MariaDB.
2. Buat virtual environment dan install dependency:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. Salin `.env.example` menjadi `.env`, lalu isi konfigurasi database dan `HELPDESK_URL`.
4. Jalankan migration:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

5. Buka `http://127.0.0.1:8000/` untuk portal publik dan `http://127.0.0.1:8000/cms/` untuk CMS redaksi.

## Database

Default konfigurasi memakai MySQL/MariaDB agar selaras dengan `template_csirt.sql`.

Untuk prototipe lokal tanpa MySQL, set:

```powershell
$env:DATABASE_ENGINE="sqlite"
python manage.py migrate
```

## CMS Redaksi

CMS kustom tersedia di `http://127.0.0.1:8000/cms/`. Login menggunakan akun staf atau superuser Django.

Fitur yang tersedia:

- Dashboard ringkas status artikel
- Daftar, pencarian, filter, tambah, edit, dan hapus artikel
- Editor visual untuk format teks, tautan, daftar, serta gambar di tengah artikel
- Daftar, tambah, edit, dan hapus kategori

Panel Django admin tetap tersedia di `http://127.0.0.1:8000/admin/` untuk pengaturan teknis dan konten lain:

- Category
- Post
- Profile
- Service
- Guidance
- PublicFile
- PublicKey
- FooterContact
- ImageProperty

Artikel draft tidak tampil di portal publik. Artikel published otomatis mendapatkan `published_at` ketika disimpan.
