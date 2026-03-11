from datetime import datetime
import logging

def default_key_in_dict(d: dict, key: str, default = None):
    try:
        return d[key]
    except KeyError:
        return default

def first_not_none(*args):
    for arg in args:
        if arg is not None:
            return arg
    return None

def convert_date(oracle_date, logger: logging.Logger = None):
    # print(oracle_date)
    try:
        if oracle_date is None:
            return None
        if isinstance(oracle_date, datetime):
            return oracle_date.strftime("%Y-%m-%d")
        return datetime.strptime(oracle_date, "%d/%m/%Y").date().strftime("%Y-%m-%d")
    except Exception as e:
        # print(e)
        # e.with_traceback()
        logger and logger.error('Date value was not in expected format %s', oracle_date)
        return None
    
from datetime import datetime

def parse_date_with_multiple_formats(date_string: str, formats = ["%d/%m/%Y", "%Y-%m-%d", "%m/%d/%Y"]) -> datetime | None:
    """
    Parses a date string that may match one of several formats.

    :param date_string: The date string to parse.
    :param formats: A list of possible date formats.
    :return: A datetime object if parsing is successful, or None if all formats fail.
    """
    if date_string is None:
            return None
    
    if isinstance(date_string, datetime):
        return date_string

    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue  # Try the next format
    return None  # If all formats fail

def calculate_day_difference(date1: str, date2: str) -> int:
    """
    Calculates the day difference between two dates in dd/mm/yyyy format.

    :param date1: The first date as a string in dd/mm/yyyy format.
    :param date2: The second date as a string in dd/mm/yyyy format.
    :return: The difference in days as an integer.
    """
    if date1 is None or date2 is None:
        return 0

    # Parse the strings into datetime objects
    d1 = parse_date_with_multiple_formats(date1)
    d2 = parse_date_with_multiple_formats(date2)

    # Calculate the difference in days
    day_difference = (d2 - d1).days

    return abs(day_difference)  # Return the absolute difference

def extract_passenger_details(row: dict[str, object]) -> list[dict[str, object]]:
    """
    Extracts passenger details from a row dictionary of the SCOTT.BILL table.

    :param row: A dictionary representing a single row of the bill table.
    :return: A list of dictionaries, each containing Name, Age, and Relation of a passenger.
    """
    passengers = []

    for i in range(1, 11):  # Assuming there are 10 passenger fields (P1-P10, A1-A10, R1-R10)
        name_key = f"P{i}"
        age_key = f"A{i}"
        relation_key = f"R{i}"

        if name_key in row and row[name_key]:  # Check if the passenger name exists and is not None
            passenger = {
                "NAME": row.get(name_key, ""),  # Default to empty string if missing
                "AGE": row.get(age_key, ""),    # Default to empty string if missing
                "RELATION": row.get(relation_key, ""),  # Default to empty string if missing
                "SEX": 'x'
            }
            passengers.append(passenger)

    return passengers

def remove_duplicates(data_list, field_name):
    """
    Remove duplicate entries from a list of dictionaries based on a specified field.

    :param data_list: List of dictionaries to process.
    :param field_name: The field name to identify duplicates.
    :return: A list with duplicates removed.
    """
    seen = set()
    unique_list = []
    
    for item in data_list:
        field_value = item.get(field_name)
        if field_value not in seen and str(field_value).strip() != '':
            seen.add(field_value)
            unique_list.append(item)
    
    return unique_list

