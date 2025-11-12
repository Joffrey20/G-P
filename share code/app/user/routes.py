from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db
from ..models import Note, User
from . import user_bp
from .forms import LoginForm, RegisterForm


@user_bp.route("/dashboard")
@login_required
def dashboard():
    notes_query = current_user.notes
    notes = (
        notes_query.order_by(Note.updated_at.desc()).all()
        if hasattr(notes_query, "order_by")
        else current_user.notes
    )
    return render_template("user/dashboard.html", user=current_user, notes=notes)


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("user.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            next_page = request.args.get("next")
            return redirect(next_page or url_for("user.dashboard"))
        flash("用户名或密码错误。", "danger")
    return render_template("user/login.html", form=form)


@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("user.dashboard"))

    form = RegisterForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("注册成功，请登录。", "success")
        return redirect(url_for("user.login"))
    return render_template("user/register.html", form=form)


@user_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("您已退出登录。", "info")
    return redirect(url_for("main.home"))


@user_bp.route("/profile/<int:user_id>")
def profile(user_id: int):
    profile_user = User.query.get_or_404(user_id)

    notes_query = profile_user.notes
    notes = (
        notes_query.order_by(Note.updated_at.desc()).all()
        if hasattr(notes_query, "order_by")
        else profile_user.notes
    )

    following_query = profile_user.following
    if hasattr(following_query, "count"):
        following_count = following_query.count()
        following_preview = following_query.limit(6).all()
    else:
        following_count = len(following_query)
        following_preview = following_query[:6]

    followers_query = profile_user.followers
    if hasattr(followers_query, "count"):
        followers_count = followers_query.count()
        followers_preview = followers_query.limit(6).all()
    else:
        followers_count = len(followers_query)
        followers_preview = followers_query[:6]

    can_edit = current_user.is_authenticated and current_user.id == profile_user.id

    return render_template(
        "user/user_profile.html",
        profile_user=profile_user,
        notes=notes,
        can_edit=can_edit,
        following_count=following_count,
        followers_count=followers_count,
        following=following_preview,
        followers=followers_preview,
    )

