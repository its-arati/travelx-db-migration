from db.datastore import connect_to_mysql, connect_to_oracle
import json
from models.mysql import populate_mysql_tables
from utils.utils import default_key_in_dict, first_not_none, convert_date, calculate_day_difference, parse_date_with_multiple_formats, remove_duplicates

from models.common import fetch_columns_for_table, fetch_columns_for_all_table, truncate_tables
from models.bills import convert_bill_row_to_structred_bill

import logging
import logging.handlers
from tqdm import tqdm

logger = logging.getLogger('migrate-bill-data')
handler = logging.handlers.RotatingFileHandler('migrate-bill-data.log', maxBytes=8*1024*1024, backupCount=80)
handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(handler)
logger.setLevel(logging.ERROR)
logger.info('This is an info message')

oracle_connection = connect_to_oracle()
mysql_connection = connect_to_mysql()

print(fetch_columns_for_all_table(mysql_connection, ['name'], 'agents'))

try:
    # clear all tables
    truncate_tables(mysql_connection, [
        'billdetails', 'passengers', 'bills', 'travelblocks', 'customers'
    ])
    # Create a cursor
    oracle_cursor = oracle_connection.cursor()

    allBillRows = fetch_columns_for_all_table(oracle_connection, ['DISTINCT *'], 'SCOTT.BILL' )

    # List to store the collated bill details
    bill_details_list = []

    # Initialize a progress bar
    progressRow = tqdm(total=len(allBillRows), desc="Fetching Data")

    # Fetch and print the data
    for row in allBillRows:
        # Convert date fields
        from_date = convert_date(row['FROMDATE'])  # FROMDATE in Oracle
        to_date = convert_date(row['TODATE'])    # TODATE in Oracle

        # Parse NOOFDAYS and use 0 in case of error
        try:
            noofdays = int(row['NOOFDAYS'])
        except (ValueError, TypeError):
            noofdays = 0

        # Calculate duration or use NOOFDAYS if available
        if noofdays > 0:
            duration = noofdays
        else:
            duration = calculate_day_difference(from_date, to_date)

        # Create a dictionary for bill details
        bill_details = convert_bill_row_to_structred_bill(row, from_date, to_date, duration)

        passengers_data = fetch_columns_for_table(oracle_connection, ['*'], 'SCOTT.PASSENGER_DETAILS', 'BLOCK_CD', row['BLOCK_CD'])

        if len(passengers_data) == 0:
            passengers_data = remove_duplicates(bill_details['BillPassengers'], 'Name')

        customer = dict()
        customer["Name"] = row['CUSTO_NAME']
        customer["Address"] = row['CUSTO_ADD']
        customer['Age'] = 0
        # Add passenger details to the 'Passengers' key
        for passenger_row in passengers_data:
            age = str(passenger_row.get('AGE')).strip()
            passenger_dict = {
                'Name': passenger_row['NAME'],
                'Age': age if age != '' else '0',
                'Sex': passenger_row['SEX'],
                'Relation': passenger_row['RELATION'],
            }
            customer['AgentCode'] = first_not_none(passenger_row.get('AGENT_CD'), 'DEFAULT')
            customer['PackageName'] = passenger_row.get('PACKAGE_NAME')
            customer['PackageDate'] = convert_date(passenger_row.get('PACKAGE_DATE'))
            customer['RegDate'] = convert_date(
                parse_date_with_multiple_formats(
                    first_not_none(default_key_in_dict(customer, 'RegDate', None), passenger_row.get('ENROLL_DATE'), bill_details.get('BillingDate'))
                )
            )

            bill_details['Passengers'].append(passenger_dict)

        customer['AgentCode'] = default_key_in_dict(customer, 'AgentCode', 'DEFAULT')
        
        # Fetch customer's age from the PASSENGERS data where relation is "Self"

        # Add customer details to the bill_details dictionary
        bill_details['Customer'] = customer

        # Add the bill details dictionary to the list
        bill_details_list.append(bill_details)

        progressRow.update(1)

    # Initialize a progress bar
    progress = tqdm(total=len(bill_details_list), desc="Copying Data")

    with open('data.json', 'w', encoding = 'utf8') as outfile:
        json.dump(bill_details_list, outfile)

    for data in bill_details_list:
        progress.update(1)
        logger.info('Copying data from Oracle to MySQL %s', data['BillId'])
        populate_mysql_tables(data, mysql_connection, logger=logger)

except Exception as e:
    logger.error('Exception occurred while copying ', e)

finally:
    # Close the cursor and connection
    if oracle_cursor:
        oracle_cursor.close()
    if oracle_connection:
        oracle_connection.close()
