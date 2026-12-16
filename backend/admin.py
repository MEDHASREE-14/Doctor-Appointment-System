
from templates.database import get_connection


def get_dashboard():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM patients")
    patient_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM doctors")
    doctor_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM appointments")
    appointment_count = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM appointments WHERE status = 'Pending'"
    )
    pending_count = cursor.fetchone()[0]

    cursor.close()
    connection.close()

    return {
        "patients": patient_count,
        "doctors": doctor_count,
        "appointments": appointment_count,
        "pending_appointments": pending_count
    }


def get_all_users():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT id, name, email, role
    FROM users
    ORDER BY id
    """

    cursor.execute(query)
    users = cursor.fetchall()

    cursor.close()
    connection.close()

    return users


def delete_user(user_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM appointments WHERE patient_id = %s",
            (user_id,)
        )

        cursor.execute(
            "DELETE FROM appointments WHERE doctor_id = %s",
            (user_id,)
        )

        cursor.execute(
            "DELETE FROM patients WHERE user_id = %s",
            (user_id,)
        )

        cursor.execute(
            "DELETE FROM doctors WHERE user_id = %s",
            (user_id,)
        )

        cursor.execute(
            "DELETE FROM users WHERE id = %s",
            (user_id,)
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
