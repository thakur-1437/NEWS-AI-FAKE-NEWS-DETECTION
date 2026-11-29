import csv
import io
import secrets
from datetime import timedelta

from werkzeug.security import generate_password_hash, check_password_hash
from flask import make_response
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4


from flask import Flask, render_template, request,redirect
import joblib
import sqlite3
from datetime import datetime

app = Flask(__name__)
from flask_mail import Mail, Message
import os

app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = "dthakur2807@gmail.com"
app.config["MAIL_PASSWORD"] = os.environ.get("NEWS_AI_EMAIL_PASSWORD")
app.config["MAIL_DEFAULT_SENDER"] = "dthakur2807@gmail.com"

mail = Mail(app)
def create_database():
    conn = sqlite3.connect("news_history.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            news TEXT,
            prediction TEXT,
            date TEXT
        )
    """)

    conn.commit()
    conn.close()


create_database()

model = joblib.load("models/fake_news_model.pkl")
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")

print("Model loaded successfully!")
print("Model classes:", model.classes_)
print("Number of features:", len(vectorizer.get_feature_names_out()))
def explain_prediction(news_text, predicted_class, top_n=8):

    # Convert article into TF-IDF features
    transformed_text = vectorizer.transform([news_text])

    # Get vocabulary and learned model weights
    feature_names = vectorizer.get_feature_names_out()
    coefficients = model.coef_[0]

    # Logistic Regression binary classification:
    # Positive weights support class 1; negative weights support class 0.
    if predicted_class == model.classes_[1]:
        contributions = coefficients
    else:
        contributions = -coefficients

    # Find the words/features present in this article
    indices = transformed_text.indices
    values = transformed_text.data

    explanations = []

    for index, value in zip(indices, values):

        impact = value * contributions[index]

        if impact > 0:
            explanations.append({
                "word": feature_names[index],
                "impact": round(float(impact), 4)
            })

    # Show the strongest supporting features first
    explanations.sort(
        key=lambda item: item["impact"],
        reverse=True
    )

    return explanations[:top_n]

from flask import render_template, request, redirect, url_for, flash

@app.route("/", methods=["GET", "POST"])
def home():
    prediction = None
    confidence = None
    news_text = ""

    if request.method == "POST":
        news_text = request.form.get("news", "").strip()

        if not news_text:
            flash("Please enter news text to analyze.", "warning")
            return render_template("index.html")

        try:
            # Use your existing trained model and vectorizer
            transformed_text = vectorization.transform([news_text])
            result = model.predict(transformed_text)[0]

            prediction = "REAL NEWS" if int(result) == 1 else "FAKE NEWS"

            if hasattr(model, "predict_proba"):
                probabilities = model.predict_proba(transformed_text)[0]
                confidence = round(float(max(probabilities)) * 100, 2)

        except Exception as e:
            flash(f"Prediction error: {str(e)}", "danger")

    return render_template(
        "index.html",
        prediction=prediction,
        confidence=confidence,
        news_text=news_text
    )
def home():
    return render_template(
        "index.html",
        prediction=None,
        confidence=None
    )
    return render_template(
    "index.html",
    prediction=result,
    confidence=confidence
)


@app.route("/about")
def about():
    return render_template("about.html")

from flask import session

app.secret_key = "change-this-to-a-long-random-secret-key"
def log_activity(username, action):

    conn = sqlite3.connect("news_history.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS admin_activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            action TEXT,
            activity_date TEXT
        )
    """)

    conn.execute(
        """
        INSERT INTO admin_activity
        (username, action, activity_date)
        VALUES (?, ?, ?)
        """,
        (
            username,
            action,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
    )

    conn.commit()
    conn.close()
def create_admin_table():
  def create_otp_table():

    conn = sqlite3.connect("news_history.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS password_resets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            otp_hash TEXT NOT NULL,
            expiry TEXT NOT NULL,
            verified INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


  create_otp_table()

def create_activity_table():

    conn = sqlite3.connect("news_history.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS admin_activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            action TEXT,
            activity_date TEXT
        )
    """)

    conn.commit()
    conn.close()


    create_activity_table()

    conn = sqlite3.connect("news_history.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS admin_activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            action TEXT,
            activity_date TEXT
        )
    """)

    conn.commit()
    conn.close()


    create_activity_table()

    conn = sqlite3.connect("news_history.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    existing = conn.execute(
        "SELECT id FROM admin_users LIMIT 1"
    ).fetchone()

    if not existing:
        password_hash = generate_password_hash("admin123")

        conn.execute(
            "INSERT INTO admin_users (username, password) VALUES (?, ?)",
            ("admin", password_hash)
        )

    conn.commit()
    conn.close()


    create_admin_table()
@app.route("/admin", methods=["GET", "POST"])
def admin():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = sqlite3.connect("news_history.db")

        user = conn.execute(
            "SELECT * FROM admin_users WHERE username = ?",
            (username,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user[2], password):

            session["admin_logged_in"] = True
            session["admin_username"] = username

            log_activity(username, "Admin Login")

            return redirect("/admin-panel")

        return render_template(
            "admin.html",
            error="Invalid username or password!"
        )

    return render_template("admin.html")
@app.route("/admin-panel")
def admin_panel():

    if not session.get("admin_logged_in"):
        return redirect("/admin")

    conn = sqlite3.connect("news_history.db")
    conn.row_factory = sqlite3.Row

    search = request.args.get("search", "").strip()

    page = request.args.get("page", 1, type=int)
    page = max(page, 1)
    per_page = 10

    total = conn.execute(
        "SELECT COUNT(*) FROM history"
    ).fetchone()[0]

    fake_count = conn.execute(
        "SELECT COUNT(*) FROM history WHERE prediction = 'Fake News'"
    ).fetchone()[0]

    real_count = conn.execute(
        "SELECT COUNT(*) FROM history WHERE prediction = 'Real News'"
    ).fetchone()[0]

    fake_percentage = round(fake_count / total * 100, 2) if total else 0
    real_percentage = round(real_count / total * 100, 2) if total else 0

    search_count = conn.execute(
        "SELECT COUNT(*) FROM history WHERE news LIKE ?",
        ('%' + search + '%',)
    ).fetchone()[0]

    total_pages = max(1, (search_count + per_page - 1) // per_page)
    page = min(page, total_pages)

    offset = (page - 1) * per_page
    
    records = conn.execute(
        """
        SELECT * FROM history
        WHERE news LIKE ?
        ORDER BY id DESC
        LIMIT ? OFFSET ?
        """,
        ('%' + search + '%', per_page, offset)
    ).fetchall()
    recent_records = conn.execute(
    "SELECT * FROM history ORDER BY id DESC LIMIT 5"
).fetchall()

    conn.close()

    return render_template(
        "admin_panel.html",
        total=total,
        fake_count=fake_count,
        real_count=real_count,
        fake_percentage=fake_percentage,
        real_percentage=real_percentage,
        records=records,
        search=search,
        search_count=search_count,
        page=page,
        total_pages=total_pages,
        recent_records=recent_records,
    )
@app.route("/delete-record/<int:record_id>", methods=["POST"])
def delete_record(record_id):

    if not session.get("admin_logged_in"):
        return redirect("/admin")

    conn = sqlite3.connect("news_history.db")

    conn.execute(
        "DELETE FROM history WHERE id = ?",
        (record_id)
    )

    conn.commit()
    conn.close()

    log_activity(
        session.get("admin_username","Administrator"),
        f"Deleted Article ID:{record_id}"
    )

    return redirect("/admin-panel")


@app.route("/admin-logout")
def admin_logout():

    session.pop("admin_logged_in", None)

    return redirect("/admin")
@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("news_history.db")
    conn.row_factory = sqlite3.Row

    total = conn.execute(
        "SELECT COUNT(*) FROM history"
    ).fetchone()[0]

    fake_count = conn.execute(
        "SELECT COUNT(*) FROM history WHERE prediction = 'Fake News'"
    ).fetchone()[0]

    real_count = conn.execute(
        "SELECT COUNT(*) FROM history WHERE prediction = 'Real News'"
    ).fetchone()[0]

    recent_records = conn.execute(
        "SELECT news, prediction, date FROM history ORDER BY id DESC LIMIT 5"
    ).fetchall()

    conn.close()

    fake_percentage = round((fake_count / total) * 100, 2) if total > 0 else 0
    real_percentage = round((real_count / total) * 100, 2) if total > 0 else 0

    return render_template(
        "dashboard.html",
        total=total,
        fake_count=fake_count,
        real_count=real_count,
        recent_records=recent_records,
        fake_percentage=fake_percentage,
        real_percentage=real_percentage
    )
@app.route("/download-report")
def download_report():
    from flask import send_file
    import io

    conn = sqlite3.connect("news_history.db")

    total = conn.execute(
        "SELECT COUNT(*) FROM history"
    ).fetchone()[0]

    fake_count = conn.execute(
        "SELECT COUNT(*) FROM history WHERE prediction = 'Fake News'"
    ).fetchone()[0]

    real_count = conn.execute(
        "SELECT COUNT(*) FROM history WHERE prediction = 'Real News'"
    ).fetchone()[0]

    conn.close()

    pdf_buffer = io.BytesIO()

    pdf = canvas.Canvas(pdf_buffer, pagesize=A4)
    width, height = A4

    pdf.setTitle("Fake News Detection Report")

    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, height - 60, "NEWS AI - Project Report")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, height - 110, "Fake News Detection System")
    pdf.drawString(50, height - 140, f"Total Articles: {total}")
    pdf.drawString(50, height - 170, f"Fake News: {fake_count}")
    pdf.drawString(50, height - 200, f"Real News: {real_count}")

    fake_percentage = round(fake_count / total * 100, 2) if total else 0
    real_percentage = round(real_count / total * 100, 2) if total else 0

    pdf.drawString(50, height - 240, f"Fake News Percentage: {fake_percentage}%")
    pdf.drawString(50, height - 270, f"Real News Percentage: {real_percentage}%")

    pdf.drawString(50, height - 320, "Generated by Machine Learning and NLP")

    pdf.save()

    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="Fake_News_Detection_Report.pdf",
        mimetype="application/pdf"
    )
@app.route("/history")
def history():
    search = request.args.get("search", "").strip()

    conn = sqlite3.connect("news_history.db")
    conn.row_factory = sqlite3.Row

    total = conn.execute(
        "SELECT COUNT(*) FROM history"
    ).fetchone()[0]

    fake_count = conn.execute(
        "SELECT COUNT(*) FROM history WHERE prediction = 'Fake News'"
    ).fetchone()[0]

    real_count = conn.execute(
        "SELECT COUNT(*) FROM history WHERE prediction = 'Real News'"
    ).fetchone()[0]

    fake_percentage = round((fake_count / total) * 100, 2) if total > 0 else 0
    real_percentage = round((real_count / total) * 100, 2) if total > 0 else 0

    records = conn.execute(
        """
        SELECT * FROM history
        WHERE news LIKE ?
        ORDER BY id DESC
        """,
        ('%' + search + '%',)
    ).fetchall()

    conn.close()

    chart_data = [fake_count, real_count]

    return render_template(
        "history.html",
        records=records,
        total=total,
        fake_count=fake_count,
        real_count=real_count,
        fake_percentage=fake_percentage,
        real_percentage=real_percentage,
        search=search,
        chart_data=chart_data
    )
@app.route("/admin-settings", methods=["GET", "POST"])
def admin_settings():

    if not session.get("admin_logged_in"):
        return redirect("/admin")

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not password or not confirm_password:
            return render_template(
                "admin_settings.html",
                error="Please fill in all fields!"
            )

        if password != confirm_password:
            return render_template(
                "admin_settings.html",
                error="Passwords do not match!"
            )

        password_hash = generate_password_hash(password)

        conn = sqlite3.connect("news_history.db")

        try:
            cursor = conn.execute(
                """
                UPDATE admin_users
                SET username = ?, password = ?
                WHERE username = ?
                """,
                (username, password_hash, session["admin_username"])
            )

            if cursor.rowcount == 0:
                conn.close()
                return render_template(
                    "admin_settings.html",
                    error="Admin account not found!"
                )

            conn.commit()
            session["admin_username"] = username
            conn.close()

            return render_template(
                "admin_settings.html",
                success="Account updated successfully!"
            )

        except sqlite3.IntegrityError:
            conn.close()
            return render_template(
                "admin_settings.html",
                error="Username already exists!"
            )

    return render_template("admin_settings.html")
@app.route("/test-page")
def test_page():
    return "<h1>NEWS AI - Test Page Working!</h1>"

@app.route("/activity-log")
def activity_log():

    if not session.get("admin_logged_in"):
        return redirect("/admin")

    conn = sqlite3.connect("news_history.db")
    conn.row_factory = sqlite3.Row

    # Create table if it does not exist
    conn.execute("""
        CREATE TABLE IF NOT EXISTS admin_activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            action TEXT,
            activity_date TEXT
        )
    """)

    conn.commit()

    search = request.args.get("search", "").strip()

    activities = conn.execute(
    """
    SELECT * FROM admin_activity
    WHERE username LIKE ? OR action LIKE ?
    ORDER BY id DESC
    """,
    ('%' + search + '%', '%' + search + '%')
).fetchall()
    total_activities = conn.execute(
    "SELECT COUNT(*) FROM admin_activity"
).fetchone()[0]
    total_logins = conn.execute(
    "SELECT COUNT(*) FROM admin_activity WHERE action = 'Admin Login'"
).fetchone()[0]

    conn.close()

    return render_template(
        "activity_log.html",
        activities=activities,
        total_activities=total_activities,
        total_logins=total_logins,
    )
@app.route("/delete-activity-log", methods=["POST"])
def delete_activity_log():

    if not session.get("admin_logged_in"):
        return redirect("/admin")

    conn = sqlite3.connect("news_history.db")

    conn.execute("DELETE FROM admin_activity")

    conn.commit()
    conn.close()

    return redirect("/activity-log")
@app.route("/download-activity-log")
def download_activity_log():

    if not session.get("admin_logged_in"):
        return redirect("/admin")

    conn = sqlite3.connect("news_history.db")

    records = conn.execute(
        """
        SELECT id, username, action, activity_date
        FROM admin_activity
        ORDER BY id DESC
        """
    ).fetchall()

    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "Username",
        "Activity",
        "Date and Time"
    ])

    writer.writerows(records)

    response = make_response(output.getvalue())

    response.headers["Content-Disposition"] = (
        "attachment; filename=admin_activity_log.csv"
    )

    response.headers["Content-Type"] = "text/csv"

    return response

@app.route("/test-email")
def test_email():

    if not session.get("admin_logged_in"):
        return redirect("/admin")

    try:
        message = Message(
            subject="NEWS AI - Email Test",
            recipients=["dthakur2807@gmail.com"],
            body="Congratulations! Your NEWS AI website is successfully connected to Gmail."
        )

        mail.send(message)

        return "Test email sent successfully! Check your Gmail inbox."

    except Exception as e:
        print("EMAIL ERROR:", e)
        return "Email sending failed. Check the VS Code terminal."
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()

        if email != "dthakur2807@gmail.com":
            return render_template(
                "forgot_password.html",
                error="Email address not recognized!"
            )

        otp = str(secrets.randbelow(900000) + 100000)
        otp_hash = generate_password_hash(otp)

        expiry = (
            datetime.now() + timedelta(minutes=5)
        ).strftime("%Y-%m-%d %H:%M:%S")

        conn = sqlite3.connect("news_history.db")

        conn.execute("""
    CREATE TABLE IF NOT EXISTS password_resets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        otp_hash TEXT NOT NULL,
        expiry TEXT NOT NULL,
        verified INTEGER DEFAULT 0
    )
""")



        conn.execute(
            """
            INSERT INTO password_resets
            (email, otp_hash, expiry, verified)
            VALUES (?, ?, ?, 0)
            """,
            (email, otp_hash, expiry)
        )

        conn.commit()
        conn.close()

        try:
            message = Message(
                subject="NEWS AI - Password Reset OTP",
                recipients=[email],
                body=f"""
Your NEWS AI password reset OTP is:

{otp}

This OTP expires in 5 minutes.

If you did not request this, ignore this email.
"""
            )

            mail.send(message)
            session["reset_email"] = email

            return redirect("/verify-otp")

        except Exception as e:
            print("OTP EMAIL ERROR:", e)

            return render_template(
                "forgot_password.html",
                error="Unable to send OTP. Please try again."
            )

    return render_template("forgot_password.html")

@app.route("/verify-otp", methods=["GET", "POST"])
def verify_otp():

    email = session.get("reset_email")

    if not email:
        return redirect("/forgot-password")

    if request.method == "POST":

        otp = request.form.get("otp", "").strip()

        conn = sqlite3.connect("news_history.db")

        record = conn.execute(
            """
            SELECT otp_hash, expiry, verified
            FROM password_resets
            WHERE email = ?
            ORDER BY id DESC LIMIT 1
            """,
            (email,)
        ).fetchone()

        conn.close()

        if not record:
            return render_template(
                "verify_otp.html",
                error="OTP not found. Request a new one."
            )

        otp_hash, expiry, verified = record

        if datetime.now() > datetime.strptime(
            expiry, "%Y-%m-%d %H:%M:%S"
        ):
            return render_template(
                "verify_otp.html",
                error="OTP expired. Request a new one."
            )

        if not check_password_hash(otp_hash, otp):
            return render_template(
                "verify_otp.html",
                error="Incorrect OTP. Please try again."
            )

        conn = sqlite3.connect("news_history.db")

        conn.execute(
            "UPDATE password_resets SET verified = 1 WHERE email = ?",
            (email,)
        )

        conn.commit()
        conn.close()

        return redirect("/reset-password")

    return render_template("verify_otp.html")

@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():

    email = session.get("reset_email")

    if not email:
        return redirect("/forgot-password")

    conn = sqlite3.connect("news_history.db")

    record = conn.execute(
        """
        SELECT verified, expiry
        FROM password_resets
        WHERE email = ?
        ORDER BY id DESC LIMIT 1
        """,
        (email,)
    ).fetchone()

    if not record or record[0] != 1:
        conn.close()
        return redirect("/forgot-password")

    if datetime.now() > datetime.strptime(
        record[1], "%Y-%m-%d %H:%M:%S"
    ):
        conn.close()
        return redirect("/forgot-password")

    if request.method == "POST":

        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(password) < 8:
            conn.close()
            return render_template(
                "reset_password.html",
                error="Password must contain at least 8 characters!"
            )

        if password != confirm_password:
            conn.close()
            return render_template(
                "reset_password.html",
                error="Passwords do not match!"
            )

        password_hash = generate_password_hash(password)

        admin = conn.execute(
            "SELECT username FROM admin_users ORDER BY id LIMIT 1"
        ).fetchone()

        if not admin:
            conn.close()
            return "Admin account not found!"

        conn.execute(
            """
            UPDATE admin_users
            SET password = ?
            WHERE username = ?
            """,
            (password_hash, admin[0])
        )

        conn.execute(
            "DELETE FROM password_resets WHERE email = ?",
            (email,)
        )

        conn.commit()
        conn.close()

        log_activity(admin[0], "Admin Reset Password")

        session.pop("reset_email", None)

        return redirect("/admin")

    conn.close()

    return render_template("reset_password.html")

@app.route("/download-history")
def download_history():

    conn = sqlite3.connect("news_history.db")

    records = conn.execute("""
        SELECT news, prediction, date
        FROM history
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["News Article", "Prediction", "Date"])

    writer.writerows(records)

    response = make_response(output.getvalue())

    response.headers["Content-Disposition"] = (
        "attachment; filename=prediction_history.csv"
    )

    response.headers["Content-Type"] = "text/csv"

    return response

@app.route("/performance")
def performance():
    return render_template("performance.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/predict", methods=["GET", "POST"])
def predict():
    result = None
    news_text = ""

    if request.method == "POST":
        news_text = request.form.get("news", "").strip()

        if news_text:
            try:
                # Convert news into numerical features
                transformed_news = vectorizer.transform([news_text])

                # Predict using trained ML model
                prediction = model.predict(transformed_news)[0]

                # Common Fake/True dataset labels:
                # 0 = FAKE, 1 = REAL
                if str(prediction).lower() in ["1", "true", "real"]:
                    result = "REAL"
                else:
                    result = "FAKE"

            except Exception as e:
                result = "Prediction error: " + str(e)

    return render_template(
        "predict.html",
        result=result,
        news_text=news_text
    )
    
if __name__ == "__main__":

    print("\nREGISTERED ROUTES:")

    for route in app.url_map.iter_rules():
        print(route)

    app.run(debug=True)
