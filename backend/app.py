import os
import sqlite3
from flask import Flask, request, jsonify, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-123")

WEBSEC_LAB       = os.environ.get("WEBSEC_LAB", "1") == "1"
DEV_INSECURE_SQL = os.environ.get("DEV_INSECURE_SQL", "1") == "1"
DEV_AUTH_BYPASS  = os.environ.get("DEV_AUTH_BYPASS", "1") == "1"

BASE_DIR     = Path(__file__).parent
DB_PATH      = BASE_DIR / "bakery.db"
FRONTEND_DIR = BASE_DIR.parent / "frontend"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    with open(BASE_DIR / "setup.sql", "r") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:path>")
def serve_file(path):
    safe = (FRONTEND_DIR / path).resolve()
    try:
        safe.relative_to(FRONTEND_DIR.resolve())
    except ValueError:
        return "Forbidden", 403
    return send_from_directory(FRONTEND_DIR, path)


@app.route("/api/health")
def health():
    return jsonify({
        "ok": True,
        "app": "Viva La Diva Bakery",
        "lab_mode": WEBSEC_LAB,
        "insecure_sql": DEV_INSECURE_SQL,
        "auth_bypass": DEV_AUTH_BYPASS
    })


@app.route("/api/register", methods=["POST"])
def api_register():
    data     = request.get_json()
    email    = data.get("email", "")
    password = data.get("password", "")
    name     = data.get("full_name", "")

    if not email or not password:
        return jsonify({"ok": False, "error": "Email and password required"}), 400

    pw_hash = generate_password_hash(password)
    try:
        conn = get_db()
        conn.execute(
            "INSERT INTO users (email, password_hash, full_name) VALUES (?, ?, ?)",
            (email, pw_hash, name)
        )
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "message": "Registered successfully"})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@app.route("/api/login", methods=["POST"])
def api_login():
    data     = request.get_json()
    email    = data.get("email", "")
    password = data.get("password", "")

    conn = get_db()
    cur  = conn.cursor()

    if DEV_INSECURE_SQL:
        sql = "SELECT * FROM users WHERE email = '" + email + "'"
        try:
            cur.execute(sql)
            row = cur.fetchone()
        except Exception as e:
            conn.close()
            return jsonify({"ok": False, "error": "DATABASE ERROR (SQLI LAB): " + str(e)}), 400
    else:
        cur.execute("SELECT * FROM users WHERE email = ?", (email,))
        row = cur.fetchone()

    conn.close()

    if not row:
        return jsonify({"ok": False, "error": "Invalid credentials"}), 401

    if DEV_AUTH_BYPASS:
        pw_ok = True
    else:
        pw_ok = check_password_hash(row["password_hash"], password)

    if not pw_ok:
        return jsonify({"ok": False, "error": "Invalid credentials"}), 401

    session["user_id"] = row["id"]
    session["email"]   = row["email"]
    session["role"]    = row["role"]
    return jsonify({"ok": True, "email": row["email"], "role": row["role"]})


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"ok": True})


@app.route("/api/me")
def api_me():
    if "user_id" not in session:
        return jsonify({"ok": False, "error": "Not logged in"}), 401
    return jsonify({"ok": True, "email": session["email"], "role": session["role"]})


@app.route("/api/products")
def api_products():
    search = request.args.get("search", "")
    conn   = get_db()
    cur    = conn.cursor()

    if DEV_INSECURE_SQL and search:
        sql = "SELECT * FROM products WHERE name LIKE '%" + search + "%'"
        try:
            cur.execute(sql)
            rows = [dict(r) for r in cur.fetchall()]
        except Exception as e:
            conn.close()
            return jsonify({
                "ok": False,
                "error": "DATABASE ERROR (SQLI LAB): " + str(e),
                "sql_fragment": sql
            }), 400
    else:
        cur.execute("SELECT * FROM products WHERE name LIKE ?", ("%" + search + "%",))
        rows = [dict(r) for r in cur.fetchall()]

    conn.close()
    return jsonify({"ok": True, "products": rows})


@app.route("/api/orders", methods=["POST"])
def api_create_order():
    if "user_id" not in session:
        return jsonify({"ok": False, "error": "Not logged in"}), 401

    data         = request.get_json()
    product_name = data.get("product_name", "")
    quantity     = data.get("quantity", 1)
    total        = data.get("total", 0)

    conn = get_db()
    conn.execute(
        "INSERT INTO orders (user_id, product_name, quantity, total) VALUES (?, ?, ?, ?)",
        (session["user_id"], product_name, quantity, total)
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "message": "Order created"})


@app.route("/api/orders", methods=["GET"])
def api_my_orders():
    if "user_id" not in session:
        return jsonify({"ok": False, "error": "Not logged in"}), 401

    conn = get_db()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE user_id = ?", (session["user_id"],))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify({"ok": True, "orders": rows})


@app.route("/api/orders/<int:oid>", methods=["GET"])
def api_order_by_id(oid):
    if "user_id" not in session:
        return jsonify({"ok": False, "error": "Not logged in"}), 401

    conn = get_db()
    cur  = conn.cursor()

    if WEBSEC_LAB:
        cur.execute("SELECT * FROM orders WHERE id = ?", (oid,))
    else:
        cur.execute("SELECT * FROM orders WHERE id = ? AND user_id = ?", (oid, session["user_id"]))

    row = cur.fetchone()
    conn.close()

    if not row:
        return jsonify({"ok": False, "error": "Order not found"}), 404
    return jsonify({"ok": True, "order": dict(row)})


@app.route("/api/admin/orders")
def api_admin_orders():
    if "user_id" not in session:
        return jsonify({"ok": False, "error": "Not logged in"}), 401

    if session.get("email") != "admin@vivaladiva.com":
        return jsonify({"ok": False, "error": "Admin access required"}), 403

    conn = get_db()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM orders")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify({"ok": True, "orders": rows})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)