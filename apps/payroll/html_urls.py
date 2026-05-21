from django.urls import path
from .views import finalize_payroll_view, generate_payroll_view, payroll_dashboard_view

urlpatterns = [
    path('payroll/dashboard/', payroll_dashboard_view, name='payroll-dashboard'),
    path('payroll/generate/', generate_payroll_view, name='payroll-generate'),
    path('payroll/<int:payroll_id>/finalize/', finalize_payroll_view, name='payroll-finalize'),
]
