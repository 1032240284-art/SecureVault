
import uuid
import tempfile

from pathlib import Path

from flask import (
    Flask,
    request,
    jsonify,
    send_from_directory,
    render_template
)

from werkzeug.utils import secure_filename

from backend.database import init_db, db
from backend.models import ActivityHistory
from backend.encryption import encrypt_file, decrypt_file


# ==========================================
# PROJECT DIRECTORIES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATE_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"
INSTANCE_DIR = BASE_DIR / "instance"


for directory in [
    TEMPLATE_DIR,
    STATIC_DIR,
    UPLOAD_DIR,
    OUTPUT_DIR,
    INSTANCE_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)


# ==========================================
# FLASK APPLICATION
# ==========================================

app = Flask(
    __name__,
    template_folder=str(TEMPLATE_DIR),
    static_folder=str(STATIC_DIR)
)

app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

database_path = INSTANCE_DIR / "securevault.db"

app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///" + database_path.as_posix()
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

init_db(app)


# ==========================================
# SAVE ACTIVITY
# ==========================================

def save_activity(
    operation,
    original_filename,
    output_filename,
    file_size,
    status
):

    activity = ActivityHistory(
        operation=operation,
        original_filename=original_filename,
        output_filename=output_filename,
        file_size=file_size,
        status=status
    )

    db.session.add(activity)
    db.session.commit()


# ==========================================
# DASHBOARD
# ==========================================

@app.route("/")
def home():

    return render_template("dashboard.html")


# ==========================================
# HISTORY PAGE
# ==========================================

@app.route("/history")
def history_page():

    return render_template("history.html")


# ==========================================
# HEALTH CHECK
# ==========================================

@app.route("/health")
def health():

    return jsonify({
        "status": "healthy",
        "application": "SecureVault"
    })


# ==========================================
# ENCRYPTION API
# ==========================================

@app.route("/api/encrypt", methods=["POST"])
def encrypt():

    uploaded_file = request.files.get("file")
    password = request.form.get("password", "")

    if uploaded_file is None:
        return jsonify({
            "status": "error",
            "message": "Please select a file."
        }), 400

    original_filename = secure_filename(
        uploaded_file.filename or ""
    )

    if not original_filename:
        return jsonify({
            "status": "error",
            "message": "Invalid filename."
        }), 400

    if not password or not password.strip():
        return jsonify({
            "status": "error",
            "message": "Please enter an encryption password."
        }), 400

    if len(password) > 1024:
        return jsonify({
            "status": "error",
            "message": "Password is too long."
        }), 400

    file_size = 0
    output_filename = None

    try:

        with tempfile.TemporaryDirectory() as temp_folder:

            input_path = Path(temp_folder) / original_filename

            uploaded_file.save(input_path)

            file_size = input_path.stat().st_size

            if file_size == 0:
                raise ValueError("Empty files are not supported.")

            output_filename = (
                f"{uuid.uuid4().hex}_{original_filename}.svault"
            )

            output_path = OUTPUT_DIR / output_filename

            encrypt_file(
                input_path,
                output_path,
                password
            )

        save_activity(
            "Encryption",
            original_filename,
            output_filename,
            file_size,
            "Success"
        )

        return jsonify({
            "status": "success",
            "message": "File encrypted successfully.",
            "filename": output_filename,
            "download_url": f"/api/download/{output_filename}"
        })

    except (ValueError, FileNotFoundError, FileExistsError, OSError) as error:

        if output_filename:
            (OUTPUT_DIR / output_filename).unlink(missing_ok=True)

        save_activity(
            "Encryption",
            original_filename,
            "Not generated",
            file_size,
            "Failed"
        )

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400


# ==========================================
# DECRYPTION API
# ==========================================

@app.route("/api/decrypt", methods=["POST"])
def decrypt():

    uploaded_file = request.files.get("file")
    password = request.form.get("password", "")

    if uploaded_file is None:
        return jsonify({
            "status": "error",
            "message": "Please select an encrypted file."
        }), 400

    original_filename = secure_filename(
        uploaded_file.filename or ""
    )

    if not original_filename:
        return jsonify({
            "status": "error",
            "message": "Invalid filename."
        }), 400

    if not password or not password.strip():
        return jsonify({
            "status": "error",
            "message": "Please enter the decryption password."
        }), 400

    if len(password) > 1024:
        return jsonify({
            "status": "error",
            "message": "Password is too long."
        }), 400

    file_size = 0
    output_filename = None

    try:

        with tempfile.TemporaryDirectory() as temp_folder:

            input_path = Path(temp_folder) / original_filename

            uploaded_file.save(input_path)

            file_size = input_path.stat().st_size

            if file_size == 0:
                raise ValueError("Empty files are not supported.")

            if original_filename.lower().endswith(".svault"):
                restored_name = original_filename[:-7]
            else:
                restored_name = "decrypted_" + original_filename

            restored_name = secure_filename(restored_name)

            if not restored_name:
                restored_name = "decrypted_file"

            output_filename = (
                f"{uuid.uuid4().hex}_{restored_name}"
            )

            output_path = OUTPUT_DIR / output_filename

            decrypt_file(
                input_path,
                output_path,
                password
            )

        save_activity(
            "Decryption",
            original_filename,
            output_filename,
            file_size,
            "Success"
        )

        return jsonify({
            "status": "success",
            "message": "File decrypted successfully.",
            "filename": output_filename,
            "download_url": f"/api/download/{output_filename}"
        })

    except (ValueError, FileNotFoundError, FileExistsError, OSError) as error:

        if output_filename:
            (OUTPUT_DIR / output_filename).unlink(missing_ok=True)

        save_activity(
            "Decryption",
            original_filename,
            "Not generated",
            file_size,
            "Failed"
        )

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400


# ==========================================
# DOWNLOAD FILE
# ==========================================

@app.route("/api/download/<filename>")
def download_file(filename):

    safe_filename = secure_filename(filename)

    if not safe_filename or safe_filename != filename:
        return jsonify({
            "error": "Invalid filename."
        }), 400

    file_path = OUTPUT_DIR / safe_filename

    if not file_path.is_file():
        return jsonify({
            "error": "File not found."
        }), 404

    return send_from_directory(
        str(OUTPUT_DIR),
        safe_filename,
        as_attachment=True
    )


# ==========================================
# ACTIVITY HISTORY API
# ==========================================

@app.route("/api/history")
def get_history():

    activities = (
        ActivityHistory.query
        .order_by(ActivityHistory.id.desc())
        .limit(100)
        .all()
    )

    return jsonify({
        "status": "success",
        "total": len(activities),
        "history": [
            activity.to_dict()
            for activity in activities
        ]
    })


# ==========================================
# ERROR HANDLING
# ==========================================

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "status": "error",
        "message": "File exceeds the 50 MB upload limit."
    }), 413


@app.errorhandler(404)
def not_found(error):

    return jsonify({
        "status": "error",
        "message": "Requested resource was not found."
    }), 404


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
