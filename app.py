import os
import json
from datetime import datetime

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
)


# =========================================================
# APP CONFIG
# =========================================================

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "change-this-secret-key"
)

ADMIN_PASSWORD = os.environ.get(
    "ADMIN_PASSWORD",
    "a1390z1397"
)

DATABASE_URL = os.environ.get("DATABASE_URL")


# =========================================================
# QUESTIONS
# =========================================================

QUESTIONS = [
    {
        "id": "mood",
        "title": "اول از همه... امروز چه حسی داری؟",
        "type": "choice",
        "options": [
            "خیلی خوب ✨",
            "خوب 😊",
            "معمولی 🙂",
            "یه کم خسته‌ام 🌙",
            "یه حس دیگه"
        ]
    },
    {
        "id": "favorite",
        "title": "اگه فقط یکی رو انتخاب کنی، کدومو بیشتر دوست داری؟",
        "type": "choice",
        "options": [
            "فیلم و سریال 🎬",
            "موسیقی 🎧",
            "بیرون رفتن 🚲",
            "حرف زدن و خندیدن 💬",
            "یه چیز دیگه"
        ]
    },
    {
        "id": "memory",
        "title": "یکی از خاطره‌های قشنگی که یادت میاد رو بنویس.",
        "type": "textarea",
        "placeholder": "هر چیزی که دوست داری..."
    },
    {
        "id": "message",
        "title": "اگه قرار بود یه پیام کوتاه برای خودت بنویسی، چی می‌نوشتی؟",
        "type": "textarea",
        "placeholder": "چند کلمه از خودت برای خودت..."
    }
]


# =========================================================
# DATABASE
# =========================================================

def get_db():
    """
    Connect to PostgreSQL.
    DATABASE_URL must be configured in Render.
    """

    if not DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL is not set. "
            "Please add DATABASE_URL to Render Environment Variables."
        )

    import psycopg
    from psycopg.rows import dict_row

    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row
    )


def init_db():
    """
    Create the responses table if it doesn't exist.
    """

    conn = get_db()

    try:
        with conn.cursor() as cur:

            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS responses (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    answers TEXT NOT NULL,
                    created_at TIMESTAMP NOT NULL
                )
                """
            )

        conn.commit()

    finally:
        conn.close()


# =========================================================
# INITIALIZE DATABASE
# =========================================================
#
# IMPORTANT:
# Gunicorn imports this file as a module.
# Therefore init_db() must run outside __main__.
#

try:
    init_db()
    print("========================================")
    print("Database initialized successfully.")
    print("========================================")

except Exception as error:
    print("========================================")
    print("Database initialization failed:")
    print(error)
    print("========================================")


# =========================================================
# HOME
# =========================================================

@app.route("/")
def index():

    return render_template(
        "index.html",
        questions=QUESTIONS
    )


# =========================================================
# SUBMIT RESPONSE
# =========================================================

@app.post("/submit")
def submit():

    name = request.form.get(
        "name",
        ""
    ).strip()

    if not name:
        return redirect(
            url_for("index")
        )

    answers = {}

    for question in QUESTIONS:

        question_id = question["id"]

        answers[question_id] = request.form.get(
            question_id,
            ""
        ).strip()

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO responses (
                    name,
                    answers,
                    created_at
                )
                VALUES (%s, %s, %s)
                """,
                (
                    name,
                    json.dumps(
                        answers,
                        ensure_ascii=False
                    ),
                    datetime.now()
                )
            )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

    return redirect(
        url_for("thanks")
    )


# =========================================================
# THANK YOU
# =========================================================

@app.route("/thanks")
def thanks():

    return render_template(
        "thanks.html"
    )


# =========================================================
# ADMIN
# =========================================================

@app.route("/admin")
def admin():

    # User is not logged in
    if not session.get("admin"):

        return render_template(
            "login.html"
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    name,
                    answers,
                    created_at
                FROM responses
                ORDER BY id DESC
                """
            )

            rows = cur.fetchall()

    finally:
        conn.close()

    responses = []

    for row in rows:

        try:

            answers = json.loads(
                row["answers"]
            )

        except (
            json.JSONDecodeError,
            TypeError
        ):

            answers = {}

        responses.append(
            {
                "id": row["id"],
                "name": row["name"],
                "answers": answers,
                "created_at": row["created_at"]
            }
        )

    return render_template(
        "admin.html",
        responses=responses
    )


# =========================================================
# ADMIN LOGIN
# =========================================================

@app.post("/admin/login")
def admin_login():

    password = request.form.get(
        "password",
        ""
    )

    if password == ADMIN_PASSWORD:

        session["admin"] = True

        return redirect(
            url_for("admin")
        )

    return render_template(
        "login.html",
        error="رمز ورود اشتباهه ❌"
    )


# =========================================================
# ADMIN LOGOUT
# =========================================================

@app.post("/admin/logout")
def admin_logout():

    session.clear()

    return redirect(
        url_for("admin")
    )


# =========================================================
# DELETE RESPONSE
# =========================================================

@app.post("/admin/delete/<int:response_id>")
def delete_response(response_id):

    if not session.get("admin"):

        return redirect(
            url_for("admin")
        )

    conn = get_db()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                DELETE FROM responses
                WHERE id = %s
                """,
                (response_id,)
            )

        conn.commit()

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()

    return redirect(
        url_for("admin")
    )


# =========================================================
# HEALTH CHECK
# =========================================================

@app.route("/health")
def health():

    try:

        conn = get_db()

        try:

            with conn.cursor() as cur:

                cur.execute(
                    "SELECT 1"
                )

                result = cur.fetchone()

        finally:

            conn.close()

        return {
            "status": "ok",
            "database": "connected",
            "test": result
        }, 200

    except Exception as error:

        return {
            "status": "error",
            "database": "unavailable",
            "message": str(error)
        }, 500


# =========================================================
# LOCAL SERVER
# =========================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(
            os.environ.get(
                "PORT",
                10000
            )
        ),
        debug=False
    )
