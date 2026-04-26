from flask import Flask, render_template, request, send_from_directory, session
from werkzeug.utils import secure_filename
import os
import random
from datetime import datetime

app = Flask(__name__)
app.secret_key = "brain_tumor_demo_secret"

UPLOAD_FOLDER = os.path.join("static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


def demo_tumor_prediction():
    classes = ["Glioma", "Meningioma", "Pituitary Tumor", "No Tumor Detected"]
    result = random.choice(classes)
    confidence = round(random.uniform(86, 98), 2)

    if result == "No Tumor Detected":
        explanation = (
            "The uploaded MRI scan does not show strong abnormal patterns in this demo analysis. "
            "The system indicates a normal scan condition with high confidence."
        )
    else:
        explanation = (
            f"The system predicts {result}. The highlighted visual output represents suspicious "
            "intensity and structural regions used as supportive cues for interpretation."
        )

    return result, confidence, explanation


def demo_stroke_prediction():
    results = [
        ("No Stroke Detected", "Low Risk"),
        ("Ischemic Stroke Detected", "High Risk"),
        ("Hemorrhagic Stroke Detected", "Critical Risk")
    ]
    return random.choice(results)


@app.route("/", methods=["GET", "POST"])
def index():
    if "history" not in session:
        session["history"] = []

    if request.method == "POST":
        file = request.files.get("file")

        if file and file.filename:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)

            result, confidence, explanation = demo_tumor_prediction()

            session["history"].append({
                "file": filename,
                "result": result,
                "confidence": f"{confidence}%",
                "time": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            session.modified = True

            return render_template(
                "index.html",
                result=result,
                confidence=f"{confidence}%",
                explanation=explanation,
                file_path=f"/uploads/{filename}",
                heatmap_path=f"/uploads/{filename}",
                report_path=None,
                history=session["history"]
            )

    return render_template(
        "index.html",
        result=None,
        history=session.get("history", [])
    )


@app.route("/stroke", methods=["GET", "POST"])
def stroke():
    if request.method == "POST":
        file = request.files.get("file")

        if file and file.filename:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)

            result, risk = demo_stroke_prediction()

            return render_template(
                "stroke.html",
                result=result,
                risk=risk,
                image=filename
            )

    return render_template("stroke.html")


@app.route("/history")
def history():
    history_data = session.get("history", [])
    return render_template("history.html", history=history_data[::-1])


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.errorhandler(404)
def page_not_found(e):
    return render_template("index.html", result=None, history=session.get("history", [])), 404


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
