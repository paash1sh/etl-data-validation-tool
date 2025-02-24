"""
Database connection utilities for ETL validation
Supports PostgreSQL, MySQL, SQL Server
"""

import os
import pandas as pd


def get_postgres_connection():
    import psycopg2
    return psycopg2.connect(
        host=os.getenv("PG_HOST"),
        database=os.getenv("PG_DATABASE"),
        user=os.getenv("PG_USER"),
        password=os.getenv("PG_PASSWORD"),
        port=os.getenv("PG_PORT", 5432)
    )


def get_sqlserver_connection():
    import pyodbc
    conn_str = (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={os.getenv('MSSQL_HOST')};"
        f"DATABASE={os.getenv('MSSQL_DATABASE')};"
        f"UID={os.getenv('MSSQL_USER')};"
        f"PWD={os.getenv('MSSQL_PASSWORD')}"
    )
    return pyodbc.connect(conn_str)


def query_to_df(connection, query, params=None):
    """Execute SQL query and return DataFrame"""
    return pd.read_sql(query, connection, params=params)


def get_table_row_count(connection, table_name, schema="dbo"):
    df = query_to_df(connection, f"SELECT COUNT(*) as cnt FROM {schema}.{table_name}")
    return df["cnt"].iloc[0]


def get_table_columns(connection, table_name, schema="dbo"):
    df = query_to_df(
        connection,
        f"SELECT COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS "
        f"WHERE TABLE_NAME = '{table_name}' AND TABLE_SCHEMA = '{schema}'"
    )
    return df


def compare_table_counts(source_conn, target_conn, tables):
    """Compare row counts for multiple tables"""
    results = []
    print(f"\n{'Table':<35} {'Source':>10} {'Target':>10} {'Match':>8}")
    print("-" * 65)
    for table in tables:
        src = get_table_row_count(source_conn, table)
        tgt = get_table_row_count(target_conn, table)
        match = src == tgt
        icon = "✅" if match else "❌"
        print(f"{table:<35} {src:>10} {tgt:>10} {icon:>8}")
        results.append({"table": table, "source": src, "target": tgt, "match": match})
    return results
# db connector
