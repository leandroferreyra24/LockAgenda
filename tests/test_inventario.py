def test_crear_categoria_y_insumo(client):

    from database import get_db

    with client.application.app_context():

        db = get_db()

        db.execute("""
            INSERT INTO categorias (nombre)
            VALUES (?)
        """, ("Chips",))

        db.commit()

        categoria = db.execute("""
            SELECT id
            FROM categorias
            WHERE nombre = ?
        """, ("Chips",)).fetchone()

        db.execute("""
            INSERT INTO insumos (
                nombre,
                categoria_id,
                precio,
                stock_minimo
            )
            VALUES (?, ?, ?, ?)
        """, (
            "Chip A",
            categoria["id"],
            12.50,
            3
        ))

        db.commit()

        insumo = db.execute("""
            SELECT *
            FROM insumos
            WHERE nombre = ?
        """, ("Chip A",)).fetchone()

        assert insumo is not None

        assert insumo["stock_actual"] == 0

        assert insumo["stock_reservado"] == 0


def test_rechazar_categoria_inexistente(client):

    from database import get_db
    import sqlite3

    with client.application.app_context():

        db = get_db()

        try:

            db.execute("""
                INSERT INTO insumos (
                    nombre,
                    categoria_id,
                    precio
                )
                VALUES (?, ?, ?)
            """, (
                "Insumo incorrecto",
                999,
                10
            ))

            db.commit()

            assert False, "Se aceptó una categoría inexistente."

        except sqlite3.IntegrityError:

            db.rollback()