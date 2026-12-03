# Sidharth Sajan (101338800)
# Next: Kishaan and Sheethal each create their own app/config.ini; this file needs no edits.

# Connects the app to PostgreSQL.
import configparser
import os

import psycopg2

# The settings file sits in the same folder as this file.
CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.ini")


# Reads config.ini and returns an open database connection.
def connect():
    config = configparser.ConfigParser(interpolation=None)  # lets passwords contain %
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
        # a setting was left out of config.ini
        raise SystemExit(f"app/config.ini is missing the setting {missing}.")
    except psycopg2.OperationalError as error:
        # wrong password, server off, or database not created
        raise SystemExit(f"Could not connect to PostgreSQL:\n{error}")
