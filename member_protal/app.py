import os
import sqlite3
from datetime import datetime
from functools import wraps
from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "portal.db")
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    db = sqlite3.connect(DATABASE)
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            full_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    db.commit()
    db.close()
    
@app.before_request
def load_current_user():
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        db = get_db()
        g.user = db.execute(
            "SELECT id, username, email, full_name, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        
        
@app.route("/")
def index():
    if g.user:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("dashboard"))
    
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        full_name = request.form.get("full_name", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        
        if not username or not email or not full_name or not password:
            flash("所有欄位皆必填，請完整填寫。", "error")
            return render_template("register.html")
        
        if len(username) <3 or len(username) >20:
            flash("帳號長度需介於 3 至 20 個字元之間。", "error")
            return render_template("register.html")
        
        if "@" not in email or "." not in email.split("@")[-1]:
            flash("請輸入有效電子郵件格式。", "error")
            return render_template("register.html")
        
        if len(password) < 6:
            flash("密碼長度至少需要 6 個字元。", "error")
            return render_template("register.html")
        
        if password != confirm_password:
            flash("兩次輸入的密碼不一致", "error")
            return render_template("register.html")
        
        db = get_db()
        existing = db.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?",
            (username, email),
        ).fetchone()
        
        if existing is not None:
            flash("此帳號或電子郵件已被註冊，請改用其他資料。", "error")
            return render_template("register.html")
        
        password_hash = generate_password_hash(password)
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        db.execute(
            """
            INSERT INTO users (username, email, full_name, password_hash, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (username, email, full_name, password_hash, created_at),
        )        
        db.commit()
        
        flash("註冊成功！請使用您的帳號與密碼登入。", "success")
        return redirect(url_for("login"))
    
    return render_template("register.html")


@app.route("/login", methods = ["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("dashboard"))
    
    if request.method == "POST":
        account = request.form.get("account", "").strip()
        password = request.form.get("password", "")
        
        if not account or not password:
            flash("請輸入帳號(或 Email) 與密碼。", "error")
            return render_template("login.html")
        
        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ? OR email = ?",
            (account, account.lower()),
        ).fetchone()
        
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("帳號或密碼錯誤，請重新確認。", "error")
            return render_template("login.html")
        
        session.clear()
        session["user_id"] = user["id"]
        flash(f"歡迎回來，{user['full_name']}!", "success")
        return redirect(url_for("dashboard"))
    
    return render_template("login.html")

def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(**kwargs):
        if "user_id" not in session:
            flash("請先登入會員帳號以存取此頁面。", "warning")
            return redirect(url_for("login"))
        return view_func(**kwargs)

    return wrapped_view


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", user=g.user)

@app.route("/logout")
def logout():
    session.clear()
    flash("您已成功登出。", "info")
    return redirect(url_for("login"))
    

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)