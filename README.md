# AURAVIA — Full-Stack Web App

A premium, full-stack restaurant website built with **Flask, SQLAlchemy, MySQL, Bootstrap 5**, and a custom **Black & Gold luxury theme**. Includes customer ordering/reservations and a full admin back-office.

---

## ✨ Features

**Public Website**
- Full-screen animated hero, restaurant intro, featured dishes, chef's specials, customer reviews, gallery preview
- Menu with 11 categories (South Indian, North Indian, Chinese, Tandoori, Pizza, Burger, Pasta, Seafood, Biryani, Desserts, Beverages), search & category filters, veg/non-veg badges
- Table reservation form, contact form
- Fully responsive, glassmorphism cards, scroll-reveal animations, page loader

**Customer Account**
- Register / Login / Forgot Password (hashed passwords via Bcrypt)
- Profile management, Cart (AJAX add-to-cart), Checkout, Order History, Reservation History

**Admin Dashboard**
- Live stats: total customers, orders, revenue, reservations
- Manage Categories, Menu Items (add/edit/delete), Orders (status updates), Reservations (status updates), Customers (block/unblock), Gallery, and Contact Messages

---

## 🧱 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Flask |
| ORM | SQLAlchemy (Flask-SQLAlchemy) |
| Database | MySQL 8.x (PyMySQL driver) |
| Auth | Flask-Login + Flask-Bcrypt (password hashing) |
| Frontend | Jinja2, HTML5, CSS3, Bootstrap 5, vanilla JS |
| Icons | Font Awesome 6 |

## 📁 Project Structure

```
restaurant_app/
├── app.py                # App factory, login manager, context processor
├── config.py              # Configuration (reads from .env)
├── models.py               # SQLAlchemy models (9+ tables)
├── routes.py               # All controllers (public, customer, admin)
├── seed_data.py            # One-command DB seeding script
├── database.sql            # Raw MySQL schema + sample data (manual option)
├── requirements.txt
├── .env.example
├── static/
│   ├── css/style.css        # Black & Gold luxury theme
│   ├── js/script.js         # Loader, animations, AJAX cart
│   └── images/              # Placeholder images (replace with real photos)
└── templates/
    ├── base.html, index.html, about.html, menu.html, gallery.html,
    │   reservation.html, contact.html, login.html, register.html,
    │   forgot_password.html, 404.html, 500.html
    ├── customer/            # dashboard, profile, cart, checkout, history pages
    └── admin/               # dashboard, categories, menu items, orders, etc.
```

## 🗄️ Database Schema

`users`, `admins`, `categories`, `menu_items`, `cart`, `orders`, `order_items`, `reservations`, `contacts`, plus `gallery` and `reviews` (support tables for the gallery manager and homepage testimonials). Full relationships and foreign keys are defined in both `models.py` (SQLAlchemy) and `database.sql` (raw SQL).

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+
- MySQL Server 8.x (or MariaDB 10.5+) running locally or remotely

### 2. Clone & install dependencies
```bash
cd restaurant_app
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Create the database
```sql
CREATE DATABASE auravia_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```
You do **not** need to run `database.sql` manually — the app can create every table automatically via SQLAlchemy (step 5). `database.sql` is provided as a reference / alternative if you prefer raw SQL or need to import the schema into a hosting panel like phpMyAdmin.

### 4. Configure environment
```bash
cp .env.example .env
```
Edit `.env` with your MySQL credentials:
```
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=auravia_db
SECRET_KEY=some-long-random-string
```

### 5. Create tables & seed sample data
```bash
python seed_data.py
```
This creates all tables and inserts:
- Default admin (`username: admin`, `password: Admin@123`)
- All 11 menu categories
- ~26 sample menu items across every category
- Sample gallery entries and customer reviews

### 6. Run the app
```bash
python app.py
```
Visit **http://localhost:5000**

- Customer site: `/`, `/register`, `/login`
- Admin panel: `/admin/login` → `admin` / `Admin@123`

> ⚠️ **Change the default admin password** immediately in a production deployment.

---

## 🖼️ Replacing Images

The app ships with generated placeholder images so every page renders correctly out of the box. For a production launch, replace the files below with real photography (keep the same filenames, or update the `image` field values in the `menu_items` / `gallery` tables):

- `static/images/hero-bg.jpg` — homepage hero background
- `static/images/intro-1.jpg`, `intro-2.jpg`, `about-1.jpg` — story sections
- `static/images/pattern-bg.jpg` — chef's special parallax strip
- `static/images/default-avatar.png` — customer default avatar
- `static/images/menu-placeholder.jpg` — fallback for any missing dish photo
- `static/images/menu/*.jpg` — individual dish photos (filenames referenced in `menu_items.image`)
- `static/images/gallery/*.jpg` — gallery photos (filenames referenced in `gallery.image`)

Admins can add new dishes/gallery entries with any filename through the Admin Dashboard — just make sure the matching image file exists under `static/images/menu/` or `static/images/gallery/`.

---

## 🔐 Security Notes

- Passwords are hashed with **bcrypt** (never stored in plain text) for both customers and admins.
- Session-based auth via **Flask-Login**, with separate access-control decorators (`customer_required`, `admin_required`) so customer and admin sessions can never access each other's areas.
- Set a strong, unique `SECRET_KEY` in `.env` before deploying.
- Consider adding CSRF protection (Flask-WTF is already listed in `requirements.txt`) and HTTPS termination at your reverse proxy for production.

## ☁️ Deploying to Render (or Railway / any Linux host)

The project ships ready for this — `Procfile`, `runtime.txt`, and `gunicorn` are already in place.

### 1. Push the project to a Git repository (GitHub/GitLab).

### 2. Create a MySQL database
On Render: *New → PostgreSQL is built-in, but for MySQL* use a managed provider (e.g. PlanetScale, Railway MySQL, Aiven, or your own server) and copy its connection string. Any host that gives you a `DATABASE_URL` or individual host/user/password/db values works.

### 3. Create the Web Service
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT` *(already the default in `Procfile` — Render detects it automatically)*
- **Runtime:** Python (reads `runtime.txt` automatically)

### 4. Set environment variables on the host dashboard
| Variable | Example |
|---|---|
| `SECRET_KEY` | a long random string |
| `DATABASE_URL` | `mysql+pymysql://user:pass@host:3306/dbname` (or set `DB_HOST`/`DB_USER`/`DB_PASSWORD`/`DB_PORT`/`DB_NAME` individually) |
| `SESSION_COOKIE_SECURE` | `true` (once your Render URL is live on HTTPS) |
| `FLASK_DEBUG` | `false` |

> The app also accepts a bare `mysql://...` or `postgres://...` URL (as some hosts auto-inject) — `config.py` automatically rewrites it to the correct driver (`mysql+pymysql://` / `postgresql+psycopg2://`) so you never hit a `ModuleNotFoundError` for a missing DB driver.

### 5. Seed the database (one-time, after first deploy)
Open a shell on your host (Render → Shell tab, or `railway run`) and run:
```bash
python seed_data.py
```
This creates every table and inserts the default admin + sample menu/gallery/reviews. It's idempotent — safe to re-run any time without duplicating data.

### 6. Verify
- `https://your-app.onrender.com/` → homepage loads, styling/images present
- `https://your-app.onrender.com/admin/login` → log in with `admin` / `Admin@123`, then **change the password immediately**

### Common deployment pitfalls this project already guards against
- **`ModuleNotFoundError: MySQLdb`** → fixed by using `pymysql` + automatic URL driver rewriting (see step 4 note above).
- **MySQL "server has gone away" after idle time** → `pool_pre_ping` + `pool_recycle=280` in `config.py` reconnect automatically.
- **500 error on any page due to a transient DB hiccup** → global `SQLAlchemyError` handler in `app.py` rolls back the session and renders a friendly `500.html` instead of crashing.
- **Static files / menu images 404 after deploy** → served directly by Flask's built-in static handler (`static/` ships inside the repo, no external volume needed); verified working under real Gunicorn in testing.
- **App won't boot without a live database** → table creation/seeding is a separate, explicit step (`seed_data.py`), so the web process itself starts even before the DB is fully configured.

---

## 🧪 Tested Before Delivery
This project was verified end-to-end before packaging:
- All python files pass a syntax check
- Full request-cycle test: home/about/menu/gallery/reservation/contact, customer register → login → browse menu → add to cart → checkout → order history → reservation → reservation history → logout, forgot-password reset + re-login, and the entire admin flow (login → dashboard → categories → menu items → orders → reservations → customers → gallery → messages → logout) — **all return HTTP 200 with no errors**
- The app was booted under **real Gunicorn** (not just Flask's dev server) and hit live over HTTP, including static CSS and menu image delivery — confirmed working with an empty error log

---

## 📝 License

This project was custom-built for **AURAVIA** and may be freely modified for your deployment.
