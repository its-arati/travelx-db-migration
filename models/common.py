import mysql.connector

def truncate_tables(conn, tables):
    """
    Truncate the specified tables in the MySQL database.

    :param conn: MySQL connection object
    :param tables: List of table names to truncate
    """
    cursor = conn.cursor()
    try:
        # Disable foreign key checks to allow truncating tables with dependencies
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
        
        # Truncate each table in the provided list
        for table in tables:
            cursor.execute(f"TRUNCATE TABLE `{table}`;")
        
        # Re-enable foreign key checks
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
        
        # Commit the changes
        conn.commit()
        print(f"Successfully truncated tables: {tables}")
    except Exception as e:
        # Rollback in case of error
        conn.rollback()
        print(f"Error truncating tables: {e}")
    finally:
        # Close the cursor
        cursor.close()

    

def fetch_columns_for_table(conn, columns, table, identifyingColumn, identifier):
    """
    fetches data for all columns defined in parameter from table.
    """
    columns_str = ", ".join(columns)
    query = f"SELECT {columns_str} FROM {table} WHERE {identifyingColumn} = :id"
    
    cursor = conn.cursor()
    cursor.execute(query, id=identifier)
    result_columns = [col[0] for col in cursor.description]
    rows = [dict(zip(result_columns, row)) for row in cursor.fetchall()]
    cursor.close()
    return rows

def fetch_columns_for_all_table(conn, columns, table):
    columns_str = ", ".join(columns)
    query = f"SELECT {columns_str} FROM {table}"
    
    cursor = conn.cursor()
    cursor.execute(query)
    result_columns = [col[0] for col in cursor.description]
    rows = [dict(zip(result_columns, row)) for row in cursor.fetchall()]
    cursor.close()
    return rows

def insert_into_table(conn, table_name, data):
    """
    Inserts a dictionary into a specified MySQL table.
    
    :param conn: MySQL connection object
    :param table_name: Name of the table to insert data into
    :param data: Dictionary containing the column names as keys and values to insert
    :return: The number of rows inserted or error message
    """
    try:
        # Extract keys and values from the dictionary
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["%s"] * len(data))
        values = tuple(data.values())

        # Construct the SQL query
        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        
        # Execute the query
        cursor = conn.cursor()
        cursor.execute(query, values)
        
        return cursor.rowcount  # Return the number of rows inserted
    except mysql.connector.Error as err:
        raise f"Error: {err}"
    finally:
        if 'cursor' in locals():
            cursor.close()

def generate_unique_key(cursor, table_name, supplied_key, key_column_name='id', max_attempts=100, logger = None):

    # Check if the supplied key already exists in the database
    # cursor.reset()
    sql = f"SELECT COUNT({key_column_name}) FROM {table_name} WHERE {key_column_name} LIKE %s"
    cursor.execute(sql, (f"{supplied_key}%",))
    count = cursor.fetchone()[0]

    if count == 0:
        return supplied_key  # Key is unique, no need to modify

    logger and logger.warning('Supplied key %s has %s duplicate values in %s', supplied_key, count, table_name)

    # Key already exists, generate a unique key
    logger and logger.info('Generating a unique key using %s for table %s', supplied_key, table_name)
    attempts = 1
    while attempts <= max_attempts:
        count = count + 1
        # Generate a suffix based on the count of existing keys
        suffix = f"/D{count:02}"

        # Check if the new key exists in the database
        new_key = f"{supplied_key}{suffix}"
        # cursor.reset()
        cursor.execute(f"SELECT COUNT({key_column_name}) FROM {table_name} WHERE {key_column_name} = %s", (new_key,))
        count_new_key = cursor.fetchone()[0]

        if count_new_key == 0:
            logger and logger.info('Generated a unique key using %s for table %s', supplied_key, table_name)
            return new_key  # Unique key generated

        attempts += 1

    # Maximum attempts reached, raise an exception or handle as needed
    raise Exception(f"Failed to generate a unique key for {supplied_key} after {max_attempts} attempts")
