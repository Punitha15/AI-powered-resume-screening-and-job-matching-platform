from flask import Flask, render_template, request
import PyPDF2

from job_matcher import find_best_match

app = Flask(__name__)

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
# RUN APP
# -----------------------------
if __name__ == "__main__":

    app.run(debug=True)