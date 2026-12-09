from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from controllers.auth_controller import login_required

from models.insumo_model import (
    listar_insumos,
    obtener_insumo,
    crear_insumo,
    actualizar_insumo,
    desactivar_insumo
)

from models.categoria_model import listar_categorias


insumos_bp = Blueprint(
    "insumos",
    __name__,
    url_prefix="/inventario"
)


@insumos_bp.route("/")
@login_required
def listado():

    insumos = listar_insumos()

    return render_template(
        "inventario/listado.html",
        insumos=insumos
    )


@insumos_bp.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():

    categorias = listar_categorias()

    if request.method == "POST":

        nombre = request.form.get(
            "nombre", ""
        ).strip()

        categoria_id = request.form.get("categoria_id")

        try:

            precio = float(request.form.get("precio", ""))

            stock_minimo = int(
                request.form.get("stock_minimo", "0")
            )

            if not nombre:
                raise ValueError("El nombre es obligatorio.")

            if not categoria_id:
                raise ValueError("Debes seleccionar una categoría.")

            if precio < 0 or stock_minimo < 0:
                raise ValueError("Los valores no pueden ser negativos.")

            categoria_valida = any(
                str(c["id"]) == categoria_id
                for c in categorias
            )

            if not categoria_valida:
                raise ValueError("La categoría no es válida.")

            crear_insumo(
                nombre,
                request.form.get("descripcion", "").strip(),
                int(categoria_id),
                precio,
                stock_minimo
            )

            flash(
                "Insumo registrado correctamente.",
                "success"
            )

            return redirect(url_for("insumos.listado"))

        except ValueError as error:

            flash(str(error), "error")

    return render_template(
        "inventario/formulario.html",
        insumo=None,
        categorias=categorias
    )


@insumos_bp.route("/editar/<int:insumo_id>",
                  methods=["GET", "POST"])
@login_required
def editar(insumo_id):

    insumo = obtener_insumo(insumo_id)

    categorias = listar_categorias()

    if insumo is None or insumo["activo"] == 0:

        flash("Insumo no encontrado.", "error")

        return redirect(url_for("insumos.listado"))

    if request.method == "POST":

        try:

            nombre = request.form.get(
                "nombre", ""
            ).strip()

            precio = float(request.form.get("precio", ""))

            stock_minimo = int(
                request.form.get("stock_minimo", "0")
            )

            categoria_id = int(
                request.form.get("categoria_id", "")
            )

            if not nombre:
                raise ValueError("El nombre es obligatorio.")

            if precio < 0 or stock_minimo < 0:
                raise ValueError("No se admiten valores negativos.")

            categoria_valida = any(
                c["id"] == categoria_id
                for c in categorias
            )

            if not categoria_valida:
                raise ValueError("La categoría no es válida.")

            actualizar_insumo(
                insumo_id,
                nombre,
                request.form.get("descripcion", "").strip(),
                categoria_id,
                precio,
                stock_minimo
            )

            flash("Insumo actualizado.", "success")

            return redirect(url_for("insumos.listado"))

        except ValueError as error:

            flash(str(error), "error")

    return render_template(
        "inventario/formulario.html",
        insumo=insumo,
        categorias=categorias
    )


@insumos_bp.route("/baja/<int:insumo_id>", methods=["POST"])
@login_required
def baja(insumo_id):

    insumo = obtener_insumo(insumo_id)

    if insumo is None:

        flash("Insumo no encontrado.", "error")

    elif insumo["stock_reservado"] > 0:

        flash(
            "No se puede dar de baja un insumo con stock reservado.",
            "error"
        )

    else:

        desactivar_insumo(insumo_id)

        flash("Insumo dado de baja.", "success")

    return redirect(url_for("insumos.listado"))