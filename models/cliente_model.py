from database import get_db


def listar_clientes():

    db = get_db()

    return db.execute("""
        SELECT *
        FROM clientes
        WHERE activo = 1
        ORDER BY nombre
    """).fetchall()


def obtener_cliente(cliente_id):

    db = get_db()

    return db.execute("""
        SELECT *
        FROM clientes
        WHERE id = ?
    """, (cliente_id,)).fetchone()


def crear_cliente(
    nombre,
    telefono,
    email,
    direccion,
    observaciones
):

    db = get_db()

    db.execute("""
        INSERT INTO clientes (
            nombre,
            telefono,
            email,
            direccion,
            observaciones
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        nombre,
        telefono,
        email,
        direccion,
        observaciones
    ))

    db.commit()


def actualizar_cliente(
    cliente_id,
    nombre,
    telefono,
    email,
    direccion,
    observaciones
):

    db = get_db()

    db.execute("""
        UPDATE clientes
        SET
            nombre = ?,
            telefono = ?,
            email = ?,
            direccion = ?,
            observaciones = ?
        WHERE id = ?
    """, (
        nombre,
        telefono,
        email,
        direccion,
        observaciones,
        cliente_id
    ))

    db.commit()


def dar_baja_cliente(cliente_id):

    db = get_db()

    db.execute("""
        UPDATE clientes
        SET activo = 0
        WHERE id = ?
    """, (cliente_id,))

    db.commit()