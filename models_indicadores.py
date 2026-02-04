from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint

db = SQLAlchemy()

class Proceso(db.Model):
    __tablename__ = "ind_procesos"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(180), nullable=False, unique=True)
    activo = db.Column(db.Boolean, default=True, nullable=False)

class Subproceso(db.Model):
    __tablename__ = "ind_subprocesos"
    id = db.Column(db.Integer, primary_key=True)
    proceso_id = db.Column(db.Integer, db.ForeignKey("ind_procesos.id"), nullable=False)
    nombre = db.Column(db.String(180), nullable=False)
    activo = db.Column(db.Boolean, default=True, nullable=False)

class Indicador(db.Model):
    __tablename__ = "ind_indicadores"
    id = db.Column(db.Integer, primary_key=True)

    # ✅ NUEVO (para procesos sin subprocesos)
    proceso_id = db.Column(db.Integer, db.ForeignKey("ind_procesos.id"), nullable=True)

    # ✅ AHORA nullable=True (porque algunos indicadores NO tendrán subproceso)
    subproceso_id = db.Column(db.Integer, db.ForeignKey("ind_subprocesos.id"), nullable=True)

    nombre = db.Column(db.String(220), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)

    frecuencia = db.Column(db.String(50), default="Mensual", nullable=False)
    meta = db.Column(db.Numeric(12, 2), nullable=True)
    unidad = db.Column(db.String(30), default="%", nullable=True)

    activo = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        # ✅ obliga: uno de los dos debe existir (pero no ambos)
        CheckConstraint(
            "(proceso_id IS NOT NULL AND subproceso_id IS NULL) OR "
            "(proceso_id IS NULL AND subproceso_id IS NOT NULL)",
            name="ck_ind_indicadores_target"
        ),
    )
