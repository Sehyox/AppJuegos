from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# Instancia compartida de la base de datos
db = SQLAlchemy()

# Gestor de sesiones y autenticación
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Debes iniciar sesión para acceder.'
login_manager.login_message_category = 'warning'
