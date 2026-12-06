from database import get_db


def listar_categorias():

    db = get_db()

    return db.execute("""
        SELECT *
        FROM categorias
        WHERE activo = 1
        ORDER BY nombre
    """).fetchall()


def obtener_categoria(categoria_id):

    db = get_db()

    return db.execute("""
        SELECT *
        FROM categorias
        WHERE id = ?
    """, (categoria_id,)).fetchone()


def crear_categoria(nombre, descripcion):

    db = get_db()

    db.execute("""
        INSERT INTO categorias (
            nombre,
            descripcion
        )
        VALUES (?, ?)
    """, (nombre, descripcion))

    db.commit()


def actualizar_categoria(
    categoria_id,
    nombre,
    descripcion
):

    db = get_db()

    db.execute("""
        UPDATE categorias
        SET
            nombre = ?,
            descripcion = ?
        WHERE id = ?
    """, (
        nombre,
        descripcion,
        categoria_id
    ))

    db.commit()


def desactivar_categoria(categoria_id):

    db = get_db()

    db.execute("""
        UPDATE categorias
        SET activo = 0
        WHERE id = ?
    """, (categoria_id,))

    db.commit()