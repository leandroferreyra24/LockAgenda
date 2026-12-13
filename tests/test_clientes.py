def login(client):

    return client.post(
        "/login",
        data={
            "email": "admin@lockagenda.local",
            "password": "Admin123!"
        }
    )


def test_crear_cliente(client):

    login(client)

    response = client.post(
        "/clientes/nuevo",
        data={
            "nombre": "Juan Pérez",
            "telefono": "600123456",
            "email": "juan@email.com",
            "direccion": "Madrid",
            "observaciones": "Cliente habitual"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    assert b"Juan P" in response.data


def test_editar_cliente(client):

    login(client)

    client.post(
        "/clientes/nuevo",
        data={
            "nombre": "Juan Pérez",
            "telefono": "600123456",
            "email": "juan@email.com"
        }
    )

    from database import get_db

    with client.application.app_context():

        db = get_db()

        cliente = db.execute("""
            SELECT id
            FROM clientes
            WHERE nombre = ?
        """, ("Juan Pérez",)).fetchone()

        cliente_id = cliente["id"]

    response = client.post(
        f"/clientes/editar/{cliente_id}",
        data={
            "nombre": "Juan Pérez",
            "telefono": "611111111",
            "email": "",
            "direccion": "",
            "observaciones": ""
        },
        follow_redirects=True
    )

    assert response.status_code == 200


def test_baja_cliente(client):

    login(client)

    client.post(
        "/clientes/nuevo",
        data={
            "nombre": "Cliente de prueba",
            "telefono": "611111111",
            "email": "cliente@prueba.com"
        }
    )

    from database import get_db

    with client.application.app_context():

        db = get_db()

        cliente = db.execute("""
            SELECT id
            FROM clientes
            WHERE nombre = ?
        """, ("Cliente de prueba",)).fetchone()

        cliente_id = cliente["id"]

    response = client.post(
        f"/clientes/baja/{cliente_id}",
        follow_redirects=True
    )

    assert response.status_code == 200

    with client.application.app_context():

        db = get_db()

        cliente = db.execute("""
            SELECT activo
            FROM clientes
            WHERE id = ?
        """, (cliente_id,)).fetchone()

        assert cliente["activo"] == 0