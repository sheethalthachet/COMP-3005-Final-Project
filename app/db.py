# Sidharth Sajan (101338800)
# Kishaan, Sheethal: please make your own app/config.ini.

# Connects the app to PostgreSQL.
import configparser
import os

import psycopg2

# Settings file location.
CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.ini")


# Opens the database connection.
def connect():
    config = configparser.ConfigParser(interpolation=None)  # allows % in passwords
    if not config.read(CONFIG_PATH, encoding="utf-8"):
        raise SystemExit("Missing app/config.ini. Copy app/config.ini.example and edit it.")
    try:
        db = config["database"]
        return psycopg2.connect(
            host=db["host"],
            port=db["port"],
            dbname=db["dbname"],
            user=db["user"],
            password=db["password"],
        )
    except KeyError as missing:
        # missing setting
        raise SystemExit(f"app/config.ini is missing the setting {missing}.")
    except psycopg2.OperationalError as error:
        # wrong password or server off
        raise SystemExit(f"Could not connect to PostgreSQL:\n{error}")
