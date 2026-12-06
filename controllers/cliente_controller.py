import sqlite3
from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from controllers.auth_controller import login_required

from models.cliente_model import (
    listar_clientes,
    obtener_cliente,
    crear_cliente,
    actualizar_cliente,
    dar_baja_cliente
)

clientes_bp = Blueprint(
    "clientes",
    __name__,
    url_prefix="/clientes"
)


def leer_formulario():
    """Lee y normaliza los datos del formulario."""

    return {
        "nombre": request.form.get("nombre", "").strip(),
        "telefono": request.form.get("telefono", "").strip(),
        "email": request.form.get("email", "").strip().lower(),
        "direccion": request.form.get("direccion", "").strip(),
        "observaciones": request.form.get("observaciones", "").strip(),
    }


def validar(datos):
    """Devuelve una lista de errores según las restricciones de schema.sql."""

    errores = []

    # nombre TEXT NOT NULL
    if not datos["nombre"]:
        errores.append("El nombre es obligatorio.")

    # telefono TEXT NOT NULL
    if not datos["telefono"]:
        errores.append("El teléfono es obligatorio.")

    # email TEXT NOT NULL UNIQUE
    if not datos["email"]:
        errores.append("El email es obligatorio.")
    elif "@" not in datos["email"]:
        errores.append("El email no tiene un formato válido.")

    return errores


def mensaje_integridad(error):
    """Traduce un IntegrityError de SQLite a un mensaje para el usuario."""

    if "clientes.email" in str(error):
        return (
            "Ya existe un cliente con ese email "
            "(puede estar dado de baja)."
        )

    return "No se pudo guardar el cliente: los datos no son válidos."


def formatear_fecha(texto):
    """Convierte 'AAAA-MM-DD HH:MM:SS' en 'DD/MM/AAAA HH:MM'."""

    try:
        fecha = datetime.strptime(texto, "%Y-%m-%d %H:%M:%S")
        return fecha.strftime("%d/%m/%Y %H:%M")
    except (TypeError, ValueError):
        return texto or "-"


@clientes_bp.route("/")
@login_required
def listado():

    clientes = listar_clientes()

    return render_template(
        "clientes/listado.html",
        clientes=clientes
    )


@clientes_bp.route("/<int:cliente_id>")
@login_required
def ver(cliente_id):

    cliente = obtener_cliente(cliente_id)

    if cliente is None or cliente["activo"] == 0:

        flash("Cliente no encontrado.", "error")

        return redirect(url_for("clientes.listado"))

    return render_template(
        "clientes/detalle.html",
        cliente=cliente,
        fecha_creacion=formatear_fecha(cliente["fecha_creacion"])
    )


@clientes_bp.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():

    if request.method == "POST":

        datos = leer_formulario()
        errores = validar(datos)

        if not errores:

            try:
                crear_cliente(
                    datos["nombre"],
                    datos["telefono"],
                    datos["email"],
                    datos["direccion"],
                    datos["observaciones"]
                )

            except sqlite3.IntegrityError as error:
                errores.append(mensaje_integridad(error))

            else:
                flash("Cliente registrado correctamente.", "success")
                return redirect(url_for("clientes.listado"))

        # Hay errores: se vuelve a mostrar el formulario con lo escrito
        for error in errores:
            flash(error, "error")

        return render_template(
            "clientes/formulario.html",
            cliente=datos,
            es_nuevo=True,
            cliente_id=None
        )

    return render_template(
        "clientes/formulario.html",
        cliente=None,
        es_nuevo=True,
        cliente_id=None
    )


@clientes_bp.route("/editar/<int:cliente_id>", methods=["GET", "POST"])
@login_required
def editar(cliente_id):

    cliente = obtener_cliente(cliente_id)

    if cliente is None or cliente["activo"] == 0:

        flash("Cliente no encontrado.", "error")

        return redirect(url_for("clientes.listado"))

    if request.method == "POST":

        datos = leer_formulario()
        errores = validar(datos)

        if not errores:

            try:
                actualizar_cliente(
                    cliente_id,
                    datos["nombre"],
                    datos["telefono"],
                    datos["email"],
                    datos["direccion"],
                    datos["observaciones"]
                )

            except sqlite3.IntegrityError as error:
                errores.append(mensaje_integridad(error))

            else:
                flash("Cliente actualizado correctamente.", "success")
                # Se vuelve a la ficha del cliente, de donde se llegó a editar
                return redirect(url_for("clientes.ver", cliente_id=cliente_id))

        for error in errores:
            flash(error, "error")

        return render_template(
            "clientes/formulario.html",
            cliente=datos,
            es_nuevo=False,
            cliente_id=cliente_id
        )

    return render_template(
        "clientes/formulario.html",
        cliente=cliente,
        es_nuevo=False,
        cliente_id=cliente_id
    )


@clientes_bp.route("/baja/<int:cliente_id>", methods=["POST"])
@login_required
def baja(cliente_id):

    cliente = obtener_cliente(cliente_id)

    if cliente is None or cliente["activo"] == 0:

        flash("Cliente no encontrado.", "error")

    else:

        dar_baja_cliente(cliente_id)

        flash("Cliente dado de baja correctamente.", "success")

    return redirect(url_for("clientes.listado"))