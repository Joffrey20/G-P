from __future__ import annotations

from datetime import datetime

from flask import Flask, render_template
from flask_login import current_user, login_required

from app import create_app

app: Flask = create_app()


@app.route("/")
def home():
    public_notes = []  # TODO: 查询公开笔记
    return render_template("home.html", public_notes=public_notes, current_year=datetime.utcnow().year)


@app.route("/dashboard")
@login_required
def dashboard():
    notes = getattr(current_user, "notes", [])
    return render_template("user/dashboard.html", user=current_user, notes=notes)


@app.route("/about")
def about():
    return "关于我们页面"


@app.route("/contact")
def contact():
    return "联系我们"


@app.route("/terms")
def terms():
    return "使用条款"


@app.route("/privacy")
def privacy():
    return "隐私政策"


if __name__ == "__main__":
    app.run(debug=True)

