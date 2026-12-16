
from templates.database import get_connection


def register_doctor(name, email, password, specialization, availability, fee):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
        INSERT INTO users (name, email, password, role)
        VALUES (%s, %s, %s, 'Doctor')
        """

        cursor.execute(query, (name, email, password))
        user_id = cursor.lastrowid

        query = """
        INSERT INTO doctors
        (user_id, specialization, availability, consultation_fee)
        VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (user_id, specialization, availability, fee)
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_doctors():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT doctors.id, users.name, users.email,
           doctors.specialization,
           doctors.availability,
           doctors.consultation_fee
    FROM doctors
    JOIN users ON doctors.user_id = users.id
    """

    cursor.execute(query)
    doctors = cursor.fetchall()

    cursor.close()
    connection.close()

    return doctors


def get_doctor(doctor_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT doctors.id, users.name, users.email,
           doctors.specialization,
           doctors.availability,
           doctors.consultation_fee
    FROM doctors
    JOIN users ON doctors.user_id = users.id
    WHERE doctors.id = %s
    """

    cursor.execute(query, (doctor_id,))
    doctor = cursor.fetchone()

    cursor.close()
    connection.close()

    return doctor


def update_availability(doctor_id, availability):
    connection = get_connection()
    cursor = connection.cursor()

    query = """
    UPDATE doctors
    SET availability = %s
    WHERE id = %s
    """

    cursor.execute(query, (availability, doctor_id))
    connection.commit()

    cursor.close()
    connection.close()
