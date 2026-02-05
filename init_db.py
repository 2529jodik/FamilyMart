import sqlite3

def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    # ================= ADMIN =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    # Admin default: admin / admin123
    cur.execute("INSERT OR IGNORE INTO admin (username, password) VALUES (?, ?)", ("admin", "admin123"))

    # ================= PRODUK =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS produk (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT,
        deskripsi TEXT,
        harga INTEGER,
        gambar TEXT
    )
    """)

    # ================= GALERI =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS galeri (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        judul TEXT,
        gambar TEXT
    )
    """)

    # ================= PARTNERS =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS partners (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT,
        logo TEXT
    )
    """)

    # ================= ARTIKEL =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS artikel (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        judul TEXT,
        isi TEXT,
        tanggal TEXT,
        gambar TEXT,
        link TEXT
    )
    """)

    # ================= EVENT & PROMO =================
    cur.execute("""
    CREATE TABLE IF NOT EXISTS event (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT,
        deskripsi TEXT,
        tanggal TEXT,
        gambar TEXT
    )
    """)

    # ================= PESAN (HUBUNGI KAMI) =================
    # Tabel ini krusial buat nampung kiriman dari form kontak user
    cur.execute("""
    CREATE TABLE IF NOT EXISTS pesan (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT,
        email TEXT,
        subjek TEXT,
        pesan TEXT,
        tanggal TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()
    print("Database & Tabel Berhasil Diperbarui!")
    print("- Admin: admin/admin123")
    print("- Artikel: Mendukung Link URL")
    print("- Event: Mendukung Gambar & Deskripsi")
    print("- Pesan: Tabel Hubungi Kami Siap Digunakan")

if __name__ == "__main__":
    init_db()