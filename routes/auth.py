from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.usuario import Usuario

auth = Blueprint('auth', __name__)


@auth.route('/login', methods=['GET', 'POST'])
def login():
    # Si ya está logueado no tiene sentido que entre aquí
    if current_user.is_authenticated:
        return redirect(url_for('torneo.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        usuario = Usuario.query.filter_by(email=email, activo=True).first()

        if usuario and usuario.check_password(password):
            login_user(usuario)
            flash(f'¡Bienvenido, {usuario.nombre}!', 'success')
            next_page = request.args.get('next')
            # El admin va al dashboard, el resto al catálogo de juegos
            if usuario.es_admin:
                return redirect(next_page or url_for('admin.dashboard'))
            return redirect(next_page or url_for('torneo.index'))

        flash('Email o contraseña incorrectos.', 'danger')

    return render_template('login.html')


@auth.route('/registro', methods=['GET', 'POST'])
def registro():
    if current_user.is_authenticated:
        return redirect(url_for('torneo.index'))

    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirmar = request.form.get('confirmar', '')

        # Validaciones básicas antes de guardar
        if not nombre or not email or not password:
            flash('Todos los campos son obligatorios.', 'danger')
        elif password != confirmar:
            flash('Las contraseñas no coinciden.', 'danger')
        elif len(password) < 6:
            flash('La contraseña debe tener al menos 6 caracteres.', 'danger')
        elif Usuario.query.filter_by(email=email).first():
            flash('Este email ya está registrado.', 'danger')
        else:
            nuevo = Usuario(nombre=nombre, email=email)
            nuevo.set_password(password)
            db.session.add(nuevo)
            db.session.commit()
            flash('¡Cuenta creada! Ya puedes iniciar sesión.', 'success')
            return redirect(url_for('auth.login'))

    return render_template('registro.html')


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada.', 'info')
    return redirect(url_for('auth.login'))
