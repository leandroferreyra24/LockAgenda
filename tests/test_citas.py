from services import agenda_service
from database import get_db


def preparar_datos(db, stock=10):
    db.execute("INSERT INTO categorias (nombre) VALUES (?)", ("Categoria citas",))
    categoria_id = db.execute(
        "SELECT id FROM categorias WHERE nombre = ?", ("Categoria citas",)
    ).fetchone()["id"]

    db.execute("""
        INSERT INTO insumos (nombre, categoria_id, precio, stock_actual, stock_minimo)
        VALUES (?, ?, ?, ?, ?)
    """, ("Cilindro de prueba", categoria_id, 15, stock, 1))
    insumo_id = db.execute(
        "SELECT id FROM insumos WHERE nombre = ?", ("Cilindro de prueba",)
    ).fetchone()["id"]

    db.execute("""
        INSERT INTO clientes (nombre, telefono, email)
        VALUES (?, ?, ?)
    """, ("Cliente Citas", "600000000", "citas@example.test"))
    cliente_id = db.execute(
        "SELECT id FROM clientes WHERE email = ?", ("citas@example.test",)
    ).fetchone()["id"]

    db.execute("""
        INSERT INTO servicios (nombre, descripcion, tarifa)
        VALUES (?, ?, ?)
    """, ("Servicio Citas", "Servicio de prueba", 25))
    servicio_id = db.execute(
        "SELECT id FROM servicios WHERE nombre = ?", ("Servicio Citas",)
    ).fetchone()["id"]

    usuario_id = db.execute("""
        SELECT id FROM usuarios WHERE email = ?
    """, ("admin@lockagenda.local",)).fetchone()["id"]

    db.commit()
    return cliente_id, servicio_id, usuario_id, insumo_id


def crear_cita_prueba(db, datos, cantidad=2, fecha="2030-05-10", hora="10:00"):
    cliente_id, servicio_id, usuario_id, insumo_id = datos
    return agenda_service.crear_cita(
        db,
        cliente_id,
        servicio_id,
        usuario_id,
        fecha,
        hora,
        60,
        "Cita de prueba",
        [{"insumo_id": insumo_id, "cantidad": cantidad}]
    )


def test_crear_cita_asocia_insumo_y_reserva_stock(client):
    with client.application.app_context():
        db = get_db()
        datos = preparar_datos(db, stock=10)

        cita_id = crear_cita_prueba(db, datos, cantidad=3)

        cita_insumo = db.execute("""
            SELECT cantidad FROM cita_insumos
            WHERE cita_id = ? AND insumo_id = ?
        """, (cita_id, datos[3])).fetchone()

        insumo = db.execute("""
            SELECT stock_actual, stock_reservado
            FROM insumos WHERE id = ?
        """, (datos[3],)).fetchone()

        assert cita_insumo["cantidad"] == 3
        assert insumo["stock_actual"] == 10
        assert insumo["stock_reservado"] == 3


def test_stock_insuficiente_no_guarda_cita_ni_reserva(client):
    with client.application.app_context():
        db = get_db()
        datos = preparar_datos(db, stock=2)

        try:
            crear_cita_prueba(db, datos, cantidad=3)
            assert False, "Se permitió reservar más unidades de las disponibles."
        except ValueError as error:
            assert "Stock insuficiente" in str(error)

        total_citas = db.execute("SELECT COUNT(*) AS total FROM citas").fetchone()["total"]
        insumo = db.execute("""
            SELECT stock_reservado FROM insumos WHERE id = ?
        """, (datos[3],)).fetchone()

        assert total_citas == 0
        assert insumo["stock_reservado"] == 0


def test_reprogramar_cita_conserva_reserva(client):
    with client.application.app_context():
        db = get_db()
        datos = preparar_datos(db, stock=10)
        cita_id = crear_cita_prueba(db, datos, cantidad=4)

        agenda_service.reprogramar_cita(db, cita_id, "2030-05-11", "11:30")

        cita = db.execute(
            "SELECT fecha, hora FROM citas WHERE id = ?", (cita_id,)
        ).fetchone()
        insumo = db.execute(
            "SELECT stock_reservado FROM insumos WHERE id = ?", (datos[3],)
        ).fetchone()

        assert cita["fecha"] == "2030-05-11"
        assert cita["hora"] == "11:30"
        assert insumo["stock_reservado"] == 4


def test_cancelar_cita_libera_reserva_una_sola_vez(client):
    with client.application.app_context():
        db = get_db()
        datos = preparar_datos(db, stock=10)
        cita_id = crear_cita_prueba(db, datos, cantidad=4)

        agenda_service.cancelar_cita(db, cita_id)

        insumo = db.execute(
            "SELECT stock_reservado FROM insumos WHERE id = ?", (datos[3],)
        ).fetchone()
        cita = db.execute(
            "SELECT estado FROM citas WHERE id = ?", (cita_id,)
        ).fetchone()

        assert cita["estado"] == "CANCELADA"
        assert insumo["stock_reservado"] == 0

        try:
            agenda_service.cancelar_cita(db, cita_id)
            assert False, "Se permitió cancelar dos veces la misma cita."
        except ValueError:
            pass

        insumo = db.execute(
            "SELECT stock_reservado FROM insumos WHERE id = ?", (datos[3],)
        ).fetchone()
        assert insumo["stock_reservado"] == 0
