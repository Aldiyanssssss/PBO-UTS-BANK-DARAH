import os
import mysql.connector
from mysql.connector import pooling

class DatabaseConnection:
    _pool = None

    @classmethod
    def get_connection(cls):
        if cls._pool is None:
            cls._pool = pooling.MySQLConnectionPool(
                pool_name="bank_darah_pool",
                pool_size=5,
                host=os.getenv("DB_HOST", "localhost"),
                port=int(os.getenv("DB_PORT", "3306")),
                user=os.getenv("DB_USER", "root"),
                password=os.getenv("DB_PASSWORD", ""),
                database=os.getenv("DB_NAME", "bank_darah"),
                autocommit=False
            )
        return cls._pool.get_connection()
