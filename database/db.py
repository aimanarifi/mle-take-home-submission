
import psycopg
import os

class DBClient:
    """singleton database client class"""

    _db_client: DBClient = None
    _conn = None


    def __new__(cls, *args, **kwargs):
        if cls._db_client is None:
            cls._db_client = super().__new__(cls)

            #initialize the database client here
            #cls._db_client = ...
        return cls._db_client

    def connect(self):
        """Connect to the database."""
        if self._conn is None or self._conn.closed == 1: 
            conn = psycopg.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            dbname =os.environ.get("DB_NAME", "companies"),
            user=os.environ.get("DB_USER", "postgres"), 
            password=os.environ.get("DB_PASSWORD", "postgres")
            )

            self._conn = conn

        return self._conn

    def disconnect(self):

        """Disconnect from the database."""
        if self._conn is not None and self._conn.closed == 0:
            self._conn.close()
            self._conn = None

    
