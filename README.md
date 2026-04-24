# Viva La Diva Bakery — Web Security Lab

A Flask-based web application demonstrating common web vulnerabilities for educational purposes.

## 🔐 Security Vulnerabilities (Lab)

- **SQL Injection (Authentication Bypass)** — `' OR '1'='1` in login email field
- **SQL Injection (UNION Attack)** — Extract user data from products search
- **IDOR (Insecure Direct Object Reference)** — Access other users' orders
- **Admin Bypass** — Email-based access control vulnerability

## 🛠️ Tech Stack

- **Backend:** Python 3, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript (Vanilla)
- **Lab Mode:** Environment variables control vulnerabilities

## 📁 Project Structure
viva-la-diva-bakery/
├── backend/
│   ├── app.py           # Flask application with lab endpoints
│   ├── setup.sql        # SQLite schema and sample data
│   └── requirements.txt
├── frontend/
│   ├── index.html       # Home page
│   ├── login.html       # Login (SQLi lab)
│   ├── menu.html        # Menu (SQLi lab)
│   └── style.css        # Styling
├── .env                 # Environment variables
└── README.md
## 🚀 Running Locally

### Prerequisites
- Python 3.10+
- Virtual environment

### Setup

```bash
# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install flask python-dotenv werkzeug

# Run Flask app
python backend\app.py
```

Visit: `http://localhost:5000`

## 🧪 Lab Scenarios

### 1. SQL Injection — Login Bypass
- Go to: `http://localhost:5000/login.html`
- Email: `' OR '1'='1`
- Password: any
- Result: Logs in as admin@vivaladiva.com without valid password

### 2. SQL Injection — Data Extraction
- Go to: `http://localhost:5000/menu.html`
- Search: `%' UNION SELECT 1,email,password_hash,0,role FROM users--`
- Result: Admin credentials exposed in product cards

### 3. IDOR — Access Other Users' Orders
- Login as regular user
- Modify order ID in browser: `/api/orders/1`, `/api/orders/2`
- Result: Can view other users' orders

## 🔒 Environment Variables
FLASK_SECRET_KEY=your-secret-key
WEBSEC_LAB=1                  # Enable lab vulnerabilities
DEV_INSECURE_SQL=1            # Enable SQL injection
DEV_AUTH_BYPASS=1             # Disable password checking
## ⚠️ Warning

This application is **for educational purposes only**. The vulnerabilities are intentional and should never be used in production environments. Always sanitize inputs, use parameterized queries, and implement proper authentication.

## 📚 Learning Resources

- OWASP Top 10: https://owasp.org/www-project-top-ten/
- SQL Injection: https://owasp.org/www-community/attacks/SQL_Injection
- IDOR: https://owasp.org/www-community/Insecure_Direct_Object_References

## 🎓 University Project

This project was created for a Web Security course to demonstrate real vulnerabilities in a controlled environment.