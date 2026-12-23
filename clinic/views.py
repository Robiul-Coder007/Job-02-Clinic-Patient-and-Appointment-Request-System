from django.db.models import Q
from django.contrib import messages
from django.urls import reverse_lazy
from django.contrib.auth.models import User
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_http_methods
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.generic import CreateView, ListView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from .dao import AppointmentRequestDAO
from .models import Department, Doctor, PatientProfile
from .forms import PatientRegistrationForm, PatientProfileUpdateForm, DoctorForm, AppointmentRequestForm

def get_departments():
    return Department.objects.values_list('name', flat=True).order_by('name')

def is_staff_user(user):
    return user.is_authenticated and user.is_staff

class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = 'login'

    def test_func(self):
        return self.request.user.is_staff

def home(request):
    doctors_qs = Doctor.objects.select_related('department').all()
    context = {
        'page': 'Home - Green Life Clinic',
        'total_doctors': doctors_qs.count(),
        'available_count': Doctor.available_doctors.count(),
        'departments': get_departments(),
        'featured_doctors': doctors_qs[:2],
    }
    return render(request, 'clinic/home.html', context)

def doctor_list(request):
    search = request.GET.get('s', '').strip()
    doctors = Doctor.objects.select_related('department').all()
    if search:
        doctors = doctors.filter(
            Q(name__icontains=search) | 
            Q(specialization__icontains=search)
        )
    context = {
        'page': 'Doctors - Green Life Clinic',
        'doctors': doctors,
        'query': search,
        'departments': get_departments(),
    }
    return render(request, 'clinic/doctor_list.html', context)

def department_doctors(request, dept_name):
    department = get_object_or_404(Department, name__iexact=dept_name)
    doctors = department.doctors.all()
    context = {
        'page': f'{department.name} - Green Life Clinic',
        'dept_name': department.name,
        'doctors': doctors,
        'departments': get_departments(),
    }
    return render(request, 'clinic/department.html', context)

def doctor_detail(request, doctor_id):
    doctor = get_object_or_404(Doctor.objects.select_related('department'), pk=doctor_id)
    context = {
        'page': f'{doctor.name} - Green Life Clinic',
        'doctor': doctor,
        'departments': get_departments(),
    }
    return render(request, 'clinic/doctor_detail.html', context)

@require_http_methods(["GET", "POST"])
def enquiry(request):
    submitted = False
    error = None
    form_data = {}
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        doctor_name = request.POST.get('doctor', '').strip()
        message = request.POST.get('message', '').strip()
        form_data = {'name': name, 'email': email, 'doctor': doctor_name, 'message': message}
        if not name or not email or not message:
            error = "Please fill in all required fields (Name, Email, and Message)."
        else:
            submitted = True

    context = {
        'page': 'Enquiry - Green Life Clinic',
        'doctors': Doctor.objects.all(),
        'departments': get_departments(),
        'submitted': submitted,
        'error': error,
        'form_data': form_data,
    }
    return render(request, 'clinic/enquiry.html', context)

def about(request):
    context = {
        'page': 'About - Green Life Clinic',
        'departments': get_departments(),
    }
    return render(request, 'clinic/about.html', context)

class ManageDoctorListView(StaffRequiredMixin, ListView):
    model = Doctor
    template_name = 'clinic/manage_doctors.html'
    context_object_name = 'doctors'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page'] = 'Manage Doctors - Green Life Clinic'
        context['departments'] = get_departments()
        return context

class DoctorCreateView(StaffRequiredMixin, CreateView):
    model = Doctor
    form_class = DoctorForm
    template_name = 'clinic/doctor_form.html'
    success_url = reverse_lazy('manage_doctors')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page'] = 'Add Doctor - Green Life Clinic'
        context['title'] = 'Add Doctor'
        context['departments'] = get_departments()
        return context

class DoctorUpdateView(StaffRequiredMixin, UpdateView):
    model = Doctor
    form_class = DoctorForm
    template_name = 'clinic/doctor_form.html'
    success_url = reverse_lazy('manage_doctors')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page'] = 'Edit Doctor - Green Life Clinic'
        context['title'] = 'Edit Doctor'
        context['departments'] = get_departments()
        return context

class DoctorDeleteView(StaffRequiredMixin, DeleteView):
    model = Doctor
    template_name = 'clinic/doctor_confirm_delete.html'
    success_url = reverse_lazy('manage_doctors')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page'] = 'Delete Doctor - Green Life Clinic'
        context['departments'] = get_departments()
        return context

def register_patient(request):
    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
            )
            PatientProfile.objects.create(
                user=user,
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address'],
            )
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('my_appointments')
    else:
        form = PatientRegistrationForm()
    context = {
        'page': 'Patient Registration - Green Life Clinic',
        'form': form,
        'departments': get_departments(),
    }
    return render(request, 'clinic/register.html', context)

def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
    else:
        form = AuthenticationForm()
    context = {
        'page': 'Login - Green Life Clinic',
        'form': form,
        'departments': get_departments(),
    }
    return render(request, 'clinic/login.html', context)

def user_logout(request):
    logout(request)
    return redirect('home')

@login_required(login_url='login')
def update_profile(request):
    profile, _ = PatientProfile.objects.get_or_create(
        user=request.user,
        defaults={'phone': '01700000000', 'address': 'Dhaka'},
    )
    if request.method == 'POST':
        form = PatientProfileUpdateForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('update_profile')
    else:
        form = PatientProfileUpdateForm(instance=profile)
    context = {
        'page': 'Update Profile - Green Life Clinic',
        'form': form,
        'departments': get_departments(),
    }
    return render(request, 'clinic/update_profile.html', context)

@login_required(login_url='login')
def request_appointment(request):
    if request.user.is_staff:
        messages.warning(request, 'Only patients can request appointments.')
        return redirect('manage_appointments')

    if request.method == 'POST':
        form = AppointmentRequestForm(request.POST, patient=request.user)
        if form.is_valid():
            AppointmentRequestDAO.create(
                patient=request.user,
                doctor=form.cleaned_data['doctor'],
                appointment_date=form.cleaned_data['appointment_date'],
                problem=form.cleaned_data['problem'],
            )
            messages.success(request, 'Appointment request submitted!')
            return redirect('my_appointments')
    else:
        form = AppointmentRequestForm(patient=request.user)

    context = {
        'page': 'Request Appointment - Green Life Clinic',
        'form': form,
        'departments': get_departments(),
    }
    return render(request, 'clinic/request_appointment.html', context)

@login_required(login_url='login')
def my_appointments(request):
    appointments = AppointmentRequestDAO.get_by_patient(request.user)
    context = {
        'page': 'My Appointments - Green Life Clinic',
        'appointments': appointments,
        'departments': get_departments(),
    }
    return render(request, 'clinic/my_appointments.html', context)

@user_passes_test(is_staff_user, login_url='login')
def manage_appointments(request):
    appointments = AppointmentRequestDAO.get_all()
    context = {
        'page': 'Manage Appointments - Green Life Clinic',
        'appointments': appointments,
        'departments': get_departments(),
    }
    return render(request, 'clinic/manage_appointments.html', context)

@user_passes_test(is_staff_user, login_url='login')
def update_appointment_status(request, id, status):
    if status in ('Approved', 'Rejected'):
        AppointmentRequestDAO.update_status(id, status)
        messages.success(request, f'Appointment marked as {status}.')
    else:
        messages.error(request, 'Invalid status.')
    return redirect('manage_appointments')