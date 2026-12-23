from django.db import models
from django.contrib.auth.models import User

class AvailableDoctorManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_available=True)

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    floor = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.name} ({self.floor})"

class Doctor(models.Model):
    SPECIALIZATION_CHOICES = [
        ('Medicine', 'Medicine'),
        ('Child', 'Child'),
        ('Skin', 'Skin'),
        ('Eye', 'Eye'),
    ]
    name = models.CharField(max_length=120)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='doctors')
    specialization = models.CharField(max_length=20, choices=SPECIALIZATION_CHOICES)
    joining_date = models.DateField()
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.BooleanField(default=True)

    objects = models.Manager()
    available_doctors = AvailableDoctorManager()

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.specialization}"

class PatientProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    phone = models.CharField(max_length=15)
    address = models.TextField()

    def __str__(self):
        return f"{self.user.username} ({self.phone})"

class AppointmentRequest(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateField()
    problem = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['patient', 'doctor', 'appointment_date'],
                name='unique_patient_doctor_date',
            )
        ]

    def __str__(self):
        return f"{self.patient.username} -> {self.doctor.name} ({self.appointment_date})"