import os

from flask import Flask, app
from config import Config
from database import close_db
from models.empresa_model import obtener_empresa

# Importar los controladores
from controllers.auth_controller import auth_bp
from controllers.main_controller import main_bp
from controllers.empresa_controller import empresa_bp
from controllers.cliente_controller import clientes_bp
from controllers.categoria_controller import categorias_bp
from controllers.insumo_controller import insumos_bp
from controllers.movimiento_controller import movimientos_bp
from controllers.servicio_controller import servicios_bp
from controllers.cita_controller import citas_bp





def create_app():

    app = Flask(__name__)
   
    # Cargar configuración
    app.config.from_object(Config)

    # Crear las carpetas necesarias si no existen
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Cerrar la conexión a la base de datos al terminar cada petición
    app.teardown_appcontext(close_db)

    # Hacer que "empresa" esté disponible en todas las plantillas (base.html la usa)
    @app.context_processor
    def inyectar_empresa():
        return {"empresa": obtener_empresa()}

    # Registrar los controladores
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(empresa_bp)
    app.register_blueprint(clientes_bp)
    app.register_blueprint(categorias_bp)
    app.register_blueprint(insumos_bp)
    app.register_blueprint(movimientos_bp)
    app.register_blueprint(servicios_bp)
    app.register_blueprint(citas_bp)

    return app


# Crear la aplicación
app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
