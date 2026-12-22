from flask import render_template
from flask_login import login_required, current_user
from . import main_bp


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/profile")
@login_required
def profile():
    return render_template("profile.html", user=current_user)
