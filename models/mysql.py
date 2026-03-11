import logging
import mysql.connector
from models.common import *
from utils.utils import *

def insert_customer(cursor, customer_data, logger: logging.Logger = None):
    logger.info('inserting customer data: %s', customer_data) 

    query = """
        INSERT INTO customers (Name, Address, Contact, Age)
        VALUES (%s, %s, %s, %s)
    """
    # cursor.reset()
    cursor.execute(query, (customer_data["Name"], customer_data["Address"], 'N/A', customer_data["Age"]))
    
    logger.info('Customer inserted with id: %s', cursor.lastrowid)
    return cursor.lastrowid

def insert_travel_block(cursor: mysql.connector.cursor_cext.CMySQLCursor, travel_block_data, cust_id, logger: logging.Logger = None):
    logger and logger.info('Inserting travel block data %s for customer %s', travel_block_data, cust_id)
    # Fetch AgentID based on AgentCode
    agent_query = "SELECT AgentID FROM agents WHERE AgentCode = %s"
    # cursor.reset()
    cursor.execute(agent_query, (travel_block_data["Customer"]["AgentCode"],))
    agent_id = cursor.fetchone()[0] if cursor.rowcount else None

    # Fetch ActivePackageID based on PackageName and PackageDate (assuming PackageDate is provided)
    if default_key_in_dict(travel_block_data["Customer"], "PackageDate") is None:
        packName =travel_block_data["Customer"].get("PackageName") or "Unknown Package Name"
        logger.warning('For customer id %s package date is none. will take the first active package found for %s', cust_id, packName)
        try: 
            package_query = """
                SELECT ActivePackageID
                FROM activepackages ap
                JOIN travelpackages tp ON ap.PackageID = tp.PackageID
                WHERE tp.PackageName = %s
            """
            
            # cursor.reset()
            cursor.execute(package_query, (packName,))
        except Exception as e:
            e.with_traceback()
    else:
        package_query = """
            SELECT ActivePackageID
            FROM activepackages ap
            JOIN travelpackages tp ON ap.PackageID = tp.PackageID
            WHERE tp.PackageName = %s AND ap.AvailableDate = %s
        """
        
        # cursor.reset()
        cursor.execute(package_query, (
            travel_block_data["Customer"]["PackageName"],
            travel_block_data['Customer']['PackageDate']
        ))
    active_package_id = cursor.fetchone()[0] if cursor.rowcount else None

    logger.info('Active package id selected for %s is %s', cust_id, active_package_id)

    travel_block_code = generate_unique_key(cursor, 'travelblocks', travel_block_data["TravelBlockCode"], 'BlockCode', 12)

    # Insert into travelblocks
    query = """
        INSERT INTO travelblocks (BlockCode, RegistrationDate, AgentID, ActivePackageID, CustomerID)
        VALUES (%s, %s, %s, %s, %s)
    """
    # cursor.reset()
    logger.info('Inserting travel block data for %s', travel_block_code)
    cursor.execute(query, (
        travel_block_code,
        travel_block_data["Customer"]["RegDate"],
        agent_id,
        active_package_id,
        cust_id
    ))
    travel_block_data["TravelBlockCode"] = travel_block_code
    return travel_block_code


def insert_passenger(cursor, passenger_data, travel_block_id, logger: logging.Logger = None):
    query = """
        INSERT INTO passengers (Name, Age, Sex, Relation, TravelBlockID)
        VALUES (%s, %s, %s, %s, %s)
    """
    # cursor.reset()
    logger.info('Inserting passenger data %s on %s', passenger_data, travel_block_id)
    cursor.execute(query, (
        passenger_data["Name"],
        passenger_data["Age"],
        passenger_data["Sex"],
        passenger_data["Relation"],
        travel_block_id
    ))

from tqdm import tqdm

# ... (Previous code for connection and other functions)

def insert_bill_details(mysql_cursor, bill_id, bill_details_list, logger: logging.Logger = None):
    # Insert into BillDetails
    query = """
        INSERT INTO BillDetails (BillID, JourneyDate, JourneyDetails, Distance, RateAdult, RateChild, Cost, AdultCnt, ChildCnt, SeniorCnt, RateSenior)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    mysql_cursor.reset()
    for detail in bill_details_list:
        logger.info('Inserting bill details for bill %s: %s', bill_id, detail)
        mysql_cursor.execute(query, (
            bill_id,
            detail["Date"],
            detail["Detail"],
            detail["Km"],
            detail["AdultRate"],
            detail["ChildRate"],
            detail["Subtotal"],
            detail["AdultCount"],
            detail["ChildCount"],
            detail.get('SeniorCount'),
            detail.get('SeniorRate')
        ))

def insert_bill(mysql_cursor, bill_data, logger: logging.Logger = None):
    # Insert into Bill
    query = """
        INSERT INTO Bills (
            BillID, TravelBlockID, Source, Destination, ViaPlace, StartDate, EndDate,
            Duration, Distance, AdultCnt, ChildCnt, RateAdult, RateChild, Documents, BillingDate
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
    """

    bill_id = generate_unique_key(mysql_cursor, 'Bills', bill_data["BillId"], 'BillId', logger=logger)
    mysql_cursor.reset()
    logger.info('Inserting Bill Data %s as %s', bill_data, bill_id)
    mysql_cursor.execute(query, (
        bill_id,
        bill_data["TravelBlockCode"],
        bill_data["Source"],
        bill_data["Destination"],
        bill_data["Via"],
        bill_data["FromDate"],
        bill_data["ToDate"],
        bill_data["NoOfDays"],
        bill_data["TotalKm"],
        bill_data["AdultCount"],
        bill_data["ChildCount"],
        bill_data["RateAdult"],
        bill_data["RateChild"],
        bill_data["Documents"],
        bill_data["BillingDate"]
    ))
    
    bill_data["BillId"] = bill_id

    # Insert BillDetails
    insert_bill_details(mysql_cursor, bill_id, bill_data["Details"], logger)

    return bill_id



def populate_mysql_tables(data, mysql_connection, logger: logging.Logger = None):
    try:
        logger.info('Initiating data copy to mysql')
        mysql_cursor = mysql_connection.cursor(buffered=True)

        # Insert Customer
        customer_id = insert_customer(mysql_cursor, data["Customer"], logger)

        # Insert Travel Block
        travel_block_id = insert_travel_block(mysql_cursor, data, customer_id, logger)

        # Insert Passengers
        for passenger in data["Passengers"]:
            insert_passenger(mysql_cursor, passenger, travel_block_id, logger)

        # Insert Bill
        bill_id = insert_bill(mysql_cursor, data, logger)

        logger and logger.info('Bill Successfully pushed into MySQL with id %s', bill_id)
        # Commit the changes
        mysql_connection.commit()
        mysql_cursor.close()

        # print("Data inserted successfully.")

    except Exception as e:
        logger and logger.error('Exception %s occurred while inserting the data %s', e, data)
