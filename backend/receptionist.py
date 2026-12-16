
from templates.database import get_connection


def get_all_appointments():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT appointments.id,
           p.name AS patient_name,
           p.email AS patient_email,
           patients.phone,
           d.name AS doctor_name,
           doctors.specialization,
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
    records = cursor.fetchall()

    cursor.close()
    connection.close()

    return records


def get_patient_details(patient_id):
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


def update_appointment_status(appointment_id, status):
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
