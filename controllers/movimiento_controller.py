from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from controllers.auth_controller import login_required

from models.insumo_model import listar_insumos

from models.movimiento_model import (
    listar_movimientos
)

from services.inventario_service import (
    registrar_movimiento
)


movimientos_bp = Blueprint(
    "movimientos",
    __name__,
    url_prefix="/movimientos"
)


@movimientos_bp.route("/ajuste", methods=["GET", "POST"])
@login_required
def ajuste():

    insumos = listar_insumos()

    if request.method == "POST":

        try:

            insumo_id = int(
                request.form.get("insumo_id", "")
            )

            tipo = request.form.get("tipo", "")

            cantidad = int(
                request.form.get("cantidad", "")
            )

            motivo = request.form.get(
                "motivo", ""
            ).strip()

            if not motivo:
                raise ValueError("Debes indicar un motivo.")

            usuario_id = session["usuario_id"]

            registrar_movimiento(
                insumo_id,
                usuario_id,
                tipo,
                cantidad,
                motivo
            )

            flash(
                "Movimiento registrado correctamente.",
                "success"
            )

            return redirect(
                url_for("movimientos.historial")
            )

        except (ValueError, TypeError) as error:

            flash(str(error), "error")

    return render_template(
        "inventario/ajuste_stock.html",
        insumos=insumos
    )


@movimientos_bp.route("/")
@login_required
def historial():

    movimientos = listar_movimientos()

    return render_template(
        "inventario/movimientos.html",
        movimientos=movimientos
    )