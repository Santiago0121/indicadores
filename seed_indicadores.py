from app import create_app
from models_indicadores import db, Proceso, Subproceso, Indicador

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    p1 = Proceso(nombre="Gerencia")
    p2 = Proceso(nombre="Calidad")
    p3 = Proceso(nombre="Recursos Fisicos")
    p4 = Proceso(nombre="Gestion Financiera")
    p5 = Proceso(nombre="Asistencial")
    p6 = Proceso(nombre="Talento Humano")
    p7 = Proceso(nombre="Sistemas de Informacion")
    p8 = Proceso(nombre="Direccion Comercial")
    

    db.session.add_all([p1, p2, p3, p4, p5, p6, p7, p8])
    db.session.flush()

    sp1 = Subproceso(proceso_id=p1.id, nombre="Revision por la Direcccion")
    sp2 = Subproceso(proceso_id=p1.id, nombre="Ejecucion Presupuestal")
    sp3 = Subproceso(proceso_id=p1.id, nombre="Nivel de Ventas y Recaudo")
    sp4 = Subproceso(proceso_id=p3.id, nombre="Auditorías")
    sp5 = Subproceso(proceso_id=p3.id, nombre="Seguridad del paciente")

    db.session.add_all([sp1, sp2, sp3, sp4, sp5])
    db.session.flush()

    indicadores = [
        Indicador(subproceso_id=sp1.id, nombre="Revision por la Direcccion", descripcion="Evaluación formal por la dirección del estado y de la adecuación de los sistemas de gestión en relacion a los requisitos legales aplicables.", frecuencia="Mensual", meta=95, unidad="%"),
        Indicador(subproceso_id=sp2.id, nombre="Ejecucion Presupuestal", descripcion="Estima la cantidad de recursos a utilizar en cada  proceso especifico", frecuencia="Mensual", meta=4.5, unidad="/5"),
        Indicador(subproceso_id=sp3.id, nombre="Nivel de ventas y recaudos", descripcion="Seguimiento a la estabilidad financiera", frecuencia="Mensual", meta=90, unidad="%"),
        Indicador(subproceso_id=sp4.id, nombre="Auditorías ejecutadas", descripcion="Auditorías realizadas vs plan", frecuencia="Trimestral", meta=100, unidad="%"),
        Indicador(subproceso_id=sp5.id, nombre="Porcentaje de eventos adversos", descripcion="Eventos adversos reportados", frecuencia="Mensual", meta=2, unidad="%"),
        Indicador(subproceso_id=sp3.id, nombre="Oportunidad en respuesta a PQR", descripcion="Sirve para medir la oportunidad que tiene la organización para responder PQR", frecuencia="Mensual", meta=5, unidad="días"),
    ]

    db.session.add_all(indicadores)
    db.session.commit()

print("✅ Base de datos creada y datos de ejemplo insertados.")
