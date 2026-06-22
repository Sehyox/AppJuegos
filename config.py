import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    # Clave secreta para las sesiones, se puede sobreescribir con variable de entorno
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-cambiar-en-produccion')
    # Base de datos SQLite en la misma carpeta del proyecto
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'torneo.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
