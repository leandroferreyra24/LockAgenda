def iniciar_sesion(client):

    return client.post(
        "/login",
        data={
            "email": "admin@lockagenda.local",
            "password": "Admin123!"
        }
    )


def test_configurar_empresa(client):

    iniciar_sesion(client)

    response = client.post(
        "/empresa",
        data={
            "razon_social": "Cerrajerías N&N",
            "identificacion_fiscal": "B12345678",
            "direccion": "Barcelona",
            "telefono": "600123456",
            "email": "info@cerrajeria.com"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    assert b"guardados correctamente" in response.data


def test_empresa_sin_razon_social(client):

    iniciar_sesion(client)

    response = client.post(
        "/empresa",
        data={
            "razon_social": ""
        },
        follow_redirects=True
    )

    assert b"La razon social es obligatoria" in response.data