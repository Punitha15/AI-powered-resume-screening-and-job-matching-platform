from flask import Flask, render_template, request, send_file
import io
from reportlab.pdfgen import canvas
import PyPDF2

from job_matcher import find_best_match

app = Flask(__name__)

# Store latest report data
report_data = {}


# -----------------------------
# PDF TEXT EXTRACTION
# -----------------------------
def extract_text(pdf):

    text = ""

    reader = PyPDF2.PdfReader(pdf)

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text

    return text


# -----------------------------
# LOGIN PAGE
# -----------------------------
@app.route("/")
def home():

    return render_template("login.html")


# -----------------------------
# LOGIN CHECK
# -----------------------------
@app.route("/login", methods=["POST"])
def login():

    username = request.form["username"]
    password = request.form["password"]

    if username == "admin" and password == "1234":

        return render_template("index.html")

    return """
    <h2>❌ Invalid Username or Password</h2>
    <br>
    <a href="/">Go Back</a>
    """


# -----------------------------
# RESUME ANALYSIS
# -----------------------------
@app.route("/analyze", methods=["POST"])
def analyze():

    global report_data

    resume = request.files["resume"]

    text = extract_text(resume)

    job, found, required = find_best_match(text)

    match_score = round(
        len(found) /
        max(len(required), 1)
        * 100,
        2
    )

    missing = list(
        set(required) -
        set(found)
    )

    recommendations = []

    for skill in missing:

        recommendations.append(
            f"Learn {skill}"
        )

    if match_score >= 80:

        strength = "Excellent"

    elif match_score >= 60:

        strength = "Good"

    else:

        strength = "Needs Improvement"

    # Save data for PDF report
    report_data = {
        "job": job,
        "score": match_score,
        "found": found,
        "missing": missing,
        "recommendations": recommendations,
        "strength": strength,
        "found_count": len(found),
        "missing_count": len(missing),
        "total_skills": len(required)
    }

    return render_template(
        "index.html",
        job=job,
        score=match_score,
        found=found,
        missing=missing,
        recommendations=recommendations,
        strength=strength,
        found_count=len(found),
        missing_count=len(missing),
        total_skills=len(required)
    )


# -----------------------------
# DOWNLOAD PDF REPORT
# -----------------------------
@app.route("/download_report")
def download_report():

    global report_data

    pdf = io.BytesIO()

    p = canvas.Canvas(pdf)

    y = 800

    p.setFont("Helvetica-Bold", 18)
    p.drawString(180, y, "TalentMatch AI Report")

    y -= 50

    p.setFont("Helvetica", 12)

    p.drawString(
        50,
        y,
        f"Recommended Job: {report_data.get('job','N/A')}"
    )

    y -= 25

    p.drawString(
        50,
        y,
        f"ATS Score: {report_data.get('score',0)}%"
    )

    y -= 25

    p.drawString(
        50,
        y,
        f"Profile Strength: {report_data.get('strength','N/A')}"
    )

    y -= 25

    p.drawString(
        50,
        y,
        f"Found Skills: {report_data.get('found_count',0)}"
    )

    y -= 25

    p.drawString(
        50,
        y,
        f"Missing Skills: {report_data.get('missing_count',0)}"
    )

    y -= 25

    p.drawString(
        50,
        y,
        f"Total Skills: {report_data.get('total_skills',0)}"
    )

    y -= 40

    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Skills Found")

    y -= 25

    p.setFont("Helvetica", 12)

    for skill in report_data.get("found", []):
        p.drawString(70, y, f"• {skill}")
        y -= 18

    y -= 15

    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Missing Skills")

    y -= 25

    p.setFont("Helvetica", 12)

    for skill in report_data.get("missing", []):
        p.drawString(70, y, f"• {skill}")
        y -= 18

    y -= 15

    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Recommendations")

    y -= 25

    p.setFont("Helvetica", 12)

    for rec in report_data.get("recommendations", []):
        p.drawString(70, y, f"• {rec}")
        y -= 18

    p.save()

    pdf.seek(0)

    return send_file(
        pdf,
        as_attachment=True,
        download_name="TalentMatch_Report.pdf",
        mimetype="application/pdf"
    )


# -----------------------------
# RUN APP
# -----------------------------
if __name__ == "__main__":

    app.run(debug=True)
