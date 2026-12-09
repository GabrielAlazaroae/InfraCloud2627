import hashlib, hmac, os, sqlite3
from datetime import datetime
from flask import Flask, request, jsonify, render_template, redirect, session, url_for

app = Flask(__name__)
# Secret key for the session cookie: from env, else random per start
# (random fallback means sessions are lost on restart / differ per worker).
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(32)
# DB_PATH (bv. een gedeeld Docker-volume) of, als die ontbreekt, login.db naast dit bestand
DB = os.environ.get("DB_PATH") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "login.db")


def db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS USER_PLAIN (username TEXT PRIMARY KEY, password TEXT)")
    con.execute("""CREATE TABLE IF NOT EXISTS USER_HASH (username TEXT PRIMARY KEY, salt BLOB,
        password_hash BLOB, account_created TEXT, last_login TEXT, num_logins INTEGER)""")
    return con


def hash_pw(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 100_000)


def now():
    return datetime.now().isoformat(timespec="seconds")


def res(msg, ok, code=None):
    return jsonify(message=msg, success=ok), code or (200 if ok else 401)


# ---- v1: INSECURE (plain text). The course version built the SQL with .format(),
# which is SQL-injectable; here we use ? placeholders, but passwords stay in plain text.
@app.post("/signup/v1")
def signup_v1():
    u, p = request.form.get("username"), request.form.get("password")
    if not u or not p:
        return res("username and password required", False, 400)
    with db() as con:
        try:
            con.execute("INSERT INTO USER_PLAIN (username, password) VALUES (?, ?)", (u, p))
        except sqlite3.IntegrityError:
            return res("user already exists", False, 409)
    return res("user created (plain text!)", True, 201)


@app.post("/login/v1")
def login_v1():
    u, p = request.form.get("username"), request.form.get("password")
    row = db().execute("SELECT 1 FROM USER_PLAIN WHERE username=? AND password=?", (u, p)).fetchone()
    return res("login success", True) if row else res("login failed", False)


# ---- v2: SECURE (salted PBKDF2 hash)
def create_user(con, u, p):
    """Insert a v2 user (salted hash). Returns False if the user exists."""
    salt = os.urandom(16)
    try:
        con.execute("INSERT INTO USER_HASH VALUES (?, ?, ?, ?, NULL, 0)", (u, salt, hash_pw(p, salt), now()))
    except sqlite3.IntegrityError:
        return False
    return True


@app.post("/signup/v2")
def signup_v2():
    u, p = request.form.get("username"), request.form.get("password")
    if not u or not p:
        return res("username and password required", False, 400)
    with db() as con:
        if not create_user(con, u, p):
            return res("user already exists", False, 409)
    return res("user created (salted hash)", True, 201)


def check(con, u, p):
    row = con.execute("SELECT salt, password_hash FROM USER_HASH WHERE username=?", (u,)).fetchone()
    return bool(row and p and hmac.compare_digest(row[1], hash_pw(p, row[0])))


def login_user(con, u, p):
    """Check credentials and record the login. Returns True on success."""
    if not check(con, u, p):
        return False
    con.execute("UPDATE USER_HASH SET last_login=?, num_logins=num_logins+1 WHERE username=?", (now(), u))
    return True


@app.post("/login/v2")
def login_v2():
    u, p = request.form.get("username"), request.form.get("password")
    with db() as con:
        if not login_user(con, u, p):
            return res("login failed", False)
    return res("login success", True)


def set_password(con, u, old, new):
    if not check(con, u, old):
        return False
    salt = os.urandom(16)
    con.execute("UPDATE USER_HASH SET salt=?, password_hash=? WHERE username=?", (salt, hash_pw(new, salt), u))
    return True


@app.post("/change_password")
def change_password():
    u, p, n = (request.form.get(k) for k in ("username", "password", "new_password"))
    if not n:
        return res("new_password required", False, 400)
    with db() as con:
        if not set_password(con, u, p, n):
            return res("wrong username or password", False)
    return res("password changed", True)


# ---- Browser pages (all use the secure v2 helpers)
@app.get("/")
def index():
    return redirect(url_for("login_page"))


@app.route("/signup", methods=["GET", "POST"])
def signup_page():
    if request.method == "GET":
        return render_template("signup.html")
    u, p, p2 = request.form.get("username", "").strip(), request.form.get("password", ""), request.form.get("password2", "")
    if not u or not p:
        return render_template("signup.html", error="Username and password are required."), 400
    if p != p2:
        return render_template("signup.html", error="Passwords do not match.", username=u), 400
    with db() as con:
        if not create_user(con, u, p):
            return render_template("signup.html", error=f"User '{u}' already exists.", username=u), 409
    return render_template("login.html", info="Account created, you can log in now.", username=u), 201


@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "GET":
        return render_template("login.html")
    u, p = request.form.get("username", "").strip(), request.form.get("password", "")
    with db() as con:
        if not login_user(con, u, p):
            return render_template("login.html", error="Wrong username or password.", username=u), 401
    session["user"] = u
    return redirect(url_for("welcome"))


@app.get("/welcome")
def welcome():
    u = session.get("user")
    row = u and db().execute(
        "SELECT username, account_created, last_login, num_logins FROM USER_HASH WHERE username=?", (u,)).fetchone()
    if not row:
        session.clear()
        return redirect(url_for("login_page"))
    return render_template("welcome.html", user=dict(zip(("username", "account_created", "last_login", "num_logins"), row)))


@app.route("/change_password_page", methods=["GET", "POST"])
def change_password_page():
    u = session.get("user")
    if not u:
        return redirect(url_for("login_page"))
    if request.method == "GET":
        return render_template("change_password.html")
    old, new = request.form.get("password", ""), request.form.get("new_password", "")
    if not new:
        return render_template("change_password.html", error="New password is required."), 400
    with db() as con:
        if not set_password(con, u, old, new):
            return render_template("change_password.html", error="Current password is wrong."), 401
    return render_template("change_password.html", info="Password changed.")


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))


@app.delete("/delete/all")
def delete_all():  # test helper only
    with db() as con:
        con.execute("DELETE FROM USER_PLAIN")
        con.execute("DELETE FROM USER_HASH")
    return res("all users deleted", True)


if __name__ == "__main__":
    # USE_TLS=0 -> plain HTTP (e.g. behind a Docker/CML reverse proxy); default is HTTPS ad-hoc cert.
    tls = os.environ.get("USE_TLS", "1") != "0"
    app.run(host="0.0.0.0", port=5555, ssl_context="adhoc" if tls else None)
