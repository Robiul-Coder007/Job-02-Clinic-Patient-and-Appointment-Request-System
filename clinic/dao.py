from django.shortcuts import get_object_or_404
from .models import AppointmentRequest

class AppointmentRequestDAO:
    @staticmethod
    def create(patient, doctor, appointment_date, problem):
        return AppointmentRequest.objects.create(
            patient=patient,
            doctor=doctor,
            appointment_date=appointment_date,
            problem=problem,
            status='Pending',
        )

    @staticmethod
    def get_by_id(id):
        return get_object_or_404(AppointmentRequest, pk=id)

    @staticmethod
    def get_all():
        return AppointmentRequest.objects.select_related('patient', 'doctor', 'doctor__department').all()

    @staticmethod
    def get_by_patient(patient):
        return AppointmentRequest.objects.select_related('doctor', 'doctor__department').filter(patient=patient)

    @staticmethod
    def update_status(id, status):
        appointment = get_object_or_404(AppointmentRequest, pk=id)
        appointment.status = status
        appointment.save(update_fields=['status'])
        return appointment

    @staticmethod
    def delete(id):
        appointment = get_object_or_404(AppointmentRequest, pk=id)
        appointment.delete()
        return True