from utils.utils import first_not_none, convert_date, extract_passenger_details, parse_date_with_multiple_formats

def fetch_all_rows(conn, identifier, is_block_cd=True):
    """
    Fetch all rows from SCOTT.BILL based on BLOCK_CD or BILLNO, and return as key-value pairs.

    :param conn: cx_Oracle connection object
    :param identifier: BLOCK_CD or BILLNO value
    :param is_block_cd: True if identifier is BLOCK_CD, False if BILLNO
    :return: List of dictionaries (key-value pairs)
    """
    query = "SELECT * FROM SCOTT.BILL WHERE BLOCK_CD = :id" if is_block_cd else "SELECT * FROM SCOTT.BILL WHERE BILLNO = :id"
    cursor = conn.cursor()
    cursor.execute(query, id=identifier)
    columns = [col[0] for col in cursor.description]
    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
    cursor.close()
    return rows

def fetch_specific_data(conn, identifier, is_block_cd=True):
    """
    Fetch specific columns (SOURCE, DESTI, FROMDATE, TODATE) from SCOTT.BILL as key-value pairs.

    :param conn: cx_Oracle connection object
    :param identifier: BLOCK_CD or BILLNO value
    :param is_block_cd: True if identifier is BLOCK_CD, False if BILLNO
    :return: List of dictionaries (key-value pairs)
    """
    query = """
    SELECT SOURCE, DESTI, FROMDATE, TODATE 
    FROM SCOTT.BILL 
    WHERE BLOCK_CD = :id""" if is_block_cd else """
    SELECT SOURCE, DESTI, FROMDATE, TODATE 
    FROM SCOTT.BILL 
    WHERE BILLNO = :id"""
    
    cursor = conn.cursor()
    cursor.execute(query, id=identifier)
    columns = [col[0] for col in cursor.description]
    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
    cursor.close()
    return rows

def fetch_columns_for_bill(conn, identifier, columns, is_block_cd=True):
    """
    Fetch specific columns for a particular BILLNO or BLOCK_CD, and return as key-value pairs.

    :param conn: cx_Oracle connection object
    :param identifier: BLOCK_CD or BILLNO value
    :param columns: List of column names to retrieve
    :param is_block_cd: True if identifier is BLOCK_CD, False if BILLNO
    :return: List of dictionaries (key-value pairs)
    """
    columns_str = ", ".join(columns)
    query = f"SELECT {columns_str} FROM SCOTT.BILL WHERE BLOCK_CD = :id" if is_block_cd else f"SELECT {columns_str} FROM SCOTT.BILL WHERE BILLNO = :id"
    
    cursor = conn.cursor()
    cursor.execute(query, id=identifier)
    result_columns = [col[0] for col in cursor.description]
    rows = [dict(zip(result_columns, row)) for row in cursor.fetchall()]
    cursor.close()
    return rows

def convert_bill_row_to_structred_bill(row, from_date, to_date, duration):
        bill_details = {
            'BillId': row['BILLNO'],
            'TravelBlockCode': row['BLOCK_CD'],
            'Source': row['SOURCE'],
            'Destination': row['DESTI'],
            'Via': row['VIA'],
            'FromDate': from_date,
            'ToDate': to_date,
            'NoOfDays': duration,
            'TotalKm': row['TOTKM'],
            'AdultCount': row['ADULT'],
            'ChildCount': row['CHILD'],
            'RateAdult': row['A_RATE'],
            'RateChild': row['C_RATE'],
            'Details': [
                {'Date': convert_date(row['DATE1']), 'Detail': row['DETAIL1'], 'Km': row['KM1'], 'AdultRate': row['ADULT1'], 'ChildRate': row['CHILD1'], 'Subtotal': row['STOTAL1'], 'AdultCount': first_not_none(row['AD1'], row['ADULT']), 'ChildCount': first_not_none(row['C1'], row['CHILD']), 'SeniorCount': row['SCZ1'], 'SeniorRate': row['SC1'] },
                {'Date': convert_date(row['DATE2']), 'Detail': row['DETAIL2'], 'Km': row['KM2'], 'AdultRate': row['ADULT2'], 'ChildRate': row['CHILD2'], 'Subtotal': row['STOTAL2'], 'AdultCount': first_not_none(row['AD2'], row['ADULT']), 'ChildCount': first_not_none(row['C2'], row['CHILD']), 'SeniorCount': row['SCZ2'], 'SeniorRate': row['SC2'] },
                {'Date': convert_date(row['DATE3']), 'Detail': row['DETAIL3'], 'Km': row['KM3'], 'AdultRate': row['ADULT3'], 'ChildRate': row['CHILD3'], 'Subtotal': row['STOTAL3'], 'AdultCount': first_not_none(row['AD3'], row['ADULT']), 'ChildCount': first_not_none(row['C3'], row['CHILD']), 'SeniorCount': row['SCZ3'], 'SeniorRate': row['SC3'] },
                {'Date': None,                       'Detail': row['DETAIL4'], 'Km': row['KM4'], 'AdultRate': None,          'ChildRate': None,          'Subtotal': row['STOTAL4'], 'AdultCount': first_not_none(row['AD4'], row['ADULT']), 'ChildCount': first_not_none(row['C4'], row['CHILD']), 'SeniorCount': row['SCZ4'], 'SeniorRate': None },
                {'Date': convert_date(row['DATE5']), 'Detail': row['DETAIL5'], 'Km': row['KM5'], 'AdultRate': row['ADULT4'], 'ChildRate': row['CHILD4'], 'Subtotal': row['STOTAL5'], 'AdultCount': first_not_none(row['AD5'], row['ADULT']), 'ChildCount': first_not_none(row['C5'], row['CHILD']), 'SeniorCount': row['SCZ5'], 'SeniorRate': row['SC4'] },
                # Add more details as needed
            ],
            'TotalAmount': row['TOTAL'],  # Assuming TOTAL is at index 43
            'Documents': row['DOCUMENTS'],
            'Passengers': [],  # Placeholder for passenger details
            'BillPassengers': extract_passenger_details(row),
            'BillingDate': convert_date(parse_date_with_multiple_formats(row['BDATE']))
        }
        
        return bill_details