def test_crear_servicio(client):

    from database import get_db

    with client.application.app_context():

        db = get_db()

        db.execute("""
            INSERT INTO servicios (
                nombre,
                descripcion,
                tarifa
            )
            VALUES (?, ?, ?)
        """, (
            "Cambio de bombín",
            "Sustitución de bombín",
            65.00
        ))

        db.commit()

        servicio = db.execute("""
            SELECT *
            FROM servicios
            WHERE nombre = ?
        """, ("Cambio de bombín",)).fetchone()

        assert servicio is not None

        assert servicio["tarifa"] == 65.00


def test_tarifa_negativa_rechazada(client):

    import sqlite3

    from database import get_db

    with client.application.app_context():

        db = get_db()

        try:

            db.execute("""
                INSERT INTO servicios (
                    nombre,
                    tarifa
                )
                VALUES (?, ?)
            """, (
                "Servicio incorrecto",
                -10
            ))

            db.commit()

            assert False, "Se aceptó una tarifa negativa."

        except sqlite3.IntegrityError:

            db.rollback()