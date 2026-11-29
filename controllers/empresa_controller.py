import os
import uuid

from flask import (
    Blueprint, render_template, request, redirect, url_for,
    session, flash, current_app
)
from werkzeug.utils import secure_filename

from models.empresa_model import (
    obtener_empresa,
    crear_empresa,
    actualizar_empresa
)


empresa_bp = Blueprint("empresa", __name__)

EXTENSIONES_PERMITIDAS = {"png", "jpg", "jpeg", "webp"}


def guardar_logo(archivo):
    """Guarda el logo subido y devuelve su nombre, o None si no hay archivo."""

    if not archivo or archivo.filename == "":
        return None

    nombre = secure_filename(archivo.filename)
    extension = nombre.rsplit(".", 1)[-1].lower() if "." in nombre else ""

    if extension not in EXTENSIONES_PERMITIDAS:
        return False

    nombre_final = f"{uuid.uuid4().hex}.{extension}"

    os.makedirs(current_app.config["UPLOAD_FOLDER"], exist_ok=True)
    archivo.save(os.path.join(current_app.config["UPLOAD_FOLDER"], nombre_final))

    return nombre_final


@empresa_bp.route("/empresa", methods=["GET", "POST"])
def empresa():

    # Comprobar que existe una sesión
    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))

    # Procesar el formulario
    if request.method == "POST":

        datos = {
            "razon_social": request.form.get("razon_social"),
            "identificacion_fiscal": request.form.get("identificacion_fiscal"),
            "direccion": request.form.get("direccion"),
            "telefono": request.form.get("telefono"),
            "email": request.form.get("email"),
            "logo": None
        }

        if not (datos["razon_social"] or "").strip():
            flash("La razon social es obligatoria", "error")
            return render_template("empresa.html", empresa=obtener_empresa())

        # Comprobar si ya existe la empresa
        empresa_actual = obtener_empresa()

        # El archivo del logo llega en request.files, no en request.form
        logo = guardar_logo(request.files.get("logo"))

        if logo is False:
            flash("Formato de logotipo no permitido (png, jpg, jpeg, webp)", "error")
            return render_template("empresa.html", empresa=empresa_actual)

        # Si no se sube un logo nuevo, se conserva el actual
        if logo:
            datos["logo"] = logo
        elif empresa_actual:
            datos["logo"] = empresa_actual["logo"]

        if empresa_actual:
            actualizar_empresa(datos)
        else:
            crear_empresa(datos)

        flash("Datos de la empresa guardados correctamente", "success")

        return redirect(url_for("empresa.empresa"))

    # Obtener los datos para mostrarlos en pantalla
    empresa_actual = obtener_empresa()

    return render_template(
        "empresa.html",
        empresa=empresa_actual
    )