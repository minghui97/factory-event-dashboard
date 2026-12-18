from contextlib import closing
from functools import wraps
from pathlib import Path
from sqlite3 import connect

import pandas as pd

db_path = Path(__file__).resolve().with_name("employee_events.db")


class QueryMixin:
    def pandas_query(self, sql_query, params=()):
        with closing(connect(db_path.as_uri() + "?mode=ro", uri=True)) as conn:
            return pd.read_sql_query(sql_query, conn, params=params)

    def query(self, sql_query, params=()):
        with closing(connect(db_path.as_uri() + "?mode=ro", uri=True)) as conn:
            return conn.execute(sql_query, params).fetchall()


def query(func):
    """
    Decorator that runs a standard sql execution
    and returns a list of tuples
    """

    @wraps(func)
    def run_query(*args, **kwargs):
        query_string = func(*args, **kwargs)
        connection = connect(db_path)
        cursor = connection.cursor()
        result = cursor.execute(query_string).fetchall()
        connection.close()
        return result
    
    return run_query
