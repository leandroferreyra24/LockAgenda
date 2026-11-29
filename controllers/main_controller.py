from flask import Blueprint, render_template, session, redirect, url_for


main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def inicio():

    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))

    return redirect(url_for("main.dashboard"))


@main_bp.route("/dashboard")
def dashboard():

    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))

    return render_template("dashboard.html")