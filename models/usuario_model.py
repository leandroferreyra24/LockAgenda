from database import get_db


def obtener_usuario_por_email(email):

    db = get_db()

    usuario = db.execute("""
        SELECT *
        FROM usuarios
        WHERE email = ?
    """, (email,)).fetchone()

    return usuario