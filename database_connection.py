import mysql.connector
from getpass import getpass

connection = None

try:
    connection = mysql.connector.connect(
        host="localhost",
        port=3307,
        user="fintech_user",
        password=getpass("Enter MySQL password: "),
        database="fintech_db"
    )

    print("MySQL Connected Successfully")

    cursor = connection.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM fintech_customers"
    )

    result = cursor.fetchone()

    print("Total Customers:", result[0])

    cursor.close()

except mysql.connector.Error as error:
    print("Database Error:", error)

finally:
    if connection and connection.is_connected():
        connection.close()
        print("MySQL Connection Closed")