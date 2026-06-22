from models import db
from datetime import datetime


class Participacion(db.Model):
    __tablename__ = 'participaciones'

    id = db.Column(db.Integer, primary_key=True)
    # Claves foráneas que relacionan la participación con un usuario y un juego
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    juego_id = db.Column(db.Integer, db.ForeignKey('juegos.id'), nullable=False)
    nivel = db.Column(db.String(20), nullable=False)
    puntuacion = db.Column(db.Integer, default=0)
    eliminado = db.Column(db.Boolean, default=False)
    fecha_inscripcion = db.Column(db.DateTime, default=datetime.utcnow)

    NIVELES = ['amateur', 'normal', 'expert']

    @property
    def posicion(self):
        participantes = Participacion.query.filter_by(
            juego_id=self.juego_id, eliminado=False
        ).order_by(Participacion.puntuacion.desc()).all()
    
        posicion_actual = 1
        for i, p in enumerate(participantes):
            # Si no es el primero y tiene menos puntos que el anterior, actualiza la posición
            if i > 0 and p.puntuacion < participantes[i - 1].puntuacion:
                posicion_actual = i + 1
            # Cuando encontramos al jugador devolvemos su posición
            if p.id == self.id:
                return posicion_actual
    
        return None

    def __repr__(self):
        return f'<Participacion {self.usuario_id} en juego {self.juego_id} | {self.nivel}>'
