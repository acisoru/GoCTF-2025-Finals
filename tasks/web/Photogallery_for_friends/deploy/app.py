import os
import sqlite3
import uuid
import json
import threading
import time
from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory
from itsdangerous import URLSafeTimedSerializer
from werkzeug.utils import secure_filename


# ================= Flask App =================
app = Flask(__name__)
app.secret_key = "ksamfoKWIfakslmFIPJ(F#934j283jf8a9JFasdmalwifkS<)"
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def make_admin_cookie():
    """Сгенерировать куку как при реальном login()"""
    session_interface = SecureCookieSessionInterface()
    s = session_interface.get_signing_serializer(app)
    data = {"user_id": 1, "is_admin": True}  # как в login()
    return s.dumps(data)


# ================= Admin bot via Selenium =================
def admin_bot_selenium():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import NoAlertPresentException  # <-- вот это


    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.binary_location = "/usr/bin/chromium"

    driver = webdriver.Chrome(options=chrome_options)

    driver.get("http://127.0.0.1:5000/")  # обязательно сначала зайти на домен
    driver.add_cookie({"name": "session", "value": "eyJpc19hZG1pbiI6dHJ1ZSwidXNlcl9pZCI6MX0.aMIa0g.df7dYx9bOiG-7_Yq5v8neaI5s-A", "path": "/"})

    while True:
        driver.get("http://127.0.0.1:5000/gallery")
        # закрываем alert
        try:
            alert = driver.switch_to.alert
            print("[BOT] Closing alert:", alert.text)
            alert.dismiss()
        except NoAlertPresentException:
            pass
        print("[BOT] Accessed /gallery")
        time.sleep(30)


DB_FILE = "users.db"
METADATA_FILE = os.path.join(UPLOAD_FOLDER, "metadata.json")
if not os.path.exists(METADATA_FILE):
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump({}, f)

# ================= DB =================
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        """CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, username TEXT, password TEXT, is_admin INTEGER)"""
    )
    c.execute("SELECT id FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, is_admin) VALUES ('admin','fmdfklALSKMALKFmalksdmlWFNMALKSmlkaSMFLKAWFM;aslmf;AWMFL',1)")
    conn.commit()
    conn.close()

# ================= META =================
def save_meta(storage_name, orig_name):
    try:
        with open(METADATA_FILE, "r+", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except Exception:
                data = {}
            data[storage_name] = orig_name
            f.seek(0)
            json.dump(data, f, ensure_ascii=False)
            f.truncate()
    except FileNotFoundError:
        with open(METADATA_FILE, "w", encoding="utf-8") as f:
            json.dump({storage_name: orig_name}, f, ensure_ascii=False)

def load_meta():
    try:
        with open(METADATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

# ================= ROUTES =================
@app.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return redirect(url_for("gallery"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT id, is_admin FROM users WHERE username=? AND password=?", (username, password))
        row = c.fetchone()
        conn.close()
        if row:
            session["user_id"] = row[0]
            session["is_admin"] = bool(row[1])
            return redirect(url_for("gallery"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password, is_admin) VALUES (?, ?, 0)", (username, password))
        conn.commit()
        conn.close()
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/upload", methods=["GET", "POST"])
def upload():
    if "user_id" not in session:
        return redirect(url_for("login"))
    if request.method == "POST":
        file = request.files.get("file")
        if not file:
            return "No file"
        orig_filename = file.filename or ""
        if orig_filename.endswith(".png") or orig_filename.endswith(".jpg"):
            ext = "." + orig_filename.rsplit(".", 1)[-1]
            storage_name = secure_filename(str(uuid.uuid4()) + ext)
            path = os.path.join(UPLOAD_FOLDER, storage_name)
            file.save(path)
            save_meta(storage_name, orig_filename)
            return redirect(url_for("gallery"))
        else:
            return "Invalid file type"
    return render_template("upload.html")

@app.route("/gallery")
def gallery():
    meta = load_meta()
    items = list(meta.items())  # (storage_name, orig_name)
    return render_template("gallery.html", files=items)

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route("/admin/flag")
def flag():
    if session.get("is_admin"):
        return "GOCTF{1t_1s_g00d_t0_t4k3_s0m3_c00k13}"
    return "Admins only!"

# ================= MAIN =================
if __name__ == "__main__":
    init_db()
    threading.Thread(target=admin_bot_selenium, daemon=True).start()
    app.run(host="0.0.0.0", port=5000)
