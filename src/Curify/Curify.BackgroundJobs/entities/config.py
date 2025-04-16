import os
from urllib.parse import quote_plus

username = os.environ.get("DB_USER_NAME")
password = quote_plus(os.environ.get("DB_PASSWORD"))
server = "curify-studio.database.windows.net"
database = "curify_db"

connection_string = f"mssql+pyodbc://{username}:{password}@{server}/{database}?driver=ODBC+Driver+17+for+SQL+Server"