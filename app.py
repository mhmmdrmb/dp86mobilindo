from flask import Flask, render_template, request, redirect, session
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "rahasia"

# =========================
# FORMAT RUPIAH
# =========================
def rupiah(angka):
    return "Rp {:,}".format(angka).replace(",", ".")

app.jinja_env.filters['rupiah'] = rupiah

# =========================
# KONFIGURASI UPLOAD
# =========================
UPLOAD_FOLDER = 'static/images'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# =========================
# AMBIL DATA MOBIL
# =========================
def get_mobil():
    conn = sqlite3.connect('mobil.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("SELECT * FROM mobil")
    data = c.fetchall()

    conn.close()
    return data

# =========================
# HALAMAN UTAMA
# =========================
@app.route("/")
def home():
    mobil = get_mobil()
    return render_template("index.html", data=mobil)

# =========================
# LOGIN ADMIN
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect('mobil.db')
        c = conn.cursor()

        c.execute("SELECT * FROM admin WHERE username=? AND password=?", (username, password))
        user = c.fetchone()

        conn.close()

        if user:
            session["login"] = True
            return redirect("/")
        else:
            error = "Username atau password salah!"

    return render_template("login.html", error=error)

# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.pop("login", None)
    return redirect("/")

# =========================
# TAMBAH MOBIL (UPLOAD GAMBAR)
# =========================
@app.route("/tambah", methods=["GET", "POST"])
def tambah():
    if not session.get("login"):
        return redirect("/login")

    if request.method == "POST":
        nama = request.form["nama"]
        merk = request.form["merk"]
        harga = request.form["harga"]
        tahun = request.form["tahun"]
        deskripsi = request.form["deskripsi"]

        file = request.files["gambar"]

        filename = ""
        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        conn = sqlite3.connect('mobil.db')
        c = conn.cursor()

        c.execute("""
            INSERT INTO mobil (nama_mobil, merk, harga, tahun, deskripsi, gambar)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (nama, merk, harga, tahun, deskripsi, filename))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("tambah.html")

# =========================
# EDIT MOBIL
# =========================
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if not session.get("login"):
        return redirect("/login")

    conn = sqlite3.connect('mobil.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    if request.method == "POST":
        nama = request.form["nama"]
        merk = request.form["merk"]
        harga = request.form["harga"]
        tahun = request.form["tahun"]
        deskripsi = request.form["deskripsi"]

        c.execute("""
            UPDATE mobil 
            SET nama_mobil=?, merk=?, harga=?, tahun=?, deskripsi=? 
            WHERE id=?
        """, (nama, merk, harga, tahun, deskripsi, id))

        conn.commit()
        conn.close()

        return redirect("/")

    c.execute("SELECT * FROM mobil WHERE id=?", (id,))
    data = c.fetchone()
    conn.close()

    return render_template("edit.html", m=data)

# =========================
# HAPUS MOBIL
# =========================
@app.route("/hapus/<int:id>")
def hapus(id):
    if not session.get("login"):
        return redirect("/login")

    conn = sqlite3.connect('mobil.db')
    c = conn.cursor()

    c.execute("DELETE FROM mobil WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/")

# =========================
# DETAIL MOBIL + SIMULASI
# =========================
@app.route("/detail/<int:id>", methods=["GET", "POST"])
def detail(id):
    conn = sqlite3.connect('mobil.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("SELECT * FROM mobil WHERE id=?", (id,))
    mobil = c.fetchone()

    hasil = None

    if request.method == "POST":
        dp_persen = int(request.form["dp"])
        tenor = int(request.form["tenor"])

        harga = mobil["harga"]

        dp = harga * dp_persen / 100
        sisa = harga - dp

        # =========================
        # BUNGA BERDASARKAN TENOR
        # =========================
        if tenor == 12:
            bunga_rate = 0.05
        elif tenor == 24:
            bunga_rate = 0.06
        elif tenor == 36:
            bunga_rate = 0.07
        elif tenor == 48:
            bunga_rate = 0.08
        else:
            bunga_rate = 0.09

        bunga = sisa * bunga_rate * (tenor / 12)
        total = sisa + bunga
        cicilan = total / tenor

        hasil = {
            "dp": int(dp),
            "sisa": int(sisa),
            "bunga": int(bunga),
            "total": int(total),
            "cicilan": int(cicilan)
        }

    conn.close()

    return render_template("detail.html", m=mobil, hasil=hasil)

# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    app.run(debug=True)