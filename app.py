import os
import sqlite3
from flask import Flask, render_template, request, redirect, session, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "secret_key"

# --- KONFIGURASI UPLOAD ---
UPLOAD_FOLDER = 'static/img/'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# --- DATABASE HELPER ---
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- FRONTEND ROUTE ---
@app.route("/")
def home():
    conn = get_db()
    produk = conn.execute("SELECT * FROM produk").fetchall()
    galeri = conn.execute("SELECT * FROM galeri").fetchall()
    partners = conn.execute("SELECT * FROM partners").fetchall()
    artikel = conn.execute("SELECT * FROM artikel ORDER BY id DESC").fetchall()
    event = conn.execute("SELECT * FROM event ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("home.html", produk=produk, galeri=galeri, partners=partners, artikel=artikel, event=event)

# --- AUTHENTICATION ---
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = get_db()
        admin = conn.execute("SELECT * FROM admin WHERE username=? AND password=?", (username, password)).fetchone()
        conn.close()
        if admin:
            session["admin"] = admin["username"]
            return redirect(url_for("admin_dashboard"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# --- ADMIN DASHBOARD ---
@app.route("/admin")
def admin_dashboard():
    if "admin" not in session: return redirect(url_for("login"))
    conn = get_db()
    produk = conn.execute("SELECT * FROM produk").fetchall()
    galeri = conn.execute("SELECT * FROM galeri").fetchall()
    partners = conn.execute("SELECT * FROM partners").fetchall()
    artikel = conn.execute("SELECT * FROM artikel ORDER BY id DESC").fetchall()
    event = conn.execute("SELECT * FROM event ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("admin.html", produk=produk, galeri=galeri, partners=partners, artikel=artikel, event=event)

# --- CRUD PRODUK ---
@app.route("/admin/produk", methods=["POST"])
def admin_produk():
    if "admin" not in session: return redirect(url_for("login"))
    nama = request.form["nama"]; deskripsi = request.form["deskripsi"]; harga = request.form["harga"]
    file = request.files.get('gambar')
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        conn = get_db()
        conn.execute("INSERT INTO produk (nama, deskripsi, harga, gambar) VALUES (?, ?, ?, ?)", (nama, deskripsi, harga, filename))
        conn.commit(); conn.close()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/edit_produk/<int:id>", methods=["GET", "POST"])
def edit_produk(id):
    if "admin" not in session: return redirect(url_for("login"))
    conn = get_db()
    if request.method == "POST":
        nama = request.form["nama"]; deskripsi = request.form["deskripsi"]; harga = request.form["harga"]
        file = request.files.get('gambar')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            conn.execute("UPDATE produk SET nama=?, deskripsi=?, harga=?, gambar=? WHERE id=?", (nama, deskripsi, harga, filename, id))
        else:
            conn.execute("UPDATE produk SET nama=?, deskripsi=?, harga=? WHERE id=?", (nama, deskripsi, harga, id))
        conn.commit(); conn.close()
        return redirect(url_for("admin_dashboard"))
    data = conn.execute("SELECT * FROM produk WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("edit_form.html", type="produk", data=data)

@app.route("/admin/hapus_produk/<int:id>")
def hapus_produk(id):
    if "admin" not in session: return redirect(url_for("login"))
    conn = get_db(); conn.execute("DELETE FROM produk WHERE id = ?", (id,)); conn.commit(); conn.close()
    return redirect(url_for("admin_dashboard"))

# --- CRUD GALERI ---
@app.route("/admin/galeri", methods=["POST"])
def admin_galeri():
    if "admin" not in session: return redirect(url_for("login"))
    judul = request.form["judul"]
    file = request.files.get('gambar')
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        conn = get_db()
        conn.execute("INSERT INTO galeri (judul, gambar) VALUES (?, ?)", (judul, filename))
        conn.commit(); conn.close()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/edit_galeri/<int:id>", methods=["GET", "POST"])
def edit_galeri(id):
    if "admin" not in session: return redirect(url_for("login"))
    conn = get_db()
    if request.method == "POST":
        judul = request.form["judul"]
        file = request.files.get('gambar')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            conn.execute("UPDATE galeri SET judul=?, gambar=? WHERE id=?", (judul, filename, id))
        else:
            conn.execute("UPDATE galeri SET judul=? WHERE id=?", (judul, id))
        conn.commit(); conn.close()
        return redirect(url_for("admin_dashboard"))
    data = conn.execute("SELECT * FROM galeri WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("edit_form.html", type="galeri", data=data)

@app.route("/admin/hapus_galeri/<int:id>")
def hapus_galeri(id):
    if "admin" not in session: return redirect(url_for("login"))
    conn = get_db(); conn.execute("DELETE FROM galeri WHERE id = ?", (id,)); conn.commit(); conn.close()
    return redirect(url_for("admin_dashboard"))

# --- CRUD PARTNERS ---
@app.route("/admin/partners", methods=["POST"])
def admin_partners():
    if "admin" not in session: return redirect(url_for("login"))
    nama = request.form["nama_partner"]
    file = request.files.get('logo_partner')
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        conn = get_db()
        conn.execute("INSERT INTO partners (nama, logo) VALUES (?, ?)", (nama, filename))
        conn.commit(); conn.close()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/edit_partner/<int:id>", methods=["GET", "POST"])
def edit_partner(id):
    if "admin" not in session: return redirect(url_for("login"))
    conn = get_db()
    if request.method == "POST":
        nama = request.form["nama_partner"]
        file = request.files.get('logo_partner')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            conn.execute("UPDATE partners SET nama=?, logo=? WHERE id=?", (nama, filename, id))
        else:
            conn.execute("UPDATE partners SET nama=? WHERE id=?", (nama, id))
        conn.commit(); conn.close()
        return redirect(url_for("admin_dashboard"))
    data = conn.execute("SELECT * FROM partners WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("edit_form.html", type="partners", data=data)

@app.route("/admin/hapus_partner/<int:id>")
def hapus_partner(id):
    if "admin" not in session: return redirect(url_for("login"))
    conn = get_db(); conn.execute("DELETE FROM partners WHERE id = ?", (id,)); conn.commit(); conn.close()
    return redirect(url_for("admin_dashboard"))

# --- CRUD ARTIKEL ---
@app.route("/admin/artikel", methods=["POST"])
def admin_artikel():
    if "admin" not in session: return redirect(url_for("login"))
    judul = request.form["judul"]; isi = request.form["isi"]; tanggal = request.form["tanggal"]
    link = request.form.get("link") 
    file = request.files.get('gambar_artikel')
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        conn = get_db()
        conn.execute("INSERT INTO artikel (judul, isi, tanggal, gambar, link) VALUES (?, ?, ?, ?, ?)", (judul, isi, tanggal, filename, link))
        conn.commit(); conn.close()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/edit_artikel/<int:id>", methods=["GET", "POST"])
def edit_artikel(id):
    if "admin" not in session: return redirect(url_for("login"))
    conn = get_db()
    if request.method == "POST":
        judul = request.form["judul"]; isi = request.form["isi"]; tanggal = request.form["tanggal"]; link = request.form.get("link")
        file = request.files.get('gambar_artikel')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            conn.execute("UPDATE artikel SET judul=?, isi=?, tanggal=?, gambar=?, link=? WHERE id=?", (judul, isi, tanggal, filename, link, id))
        else:
            conn.execute("UPDATE artikel SET judul=?, isi=?, tanggal=?, link=? WHERE id=?", (judul, isi, tanggal, link, id))
        conn.commit(); conn.close()
        return redirect(url_for("admin_dashboard"))
    data = conn.execute("SELECT * FROM artikel WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("edit_form.html", type="artikel", data=data)

@app.route("/admin/hapus_artikel/<int:id>")
def hapus_artikel(id):
    if "admin" not in session: return redirect(url_for("login"))
    conn = get_db(); conn.execute("DELETE FROM artikel WHERE id = ?", (id,)); conn.commit(); conn.close()
    return redirect(url_for("admin_dashboard"))

# --- CRUD EVENT ---
@app.route("/admin/event", methods=["POST"])
def admin_event():
    if "admin" not in session: return redirect(url_for("login"))
    nama = request.form["nama"]; deskripsi = request.form["deskripsi"]; tanggal = request.form["tanggal"]
    file = request.files.get('gambar_event')
    filename = ""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    conn = get_db()
    conn.execute("INSERT INTO event (nama, deskripsi, tanggal, gambar) VALUES (?, ?, ?, ?)", (nama, deskripsi, tanggal, filename))
    conn.commit(); conn.close()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/edit_event/<int:id>", methods=["GET", "POST"])
def edit_event(id):
    if "admin" not in session: return redirect(url_for("login"))
    conn = get_db()
    if request.method == "POST":
        nama = request.form["nama"]; deskripsi = request.form["deskripsi"]; tanggal = request.form["tanggal"]
        file = request.files.get('gambar_event')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            conn.execute("UPDATE event SET nama=?, deskripsi=?, tanggal=?, gambar=? WHERE id=?", (nama, deskripsi, tanggal, filename, id))
        else:
            conn.execute("UPDATE event SET nama=?, deskripsi=?, tanggal=? WHERE id=?", (nama, deskripsi, tanggal, id))
        conn.commit(); conn.close()
        return redirect(url_for("admin_dashboard"))
    data = conn.execute("SELECT * FROM event WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("edit_form.html", type="event", data=data)

@app.route("/admin/hapus_event/<int:id>")
def hapus_event(id):
    if "admin" not in session: return redirect(url_for("login"))
    conn = get_db(); conn.execute("DELETE FROM event WHERE id = ?", (id,)); conn.commit(); conn.close()
    return redirect(url_for("admin_dashboard"))

if __name__ == "__main__":
    app.run(debug=True)