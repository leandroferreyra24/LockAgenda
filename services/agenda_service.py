from datetime import datetime, timedelta

from models.cita_insumo_model import (
    asociar_insumos_cita,
    obtener_insumos_cita,
)

from models.insumo_model import listar_insumos_disponibles_para_reserva
from services.stock_service import descontar_insumos

def comprobar_solapamiento(
    db,
    usuario_id,
    fecha,
    hora,
    duracion_minutos,
    excluir_cita_id=None
):
    """Comprueba si el empleado tiene otra cita confirmada que se solape."""
    try:
        nuevo_inicio = datetime.strptime(
            f"{fecha} {hora}", "%Y-%m-%d %H:%M"
        )
    except (TypeError, ValueError):
        raise ValueError("La fecha o la hora no tienen un formato válido.")

    nuevo_fin = nuevo_inicio + timedelta(minutes=duracion_minutos)

    consulta = """
        SELECT id, fecha, hora, duracion_minutos
        FROM citas
        WHERE usuario_id = ? AND estado = 'CONFIRMADA'
    """
    parametros = [usuario_id]

    if excluir_cita_id is not None:
        consulta += " AND id != ?"
        parametros.append(excluir_cita_id)

    for cita in db.execute(consulta, parametros).fetchall():
        inicio_existente = datetime.strptime(
            f"{cita['fecha']} {cita['hora']}", "%Y-%m-%d %H:%M"
        )
        fin_existente = inicio_existente + timedelta(
            minutes=cita["duracion_minutos"]
        )

        if nuevo_inicio < fin_existente and nuevo_fin > inicio_existente:
            return False

    return True


def listar_citas(db):
    consulta = """
        SELECT
            c.id, c.cliente_id, c.servicio_id, c.usuario_id,
            c.fecha, c.hora, c.duracion_minutos, c.descripcion, c.estado,
            cl.nombre AS cliente_nombre,
            s.nombre AS servicio_nombre,
            u.nombre AS empleado_nombre,
            u.apellido AS empleado_apellido
        FROM citas c
        INNER JOIN clientes cl ON c.cliente_id = cl.id
        INNER JOIN servicios s ON c.servicio_id = s.id
        INNER JOIN usuarios u ON c.usuario_id = u.id
        ORDER BY c.fecha DESC, c.hora DESC
    """
    return db.execute(consulta).fetchall()


def obtener_cita(db, cita_id):
    consulta = """
        SELECT
            c.*,
            cl.nombre AS cliente_nombre,
            cl.telefono AS cliente_telefono,
            s.nombre AS servicio_nombre,
            u.nombre AS empleado_nombre,
            u.apellido AS empleado_apellido
        FROM citas c
        INNER JOIN clientes cl ON c.cliente_id = cl.id
        INNER JOIN servicios s ON c.servicio_id = s.id
        INNER JOIN usuarios u ON c.usuario_id = u.id
        WHERE c.id = ?
    """
    return db.execute(consulta, (cita_id,)).fetchone()


def obtener_datos_formulario(db):
    clientes = db.execute("""
        SELECT id, nombre FROM clientes
        WHERE activo = 1 ORDER BY nombre
    """).fetchall()

    servicios = db.execute("""
        SELECT id, nombre FROM servicios
        WHERE activo = 1 ORDER BY nombre
    """).fetchall()

    usuarios = db.execute("""
        SELECT id, nombre, apellido, email FROM usuarios
        WHERE activo = 1 ORDER BY nombre
    """).fetchall()

    return clientes, servicios, usuarios


def obtener_insumos_disponibles(db):
    """Lista insumos activos y calcula cuánto stock se puede reservar."""
    return listar_insumos_disponibles_para_reserva(db)


def obtener_insumos_de_cita(db, cita_id):
    return obtener_insumos_cita(db, cita_id)


def _validar_insumos(db, insumos):
    """
    Valida la lista recibida del formulario.
    El formato esperado es:
    [{"insumo_id": 1, "cantidad": 2}, ...]
    """
    if insumos is None:
        return []

    if not isinstance(insumos, list):
        raise ValueError("La selección de insumos no es válida.")

    normalizados = []
    ids_vistos = set()

    for item in insumos:
        try:
            insumo_id = int(item["insumo_id"])
            cantidad = int(item["cantidad"])
        except (KeyError, TypeError, ValueError):
            raise ValueError("Debes indicar un insumo y una cantidad válida.")

        if insumo_id <= 0 or cantidad <= 0:
            raise ValueError("La cantidad de cada insumo debe ser mayor que cero.")

        if insumo_id in ids_vistos:
            raise ValueError("No puedes seleccionar dos veces el mismo insumo.")

        ids_vistos.add(insumo_id)

        insumo = db.execute("""
            SELECT id, nombre, stock_actual, stock_reservado, activo
            FROM insumos
            WHERE id = ?
        """, (insumo_id,)).fetchone()

        if insumo is None or insumo["activo"] != 1:
            raise ValueError("Uno de los insumos seleccionados no existe o está inactivo.")

        disponible = insumo["stock_actual"] - insumo["stock_reservado"]

        if cantidad > disponible:
            raise ValueError(
                f"Stock insuficiente para '{insumo['nombre']}'. "
                f"Disponible: {disponible}; solicitado: {cantidad}."
            )

        normalizados.append({
            "insumo_id": insumo_id,
            "cantidad": cantidad,
            "nombre": insumo["nombre"]
        })

    return normalizados


def crear_cita(
    db,
    cliente_id,
    servicio_id,
    usuario_id,
    fecha,
    hora,
    duracion_minutos,
    descripcion=None,
    insumos=None
):
    """
    Crea la cita, guarda sus insumos y reserva el stock en una única
    transacción. Si una validación falla, no se guarda ninguna parte.
    """
    try:
        db.execute("BEGIN IMMEDIATE")

        if duracion_minutos <= 0:
            raise ValueError("La duración debe ser mayor que cero.")

        for tabla, identificador, mensaje in [
            ("clientes", cliente_id, "El cliente seleccionado no existe o está inactivo."),
            ("servicios", servicio_id, "El servicio seleccionado no existe o está inactivo."),
            ("usuarios", usuario_id, "El empleado seleccionado no existe o está inactivo.")
        ]:
            registro = db.execute(
                f"SELECT id FROM {tabla} WHERE id = ? AND activo = 1",
                (identificador,)
            ).fetchone()
            if registro is None:
                raise ValueError(mensaje)

        disponible = comprobar_solapamiento(
            db, usuario_id, fecha, hora, duracion_minutos
        )
        if not disponible:
            raise ValueError("El empleado ya tiene otra cita en ese horario.")

        insumos_validados = _validar_insumos(db, insumos or [])

        cursor = db.execute("""
            INSERT INTO citas (
                cliente_id, servicio_id, usuario_id, fecha, hora,
                duracion_minutos, descripcion, estado
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 'CONFIRMADA')
        """, (
            cliente_id, servicio_id, usuario_id, fecha, hora,
            duracion_minutos, descripcion
        ))
        cita_id = cursor.lastrowid

        asociar_insumos_cita(db, cita_id, insumos_validados)

        for item in insumos_validados:
            db.execute("""
                UPDATE insumos
                SET stock_reservado = stock_reservado + ?
                WHERE id = ?
            """, (item["cantidad"], item["insumo_id"]))

            # El movimiento deja constancia de la reserva. El stock_actual
            # no cambia hasta que el trabajo se finalice en el Sprint 4.
            stock = db.execute("""
                SELECT stock_actual FROM insumos WHERE id = ?
            """, (item["insumo_id"],)).fetchone()["stock_actual"]

            db.execute("""
                INSERT INTO movimientos (
                    insumo_id, usuario_id, tipo, cantidad,
                    stock_anterior, stock_nuevo, motivo
                )
                VALUES (?, ?, 'RESERVA', ?, ?, ?, ?)
            """, (
                item["insumo_id"], usuario_id, item["cantidad"],
                stock, stock,
                f"Reserva para la cita #{cita_id}"
            ))

        db.commit()
        return cita_id

    except Exception:
        db.rollback()
        raise


def reprogramar_cita(db, cita_id, fecha, hora):
    """Cambia fecha y hora sin alterar los insumos ni sus reservas."""
    try:
        db.execute("BEGIN IMMEDIATE")

        cita = db.execute("""
            SELECT * FROM citas WHERE id = ?
        """, (cita_id,)).fetchone()

        if cita is None:
            raise ValueError("La cita solicitada no existe.")

        if cita["estado"] != "CONFIRMADA":
            raise ValueError("Solo se pueden reprogramar citas confirmadas.")

        disponible = comprobar_solapamiento(
            db, cita["usuario_id"], fecha, hora,
            cita["duracion_minutos"], excluir_cita_id=cita_id
        )
        if not disponible:
            raise ValueError("El empleado ya tiene otra cita en ese horario.")

        db.execute("""
            UPDATE citas SET fecha = ?, hora = ? WHERE id = ?
        """, (fecha, hora, cita_id))

        db.commit()

    except Exception:
        db.rollback()
        raise


def cancelar_cita(db, cita_id):
    """
    Cancela una cita confirmada y libera sus reservas una sola vez.
    No borra la cita ni su histórico de insumos.
    """
    try:
        db.execute("BEGIN IMMEDIATE")

        cita = db.execute("""
            SELECT id, estado FROM citas WHERE id = ?
        """, (cita_id,)).fetchone()

        if cita is None:
            raise ValueError("La cita solicitada no existe.")

        if cita["estado"] != "CONFIRMADA":
            raise ValueError("La cita no está confirmada o ya fue cancelada.")

        asignaciones = obtener_insumos_cita(db, cita_id)

        for item in asignaciones:
            resultado = db.execute("""
                UPDATE insumos
                SET stock_reservado = stock_reservado - ?
                WHERE id = ? AND stock_reservado >= ?
            """, (
                item["cantidad"], item["insumo_id"], item["cantidad"]
            ))

            if resultado.rowcount != 1:
                raise ValueError(
                    f"No se pudo liberar correctamente la reserva de '{item['nombre']}'."
                )

        db.execute("""
            UPDATE citas SET estado = 'CANCELADA' WHERE id = ?
        """, (cita_id,))

        db.commit()

    except Exception:
        db.rollback()
        raise



def finalizar_trabajo(db, cita_id, usuario_id):
    """
    Finaliza una cita y descuenta sus insumos en una única transacción.
    """

    try:
        db.execute("BEGIN IMMEDIATE")

        cita = db.execute("""
            SELECT id, estado
            FROM citas
            WHERE id = ?
        """, (cita_id,)).fetchone()

        if cita is None:
            raise ValueError("La cita solicitada no existe.")

        if cita["estado"] != "CONFIRMADA":
            raise ValueError(
                "Solo se pueden finalizar citas confirmadas. "
                "La cita puede estar cancelada o ya finalizada."
            )

        # Descontar insumos y registrar movimientos.
        descontar_insumos(db, cita_id, usuario_id)

        # Cambiar estado y guardar la fecha real de finalización.
        resultado = db.execute("""
            UPDATE citas
            SET
                estado = 'FINALIZADA',
                fecha_finalizacion = CURRENT_TIMESTAMP
            WHERE id = ?
                AND estado = 'CONFIRMADA'
        """, (cita_id,))

        if resultado.rowcount != 1:
            raise ValueError("No se pudo finalizar la cita.")

        db.commit()

    except Exception:
        db.rollback()
        raise
