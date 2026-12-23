"""SiteScan Flask Application.

Post-Disaster Building Damage Assessment and Emergency Response Prioritization System.
"""

from __future__ import annotations

import os
import re
import uuid
from pathlib import Path

from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    send_from_directory,
)
from PIL import Image, ImageOps, UnidentifiedImageError
from werkzeug.exceptions import HTTPException, RequestEntityTooLarge
from werkzeug.utils import secure_filename

from config import Config
from database.db import (
    delete_building_by_id,
    generate_building_code,
    get_building_by_id,
    get_dashboard_stats,
    init_db,
    insert_building_report,
    list_building_reports,
)
from models.classifier import DamageClassifier

ALLOWED_SAMPLE_FILES = {
    "sample-none.png",
    "sample-moderate.png",
    "sample-severe.png",
}
SAFE_UPLOAD_NAME_RE = re.compile(r"^[a-f0-9]{32}\.(png|jpg|jpeg|webp)$")


def create_app(config_class: type[Config] = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure required directories exist
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["DATABASE_DIR"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["MODELS_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["SAMPLE_IMAGES_FOLDER"]).mkdir(parents=True, exist_ok=True)

    # Guard Pillow against decompression bombs
    Image.MAX_IMAGE_PIXELS = app.config["MAX_IMAGE_DIMENSION"] ** 2

    # Initialize SQLite schema and fictional demo records
    init_db(app.config["DATABASE_PATH"], seed_demo=True)

    # Initialize modular damage classifier (auto-detects trained model or Demo Mode)
    classifier = DamageClassifier(
        models_dir=app.config["MODELS_FOLDER"],
        configured_model_path=app.config["MODEL_WEIGHTS_PATH"],
    )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _is_allowed_extension(filename: str) -> bool:
        return (
            "." in filename
            and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]
        )

    def _validate_and_save_upload(file_storage) -> str:
        """Strictly validate an uploaded image and re-save a sanitized copy."""
        if not file_storage or not file_storage.filename:
            raise ValueError("Please select an image file to analyze.")

        original_name = secure_filename(file_storage.filename)
        if not original_name or not _is_allowed_extension(original_name):
            raise ValueError(
                "Unsupported file format. Please upload a PNG, JPG, JPEG, or WEBP image."
            )

        ext = original_name.rsplit(".", 1)[1].lower()
        if ext == "jpeg":
            ext = "jpg"

        # Step 1: Verify file is actually a valid image matching an allowed format
        try:
            file_storage.stream.seek(0)
            with Image.open(file_storage.stream) as probe:
                fmt = (probe.format or "").upper()
                width, height = probe.size
                if fmt not in app.config["ALLOWED_IMAGE_FORMATS"]:
                    raise ValueError(
                        "Invalid image format detected. Only PNG, JPEG, and WEBP images are allowed."
                    )
                if width < 32 or height < 32:
                    raise ValueError("Image resolution is too small (minimum 32x32 pixels).")
                if (
                    width > app.config["MAX_IMAGE_DIMENSION"]
                    or height > app.config["MAX_IMAGE_DIMENSION"]
                ):
                    raise ValueError(
                        f"Image dimensions exceed {app.config['MAX_IMAGE_DIMENSION']}px limit."
                    )
                probe.verify()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
            raise ValueError(
                "The uploaded file could not be verified as a safe, valid image."
            ) from exc

        # Step 2: Re-open and save a clean sanitized copy under a UUID filename
        safe_filename = f"{uuid.uuid4().hex}.{ext}"
        target_path = Path(app.config["UPLOAD_FOLDER"]) / safe_filename

        file_storage.stream.seek(0)
        with Image.open(file_storage.stream) as img:
            img = ImageOps.exif_transpose(img)
            save_kwargs = {}
            if ext == "jpg":
                img = img.convert("RGB")
                save_format = "JPEG"
                save_kwargs = {"quality": 90, "optimize": True}
            elif ext == "png":
                if img.mode not in ("RGB", "RGBA"):
                    img = img.convert("RGB")
                save_format = "PNG"
            else:
                if img.mode not in ("RGB", "RGBA"):
                    img = img.convert("RGB")
                save_format = "WEBP"
                save_kwargs = {"quality": 88}

            # Downscale excessively large photos gently for fast storage & display
            img.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
            img.save(target_path, format=save_format, **save_kwargs)

        return safe_filename

    def _parse_optional_coord(raw_val: str | None, min_val: float, max_val: float, label: str):
        if raw_val is None or str(raw_val).strip() == "":
            return None
        try:
            num = float(str(raw_val).strip())
        except ValueError as exc:
            raise ValueError(f"{label} must be a valid decimal number.") from exc
        if not (min_val <= num <= max_val):
            raise ValueError(f"{label} must be between {min_val} and {max_val}.")
        return round(num, 6)

    @app.context_processor
    def inject_globals():
        return {
            "model_status": classifier.get_status(),
            "disaster_types": app.config["DISASTER_TYPES"],
            "damage_categories": app.config["DAMAGE_CATEGORIES"],
            "default_map_center": app.config["DEFAULT_MAP_CENTER"],
            "default_map_zoom": app.config["DEFAULT_MAP_ZOOM"],
        }

    # ------------------------------------------------------------------
    # Page Routes
    # ------------------------------------------------------------------
    @app.route("/")
    def index():
        stats = get_dashboard_stats(app.config["DATABASE_PATH"])
        return render_template("index.html", stats=stats)

    @app.route("/dashboard")
    def dashboard():
        return render_template("dashboard.html", active_page="dashboard")

    @app.route("/analyze")
    def analyze_page():
        return render_template("analyze.html", active_page="analyze")

    @app.route("/reports")
    def reports_page():
        return render_template("reports.html", active_page="reports")

    @app.route("/map")
    def map_page():
        return render_template("map.html", active_page="map")

    # ------------------------------------------------------------------
    # Safe Upload Serving
    # ------------------------------------------------------------------
    @app.route("/uploads/<path:filename>")
    def serve_upload(filename: str):
        if not SAFE_UPLOAD_NAME_RE.match(filename):
            return jsonify({"error": "Invalid file reference."}), 400
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    # ------------------------------------------------------------------
    # REST API Routes
    # ------------------------------------------------------------------
    @app.route("/api/status", methods=["GET"])
    def api_status():
        return jsonify(classifier.get_status())

    @app.route("/api/stats", methods=["GET"])
    def api_stats():
        stats = get_dashboard_stats(app.config["DATABASE_PATH"])
        stats["model_status"] = classifier.get_status()
        return jsonify(stats)

    @app.route("/api/buildings", methods=["GET"])
    def api_list_buildings():
        priority = request.args.get("priority") or None
        damage_category = request.args.get("damage_category") or None
        disaster_type = request.args.get("disaster_type") or None
        search = request.args.get("search") or None
        sort_by = request.args.get("sort", "priority")

        records = list_building_reports(
            app.config["DATABASE_PATH"],
            priority=priority,
            damage_category=damage_category,
            disaster_type=disaster_type,
            search=search,
            sort_by=sort_by,
        )
        return jsonify({"count": len(records), "buildings": records})

    @app.route("/api/buildings/<int:report_id>", methods=["GET"])
    def api_get_building(report_id: int):
        record = get_building_by_id(app.config["DATABASE_PATH"], report_id)
        if not record:
            return jsonify({"error": "Building report not found."}), 404
        return jsonify(record)

    @app.route("/api/buildings/<int:report_id>", methods=["DELETE"])
    def api_delete_building(report_id: int):
        deleted = delete_building_by_id(app.config["DATABASE_PATH"], report_id)
        if not deleted:
            return jsonify({"error": "Building report not found."}), 404

        # Clean up uploaded image file if it was user-uploaded (never delete demo samples)
        if deleted.get("image_source") == "upload":
            fname = deleted.get("image_filename", "")
            if SAFE_UPLOAD_NAME_RE.match(fname):
                fpath = Path(app.config["UPLOAD_FOLDER"]) / fname
                if fpath.is_file():
                    try:
                        fpath.unlink()
                    except OSError:
                        pass

        return jsonify({"deleted": True, "id": report_id, "building_code": deleted["building_code"]})

    @app.route("/api/analyze", methods=["POST"])
    def api_analyze():
        saved_upload_path: Path | None = None
        try:
            building_name = (request.form.get("building_name") or "").strip()
            if not building_name:
                building_name = "Unnamed Structure Assessment"
            if len(building_name) > 120:
                return jsonify({"error": "Building name must be 120 characters or fewer."}), 400

            disaster_type = (request.form.get("disaster_type") or "Earthquake").strip()
            if disaster_type not in app.config["DISASTER_TYPES"]:
                disaster_type = "Other"

            location_label = (request.form.get("location_label") or "").strip()
            if not location_label:
                location_label = "Unspecified Field Location"
            if len(location_label) > 160:
                return jsonify({"error": "Location description must be 160 characters or fewer."}), 400

            inspector_notes = (request.form.get("inspector_notes") or "").strip()[:800]

            latitude = _parse_optional_coord(request.form.get("latitude"), -90.0, 90.0, "Latitude")
            longitude = _parse_optional_coord(
                request.form.get("longitude"), -180.0, 180.0, "Longitude"
            )
            if (latitude is None) != (longitude is None):
                return jsonify(
                    {"error": "Please provide both latitude and longitude, or leave both blank."}
                ), 400

            sample_image = (request.form.get("sample_image") or "").strip()
            uploaded_file = request.files.get("image")

            if uploaded_file and uploaded_file.filename:
                image_filename = _validate_and_save_upload(uploaded_file)
                image_source = "upload"
                analysis_path = Path(app.config["UPLOAD_FOLDER"]) / image_filename
                saved_upload_path = analysis_path
                sample_key = None
            elif sample_image in ALLOWED_SAMPLE_FILES:
                analysis_path = Path(app.config["SAMPLE_IMAGES_FOLDER"]) / sample_image
                if not analysis_path.is_file():
                    return jsonify({"error": "Selected demo sample image is unavailable."}), 404
                image_filename = sample_image
                image_source = "sample"
                sample_key = sample_image
            else:
                return jsonify(
                    {"error": "Please upload a building image or choose a demo sample image."}
                ), 400

            result = classifier.analyze_image(str(analysis_path), sample_key=sample_key)
            building_code = generate_building_code(app.config["DATABASE_PATH"])
            status = (
                "Pending Engineering Review"
                if result["priority"] == "High"
                else "Assessed"
            )

            saved_record = insert_building_report(
                app.config["DATABASE_PATH"],
                {
                    "building_code": building_code,
                    "building_name": building_name,
                    "disaster_type": disaster_type,
                    "location_label": location_label,
                    "latitude": latitude,
                    "longitude": longitude,
                    "image_filename": image_filename,
                    "image_source": image_source,
                    "damage_category": result["damage_category"],
                    "priority": result["priority"],
                    "model_mode": result["model_mode"],
                    "confidence_score": result["confidence_score"],
                    "visual_metrics": result["visual_metrics"],
                    "explanation": result["explanation"],
                    "recommended_actions": result["recommended_actions"],
                    "inspector_notes": inspector_notes,
                    "status": status,
                    "is_sample": image_source == "sample",
                },
            )

            return jsonify(
                {
                    "report": saved_record,
                    "analysis": result,
                }
            ), 201

        except ValueError as exc:
            if saved_upload_path and saved_upload_path.is_file():
                saved_upload_path.unlink(missing_ok=True)
            return jsonify({"error": str(exc)}), 400
        except NotImplementedError as exc:
            if saved_upload_path and saved_upload_path.is_file():
                saved_upload_path.unlink(missing_ok=True)
            return jsonify({"error": str(exc)}), 501
        except Exception:
            if saved_upload_path and saved_upload_path.is_file():
                saved_upload_path.unlink(missing_ok=True)
            app.logger.exception("Unexpected error during image analysis")
            return jsonify(
                {"error": "An unexpected error occurred while analyzing the image."}
            ), 500

    # ------------------------------------------------------------------
    # Error Handlers
    # ------------------------------------------------------------------
    @app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(_err):
        max_mb = app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024)
        return (
            jsonify({"error": f"Image file is too large. Maximum allowed size is {max_mb} MB."}),
            413,
        )

    @app.errorhandler(404)
    def handle_not_found(err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "API endpoint not found."}), 404
        return render_template("index.html", stats=get_dashboard_stats(app.config["DATABASE_PATH"])), 404

    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        if request.path.startswith("/api/"):
            return jsonify({"error": err.description}), err.code
        return err

    @app.after_request
    def set_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    print(f"SiteScan running at http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port, debug=debug)
