from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from controllers.auth_controller import login_required

from models.servicio_model import (
    listar_servicios,
    obtener_servicio,
    crear_servicio,
    actualizar_servicio,
    desactivar_servicio
)


servicios_bp = Blueprint(
    "servicios",
    __name__,
    url_prefix="/servicios"
)


@servicios_bp.route("/")
@login_required
def listado():

    servicios = listar_servicios()

    return render_template(
        "servicios/listado.html",
        servicios=servicios
    )


@servicios_bp.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():

    if request.method == "POST":

        nombre = request.form.get(
            "nombre", ""
        ).strip()

        descripcion = request.form.get(
            "descripcion", ""
        ).strip()

        try:

            tarifa = float(
                request.form.get("tarifa", "")
            )

            if not nombre:
                raise ValueError("El nombre es obligatorio.")

            if tarifa < 0:
                raise ValueError("La tarifa no puede ser negativa.")

            crear_servicio(
                nombre,
                descripcion,
                tarifa
            )

            flash(
                "Servicio registrado correctamente.",
                "success"
            )

            return redirect(url_for("servicios.listado"))

        except ValueError as error:

            flash(str(error), "error")

    return render_template(
        "servicios/formulario.html",
        servicio=None
    )


@servicios_bp.route("/editar/<int:servicio_id>",
                    methods=["GET", "POST"])
@login_required
def editar(servicio_id):

    servicio = obtener_servicio(servicio_id)

    if servicio is None or servicio["activo"] == 0:

        flash("Servicio no encontrado.", "error")

        return redirect(url_for("servicios.listado"))

    if request.method == "POST":

        try:

            nombre = request.form.get(
                "nombre", ""
            ).strip()

            descripcion = request.form.get(
                "descripcion", ""
            ).strip()

            tarifa = float(
                request.form.get("tarifa", "")
            )

            if not nombre:
                raise ValueError("El nombre es obligatorio.")

            if tarifa < 0:
                raise ValueError("La tarifa no puede ser negativa.")

            actualizar_servicio(
                servicio_id,
                nombre,
                descripcion,
                tarifa
            )

            flash(
                "Servicio actualizado.",
                "success"
            )

            return redirect(url_for("servicios.listado"))

        except ValueError as error:

            flash(str(error), "error")

    return render_template(
        "servicios/formulario.html",
        servicio=servicio
    )


@servicios_bp.route("/baja/<int:servicio_id>", methods=["POST"])
@login_required
def baja(servicio_id):

    servicio = obtener_servicio(servicio_id)

    if servicio is None:

        flash("Servicio no encontrado.", "error")

    else:

        desactivar_servicio(servicio_id)

        flash(
            "Servicio desactivado.",
            "success"
        )

    return redirect(url_for("servicios.listado"))