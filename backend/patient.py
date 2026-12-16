
from templates.database import get_connection


def register_patient(name, email, password, phone, age, gender):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
        INSERT INTO users (name, email, password, role)
        VALUES (%s, %s, %s, 'Patient')
        """

        cursor.execute(query, (name, email, password))
        user_id = cursor.lastrowid

        query = """
        INSERT INTO patients (user_id, phone, age, gender)
        VALUES (%s, %s, %s, %s)
        """

        cursor.execute(query, (user_id, phone, age, gender))
        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_patients():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT patients.id, users.name, users.email,
           patients.phone, patients.age, patients.gender
    FROM patients
    JOIN users ON patients.user_id = users.id
    """

    cursor.execute(query)
    patients = cursor.fetchall()

    cursor.close()
    connection.close()

    return patients


def get_patient(patient_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT patients.id, users.name, users.email,
           patients.phone, patients.age, patients.gender
    FROM patients
    JOIN users ON patients.user_id = users.id
    WHERE patients.id = %s
    """

    cursor.execute(query, (patient_id,))
    patient = cursor.fetchone()

    cursor.close()
    connection.close()

    return patient
