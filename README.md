# 🛒 SuperMart – Full-Stack Supermarket App

A full-featured supermarket web app built with **Flask**, **Bootstrap 5**, and **MySQL**.

---

## 📁 Project Structure

```
supermarket/
├── app.py              # Flask app, models, routes
├── wsgi.py             # Gunicorn entry point (production)
├── requirements.txt    # Python dependencies
├── render.yaml         # Render deployment config
├── .env.example        # Environment variables template
└── templates/
    ├── base.html
    ├── index.html
    ├── shop.html
    ├── product_detail.html
    ├── cart.html
    ├── checkout.html
    ├── orders.html
    ├── order_detail.html
    ├── login.html
    ├── register.html
    └── admin/
        ├── base_admin.html
        ├── dashboard.html
        ├── products.html
        ├── product_form.html
        └── orders.html
```

---

## ✅ Features

- 🛍️ Product catalog with categories and search
- 🛒 Session-based shopping cart
- 🔐 User registration & login (hashed passwords)
- 📦 Order placement and order history
- 👑 Admin panel: manage products, view/update orders
- 📊 Admin dashboard with revenue stats
- 📱 Fully responsive Bootstrap 5 UI

---

## 🚀 Local Development Setup

### 1. Clone the repo
```bash
git clone https://github.com/your-username/supermart.git
cd supermart
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create MySQL database
```sql
CREATE DATABASE supermarket_db;
```

### 5. Set environment variables
```bash
cp .env.example .env
# Edit .env with your MySQL credentials
```

### 6. Run the app
```bash
python app.py
```

Visit http://localhost:5000

**Admin login:** admin@supermart.com / admin123

---

## ☁️ Deploy to Render (Step-by-Step)

### Step 1: Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/supermart.git
git push -u origin main
```

### Step 2: Create a Render account
Go to https://render.com and sign up.

### Step 3: Add a MySQL database
Render natively supports **PostgreSQL** for free. For MySQL you have two options:

**Option A – Use PlanetScale (free MySQL in the cloud):**
1. Go to https://planetscale.com, create a free database named `supermarket_db`
2. In PlanetScale → Connect → choose **Python / SQLAlchemy**
3. Copy the connection string (format: `mysql+pymysql://user:pass@host/db?ssl_ca=...`)

**Option B – Use Render PostgreSQL (change driver):**
Replace `PyMySQL` with `psycopg2-binary` in requirements.txt and change
`mysql+pymysql://` to `postgresql://` in the DATABASE_URL.

### Step 4: Create a Web Service on Render
1. Go to https://dashboard.render.com → **New → Web Service**
2. Connect your GitHub repo
3. Fill in:
   - **Name:** supermart
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn wsgi:app --workers 2 --bind 0.0.0.0:$PORT`

### Step 5: Set Environment Variables on Render
In your web service → **Environment** tab, add:

| Key            | Value                                      |
|----------------|--------------------------------------------|
| `SECRET_KEY`   | any random 32-char string                  |
| `DATABASE_URL` | your MySQL/PostgreSQL connection string    |

### Step 6: Deploy
Click **Deploy** – Render will install dependencies and start gunicorn.
Your app will be live at: `https://supermart.onrender.com`

---

## 🔑 Default Admin Credentials
- Email: `admin@supermart.com`
- Password: `admin123`

> ⚠️ Change these immediately in production via the database.

---

## 🛠️ Tech Stack

| Layer     | Technology              |
|-----------|-------------------------|
| Backend   | Flask 3, SQLAlchemy     |
| Frontend  | Bootstrap 5, Jinja2     |
| Database  | MySQL (PyMySQL)         |
| Auth      | Werkzeug password hashing |
| Hosting   | Render                  |
| Server    | Gunicorn                |
