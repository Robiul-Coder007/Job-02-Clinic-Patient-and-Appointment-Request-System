from django.urls import path
from .views import (home, doctor_list, department_doctors, doctor_detail, enquiry, about, 
    ManageDoctorListView, DoctorCreateView, DoctorUpdateView, DoctorDeleteView, 
    register_patient, user_login, user_logout, update_profile, 
    request_appointment, my_appointments, manage_appointments, update_appointment_status)

urlpatterns = [
    path('', home, name='home'),
    path('doctors/', doctor_list, name='doctor_list'),
    path('department/<str:dept_name>/', department_doctors, name='department'),
    path('doctor/<int:doctor_id>/', doctor_detail, name='doctor_detail'),
    path('enquiry/', enquiry, name='enquiry'),
    path('about/', about, name='about'),

    path('manage/doctors/', ManageDoctorListView.as_view(), name='manage_doctors'),
    path('manage/doctors/add/', DoctorCreateView.as_view(), name='doctor_add'),
    path('manage/doctors/<int:pk>/edit/', DoctorUpdateView.as_view(), name='doctor_edit'),
    path('manage/doctors/<int:pk>/delete/', DoctorDeleteView.as_view(), name='doctor_delete'),

    path('register/', register_patient, name='register'),
    path('login/', user_login, name='login'),
    path('logout/', user_logout, name='logout'),
    path('profile/update/', update_profile, name='update_profile'),

    path('appointments/request/', request_appointment, name='request_appointment'),
    path('appointments/my/', my_appointments, name='my_appointments'),
    path('manage/appointments/', manage_appointments, name='manage_appointments'),
    path('manage/appointments/<int:id>/<str:status>/', update_appointment_status, name='update_appointment_status'),
]