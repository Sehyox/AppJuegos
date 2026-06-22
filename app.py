from flask import Flask, redirect, url_for
from config import Config
from models import db, login_manager
from models.usuario import Usuario
from models.juego import Juego
from models.participacion import Participacion
from routes.auth import auth
from routes.admin import admin
from routes.torneo import torneo


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Inicializamos la base de datos y el sistema de login
    db.init_app(app)
    login_manager.init_app(app)

    # Registramos los blueprints (módulos de rutas)
    app.register_blueprint(auth)
    app.register_blueprint(admin)
    app.register_blueprint(torneo)

    # La raíz redirige al login directamente
    @app.route('/')
    def root():
        return redirect(url_for('auth.login'))

    # Creamos las tablas y el admin por defecto al arrancar
    with app.app_context():
        db.create_all()
        _crear_admin()

    return app


def _crear_admin():
    # Solo crea el admin si no existe ninguno todavía
    if not Usuario.query.filter_by(es_admin=True).first():
        admin_user = Usuario(nombre='Admin', email='admin@torneo.com', es_admin=True)
        admin_user.set_password('admin123')
        db.session.add(admin_user)
        db.session.commit()
        print("✅ Admin creado: admin@torneo.com / admin123")


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
