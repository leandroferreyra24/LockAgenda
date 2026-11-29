from database import get_db


def obtener_empresa():

    db = get_db()

    return db.execute("""
        SELECT *
        FROM empresa
        WHERE id = 1
    """).fetchone()


def crear_empresa(datos):

    db = get_db()

    db.execute("""
        INSERT INTO empresa (
            id,
            razon_social,
            identificacion_fiscal,
            direccion,
            telefono,
            email,
            logo
        )
        VALUES (1, ?, ?, ?, ?, ?, ?)
    """, (
        datos["razon_social"],
        datos["identificacion_fiscal"],
        datos["direccion"],
        datos["telefono"],
        datos["email"],
        datos["logo"]
    ))

    db.commit()


def actualizar_empresa(datos):

    db = get_db()

    db.execute("""
        UPDATE empresa
        SET razon_social = ?,
            identificacion_fiscal = ?,
            direccion = ?,
            telefono = ?,
            email = ?,
            logo = ?
        WHERE id = 1
    """, (
        datos["razon_social"],
        datos["identificacion_fiscal"],
        datos["direccion"],
        datos["telefono"],
        datos["email"],
        datos["logo"]
    ))

    db.commit()