
import sqlite3
import os

from config import Config
from werkzeug.security import generate_password_hash


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")


def init_db(database_path=None):

    db_path = database_path or Config.DATABASE

    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    connection = sqlite3.connect(db_path)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            connection.executescript(file.read())

        # Migración para bases de datos creadas antes del Sprint 4.
        columnas = connection.execute(
            "PRAGMA table_info(citas)"
        ).fetchall()

        nombres_columnas = [columna[1] for columna in columnas]

        if "fecha_finalizacion" not in nombres_columnas:
            connection.execute("""
                ALTER TABLE citas
                ADD COLUMN fecha_finalizacion TEXT
            """)

        connection.execute("""
            INSERT OR IGNORE INTO perfiles
            (nombre, descripcion)
            VALUES
            ('Administrador', 'Acceso administrativo'),
            ('Tecnico', 'Perfil de técnico'),
            ('Encargado', 'Perfil de encargado')
        """)

        password_hash = generate_password_hash("Admin123!")

        connection.execute("""
            INSERT OR IGNORE INTO usuarios
            (nombre, email, password_hash, perfil_id)
            VALUES (?, ?, ?, ?)
        """, (
            "Administrador",
            "admin@lockagenda.local",
            password_hash,
            1
        ))

        connection.commit()

        print("Base de datos inicializada correctamente.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    init_db()
