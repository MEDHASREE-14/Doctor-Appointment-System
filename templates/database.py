import mysql.connector

def get_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Medha@1406",
        database="doctor_appointment"
    )

    return connection