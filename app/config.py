# config.py

import os
import pathlib
import connexion
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow

basedir = pathlib.Path(__file__).parent.resolve()
load_dotenv(basedir.parent / ".env")

connex_app = connexion.App(__name__, specification_dir=basedir)

app = connex_app.app
# set up connection to personal DB provided by the uni
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mssql+pyodbc:///?odbc_connect="
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=dist-6-505.uopnet.plymouth.ac.uk;"
    f"DATABASE={os.environ['DB_NAME']};"
    f"UID={os.environ['DB_UID']};"
    f"PWD={os.environ['DB_PWD']};"
    "TrustServerCertificate=yes;"
    "Encrypt=yes;"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
ma = Marshmallow(app)