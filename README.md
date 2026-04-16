# INFOVERSE.ID

Aplikasi Flask untuk menampilkan publikasi terbaru, membangun kredibilitas, dan membantu calon klien merancang campaign media sesuai budget.

## Menjalankan local

1. Buat virtual environment.
2. Install dependency:

```powershell
pip install -r requirements.txt
```

3. Salin `.env.example` menjadi `.env` lalu isi nilai yang dibutuhkan.
4. Jalankan aplikasi:

```powershell
python app.py
```

## Environment variables

- `INFOVERSE_SECRET_KEY`: secret key Flask untuk session admin.
- `INFOVERSE_ADMIN_PASSWORD`: password login admin.
- `INFOVERSE_SECURE_COOKIE`: gunakan `1` di production HTTPS.
- `INFOVERSE_DATABASE_PATH`: lokasi file SQLite untuk berita terbaru.
- `FLASK_DEBUG`: gunakan `1` hanya untuk development.
- `PORT`: port aplikasi, biasanya diisi otomatis oleh platform hosting.

## Deploy

Project ini sudah disiapkan dengan:

- `requirements.txt`
- `wsgi.py`
- `Procfile`
- `render.yaml`
- `.python-version`

Command production umumnya:

```bash
gunicorn --bind 0.0.0.0:$PORT wsgi:application
```

## Deploy ke Render

Deploy yang paling aman untuk project ini adalah menggunakan Web Service Render dengan persistent disk.

Konfigurasi Render sudah disiapkan di `render.yaml` dengan:

- runtime Python
- start command Gunicorn
- health check `/healthz`
- persistent disk di `/var/data`
- database berita SQLite di `/var/data/latest_news.db`

Karena Render secara default memakai filesystem sementara, persistent disk diperlukan agar berita yang diinput admin tetap bertahan setelah restart dan redeploy.

### Langkah deploy di Render

1. Push project ini ke GitHub.
2. Login ke Render lalu pilih **New +** > **Blueprint** atau **Web Service**.
3. Hubungkan repository GitHub Anda.
4. Jika memakai Blueprint, Render akan membaca `render.yaml` otomatis.
5. Saat diminta, isi environment variable rahasia:
   - `INFOVERSE_ADMIN_PASSWORD`
6. Pastikan service memakai:
   - build command: `pip install -r requirements.txt`
   - start command: `gunicorn --bind 0.0.0.0:$PORT wsgi:application`
   - health check path: `/healthz`
7. Pastikan persistent disk aktif di mount path `/var/data`.
8. Deploy service.
9. Setelah live, buka `/admin/login` lalu login dengan password admin yang Anda set.

### Checklist sebelum klik deploy

- Repo sudah ter-push ke GitHub
- `INFOVERSE_ADMIN_PASSWORD` sudah disiapkan
- `INFOVERSE_SECRET_KEY` tidak di-hardcode manual
- Persistent disk aktif
- Plan Render mendukung persistent disk

## Catatan penting

Berita terbaru sekarang disimpan di SQLite. File default local ada di `data/latest_news.db`, sedangkan untuk Render diarahkan ke `/var/data/latest_news.db`.

File `data/latest_news.json` masih dipertahankan sebagai seed awal/migrasi pertama. Setelah database SQLite dibuat, aplikasi akan membaca berita dari database tersebut.

Persistent disk Render hanya tersedia untuk layanan berbayar. Jika Anda ingin tetap memakai plan tanpa disk, solusi yang lebih aman adalah memindahkan berita ke database terkelola seperti Render Postgres.
