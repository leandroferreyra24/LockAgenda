from database import get_db


def listar_movimientos():

    db = get_db()

    return db.execute("""
        SELECT
            m.*,
            i.nombre AS insumo_nombre,
            u.nombre AS usuario_nombre
        FROM movimientos m

        INNER JOIN insumos i
            ON m.insumo_id = i.id

        INNER JOIN usuarios u
            ON m.usuario_id = u.id

        ORDER BY m.fecha DESC, m.id DESC
    """).fetchall()


def listar_movimientos_insumo(insumo_id):

    db = get_db()

    return db.execute("""
        SELECT
            m.*,
            u.nombre AS usuario_nombre
        FROM movimientos m

        INNER JOIN usuarios u
            ON m.usuario_id = u.id

        WHERE m.insumo_id = ?

        ORDER BY m.fecha DESC, m.id DESC
    """, (insumo_id,)).fetchall()