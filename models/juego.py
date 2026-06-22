from models import db


class Juego(db.Model):
    __tablename__ = 'juegos'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    descripcion = db.Column(db.Text, nullable=True)
    max_participantes = db.Column(db.Integer, default=16)
    activo = db.Column(db.Boolean, default=True)

    # Al eliminar un juego se borran también todas sus inscripciones
    participaciones = db.relationship('Participacion', backref='juego', lazy=True, cascade='all, delete-orphan')

    @property
    def num_participantes(self):
        # Calculamos el total contando las participaciones asociadas
        return len(self.participaciones)

    def __repr__(self):
        return f'<Juego {self.nombre}>'
