from database import get_db


def listar_servicios():

    db = get_db()

    return db.execute("""
        SELECT *
        FROM servicios
        WHERE activo = 1
        ORDER BY nombre
    """).fetchall()


def obtener_servicio(servicio_id):

    db = get_db()

    return db.execute("""
        SELECT *
        FROM servicios
        WHERE id = ?
    """, (servicio_id,)).fetchone()


def crear_servicio(nombre, descripcion, tarifa):

    db = get_db()

    db.execute("""
        INSERT INTO servicios (
            nombre,
            descripcion,
            tarifa
        )
        VALUES (?, ?, ?)
    """, (
        nombre,
        descripcion,
        tarifa
    ))

    db.commit()


def actualizar_servicio(
    servicio_id,
    nombre,
    descripcion,
    tarifa
):

    db = get_db()

    db.execute("""
        UPDATE servicios
        SET
            nombre = ?,
            descripcion = ?,
            tarifa = ?
        WHERE id = ?
    """, (
        nombre,
        descripcion,
        tarifa,
        servicio_id
    ))

    db.commit()


def desactivar_servicio(servicio_id):

    db = get_db()

    db.execute("""
        UPDATE servicios
        SET activo = 0
        WHERE id = ?
    """, (servicio_id,))

    db.commit()