#Pruebas de logging con varientas en credenciales de usuario y contraseña, para comprobar que el login
# funciona correctamente y que se redirige al dashboard si el login es correcto, o se muestra un mensaje
#  de error si el login es incorrecto.

def test_login_correcto(client):

    response = client.post(
        "/login",
        data={
            "email": "admin@lockagenda.local",
            "password": "Admin123!"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    assert b"Panel principal" in response.data


def test_login_password_incorrecta(client):

    response = client.post(
        "/login",
        data={
            "email": "admin@lockagenda.local",
            "password": "incorrecta"
        }
    )

    assert b"Credenciales incorrectas" in response.data


def test_login_usuario_inexistente(client):

    response = client.post(
        "/login",
        data={
            "email": "noexiste@lockagenda.local",
            "password": "Admin123!"
        }
    )

    assert b"Credenciales incorrectas" in response.data


def test_dashboard_sin_login(client):

    response = client.get("/dashboard")

    assert response.status_code == 302


#Prueba de cierre de sesión, para comprobar que el logout funciona correctamente y que se redirige al login

def test_logout_correcto(client):

    client.post(
        "/login",
        data={
            "email": "admin@lockagenda.local",
            "password": "Admin123!"
        }
    )

    response = client.get(
        "/logout",
        follow_redirects=True
    )

    assert response.status_code == 200

    response = client.get("/dashboard")

    assert response.status_code == 302