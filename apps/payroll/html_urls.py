from django.urls import path
from .views import generate_payroll_view, payroll_dashboard_view

urlpatterns = [
    path('payroll/dashboard/', payroll_dashboard_view, name='payroll-dashboard'),
    path('payroll/generate/', generate_payroll_view, name='payroll-generate'),
]
