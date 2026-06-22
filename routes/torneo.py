from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db
from models.juego import Juego
from models.participacion import Participacion
from models.usuario import Usuario

torneo = Blueprint('torneo', __name__)


@torneo.route('/')
@login_required
def index():
    # Cargamos solo los juegos activos y sacamos en qué juegos ya está inscrito el usuario
    juegos = Juego.query.filter_by(activo=True).all()
    mis_participaciones = Participacion.query.filter_by(usuario_id=current_user.id).all()
    mis_juegos_ids = {p.juego_id for p in mis_participaciones}
    return render_template('torneo/index.html',
                           juegos=juegos,
                           mis_juegos_ids=mis_juegos_ids,
                           mis_participaciones=mis_participaciones)


@torneo.route('/inscribirse/<int:jid>', methods=['POST'])
@login_required
def inscribirse(jid):
    juego = Juego.query.get_or_404(jid)
    nivel = request.form.get('nivel', 'amateur')

    if nivel not in Participacion.NIVELES:
        flash('Nivel no válido.', 'danger')
        return redirect(url_for('torneo.index'))

    ya_inscrito = Participacion.query.filter_by(usuario_id=current_user.id, juego_id=jid).first()

    if ya_inscrito:
        flash('Ya estás inscrito en este juego.', 'warning')
    elif juego.num_participantes >= juego.max_participantes:
        flash('El juego está completo.', 'warning')
    else:
        p = Participacion(usuario_id=current_user.id, juego_id=jid, nivel=nivel)
        db.session.add(p)
        db.session.commit()
        flash(f'¡Inscrito en {juego.nombre} como {nivel}!', 'success')

    return redirect(url_for('torneo.index'))


@torneo.route('/ranking/<int:jid>')
@login_required
def ranking(jid):
    juego = Juego.query.get_or_404(jid)
    # Ordenamos por puntuación de mayor a menor para mostrar el ranking
    participantes = Participacion.query.filter_by(juego_id=jid).order_by(
        Participacion.puntuacion.desc()
    ).all()
    # Excluimos los eliminados de la gráfica
    labels = [p.usuario.nombre for p in participantes if not p.eliminado]
    datos = [p.puntuacion for p in participantes if not p.eliminado]
    return render_template('torneo/ranking.html',
                           juego=juego,
                           participantes=participantes,
                           labels=labels,
                           datos=datos)


@torneo.route('/perfil')
@login_required
def perfil():
    participaciones = Participacion.query.filter_by(usuario_id=current_user.id).order_by(
        Participacion.puntuacion.desc()
    ).all()

    puntuacion_total = sum(p.puntuacion for p in participaciones)

    # Buscamos la mejor posición conseguida en cualquier juego
    mejor_posicion = None
    for p in participaciones:
        pos = p.posicion
        if pos and (mejor_posicion is None or pos < mejor_posicion):
            mejor_posicion = pos

    # Datos para la gráfica de puntuación por juego
    labels = [p.juego.nombre for p in participaciones]
    datos = [p.puntuacion for p in participaciones]

    return render_template('torneo/perfil.html',
                           participaciones=participaciones,
                           puntuacion_total=puntuacion_total,
                           mejor_posicion=mejor_posicion,
                           labels=labels,
                           datos=datos)


@torneo.route('/perfil/editar', methods=['GET', 'POST'])
@login_required
def editar_perfil():
    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        password_actual = request.form.get('password_actual', '')
        password_nuevo = request.form.get('password_nuevo', '')
        confirmar = request.form.get('confirmar', '')

        if not nombre:
            flash('El nombre no puede estar vacío.', 'danger')
        else:
            current_user.nombre = nombre

            # El cambio de contraseña es opcional, solo se procesa si rellenan los campos
            if password_actual or password_nuevo:
                if not current_user.check_password(password_actual):
                    flash('La contraseña actual no es correcta.', 'danger')
                    return redirect(url_for('torneo.editar_perfil'))
                if len(password_nuevo) < 6:
                    flash('La nueva contraseña debe tener al menos 6 caracteres.', 'danger')
                    return redirect(url_for('torneo.editar_perfil'))
                if password_nuevo != confirmar:
                    flash('Las contraseñas nuevas no coinciden.', 'danger')
                    return redirect(url_for('torneo.editar_perfil'))
                current_user.set_password(password_nuevo)
                flash('Contraseña actualizada.', 'success')

            db.session.commit()
            flash('Perfil actualizado correctamente.', 'success')
            return redirect(url_for('torneo.perfil'))

    return render_template('torneo/editar_perfil.html')
