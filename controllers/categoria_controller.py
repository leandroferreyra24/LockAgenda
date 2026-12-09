from flask import Blueprint, render_template, request, redirect, url_for, flash

from controllers.auth_controller import login_required

from models.categoria_model import (
    listar_categorias,
    obtener_categoria,
    crear_categoria,
    actualizar_categoria,
    desactivar_categoria
)

categorias_bp = Blueprint(
    "categorias",
    __name__,
    url_prefix="/categorias"
)


@categorias_bp.route("/")
@login_required
def listado():

    categorias = listar_categorias()

    return render_template(
        "inventario/categorias.html",
        categorias=categorias
    )


@categorias_bp.route("/nueva")
@login_required
def nueva():

    return render_template("inventario/categoria_formulario.html")


@categorias_bp.route("/guardar", methods=["POST"])
@login_required
def guardar():

    categoria_id = request.form.get("id")

    nombre = request.form.get(
        "nombre", ""
    ).strip()

    descripcion = request.form.get(
        "descripcion", ""
    ).strip()

    if not nombre:

        flash("El nombre es obligatorio.", "error")

        return redirect(url_for("categorias.nueva"))

    try:

        if categoria_id:

            actualizar_categoria(
                int(categoria_id),
                nombre,
                descripcion
            )

        else:

            crear_categoria(nombre, descripcion)

        flash(
            "Categoría guardada correctamente.",
            "success"
        )

    except Exception:

        flash(
            "No se pudo guardar la categoría. Comprueba que no exista otra con el mismo nombre.",
            "error"
        )

        return redirect(url_for("categorias.nueva"))

    return redirect(url_for("categorias.listado"))


@categorias_bp.route("/baja/<int:categoria_id>", methods=["POST"])
@login_required
def baja(categoria_id):

    categoria = obtener_categoria(categoria_id)

    if categoria is None:

        flash("Categoría no encontrada.", "error")

    else:

        desactivar_categoria(categoria_id)

        flash(
            "Categoría desactivada.",
            "success"
        )

    return redirect(url_for("categorias.listado"))