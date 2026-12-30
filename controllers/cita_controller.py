from datetime import datetime
import sqlite3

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
from database import get_db
from services import agenda_service


citas_bp = Blueprint("citas", __name__, url_prefix="/citas")


def _leer_insumos_del_formulario(formulario):
    """
    Lee campos con nombre insumo_ID.
    Ejemplo: insumo_3 = 2 significa reservar dos unidades del insumo 3.
    """
    seleccion = []

    for nombre_campo, valor in formulario.items():
        if not nombre_campo.startswith("insumo_"):
            continue

        cantidad_texto = (valor or "").strip()

        # Un campo vacío significa que el usuario no seleccionó ese insumo.
        if cantidad_texto == "":
            continue

        try:
            insumo_id = int(nombre_campo.replace("insumo_", "", 1))
            cantidad = int(cantidad_texto)
        except ValueError:
            raise ValueError("La selección o cantidad de un insumo no es válida.")

        if cantidad <= 0:
            raise ValueError("Las cantidades de insumos deben ser mayores que cero.")

        seleccion.append({
            "insumo_id": insumo_id,
            "cantidad": cantidad
        })

    return seleccion


@citas_bp.route("/")
@login_required
def listado():
    db = get_db()
    citas = agenda_service.listar_citas(db)
    return render_template("agenda/listado.html", citas=citas)


@citas_bp.route("/nueva", methods=["GET", "POST"])
@login_required
def nueva():
    db = get_db()

    if request.method == "POST":
        try:
            cliente_id = int(request.form.get("cliente_id", ""))
            servicio_id = int(request.form.get("servicio_id", ""))
            usuario_id = int(request.form.get("usuario_id", ""))
            fecha = (request.form.get("fecha") or "").strip()
            hora = (request.form.get("hora") or "").strip()
            duracion_minutos = int(request.form.get("duracion_minutos", "60"))
            descripcion = (request.form.get("descripcion") or "").strip()
            insumos = _leer_insumos_del_formulario(request.form)

            if not fecha or not hora:
                raise ValueError("Debes indicar la fecha y la hora de la cita.")

            datetime.strptime(fecha, "%Y-%m-%d")
            datetime.strptime(hora, "%H:%M")

            agenda_service.crear_cita(
                db,
                cliente_id,
                servicio_id,
                usuario_id,
                fecha,
                hora,
                duracion_minutos,
                descripcion,
                insumos
            )

            flash("La cita se ha registrado y sus insumos han quedado reservados.", "success")
            return redirect(url_for("citas.listado"))

        except (ValueError, TypeError) as error:
            db.rollback()
            flash(str(error), "error")

        except sqlite3.IntegrityError:
            db.rollback()
            flash(
                "No se pudo guardar la cita. Comprueba que el empleado no tenga otra cita en ese horario.",
                "error"
            )

        except Exception:
            db.rollback()
            flash("Se ha producido un error al registrar la cita.", "error")

    clientes, servicios, usuarios = agenda_service.obtener_datos_formulario(db)

    insumos_disponibles = agenda_service.obtener_insumos_disponibles(db)


    return render_template(
    "agenda/formulario.html",
    clientes=clientes,
    servicios=servicios,
    usuarios=usuarios,
    insumos=insumos_disponibles,
    )

@citas_bp.route("/detalle/<int:cita_id>")
@login_required
def detalle(cita_id):
    db = get_db()
    cita = agenda_service.obtener_cita(db, cita_id)

    if cita is None:
        flash("La cita solicitada no existe.", "error")
        return redirect(url_for("citas.listado"))

    insumos = agenda_service.obtener_insumos_de_cita(db, cita_id)

    return render_template(
        "agenda/detalle.html",
        cita=cita,
        insumos=insumos
    )


@citas_bp.route("/reprogramar/<int:cita_id>", methods=["GET", "POST"])
@login_required
def reprogramar(cita_id):
    db = get_db()
    cita = agenda_service.obtener_cita(db, cita_id)

    if cita is None:
        flash("La cita solicitada no existe.", "error")
        return redirect(url_for("citas.listado"))

    if request.method == "POST":
        try:
            fecha = (request.form.get("fecha") or "").strip()
            hora = (request.form.get("hora") or "").strip()

            if not fecha or not hora:
                raise ValueError("Debes indicar la nueva fecha y hora.")

            datetime.strptime(fecha, "%Y-%m-%d")
            datetime.strptime(hora, "%H:%M")

            agenda_service.reprogramar_cita(db, cita_id, fecha, hora)

            flash("La cita se ha reprogramado correctamente. Sus reservas se mantienen.", "success")
            return redirect(url_for("citas.detalle", cita_id=cita_id))

        except ValueError as error:
            db.rollback()
            flash(str(error), "error")

        except sqlite3.IntegrityError:
            db.rollback()
            flash("Ya existe una cita para ese empleado en ese horario.", "error")

        except Exception:
            db.rollback()
            flash("Se ha producido un error al reprogramar la cita.", "error")

    return render_template("agenda/reprogramar.html", cita=cita)


@citas_bp.route("/cancelar/<int:cita_id>", methods=["POST"])
@login_required
def cancelar(cita_id):
    db = get_db()

    try:
        agenda_service.cancelar_cita(db, cita_id)
        flash("La cita se ha cancelado y las reservas de insumos se han liberado.", "success")

    except ValueError as error:
        db.rollback()
        flash(str(error), "error")

    except Exception:
        db.rollback()
        flash("Se ha producido un error al cancelar la cita.", "error")

    return redirect(url_for("citas.listado"))


@citas_bp.route("/finalizar/<int:cita_id>", methods=["POST"])
@login_required
def finalizar(cita_id):

    db = get_db()

    try:
        usuario_id = session.get("usuario_id")

        if usuario_id is None:
            flash("Debes iniciar sesión para realizar esta acción.", "error")
            return redirect(url_for("auth.login"))

        agenda_service.finalizar_trabajo(
            db,
            cita_id,
            usuario_id
        )

        flash(
            "El trabajo se ha finalizado correctamente y los insumos "
            "han sido descontados del inventario.",
            "success"
        )

    except ValueError as error:
        db.rollback()
        flash(str(error), "error")

    except Exception:
        db.rollback()
        flash(
            "Se ha producido un error al finalizar el trabajo.",
            "error"
        )

    return redirect(
        url_for("citas.detalle", cita_id=cita_id)
    )
