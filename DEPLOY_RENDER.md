# Deploy ke Render

Panduan singkat ini dibuat khusus untuk project INFOVERSE.ID.

## Yang sudah disiapkan

Project ini sudah memiliki:

- `render.yaml`
- `requirements.txt`
- `wsgi.py`
- `.python-version`
- endpoint health check `/healthz`
- penyimpanan berita berbasis SQLite
- lokasi database Render di `/var/data/latest_news.db`

## Langkah deploy

1. Push project ke GitHub.
2. Buka Render Dashboard.
3. Pilih **New +** > **Blueprint**.
4. Connect repository project ini.
5. Review konfigurasi dari `render.yaml`.
6. Saat Render meminta secret, isi:
   - `INFOVERSE_ADMIN_PASSWORD`
7. Jalankan deploy.

## Konfigurasi yang dipakai

- Runtime: `Python`
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn --bind 0.0.0.0:$PORT wsgi:application`
- Health check: `/healthz`
- Disk mount path: `/var/data`
- SQLite path: `/var/data/latest_news.db`

## Setelah deploy berhasil

1. Buka domain Render Anda.
2. Pastikan halaman publik terbuka normal.
3. Buka:

```text
/admin/login
```

4. Login menggunakan password admin yang Anda set di Render.
5. Tambah satu berita uji.
6. Redeploy manual sekali dari dashboard Render.
7. Pastikan berita uji masih ada.

Jika berita masih ada setelah redeploy, berarti persistent disk dan database sudah bekerja dengan benar.

## Catatan

- Persistent disk di Render umumnya membutuhkan plan berbayar.
- Jika Anda ingin scaling multi-instance di masa depan, sebaiknya migrasikan berita dari SQLite ke database terkelola seperti Render Postgres.
