from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from models import db
from models.usuario import Usuario
from models.juego import Juego
from models.participacion import Participacion

admin = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    # Decorador que bloquea el acceso a rutas de admin si el usuario no tiene permisos
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.es_admin:
            flash('Acceso restringido a administradores.', 'danger')
            return redirect(url_for('torneo.index'))
        return f(*args, **kwargs)
    return decorated


@admin.route('/')
@login_required
@admin_required
def dashboard():
    total_usuarios = Usuario.query.filter_by(es_admin=False).count()
    total_juegos = Juego.query.count()
    total_participaciones = Participacion.query.count()
    juegos = Juego.query.all()
    # Preparamos los datos para las gráficas del dashboard
    labels_juegos = [j.nombre for j in juegos]
    datos_participantes = [j.num_participantes for j in juegos]
    niveles = ['amateur', 'normal', 'expert']
    datos_niveles = [Participacion.query.filter_by(nivel=n).count() for n in niveles]
    return render_template('admin/dashboard.html',
                           total_usuarios=total_usuarios,
                           total_juegos=total_juegos,
                           total_participaciones=total_participaciones,
                           labels_juegos=labels_juegos,
                           datos_participantes=datos_participantes,
                           datos_niveles=datos_niveles)


# ── Usuarios ──────────────────────────────────────────────

@admin.route('/usuarios')
@login_required
@admin_required
def usuarios():
    # Listamos solo los no administradores
    lista = Usuario.query.filter_by(es_admin=False).all()
    return render_template('admin/usuarios.html', usuarios=lista)


@admin.route('/usuarios/crear', methods=['GET', 'POST'])
@login_required
@admin_required
def crear_usuario():
    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        if not nombre or not email or not password:
            flash('Todos los campos son obligatorios.', 'danger')
        elif Usuario.query.filter_by(email=email).first():
            flash('Email ya registrado.', 'danger')
        else:
            u = Usuario(nombre=nombre, email=email)
            u.set_password(password)
            db.session.add(u)
            db.session.commit()
            flash(f'Usuario {nombre} creado.', 'success')
            return redirect(url_for('admin.usuarios'))
    return render_template('admin/form_usuario.html', usuario=None)


@admin.route('/usuarios/editar/<int:uid>', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_usuario(uid):
    u = Usuario.query.get_or_404(uid)
    if request.method == 'POST':
        u.nombre = request.form.get('nombre', u.nombre).strip()
        u.email = request.form.get('email', u.email).strip()
        nueva_pass = request.form.get('password', '')
        # Solo cambiamos la contraseña si han introducido algo
        if nueva_pass:
            u.set_password(nueva_pass)
        db.session.commit()
        flash('Usuario actualizado.', 'success')
        return redirect(url_for('admin.usuarios'))
    return render_template('admin/form_usuario.html', usuario=u)


@admin.route('/usuarios/eliminar/<int:uid>', methods=['POST'])
@login_required
@admin_required
def eliminar_usuario(uid):
    u = Usuario.query.get_or_404(uid)
    db.session.delete(u)
    db.session.commit()
    flash('Usuario eliminado.', 'success')
    return redirect(url_for('admin.usuarios'))


# ── Juegos ────────────────────────────────────────────────

@admin.route('/juegos')
@login_required
@admin_required
def juegos():
    lista = Juego.query.all()
    return render_template('admin/juegos.html', juegos=lista)


@admin.route('/juegos/crear', methods=['GET', 'POST'])
@login_required
@admin_required
def crear_juego():
    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        descripcion = request.form.get('descripcion', '').strip()
        max_p = request.form.get('max_participantes', 16)
        if not nombre:
            flash('El nombre es obligatorio.', 'danger')
        elif Juego.query.filter_by(nombre=nombre).first():
            flash('Ya existe un juego con ese nombre.', 'danger')
        else:
            j = Juego(nombre=nombre, descripcion=descripcion, max_participantes=int(max_p))
            db.session.add(j)
            db.session.commit()
            flash(f'Juego {nombre} creado.', 'success')
            return redirect(url_for('admin.juegos'))
    return render_template('admin/form_juego.html', juego=None)


@admin.route('/juegos/editar/<int:jid>', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_juego(jid):
    j = Juego.query.get_or_404(jid)
    if request.method == 'POST':
        j.nombre = request.form.get('nombre', j.nombre).strip()
        j.descripcion = request.form.get('descripcion', '').strip()
        j.max_participantes = int(request.form.get('max_participantes', j.max_participantes))
        db.session.commit()
        flash('Juego actualizado.', 'success')
        return redirect(url_for('admin.juegos'))
    return render_template('admin/form_juego.html', juego=j)


@admin.route('/juegos/eliminar/<int:jid>', methods=['POST'])
@login_required
@admin_required
def eliminar_juego(jid):
    j = Juego.query.get_or_404(jid)
    db.session.delete(j)
    db.session.commit()
    flash('Juego eliminado.', 'success')
    return redirect(url_for('admin.juegos'))


# ── Gestión torneo ────────────────────────────────────────

@admin.route('/torneo')
@login_required
@admin_required
def gestion_torneo():
    juegos = Juego.query.all()
    return render_template('admin/gestion_torneo.html', juegos=juegos)


@admin.route('/torneo/juego/<int:jid>')
@login_required
@admin_required
def detalle_juego(jid):
    juego = Juego.query.get_or_404(jid)
    # Mostramos los participantes ordenados por puntuación para ver el ranking actual
    participantes = Participacion.query.filter_by(juego_id=jid).order_by(
        Participacion.puntuacion.desc()
    ).all()
    return render_template('admin/detalle_juego.html', juego=juego, participantes=participantes)


@admin.route('/torneo/puntuacion/<int:pid>', methods=['POST'])
@login_required
@admin_required
def actualizar_puntuacion(pid):
    p = Participacion.query.get_or_404(pid)
    try:
        p.puntuacion = int(request.form.get('puntuacion', 0))
        db.session.commit()
        flash(f'Puntuación de {p.usuario.nombre} actualizada a {p.puntuacion}.', 'success')
    except ValueError:
        flash('Puntuación inválida.', 'danger')
    return redirect(url_for('admin.detalle_juego', jid=p.juego_id))


@admin.route('/torneo/toggle_eliminado/<int:pid>', methods=['POST'])
@login_required
@admin_required
def toggle_eliminado(pid):
    # Alternamos el estado: si estaba activo lo eliminamos y viceversa
    p = Participacion.query.get_or_404(pid)
    jid = p.juego_id
    p.eliminado = not p.eliminado
    db.session.commit()
    estado = 'eliminado' if p.eliminado else 'reactivado'
    flash(f'Jugador {p.usuario.nombre} {estado}.', 'success')
    return redirect(url_for('admin.detalle_juego', jid=jid))


# ── Estadísticas ──────────────────────────────────────────

@admin.route('/estadisticas')
@login_required
@admin_required
def estadisticas():
    juegos = Juego.query.all()

    # Top 10 jugadores sumando puntuaciones de todos sus juegos
    top = db.session.query(
        Usuario.nombre,
        db.func.sum(Participacion.puntuacion).label('total')
    ).join(Participacion).group_by(Usuario.id).order_by(db.text('total DESC')).limit(10).all()

    labels_top = [r.nombre for r in top]
    datos_top = [int(r.total) for r in top]

    labels_juegos = [j.nombre for j in juegos]
    datos_participantes = [j.num_participantes for j in juegos]

    niveles = ['amateur', 'normal', 'expert']
    datos_niveles = [Participacion.query.filter_by(nivel=n).count() for n in niveles]

    return render_template('admin/estadisticas.html',
                           labels_top=labels_top,
                           datos_top=datos_top,
                           labels_juegos=labels_juegos,
                           datos_participantes=datos_participantes,
                           datos_niveles=datos_niveles)
