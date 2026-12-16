
let appointments = [];

async function login() {
    let email = document.getElementById("loginEmail").value;
    let password = document.getElementById("loginPassword").value;
    let role = document.getElementById("loginRole").value;
    let message = document.getElementById("loginMessage");

    if (email == "" || password == "" || role == "") {
        message.innerHTML = "Please fill all the fields.";
        return;
    }

    try {
        let response = await fetch("/api/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email: email,
                password: password,
                role: role
            })
        });

        let result = await response.json();

        if (response.ok && result.success) {
            sessionStorage.setItem("loggedInUser", JSON.stringify(result.user));

            message.innerHTML = "Login successful! Redirecting...";

            setTimeout(function () {
                window.location.href = "/index.html";
            }, 1000);
        }
        else {
            message.innerHTML = result.message || "Invalid login details.";
        }
    }
    catch (error) {
        message.innerHTML = "Unable to connect to the server.";
    }
}

function sendMessage() {
    let name = document.getElementById("contactName").value;
    let email = document.getElementById("contactEmail").value;
    let subject = document.getElementById("contactSubject").value;
    let message = document.getElementById("contactMessage").value;

    if (name == "" || email == "" || subject == "" || message == "") {
        document.getElementById("contactResult").innerHTML =
            "Please fill all the fields.";
    }
    else {
        document.getElementById("contactResult").innerHTML =
            "Thank you! Your message has been submitted successfully.";
    }
}

function bookAppointment() {
    let name = document.getElementById("patientName").value;
    let email = document.getElementById("patientEmail").value;
    let phone = document.getElementById("patientPhone").value;
    let doctor = document.getElementById("doctorName").value;
    let date = document.getElementById("appointmentDate").value;
    let time = document.getElementById("appointmentTime").value;
    let reason = document.getElementById("appointmentReason").value;

    if (name == "" || email == "" || phone == "" || doctor == "" ||
        date == "" || time == "" || reason == "") {

        document.getElementById("appointmentMessage").innerHTML =
            "Please fill all the fields.";

    }
    else {
        let appointment = {
            patient: name,
            email: email,
            phone: phone,
            doctor: doctor,
            date: date,
            time: time,
            reason: reason,
            status: "Pending"
        };

        let clash = false;

        for (let i = 0; i < appointments.length; i++) {
            if (appointments[i].doctor == doctor &&
                appointments[i].date == date &&
                appointments[i].time == time) {

                clash = true;
            }
        }

        if (clash == true) {
            document.getElementById("appointmentMessage").innerHTML =
                "This doctor already has an appointment at that time. Choose another slot.";
        }
        else {
            appointments.push(appointment);

            document.getElementById("appointmentMessage").innerHTML =
                "Appointment booked successfully!";

            document.getElementById("patientName").value = "";
            document.getElementById("patientEmail").value = "";
            document.getElementById("patientPhone").value = "";
            document.getElementById("doctorName").value = "";
            document.getElementById("appointmentDate").value = "";
            document.getElementById("appointmentTime").value = "";
            document.getElementById("appointmentReason").value = "";

            displayAppointments();
        }
    }
}

function displayAppointments() {
    let output = "";

    for (let i = 0; i < appointments.length; i++) {

        output += "<tr>";

        output += "<td>" + appointments[i].patient + "</td>";
        output += "<td>" + appointments[i].doctor + "</td>";
        output += "<td>" + appointments[i].date + "</td>";
        output += "<td>" + appointments[i].time + "</td>";
        output += "<td>" + appointments[i].reason + "</td>";

        output += "<td class='status-pending'>" +
            appointments[i].status + "</td>";

        output += "<td>";

        if (appointments[i].status == "Pending") {
            output += "<button class='action-button' onclick='acceptAppointment(" +
                i + ")'>Accept</button>";

            output += "<button class='action-button delete-button' onclick='rejectAppointment(" +
                i + ")'>Reject</button>";
        }
        else if (appointments[i].status == "Accepted") {
            output += "<button class='action-button delete-button' onclick='cancelAppointment(" +
                i + ")'>Cancel</button>";
        }
        else {
            output += "No Action";
        }

        output += "</td>";
        output += "</tr>";
    }

    if (appointments.length == 0) {
        output = "<tr><td colspan='7'>No appointments booked yet.</td></tr>";
    }

    document.getElementById("appointmentList").innerHTML = output;

    document.getElementById("appointmentCount").innerHTML =
        appointments.length;
}

function acceptAppointment(index) {
    appointments[index].status = "Accepted";
    displayAppointments();
}

function rejectAppointment(index) {
    appointments[index].status = "Rejected";
    displayAppointments();
}

function cancelAppointment(index) {
    appointments[index].status = "Cancelled";
    displayAppointments();
}

function deleteAppointment(index) {
    appointments.splice(index, 1);
    displayAppointments();
}
