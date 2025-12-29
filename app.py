from flask import Flask, request, render_template_string, redirect, url_for, session
import joblib
import secrets

# Load trained model and vectorizer
# Ensure these files exist in your directory!
try:
    model = joblib.load("phishing_model.pkl")
    vectorizer = joblib.load("vectorizer.pkl")
    accuracy = joblib.load("model_accuracy.pkl")
except Exception as e:
    print(f"Error loading models: {e}")
    accuracy = 0.95  # Fallback for UI testing

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)  # Required for sessions

# Mock Database
USER_DATA = {"admin": "admin"}

# --- UI STYLES ---
COMMON_STYLE = """
<style>
    :root {
        --primary: #00eaff;
        --danger: #ff4c4c;
        --success: #4caf50;
        --bg: #0f172a;
    }
    body {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        background: radial-gradient(circle at top right, #1e293b, #0f172a);
        color: white;
        display: flex;
        justify-content: center;
        align-items: center;
        height: 100vh;
        margin: 0;
    }
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 40px;
        border-radius: 20px;
        width: 450px;
        text-align: center;
        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
    }
    h1 { font-weight: 300; letter-spacing: 1px; margin-bottom: 30px; }
    input {
        width: 100%;
        padding: 14px;
        margin: 10px 0;
        border-radius: 8px;
        border: 1px solid rgba(255,255,255,0.2);
        background: rgba(0,0,0,0.2);
        color: white;
        box-sizing: border-box;
        transition: 0.3s;
    }
    input:focus { outline: none; border-color: var(--primary); background: rgba(0,0,0,0.4); }
    button {
        width: 100%;
        padding: 14px;
        margin-top: 20px;
        border: none;
        border-radius: 8px;
        background: var(--primary);
        color: #0f172a;
        font-weight: bold;
        text-transform: uppercase;
        cursor: pointer;
        transition: 0.3s;
    }
    button:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(0, 234, 255, 0.4); }
    .logout-btn { background: transparent; color: #888; text-decoration: none; font-size: 13px; margin-top: 20px; display: inline-block; }
    .result { margin-top: 25px; padding: 15px; border-radius: 8px; animation: fadeIn 0.5s ease; }
    .phishing { background: rgba(255, 76, 76, 0.1); border: 1px solid var(--danger); color: var(--danger); }
    .safe { background: rgba(76, 175, 80, 0.1); border: 1px solid var(--success); color: var(--success); }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
</style>
"""

# --- ROUTES ---

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if USER_DATA.get(username) == password:
            session["logged_in"] = True
            return redirect(url_for("index"))
        error = "Invalid Credentials. Please try again."

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Login - PhishGuard</title>
        {COMMON_STYLE}
    </head>
    <body>
        <div class="glass-card">
            <h1>Admin Login</h1>
            <form method="POST">
                <input type="text" name="username" placeholder="Username" required>
                <input type="password" name="password" placeholder="Password" required>
                <button type="submit">Enter System</button>
            </form>
            <p style="color: var(--danger); margin-top: 15px; font-size: 14px;">{error}</p>
        </div>
    </body>
    </html>
    """

@app.route("/", methods=["GET", "POST"])
def index():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    result_html = ""
    if request.method == "POST":
        url = request.form["url"]
        url_vector = vectorizer.transform([url])
        prediction = model.predict(url_vector)[0]
        confidence = max(model.predict_proba(url_vector)[0]) * 100

        if prediction == 1:
            result_html = f"""
            <div class="result phishing">
                <b>⚠️ Phishing URL Detected</b><br>
                Confidence: {confidence:.2f}%
            </div>
            """
        else:
            result_html = f"""
            <div class="result safe">
                <b>✅ Legitimate URL</b><br>
                Confidence: {confidence:.2f}%
            </div>
            """

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Phishing Detection Dashboard</title>
        {COMMON_STYLE}
    </head>
    <body>
        <div class="glass-card">
            <h1 style="color: var(--primary);">🛡️ PhishGuard AI</h1>
            <p style="color: #ccc; font-size: 14px; margin-bottom: 20px;">Secure URL Analysis System</p>

            <form method="POST">
                <input type="text" name="url" placeholder="Paste URL here (e.g., http://login-secure.com)" required>
                <button type="submit">Analyze Link</button>
            </form>

            {result_html}

            <div style="margin-top: 30px; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 15px;">
                <span style="font-size: 12px; color: #888;">System Accuracy: <b>{accuracy*100:.2f}%</b></span>
                <br>
                <a href="/logout" class="logout-btn">Sign Out</a>
            </div>
        </div>
    </body>
    </html>
    """

@app.route("/logout")
def logout():
    session.pop("logged_in", None)
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)