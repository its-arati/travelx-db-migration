def fetch_all_rows_customer(conn, identifier, is_block_cd=True):
    """
    Fetch all rows from SCOTT.CUSTOMER based on BLOCK_CD or BILLNO, and return as key-value pairs.

    :param conn: cx_Oracle connection object
    :param identifier: BLOCK_CD or BILLNO value
    :param is_block_cd: True if identifier is BLOCK_CD, False if BILLNO
    :return: List of dictionaries (key-value pairs)
    """
    query = "SELECT * FROM SCOTT.CUSTOMER WHERE BLOCK_CD = :id" if is_block_cd else "SELECT * FROM SCOTT.CUSTOMER WHERE BILLNO = :id"
    cursor = conn.cursor()
    cursor.execute(query, id=identifier)
    columns = [col[0] for col in cursor.description]
    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
    cursor.close()
    return rows

def fetch_columns_for_customer(conn, identifier, columns, is_block_cd=True):
    """
    Fetch specific columns for a particular BILLNO or BLOCK_CD, and return as key-value pairs.

    :param conn: cx_Oracle connection object
    :param identifier: BLOCK_CD or BILLNO value
    :param columns: List of column names to retrieve
    :param is_block_cd: True if identifier is BLOCK_CD, False if BILLNO
    :return: List of dictionaries (key-value pairs)
    """
    columns_str = ", ".join(columns)
    query = f"SELECT {columns_str} FROM SCOTT.CUSTOMER WHERE BLOCK_CD = :id" if is_block_cd else f"SELECT {columns_str} FROM SCOTT.CUSTOMER WHERE BILLNO = :id"
    
    cursor = conn.cursor()
    cursor.execute(query, id=identifier)
    result_columns = [col[0] for col in cursor.description]
    rows = [dict(zip(result_columns, row)) for row in cursor.fetchall()]
    cursor.close()
    return rows
