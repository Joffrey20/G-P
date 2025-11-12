from datetime import datetime

from flask import Blueprint, render_template

from ..models import Note

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    public_notes = (
        Note.query.filter_by(is_public=True)
        .order_by(Note.updated_at.desc())
        .limit(12)
        .all()
    )
    return render_template(
        "home.html",
        public_notes=public_notes,
        current_year=datetime.utcnow().year,
    )


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/contact")
def contact():
    return render_template("contact.html")


@main_bp.route("/terms")
def terms():
    return render_template("terms.html")


@main_bp.route("/privacy")
def privacy():
    return render_template("privacy.html")
