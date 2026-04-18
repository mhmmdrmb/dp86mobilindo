import sqlite3

# koneksi ke database
conn = sqlite3.connect('mobil.db')

# cursor
c = conn.cursor()

# =========================
# TABEL MOBIL
# =========================
c.execute('''
CREATE TABLE IF NOT EXISTS mobil (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama_mobil TEXT,
    merk TEXT,
    harga INTEGER,
    tahun INTEGER,
    deskripsi TEXT,
    gambar TEXT
)
''')

# =========================
# TABEL ADMIN
# =========================
c.execute('''
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
''')

# =========================
# INSERT ADMIN DEFAULT
# =========================
# Cek dulu biar tidak double
c.execute("SELECT * FROM admin WHERE username = ?", ("admin",))
data = c.fetchone()

if not data:
    c.execute("INSERT INTO admin (username, password) VALUES (?, ?)", ("admin", "123"))

# simpan perubahan
conn.commit()

# tutup koneksi
conn.close()

print("Database berhasil dibuat + admin siap digunakan!")