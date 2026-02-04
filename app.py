import os
from flask import Flask
from models_indicadores import db
from blueprints.indicadores import bp_indicadores

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "axis-dev"

    # ✅ SQLite local (se crea en /instance)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(app.instance_path, "axis_indicadores.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    app.register_blueprint(bp_indicadores)

    with app.app_context():
        db.create_all()

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True , host="0.0.0.0", port=2500)
