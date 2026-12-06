from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash

from models.usuario_model import obtener_usuario_por_email


# Crear Blueprint
auth_bp = Blueprint("auth", __name__)


# Ruta de inicio de sesión
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        # Buscar usuario en la base de datos
        usuario = obtener_usuario_por_email(email)

        # Comprobar usuario y contraseña
        if (
            usuario
            and usuario["activo"]
            and check_password_hash(usuario["password_hash"], password)
        ):

            session.clear()

            session["usuario_id"] = usuario["id"]
            session["usuario_nombre"] = usuario["nombre"]
            session["usuario_email"] = usuario["email"]

            return redirect(url_for("main.dashboard"))

        else:
            flash("Credenciales incorrectas", "error")

    return render_template("login.html")
# Decorador para requerir inicio de sesión

def login_required(function):

    from functools import wraps

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "usuario_id" not in session:

            flash(
                "Debes iniciar sesión para acceder.",
                "error"
            )

            return redirect(url_for("auth.login"))

        return function(*args, **kwargs)

    return wrapper

# Ruta para cerrar sesión
@auth_bp.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("auth.login"))