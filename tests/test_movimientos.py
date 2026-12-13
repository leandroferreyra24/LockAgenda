import pytest

from services.inventario_service import registrar_movimiento


def preparar_inventario(client):

    from database import get_db

    with client.application.app_context():

        db = get_db()

        db.execute("""
            INSERT INTO categorias (nombre)
            VALUES (?)
        """, ("Categoría prueba",))

        categoria = db.execute("""
            SELECT id
            FROM categorias
            WHERE nombre = ?
        """, ("Categoría prueba",)).fetchone()

        db.execute("""
            INSERT INTO insumos (
                nombre,
                categoria_id,
                precio
            )
            VALUES (?, ?, ?)
        """, (
            "Insumo prueba",
            categoria["id"],
            10
        ))

        db.commit()

        insumo = db.execute("""
            SELECT id
            FROM insumos
            WHERE nombre = ?
        """, ("Insumo prueba",)).fetchone()

        usuario = db.execute("""
            SELECT id
            FROM usuarios
            WHERE email = ?
        """, ("admin@lockagenda.local",)).fetchone()

        return insumo["id"], usuario["id"]


def test_entrada_stock(client):

    insumo_id, usuario_id = preparar_inventario(client)

    with client.application.app_context():

        stock = registrar_movimiento(
            insumo_id,
            usuario_id,
            "ENTRADA",
            20,
            "Compra inicial"
        )

        assert stock == 20


def test_ajuste_negativo(client):

    insumo_id, usuario_id = preparar_inventario(client)

    with client.application.app_context():

        registrar_movimiento(
            insumo_id,
            usuario_id,
            "ENTRADA",
            20,
            "Compra inicial"
        )

        stock = registrar_movimiento(
            insumo_id,
            usuario_id,
            "AJUSTE",
            -5,
            "Recuento físico"
        )

        assert stock == 15


def test_rechazar_stock_negativo(client):

    insumo_id, usuario_id = preparar_inventario(client)

    with client.application.app_context():

        with pytest.raises(ValueError):

            registrar_movimiento(
                insumo_id,
                usuario_id,
                "AJUSTE",
                -10,
                "Ajuste incorrecto"
            )


def test_movimiento_no_se_guarda_si_falla(client):

    insumo_id, usuario_id = preparar_inventario(client)

    with client.application.app_context():

        from database import get_db

        db = get_db()

        with pytest.raises(ValueError):

            registrar_movimiento(
                insumo_id,
                usuario_id,
                "AJUSTE",
                -10,
                "Movimiento rechazado"
            )

        total = db.execute("""
            SELECT COUNT(*) AS total
            FROM movimientos
            WHERE insumo_id = ?
        """, (insumo_id,)).fetchone()["total"]

        assert total == 0
        