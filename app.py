import hmac
import json
import os
import sqlite3
from functools import wraps
from datetime import date
from pathlib import Path

from flask import Flask, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("INFOVERSE_SECRET_KEY", "infoverse-dev")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("INFOVERSE_SECURE_COOKIE", "0") == "1"


# Static catalog for the media ordering platform.
WHATSAPP_NUMBER = "6281370265736"
CATEGORY_ORDER = [
    "Tier 1",
    "Tier 2",
    "Tier 3",
    "Tier 4",
    "Social A",
    "Social B",
]
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
NEWS_DATA_FILE = DATA_DIR / "latest_news.json"
NEWS_DB_FILE = Path(
    os.environ.get("INFOVERSE_DATABASE_PATH", str(DATA_DIR / "latest_news.db"))
)
ADMIN_PASSWORD = os.environ.get("INFOVERSE_ADMIN_PASSWORD", "infoverse123")
ADMIN_SESSION_KEY = "infoverse_admin_authenticated"

MEDIA_ITEMS = [
    {"id": 1, "name": "Republika", "category": "Tier 1", "price": 1800000},
    {"id": 2, "name": "BeritaSatu", "category": "Tier 1", "price": 1800000},
    {"id": 3, "name": "Media Indonesia", "category": "Tier 1", "price": 1800000},
    {"id": 4, "name": "SINDOnews", "category": "Tier 1", "price": 1800000},
    {"id": 5, "name": "Jawa Pos", "category": "Tier 1", "price": 1800000},
    {"id": 6, "name": "Suara.com", "category": "Tier 1", "price": 1800000},
    {"id": 7, "name": "Merdeka.com", "category": "Tier 1", "price": 1800000},
    {"id": 8, "name": "MetroTVNews.com", "category": "Tier 1", "price": 1800000},
    {"id": 9, "name": "TVOneNews.com", "category": "Tier 1", "price": 1800000},
    {"id": 10, "name": "Viva.co.id", "category": "Tier 1", "price": 1800000},
    {"id": 11, "name": "Okezone.com", "category": "Tier 1", "price": 1800000},
    {"id": 12, "name": "iNews.id", "category": "Tier 1", "price": 1800000},
    {"id": 13, "name": "IDNTimes.com", "category": "Tier 1", "price": 1800000},
    {"id": 14, "name": "Indozone.id", "category": "Tier 1", "price": 1800000},
    {"id": 15, "name": "RRI.co.id", "category": "Tier 1", "price": 1800000},
    {"id": 16, "name": "Tribun Network", "category": "Tier 2", "price": 1500000},
    {"id": 17, "name": "Kedaulatan Rakyat", "category": "Tier 2", "price": 1500000},
    {"id": 18, "name": "Harian Jogja", "category": "Tier 2", "price": 1500000},
    {"id": 19, "name": "Akurat.co", "category": "Tier 2", "price": 1500000},
    {"id": 20, "name": "SuaraJogja.id", "category": "Tier 2", "price": 1500000},
    {"id": 21, "name": "Disway.id", "category": "Tier 2", "price": 1500000},
    {"id": 22, "name": "RadarMetro.disway.id", "category": "Tier 2", "price": 1500000},
    {"id": 23, "name": "Poskota.co.id", "category": "Tier 2", "price": 1500000},
    {"id": 24, "name": "WartaKotaLive.com", "category": "Tier 2", "price": 1500000},
    {"id": 25, "name": "Elshinta.com", "category": "Tier 2", "price": 1500000},
    {"id": 26, "name": "Inilah.com", "category": "Tier 2", "price": 1500000},
    {"id": 27, "name": "AyoYogya.com", "category": "Tier 2", "price": 1500000},
    {"id": 28, "name": "HarianMerapi.com", "category": "Tier 2", "price": 1500000},
    {"id": 29, "name": "Varta DIY", "category": "Tier 3", "price": 1000000},
    {"id": 30, "name": "Koran Bernas", "category": "Tier 3", "price": 1000000},
    {"id": 31, "name": "Prosa.id", "category": "Tier 3", "price": 1000000},
    {"id": 32, "name": "Jogja.Viva.co.id", "category": "Tier 3", "price": 1000000},
    {"id": 33, "name": "JogjaInfo.id", "category": "Tier 3", "price": 1000000},
    {"id": 34, "name": "Nalacitra.id", "category": "Tier 3", "price": 1000000},
    {"id": 35, "name": "Populi.id", "category": "Tier 3", "price": 1000000},
    {"id": 36, "name": "KabarJogja.id", "category": "Tier 3", "price": 1000000},
    {"id": 37, "name": "Hariane.com", "category": "Tier 3", "price": 1000000},
    {"id": 38, "name": "Herald.id", "category": "Tier 3", "price": 1000000},
    {"id": 39, "name": "Pidjar.com", "category": "Tier 3", "price": 1000000},
    {"id": 40, "name": "KabarJawa.com", "category": "Tier 3", "price": 1000000},
    {"id": 41, "name": "Cakrawala.co", "category": "Tier 3", "price": 1000000},
    {"id": 42, "name": "PojokMalioboro.com", "category": "Tier 3", "price": 1000000},
    {"id": 43, "name": "KabarTerdepan.com", "category": "Tier 3", "price": 1000000},
    {"id": 44, "name": "PortalJogja.com", "category": "Tier 3", "price": 1000000},
    {"id": 45, "name": "Jogjaoke.com", "category": "Tier 3", "price": 1000000},
    {"id": 46, "name": "Gerbangpatriot.com", "category": "Tier 3", "price": 1000000},
    {"id": 47, "name": "Jendelanusantara.com", "category": "Tier 3", "price": 1000000},
    {"id": 48, "name": "Wilispost.com", "category": "Tier 3", "price": 1000000},
    {"id": 49, "name": "Panjimas.com", "category": "Tier 3", "price": 1000000},
    {"id": 50, "name": "Fajarlampung.com", "category": "Tier 3", "price": 1000000},
    {"id": 51, "name": "Jabarokenews.com", "category": "Tier 3", "price": 1000000},
    {"id": 52, "name": "Rilisinfo.com", "category": "Tier 4", "price": 800000},
    {"id": 53, "name": "Isueterkininews.com", "category": "Tier 4", "price": 800000},
    {"id": 54, "name": "Redaksi31.com", "category": "Tier 4", "price": 800000},
    {"id": 55, "name": "Silumannews.com", "category": "Tier 4", "price": 800000},
    {"id": 56, "name": "Saluransatu.com", "category": "Tier 4", "price": 800000},
    {"id": 57, "name": "BeritaTopLine.com", "category": "Tier 4", "price": 800000},
    {"id": 58, "name": "Suryapos.id", "category": "Tier 4", "price": 800000},
    {"id": 59, "name": "@infojogjaterkini", "category": "Social A", "price": 750000},
    {"id": 60, "name": "@jogja.istimewa", "category": "Social A", "price": 750000},
    {"id": 61, "name": "@infojogjahits", "category": "Social A", "price": 750000},
    {"id": 62, "name": "@kabarjogjaterkini", "category": "Social A", "price": 750000},
    {"id": 63, "name": "@surabayaraya_info", "category": "Social A", "price": 750000},
    {"id": 64, "name": "@infosuroboyoan", "category": "Social A", "price": 750000},
    {"id": 65, "name": "@halojogjakarta", "category": "Social A", "price": 750000},
    {"id": 66, "name": "@jogjavibes", "category": "Social A", "price": 750000},
    {"id": 67, "name": "@jogjaseni", "category": "Social B", "price": 500000},
    {"id": 68, "name": "@agendayogyakarta", "category": "Social B", "price": 500000},
    {"id": 69, "name": "@bantulmantul", "category": "Social B", "price": 500000},
    {"id": 70, "name": "@kliksolo", "category": "Social B", "price": 500000},
    {"id": 71, "name": "@malangraya_info", "category": "Social B", "price": 500000},
    {"id": 72, "name": "@explore.malangraya", "category": "Social B", "price": 500000},
    {"id": 73, "name": "@mahasiswa.malangraya", "category": "Social B", "price": 500000},
    {"id": 74, "name": "@kuliner.malangraya", "category": "Social B", "price": 500000},
    {"id": 75, "name": "@aremamedia", "category": "Social B", "price": 500000},
    {"id": 76, "name": "@surabayaraya.info", "category": "Social B", "price": 500000},
    {"id": 77, "name": "@suroboyo.media", "category": "Social B", "price": 500000},
    {"id": 78, "name": "@infoverse.id", "category": "Social B", "price": 500000},
    {"id": 79, "name": "@infokotayogya", "category": "Social B", "price": 500000},
    {"id": 80, "name": "@wisatamalioboro", "category": "Social B", "price": 500000},
]

PORTFOLIO_ITEMS = [
    {
        "title": "Paket Kredibilitas Nasional",
        "client": "Brand Korporat",
        "media_mix": "1 Tier 1 + 1 Tier 3",
        "result": "Membantu membangun kepercayaan audiens sejak publikasi pertama dengan budget yang tetap terkontrol",
        "description": "Kombinasi ini menempatkan brand pada media berotoritas lalu memperkuat eksposurnya dengan placement tambahan agar pesan terasa lebih meyakinkan, rapi, dan konsisten.",
    },
    {
        "title": "Paket Penguatan SEO Regional",
        "client": "Bisnis Multi Kota",
        "media_mix": "Tier 3 + Tier 4",
        "result": "Memperluas jejak digital brand dengan volume publikasi yang stabil dan relevan",
        "description": "Strategi ini cocok untuk brand yang ingin memperkuat visibilitas pencarian, memperluas coverage daerah, dan menambah lapisan kehadiran digital secara bertahap.",
    },
    {
        "title": "Paket Exposure Sosial",
        "client": "Event & Lifestyle Brand",
        "media_mix": "Social A + Social B",
        "result": "Cocok untuk mendorong awareness cepat, percakapan organik, dan momentum promosi",
        "description": "Difokuskan pada akun sosial dengan audiens regional yang aktif sehingga campaign terasa lebih hidup, lebih dekat, dan lebih cepat menjangkau calon pelanggan.",
    },
]

TRUST_POINTS = [
    "Berita dan publikasi terbaru membantu calon klien melihat bukti kerja yang nyata sebelum mengambil keputusan.",
    "Perencanaan campaign berbasis budget memudahkan klien memilih kombinasi media yang terasa realistis dan tepat sasaran.",
    "Alur dari eksplorasi, simulasi, hingga konsultasi WhatsApp dibuat sederhana agar proses kerja terasa cepat, jelas, dan profesional.",
]

DEFAULT_NEWS_ITEMS = [
    {
        "id": 1,
        "title": "Publikasi nasional membantu memperkuat positioning brand di media Tier 1",
        "outlet": "Republika",
        "link": "https://example.com/berita-tier-1",
        "summary": "Liputan ini menggambarkan bagaimana placement di media utama dapat meningkatkan kepercayaan audiens dan memperkuat citra brand pada tahap awal campaign.",
        "impact": "Eksposur nasional",
        "published_at": "2026-04-01",
    },
    {
        "id": 2,
        "title": "Distribusi regional dan sosial mendorong awareness event secara lebih cepat",
        "outlet": "JogjaInfo.id",
        "link": "https://example.com/berita-regional",
        "summary": "Coverage ini menunjukkan bagaimana kombinasi media regional dan akun sosial dapat membantu pesan kampanye lebih cepat menjangkau komunitas yang relevan.",
        "impact": "Jangkauan terarah",
        "published_at": "2026-04-08",
    },
]


def build_category_summaries(media_items):
    category_map = {}

    for item in media_items:
        category_map.setdefault(item["category"], set()).add(item["price"])

    summaries = []
    for category in CATEGORY_ORDER:
        prices = category_map.get(category)
        if not prices:
            continue

        sorted_prices = sorted(prices)
        if len(sorted_prices) == 1:
            price_label = f'IDR {sorted_prices[0]:,}'.replace(",", ".")
        else:
            price_label = (
                f'Mulai dari IDR {sorted_prices[0]:,}'.replace(",", ".")
            )

        summaries.append({"name": category, "price_label": price_label})

    return summaries


def build_media_groups(media_items):
    grouped_items = {category: [] for category in CATEGORY_ORDER}

    for item in media_items:
        grouped_items.setdefault(item["category"], []).append(item)

    return [
        {
            "name": category,
            "count": len(grouped_items[category]),
            "media_items": grouped_items[category],
        }
        for category in CATEGORY_ORDER
        if grouped_items.get(category)
    ]


def build_trust_stats(media_items):
    categories = {item["category"] for item in media_items}

    return [
        {"label": "Jaringan media & creator", "value": str(len(media_items))},
        {"label": "Kategori placement", "value": str(len(categories))},
        {"label": "Strategi campaign", "value": "3"},
    ]


def get_db_connection():
    connection = sqlite3.connect(NEWS_DB_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def ensure_news_storage():
    DATA_DIR.mkdir(exist_ok=True)
    NEWS_DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    with get_db_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS news_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                outlet TEXT NOT NULL,
                link TEXT NOT NULL,
                summary TEXT NOT NULL,
                impact TEXT NOT NULL,
                published_at TEXT NOT NULL
            )
            """
        )
        existing_count = connection.execute(
            "SELECT COUNT(*) FROM news_items"
        ).fetchone()[0]

        if existing_count == 0:
            seed_items = DEFAULT_NEWS_ITEMS
            if NEWS_DATA_FILE.exists():
                try:
                    seed_items = json.loads(NEWS_DATA_FILE.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    seed_items = DEFAULT_NEWS_ITEMS

            connection.executemany(
                """
                INSERT INTO news_items (id, title, outlet, link, summary, impact, published_at)
                VALUES (:id, :title, :outlet, :link, :summary, :impact, :published_at)
                """,
                seed_items,
            )
            connection.commit()


def load_news_items():
    ensure_news_storage()

    with get_db_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, title, outlet, link, summary, impact, published_at
            FROM news_items
            ORDER BY published_at DESC, id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def create_news_item(news_item):
    ensure_news_storage()

    with get_db_connection() as connection:
        connection.execute(
            """
            INSERT INTO news_items (title, outlet, link, summary, impact, published_at)
            VALUES (:title, :outlet, :link, :summary, :impact, :published_at)
            """,
            news_item,
        )
        connection.commit()


def update_news_item_record(news_id, news_item):
    ensure_news_storage()

    with get_db_connection() as connection:
        connection.execute(
            """
            UPDATE news_items
            SET title = :title,
                outlet = :outlet,
                link = :link,
                summary = :summary,
                impact = :impact,
                published_at = :published_at
            WHERE id = :id
            """,
            {"id": news_id, **news_item},
        )
        connection.commit()


def delete_news_item_record(news_id):
    ensure_news_storage()

    with get_db_connection() as connection:
        connection.execute("DELETE FROM news_items WHERE id = ?", (news_id,))
        connection.commit()


def build_next_news_id(news_items):
    if not news_items:
        return 1

    return max(item["id"] for item in news_items) + 1


def find_news_item(news_items, news_id):
    return next((item for item in news_items if item["id"] == news_id), None)


def is_admin_authenticated():
    return session.get(ADMIN_SESSION_KEY) is True


def require_admin_auth(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not is_admin_authenticated():
            return redirect(url_for("admin_login", next=request.path))

        return view_func(*args, **kwargs)

    return wrapped_view


@app.route("/")
def index():
    news_items = load_news_items()

    return render_template(
        "index.html",
        media_items=MEDIA_ITEMS,
        media_groups=build_media_groups(MEDIA_ITEMS),
        latest_news=news_items,
        whatsapp_number=WHATSAPP_NUMBER,
        category_summaries=build_category_summaries(MEDIA_ITEMS),
        trust_stats=build_trust_stats(MEDIA_ITEMS),
        portfolio_items=PORTFOLIO_ITEMS,
        trust_points=TRUST_POINTS,
    )


@app.get("/healthz")
def healthcheck():
    ensure_news_storage()
    return {"status": "ok"}, 200


@app.get("/admin/login")
def admin_login():
    if is_admin_authenticated():
        return redirect(url_for("admin_dashboard"))

    return render_template(
        "admin_login.html",
        status=request.args.get("status", ""),
        next_url=request.args.get("next", url_for("admin_dashboard")),
    )


@app.post("/admin/login")
def admin_login_submit():
    submitted_password = request.form.get("password", "")
    next_url = request.form.get("next_url", url_for("admin_dashboard"))

    if hmac.compare_digest(submitted_password, ADMIN_PASSWORD):
        session[ADMIN_SESSION_KEY] = True
        if not next_url.startswith("/admin"):
            next_url = url_for("admin_dashboard")
        return redirect(next_url)

    return redirect(url_for("admin_login", status="invalid", next=next_url))


@app.route("/admin")
@require_admin_auth
def admin_dashboard():
    news_items = load_news_items()
    status = request.args.get("status", "")
    edit_id = request.args.get("edit", type=int)
    editing_item = find_news_item(news_items, edit_id) if edit_id else None

    return render_template(
        "admin.html",
        latest_news=news_items,
        status=status,
        editing_item=editing_item,
    )


@app.post("/admin/news")
@require_admin_auth
def add_news_item():
    title = request.form.get("title", "").strip()
    outlet = request.form.get("outlet", "").strip()
    link = request.form.get("link", "").strip()
    summary = request.form.get("summary", "").strip()
    impact = request.form.get("impact", "").strip()
    published_at = request.form.get("published_at", "").strip() or date.today().isoformat()

    if not title or not outlet or not link:
        return redirect(url_for("admin_dashboard", status="invalid"))

    create_news_item(
        {
            "title": title,
            "outlet": outlet,
            "link": link,
            "summary": summary,
            "impact": impact or "Coverage terbaru",
            "published_at": published_at,
        }
    )
    return redirect(url_for("admin_dashboard", status="added"))


@app.post("/admin/news/<int:news_id>/update")
@require_admin_auth
def update_news_item(news_id):
    news_items = load_news_items()
    news_item = find_news_item(news_items, news_id)

    if not news_item:
        return redirect(url_for("admin_dashboard", status="not_found"))

    title = request.form.get("title", "").strip()
    outlet = request.form.get("outlet", "").strip()
    link = request.form.get("link", "").strip()
    summary = request.form.get("summary", "").strip()
    impact = request.form.get("impact", "").strip()
    published_at = request.form.get("published_at", "").strip() or date.today().isoformat()

    if not title or not outlet or not link:
        return redirect(url_for("admin_dashboard", status="invalid", edit=news_id))

    update_news_item_record(
        news_id,
        {
            "title": title,
            "outlet": outlet,
            "link": link,
            "summary": summary,
            "impact": impact or "Coverage terbaru",
            "published_at": published_at,
        }
    )
    return redirect(url_for("admin_dashboard", status="updated"))


@app.post("/admin/news/<int:news_id>/delete")
@require_admin_auth
def delete_news_item(news_id):
    delete_news_item_record(news_id)
    return redirect(url_for("admin_dashboard", status="deleted"))


@app.post("/admin/logout")
@require_admin_auth
def admin_logout():
    session.pop(ADMIN_SESSION_KEY, None)
    return redirect(url_for("admin_login", status="logged_out"))


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=debug_mode,
    )
