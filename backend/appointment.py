
from templates.database import get_connection


def book_appointment(patient_id, doctor_id, date, time, reason):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
        SELECT id FROM appointments
        WHERE doctor_id = %s
        AND appointment_date = %s
        AND appointment_time = %s
        AND status IN ('Pending', 'Accepted')
        """

        cursor.execute(query, (doctor_id, date, time))

        if cursor.fetchone():
            return False

        query = """
        INSERT INTO appointments
        (patient_id, doctor_id, appointment_date,
         appointment_time, reason, status)
        VALUES (%s, %s, %s, %s, %s, 'Pending')
        """

        cursor.execute(
            query,
            (patient_id, doctor_id, date, time, reason)
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_appointments():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT appointments.id,
           p.name AS patient_name,
           d.name AS doctor_name,
           appointments.patient_id,
           appointments.doctor_id,
           appointments.appointment_date,
           appointments.appointment_time,
           appointments.reason,
           appointments.status
    FROM appointments
    JOIN patients ON appointments.patient_id = patients.id
    JOIN users p ON patients.user_id = p.id
    JOIN doctors ON appointments.doctor_id = doctors.id
    JOIN users d ON doctors.user_id = d.id
    ORDER BY appointments.appointment_date,
             appointments.appointment_time
    """

    cursor.execute(query)
    appointments = cursor.fetchall()

    cursor.close()
    connection.close()

    return appointments


def get_patient_appointments(patient_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT appointments.id,
           d.name AS doctor_name,
           doctors.specialization,
           appointments.appointment_date,
           appointments.appointment_time,
           appointments.reason,
           appointments.status
    FROM appointments
    JOIN doctors ON appointments.doctor_id = doctors.id
    JOIN users d ON doctors.user_id = d.id
    WHERE appointments.patient_id = %s
    ORDER BY appointments.appointment_date
    """

    cursor.execute(query, (patient_id,))
    records = cursor.fetchall()

    cursor.close()
    connection.close()

    return records


def update_appointment(appointment_id, status):
    if status not in ("Accepted", "Rejected", "Cancelled"):
        raise ValueError("Invalid appointment status")

    connection = get_connection()
    cursor = connection.cursor()

    query = """
    UPDATE appointments
    SET status = %s
    WHERE id = %s
    """

    cursor.execute(query, (status, appointment_id))
    connection.commit()

    updated = cursor.rowcount > 0

    cursor.close()
    connection.close()

    return updated


def accept_appointment(appointment_id):
    return update_appointment(appointment_id, "Accepted")


def reject_appointment(appointment_id):
    return update_appointment(appointment_id, "Rejected")


def cancel_appointment(appointment_id):
    return update_appointment(appointment_id, "Cancelled")
