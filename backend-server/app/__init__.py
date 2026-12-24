from flask import Flask
from dotenv import load_dotenv
from app.config import Config
from app.extensions import db

load_dotenv()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    # Bill APIs
    from app.modules.bills.routes.bill_routes import bill_api
    app.register_blueprint(bill_api, url_prefix="/api/bills")

    # Scan APIs
    from app.modules.bills.routes.scan_routes import scan_api
    app.register_blueprint(scan_api, url_prefix="/api/bills")

    print("DB CONNECTED TO:", app.config['SQLALCHEMY_DATABASE_URI'])

    return app