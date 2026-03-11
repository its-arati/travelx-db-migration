import cx_Oracle
import os
import mysql.connector

def connect_to_mysql():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PWD"),
        database=os.getenv("DB_SCHEMA")
    )

def connect_to_oracle():
    oracle_connection_string = os.getenv("ORA_CONN_STR")
    return cx_Oracle.connect(oracle_connection_string)
