# Catat Hutang (Python + Supabase)

1. Buat project di https://supabase.com, lalu jalankan `schema.sql` di SQL Editor.
2. Salin `.env.example` menjadi `.env`, isi `SUPABASE_URL` dan `SUPABASE_KEY` (Project Settings > API > anon public).
3. Install dan jalankan:
   ```
   pip install -r requirements.txt
   python app.py
   ```
4. Buka http://127.0.0.1:5000

Fitur: tambah hutang/piutang, total & saldo bersih, jatuh tempo (penanda terlambat), tandai lunas, hapus, filter status.
