import re
from django import forms
from django.contrib.auth.models import User
from .models import Doctor, PatientProfile, AppointmentRequest

class BDPhoneField(forms.CharField):
    default_error_messages = {
        'invalid_phone': 'Enter a valid Bangladesh phone number (e.g., 01712345678).'
    }

    def clean(self, value):
        value = super().clean(value)
        cleaned = re.sub(r'[\s\-]', '', value or '')
        if not re.fullmatch(r'(?:\+88)?01[3-9]\d{8}', cleaned):
            raise forms.ValidationError(self.error_messages['invalid_phone'], code='invalid_phone')
        return cleaned

class CurrencyInputWidget(forms.NumberInput):
    def __init__(self, currency_symbol='BDT', step='50', attrs=None):
        self.currency_symbol = currency_symbol
        base_attrs = {
            'class': 'form-control',
            'step': step,
            'placeholder': f'Amount in {currency_symbol}',
        }
        if attrs:
            base_attrs.update(attrs)
        super().__init__(attrs=base_attrs)

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context['widget']['attrs']['data-currency'] = self.currency_symbol
        return context

class PatientRegistrationForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    phone = BDPhoneField(max_length=15)
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}))
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Username'
        self.fields['username'].help_text = 'Must be unique.'
        self.fields['email'].label = 'Email Address'
        self.fields['phone'].label = 'Mobile Number'
        self.fields['phone'].initial = '01'
        self.fields['phone'].help_text = 'Format: 01XXXXXXXXX'
        self.fields['address'].label = 'Address'
        self.fields['address'].initial = 'Dhaka, Bangladesh'
        self.fields['password'].label = 'Password'
        self.fields['confirm_password'].label = 'Confirm Password'

        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned_data

class PatientProfileUpdateForm(forms.ModelForm):
    phone = BDPhoneField(max_length=15, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = PatientProfile
        fields = ['phone', 'address']
        widgets = {
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'department', 'specialization', 'joining_date', 'consultation_fee', 'is_available']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dr. Full Name'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'specialization': forms.Select(attrs={'class': 'form-select'}),
            'joining_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'consultation_fee': CurrencyInputWidget(currency_symbol='BDT', step='50'),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class AppointmentRequestForm(forms.ModelForm):
    class Meta:
        model = AppointmentRequest
        fields = ['doctor', 'appointment_date', 'problem']
        widgets = {
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'appointment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'problem': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe your problem...'}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        self.fields['doctor'].queryset = Doctor.available_doctors.all()

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get('doctor')
        appointment_date = cleaned_data.get('appointment_date')
        if self.patient and doctor and appointment_date:
            exists = AppointmentRequest.objects.filter(
                patient=self.patient,
                doctor=doctor,
                appointment_date=appointment_date,
            ).exists()
            if exists:
                raise forms.ValidationError(
                    'You already requested an appointment with this doctor on the selected date.'
                )
        return cleaned_data