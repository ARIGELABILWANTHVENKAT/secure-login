from flask import Flask, request, redirect, session, render_template_string
import sqlite3
import bcrypt

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ----------------------
# Database setup
# ----------------------
conn = sqlite3.connect("users.db")
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password BLOB
)
""")
conn.commit()
conn.close()

# ----------------------
# HTML Templates
# ----------------------

register_page = """
<h2>Register</h2>
<form method="POST">
Username: <input name="username"><br>
Password: <input name="password" type="password"><br>
<button>Register</button>
</form>
<a href="/login">Login</a>
"""

login_page = """
<h2>Login</h2>
<form method="POST">
Username: <input name="username"><br>
Password: <input name="password" type="password"><br>
<button>Login</button>
</form>
<a href="/register">Register</a>
"""

dashboard = """
<h2>Welcome {{user}}</h2>
<a href="/logout">Logout</a>
"""

# ----------------------
# Routes
# ----------------------

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"].encode()

        hashed = bcrypt.hashpw(password, bcrypt.gensalt())

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users(username,password) VALUES(?,?)",
                      (username, hashed))
            conn.commit()
        except:
            return "User already exists!"
        conn.close()
        return redirect("/login")

    return render_template_string(register_page)

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"].encode()

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT password FROM users WHERE username=?",(username,))
        result = c.fetchone()
        conn.close()

        if result and bcrypt.checkpw(password, result[0]):
            session["user"] = username
            return redirect("/dashboard")
        else:
            return "Invalid login"

    return render_template_string(login_page)

@app.route("/dashboard")
def dash():
    if "user" in session:
        return render_template_string(dashboard, user=session["user"])
    return redirect("/login")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

# ----------------------
@app.route("/")
def home():
    return redirect("/login")

app.run(debug=True)
