import os, sqlite3, pyotp, secrets, time, qrcode, io, base64, smtplib
from email.mime.text import MIMEText
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "majorproject" 
DB_FILE = "users.db"

# --- SMTP Configuration (Using your credentials) ---
EMAIL_ADDRESS = "jitsbatch5@gmail.com"
EMAIL_PASSWORD = "pojislvgkuvxengh"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (email TEXT PRIMARY KEY, secret TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS pending_reg (token TEXT PRIMARY KEY, email TEXT NOT NULL, secret TEXT NOT NULL, ts INTEGER NOT NULL)")
    conn.commit(); conn.close()

init_db()

def send_mail(to_email, subject, body):
    try:
        msg = MIMEText(body)
        msg['Subject'] = subject; msg['From'] = EMAIL_ADDRESS; msg['To'] = to_email
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
        return True
    except: return False

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email").strip().lower()
        
        # Check for duplicate email
        conn = sqlite3.connect(DB_FILE); c = conn.cursor()
        c.execute("SELECT email FROM users WHERE email=?", (email,))
        if c.fetchone():
            conn.close()
            flash("This email is already registered!")
            return redirect(url_for('register'))
        
        token = secrets.token_urlsafe(32)
        secret = pyotp.random_base32()
        c.execute("INSERT INTO pending_reg VALUES (?, ?, ?, ?)", (token, email, secret, int(time.time())))
        conn.commit(); conn.close()

        verify_url = url_for('verify', token=token, _external=True)
        send_mail(email, "Verify Your Registration", f"Click here to confirm your account: {verify_url}")
        return render_template("register_sent.html", email=email)
    return render_template("register.html")

# FIXED: Standardized route to resolve 404 Not Found error
@app.route("/verify")
def verify():
    token = request.args.get("token")
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("SELECT email, secret FROM pending_reg WHERE token=?", (token,))
    row = c.fetchone()
    if row:
        email, secret = row
        c.execute("INSERT OR REPLACE INTO users VALUES (?, ?)", (email, secret))
        c.execute("DELETE FROM pending_reg WHERE token=?", (token,))
        conn.commit(); conn.close()

        uri = pyotp.TOTP(secret).provisioning_uri(name=email, issuer_name="CyberStore")
        img = qrcode.make(uri); buf = io.BytesIO(); img.save(buf)
        qr_b64 = base64.b64encode(buf.getvalue()).decode()
        
        # FIXED: Ensure filename is exactly register_success.html
        return render_template("register_success.html", email=email, secret=secret, qr_b64=qr_b64)
    conn.close()
    return "Invalid Link"

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email").strip().lower()
        otp = request.form.get("otp").strip()
        conn = sqlite3.connect(DB_FILE); c = conn.cursor()
        c.execute("SELECT secret FROM users WHERE email=?", (email,))
        row = c.fetchone(); conn.close()
        
        if row and pyotp.TOTP(row[0]).verify(otp):
            session["email"] = email 
            session["cart"] = []
            return redirect(url_for('dashboard')) 
        flash("Invalid OTP")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "email" not in session: return redirect(url_for('login'))
    
    products = [
        {'id': 1, 'name': 'Cyber Watch', 'price': 199, 'img': 'https://cdn-icons-png.flaticon.com/512/977/977511.png'},
        {'id': 2, 'name': 'Neural Link', 'price': 499, 'img': 'https://cdn-icons-png.flaticon.com/512/2103/2103633.png'},
        {'id': 3, 'name': 'Neon Boots', 'price': 150, 'img': 'https://cdn-icons-png.flaticon.com/512/2553/2553753.png'},
        {'id': 4, 'name': 'Quantum GPU', 'price': 899, 'img': 'https://cdn-icons-png.flaticon.com/512/908/908424.png'}
    ]
    return render_template("dashboard.html", email=session["email"], products=products, cart_count=len(session.get('cart', [])))

@app.route("/add_to_cart/<int:product_id>")
def add_to_cart(product_id):
    if "email" not in session: return redirect(url_for('login'))
    cart = session.get("cart", [])
    cart.append(product_id); session["cart"] = cart
    return redirect(url_for('dashboard'))

# FIXED: Added missing 'recover' and 'enter_secret' to resolve BuildErrors
@app.route("/recover", methods=["GET", "POST"])
def recover():
    if request.method == "POST":
        email = request.form.get("email").strip().lower()
        recovery_url = url_for('enter_secret', _external=True)
        send_mail(email, "CyberStore Recovery Link", f"Restore access here: {recovery_url}")
        return render_template("recover_sent.html", email=email)
    return render_template("recover.html")

@app.route("/enter_secret")
def enter_secret():
    return render_template("backup.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == "__main__":
    app.run(debug=True)