from database import get_db


def listar_insumos():

    db = get_db()

    return db.execute("""
        SELECT
            i.*,
            c.nombre AS categoria_nombre
        FROM insumos i
        INNER JOIN categorias c
            ON i.categoria_id = c.id
        WHERE i.activo = 1
        ORDER BY i.nombre
    """).fetchall()


def obtener_insumo(insumo_id):

    db = get_db()

    return db.execute("""
        SELECT *
        FROM insumos
        WHERE id = ?
    """, (insumo_id,)).fetchone()


def crear_insumo(
    nombre,
    descripcion,
    categoria_id,
    precio,
    stock_minimo
):

    db = get_db()

    cursor = db.execute("""
        INSERT INTO insumos (
            nombre,
            descripcion,
            categoria_id,
            precio,
            stock_minimo
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        nombre,
        descripcion,
        categoria_id,
        precio,
        stock_minimo
    ))

    db.commit()

    return cursor.lastrowid


def actualizar_insumo(
    insumo_id,
    nombre,
    descripcion,
    categoria_id,
    precio,
    stock_minimo
):

    db = get_db()

    db.execute("""
        UPDATE insumos
        SET
            nombre = ?,
            descripcion = ?,
            categoria_id = ?,
            precio = ?,
            stock_minimo = ?
        WHERE id = ?
    """, (
        nombre,
        descripcion,
        categoria_id,
        precio,
        stock_minimo,
        insumo_id
    ))

    db.commit()


def desactivar_insumo(insumo_id):

    db = get_db()

    db.execute("""
        UPDATE insumos
        SET activo = 0
        WHERE id = ?
    """, (insumo_id,))

    db.commit()


def listar_insumos_disponibles_para_reserva(db):
    """
    Devuelve insumos activos junto con el stock que todavía puede reservarse.
    Se recibe db para reutilizar la conexión/transacción actual.
    """
    return db.execute("""
        SELECT
            i.id,
            i.nombre,
            i.precio,
            i.stock_actual,
            i.stock_reservado,
            (i.stock_actual - i.stock_reservado) AS stock_disponible,
            c.nombre AS categoria_nombre
        FROM insumos i
        INNER JOIN categorias c ON c.id = i.categoria_id
        WHERE i.activo = 1
        ORDER BY i.nombre
    """).fetchall()
