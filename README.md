# Job 02: Clinic Patient and Appointment Request System

Green Life Clinic Django project extended from Job 01 with database models, custom managers, class-based views, custom forms/widgets, DAO pattern, and built-in user authentication.

## Setup & Installation

Run the following commands in the terminal:

```bash
git clone https://github.com/Robiul-Coder007/Job-02-Clinic-Patient-and-Appointment-Request-System.git
cd Job-02-Clinic-Patient-and-Appointment-Request-System

python -m venv env
# On Windows:
.\env\scripts\activate

pip install django
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

> **Note:** Replace the repository URL above with your actual GitHub repository URL if different.

## Key Features
- **Models & Custom Manager:** `Department`, `Doctor` (with `available_doctors` manager), `PatientProfile`, and `AppointmentRequest`.
- **Staff Doctor Management (CBVs):** List, Add, Edit, and Delete doctors (restricted to logged-in staff using `StaffRequiredMixin`).
- **Authentication & Profile:** Patient registration (with custom `BDPhoneField` and validation), login, logout, and partial profile update (`phone`, `address`).
- **Appointments (DAO Pattern):** Patients can request appointments (duplicate doctor + date prevented), and staff can approve or reject them via `AppointmentRequestDAO`.

## Deliverables Included
- Complete Django project (without the `env` virtual environment folder).
- `shell_commands.txt` — Django shell commands for creating, querying, updating, and deleting records.
- `clinic_backup.json` — Database export created with `dumpdata`.

## Useful Commands

**Collect static files:**
```bash
python manage.py collectstatic --noinput
```

**Export database backup:**
```bash
python manage.py dumpdata --natural-foreign --natural-primary -e contenttypes -e auth.Permission --indent 2 > clinic_backup.json
```