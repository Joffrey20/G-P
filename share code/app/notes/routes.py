from flask import render_template
from flask_login import login_required

from . import notes_bp


@notes_bp.route("/discover")
def discover():
    return "发现笔记页面（待实现）"


@notes_bp.route("/categories")
def categories():
    return "笔记分类页面（待实现）"


@notes_bp.route("/create")
@login_required
def create():
    return "创建笔记页面（待实现）"


@notes_bp.route("/<int:note_id>")
def detail(note_id: int):
    return render_template("notes/detail_placeholder.html", note_id=note_id)

