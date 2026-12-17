import sqlite3

from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.infrastructure.database.migrate import migrate

class DbConnection:
    def __init__(self, connection, cursor):
        self.connection = connection
        self.cursor = cursor

class SqlLite3Connection(DbConnection):
    def __init__(self, environment_paths : EnvironmentPaths):
        self.db_path = environment_paths.database_path
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        super().__init__(connection, connection.cursor())
        migrate(self.db_path)