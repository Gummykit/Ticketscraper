import logging

from flask import Flask

from app.config import config
from app.models import init_db
from app.routes import bp
from app.scheduler import start_scheduler

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def create_app():
    app = Flask(__name__)
    app.secret_key = config.SECRET_KEY

    init_db()
    app.register_blueprint(bp)
    start_scheduler()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
