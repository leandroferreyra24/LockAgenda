import pytest
import tempfile
import os

from app import app
from init_db import init_db


@pytest.fixture
def client():

    db_fd, db_path = tempfile.mkstemp()

    app.config.update({

        "TESTING": True,

        "DATABASE": db_path,

        "SECRET_KEY": "clave-de-pruebas",

        "UPLOAD_FOLDER": tempfile.mkdtemp()

    })

    init_db(db_path)

    with app.test_client() as client:

        yield client

    os.close(db_fd)

    os.unlink(db_path)