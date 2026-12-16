
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import unquote
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from templates.database import get_connection
from backend.patient import register_patient, get_patients
from backend.doctor import register_doctor, get_doctors
from backend.appointment import (
    book_appointment,
    get_appointments,
    get_patient_appointments,
    accept_appointment,
    reject_appointment,
    cancel_appointment
)
from backend.admin import get_dashboard, get_all_users, delete_user
from backend.receptionist import (
    get_all_appointments,
    get_patient_details,
    update_appointment_status
)


class DoctorHandler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, default=str).encode("utf-8"))

    def read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(length)
        return json.loads(data.decode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self):
        path = unquote(self.path.split("?")[0])

        if path == "/":
            path = "/login.html"

        api_routes = {
            "/api/doctors": get_doctors,
            "/api/patients": get_patients,
            "/api/appointments": get_appointments,
            "/api/receptionist/appointments": get_all_appointments,
            "/api/admin/dashboard": get_dashboard,
            "/api/admin/users": get_all_users
        }

        if path in api_routes:
            try:
                self.send_json(api_routes[path]())
            except Exception as error:
                self.send_json({"error": str(error)}, 500)
            return

        if path.startswith("/api/"):
            self.send_json({"error": "API not found"}, 404)
            return

        if path.endswith(".html"):
            folder = os.path.join(BASE_DIR, "templates")
        elif path.startswith(("/css/", "/js/", "/images/")):
            folder = os.path.join(BASE_DIR, "static")
        else:
            self.send_json({"error": "Page not found"}, 404)
            return

        file_path = os.path.normpath(
            os.path.join(folder, path.lstrip("/"))
        )

        if os.path.commonpath([folder, file_path]) != folder:
            self.send_json({"error": "Invalid path"}, 403)
            return

        if not os.path.isfile(file_path):
            self.send_json({"error": "File not found"}, 404)
            return

        content_types = {
            ".html": "text/html",
            ".css": "text/css",
            ".js": "application/javascript",
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".webp": "image/webp"
        }

        extension = os.path.splitext(file_path)[1].lower()
        content_type = content_types.get(
            extension, "application/octet-stream"
        )

        with open(file_path, "rb") as file:
            content = file.read()

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        try:
            data = self.read_json()
            path = self.path.split("?")[0]

            if path == "/api/login":
                email = data["email"]
                password = data["password"]
                role = data["role"]

                connection = get_connection()
                cursor = connection.cursor(dictionary=True)

                try:
                    query = """
                        SELECT id, name, email, role
                        FROM users
                        WHERE email = %s
                        AND password = %s
                        AND role = %s
                    """

                    cursor.execute(query, (email, password, role))
                    user = cursor.fetchone()
                finally:
                    cursor.close()
                    connection.close()

                if user:
                    self.send_json({
                        "success": True,
                        "message": "Login successful",
                        "user": user
                    })
                else:
                    self.send_json({
                        "success": False,
                        "message": "Invalid email, password or role"
                    }, 401)

            elif path == "/api/register":
                register_patient(
                    data["name"],
                    data["email"],
                    data["password"],
                    data["phone"],
                    data["age"],
                    data["gender"]
                )

                self.send_json({
                    "message": "Patient registered successfully"
                }, 201)

            elif path == "/api/doctors/register":
                register_doctor(
                    data["name"],
                    data["email"],
                    data["password"],
                    data["specialization"],
                    data["availability"],
                    data["fee"]
                )

                self.send_json({
                    "message": "Doctor registered successfully"
                }, 201)

            elif path == "/api/appointments":
                result = book_appointment(
                    data["patient_id"],
                    data["doctor_id"],
                    data["date"],
                    data["time"],
                    data["reason"]
                )

                if result:
                    self.send_json({
                        "message": "Appointment booked successfully"
                    }, 201)
                else:
                    self.send_json({
                        "error": "Doctor is already booked at this time"
                    }, 409)

            elif path == "/api/appointments/accept":
                result = accept_appointment(data["appointment_id"])
                self.send_json({"success": result})

            elif path == "/api/appointments/reject":
                result = reject_appointment(data["appointment_id"])
                self.send_json({"success": result})

            elif path == "/api/appointments/cancel":
                result = cancel_appointment(data["appointment_id"])
                self.send_json({"success": result})

            elif path == "/api/receptionist/status":
                result = update_appointment_status(
                    data["appointment_id"],
                    data["status"]
                )
                self.send_json({"success": result})

            elif path == "/api/admin/delete-user":
                delete_user(data["user_id"])
                self.send_json({
                    "message": "User deleted successfully"
                })

            else:
                self.send_json({"error": "API not found"}, 404)

        except KeyError as error:
            self.send_json({
                "error": "Missing field: " + str(error)
            }, 400)

        except Exception as error:
            self.send_json({"error": str(error)}, 500)


server = HTTPServer(("localhost", 8000), DoctorHandler)

print("Doctor Appointment System Started")
print("Open http://localhost:8000")

server.serve_forever()
