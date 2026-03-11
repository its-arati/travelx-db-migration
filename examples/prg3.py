import cx_Oracle
import os

def connect_to_oracle():
    oracle_connection_string = os.getenv("ORA_CONN_STR")
    return cx_Oracle.connect(oracle_connection_string)

oracleConnection = connect_to_oracle()

cursor = oracleConnection.cursor()

sql = "SELECT * FROM STUDENTS"

results = cursor.execute(sql)

allRows = results.fetchall()

for row in allRows:
    print(row)

studentName = input("Enter student name: ")
studentEmail = input("Enter student email: ")

insert_sql = f"INSERT INTO STUDENTS(NAME, EMAIL, ID) VALUES('{studentName}', '{studentEmail}', {len(allRows) + 1})"

cursor.execute(insert_sql)
oracleConnection.commit()

cursor.close()
oracleConnection.close()
