from flask import Blueprint, render_template, request, jsonify
from sqlalchemy import or_

from models_indicadores import db, Proceso, Subproceso, Indicador

bp_indicadores = Blueprint("indicadores", __name__, url_prefix="/indicadores")


@bp_indicadores.get("/")
def home():
    return render_template("indicadores/home.html")


@bp_indicadores.get("/admin")
def admin():
    return render_template("indicadores/admin_full.html")


# =========================
#  TREE (Procesos + Subprocesos)
# =========================
@bp_indicadores.get("/api/tree")
def api_tree():
    procesos = Proceso.query.filter_by(activo=True).order_by(Proceso.nombre.asc()).all()
    data = []

    for p in procesos:
        subs = (Subproceso.query
                .filter_by(proceso_id=p.id, activo=True)
                .order_by(Subproceso.nombre.asc())
                .all())

        data.append({
            "id": p.id,
            "nombre": p.nombre,
            "has_subprocesos": len(subs) > 0,  # ✅ útil para el front
            "subprocesos": [{"id": s.id, "nombre": s.nombre} for s in subs]
        })

    return jsonify({"ok": True, "data": data})


@bp_indicadores.get("/api/subprocesos")
def api_subprocesos_por_proceso():
    proceso_id = request.args.get("proceso_id", type=int)
    if not proceso_id:
        return jsonify({"ok": True, "data": []})

    subs = (Subproceso.query
            .filter_by(proceso_id=proceso_id, activo=True)
            .order_by(Subproceso.nombre.asc())
            .all())

    return jsonify({"ok": True, "data": [{"id": s.id, "nombre": s.nombre} for s in subs]})


# =========================
#  LIST (Indicadores)
#  ✅ ahora soporta:
#   - subproceso_id
#   - proceso_id (si no hay subprocesos)
# =========================
@bp_indicadores.get("/api/list")
def api_list():
    proceso_id = request.args.get("proceso_id", type=int)
    subproceso_id = request.args.get("subproceso_id", type=int)
    q = (request.args.get("q") or "").strip()

    # Debe venir UNO (proceso o subproceso)
    if not proceso_id and not subproceso_id:
        return jsonify({"ok": True, "data": [], "count": 0})

    query = Indicador.query

    if subproceso_id:
        query = query.filter(Indicador.subproceso_id == subproceso_id)
    else:
        query = query.filter(Indicador.proceso_id == proceso_id)

    if q:
        like = f"%{q}%"
        query = query.filter(or_(Indicador.nombre.ilike(like), Indicador.descripcion.ilike(like)))

    items = query.order_by(Indicador.nombre.asc()).all()

    data = [{
        "id": i.id,
        "nombre": i.nombre,
        "descripcion": (i.descripcion or "")[:160],
        "frecuencia": i.frecuencia,
        "meta": float(i.meta) if i.meta is not None else None,
        "unidad": i.unidad,
        "activo": i.activo
    } for i in items]

    return jsonify({"ok": True, "data": data, "count": len(data)})



# =========================
#  CREATE Proceso
# =========================
@bp_indicadores.post("/api/procesos")
def api_crear_proceso():
    data = request.get_json(silent=True) or {}
    nombre = (data.get("nombre") or "").strip()

    if not nombre:
        return jsonify({"ok": False, "msg": "Debes escribir el nombre del proceso."}), 400

    existe = Proceso.query.filter(Proceso.nombre.ilike(nombre)).first()
    if existe:
        return jsonify({"ok": False, "msg": "Ese proceso ya existe."}), 409

    p = Proceso(nombre=nombre, activo=True)
    db.session.add(p)
    db.session.commit()
    return jsonify({"ok": True, "msg": "Proceso creado.", "id": p.id})


# =========================
#  CREATE Subproceso
# =========================
@bp_indicadores.post("/api/subprocesos")
def api_crear_subproceso():
    data = request.get_json(silent=True) or {}
    proceso_id = data.get("proceso_id")
    nombre = (data.get("nombre") or "").strip()

    if not proceso_id:
        return jsonify({"ok": False, "msg": "Debes seleccionar un proceso."}), 400
    if not nombre:
        return jsonify({"ok": False, "msg": "Debes escribir el nombre del subproceso."}), 400

    proceso = Proceso.query.get(int(proceso_id))
    if not proceso:
        return jsonify({"ok": False, "msg": "El proceso seleccionado no existe."}), 404

    existe = (Subproceso.query
              .filter(Subproceso.proceso_id == proceso.id)
              .filter(Subproceso.nombre.ilike(nombre))
              .first())
    if existe:
        return jsonify({"ok": False, "msg": "Ese subproceso ya existe en ese proceso."}), 409

    sp = Subproceso(proceso_id=proceso.id, nombre=nombre, activo=True)
    db.session.add(sp)
    db.session.commit()
    return jsonify({"ok": True, "msg": "Subproceso creado.", "id": sp.id})


# =========================
#  CREATE Indicador
#  ✅ ahora permite:
#   - por subproceso (si viene subproceso_id)
#   - por proceso (si NO viene subproceso_id)
# =========================
@bp_indicadores.post("/api/indicadores")
def api_crear_indicador():
    data = request.get_json(silent=True) or {}

    proceso_id = data.get("proceso_id")
    subproceso_id = data.get("subproceso_id")

    nombre = (data.get("nombre") or "").strip()
    descripcion = (data.get("descripcion") or "").strip() or None
    frecuencia = (data.get("frecuencia") or "Mensual").strip()
    unidad = (data.get("unidad") or "%").strip() or None
    meta = data.get("meta", None)

    if not nombre:
        return jsonify({"ok": False, "msg": "Debes escribir el nombre del indicador."}), 400

    # meta opcional
    if meta in ("", None):
        meta = None
    else:
        try:
            meta = float(meta)
        except:
            return jsonify({"ok": False, "msg": "La meta debe ser numérica."}), 400

    # ✅ Caso A: indicador por subproceso
    if subproceso_id:
        sp = Subproceso.query.get(int(subproceso_id))
        if not sp:
            return jsonify({"ok": False, "msg": "El subproceso seleccionado no existe."}), 404

        existe = (Indicador.query
                  .filter(Indicador.subproceso_id == sp.id)
                  .filter(Indicador.nombre.ilike(nombre))
                  .first())
        if existe:
            return jsonify({"ok": False, "msg": "Ese indicador ya existe en ese subproceso."}), 409

        ind = Indicador(
            proceso_id=None,
            subproceso_id=sp.id,
            nombre=nombre,
            descripcion=descripcion,
            frecuencia=frecuencia,
            meta=meta,
            unidad=unidad,
            activo=True
        )
        db.session.add(ind)
        db.session.commit()
        return jsonify({"ok": True, "msg": "Indicador creado (por subproceso).", "id": ind.id})

    # ✅ Caso B: indicador por proceso (sin subproceso)
    if not proceso_id:
        return jsonify({"ok": False, "msg": "Selecciona un proceso (si no usarás subproceso)."}), 400

    p = Proceso.query.get(int(proceso_id))
    if not p:
        return jsonify({"ok": False, "msg": "El proceso seleccionado no existe."}), 404

    existe = (Indicador.query
              .filter(Indicador.proceso_id == p.id)
              .filter(Indicador.nombre.ilike(nombre))
              .first())
    if existe:
        return jsonify({"ok": False, "msg": "Ese indicador ya existe en ese proceso."}), 409

    ind = Indicador(
        proceso_id=p.id,
        subproceso_id=None,
        nombre=nombre,
        descripcion=descripcion,
        frecuencia=frecuencia,
        meta=meta,
        unidad=unidad,
        activo=True
    )
    db.session.add(ind)
    db.session.commit()
    return jsonify({"ok": True, "msg": "Indicador creado (por proceso).", "id": ind.id})
