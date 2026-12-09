import os

from flask import Flask

import db
from routes import bp


def create_app(config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
    os.makedirs(app.instance_path, exist_ok=True)
    app.config["DATABASE"] = os.path.join(app.instance_path, "technolab.db")
    if config:
        app.config.update(config)

    db.init_app(app)
    with app.app_context():
        db.init_db()

    app.register_blueprint(bp)
    return app


if __name__ == "__main__":
    create_app().run(port=8080, debug=True)
