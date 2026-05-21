from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PayrollPeriodViewSet, PayslipViewSet

router = DefaultRouter()
router.register('periods', PayrollPeriodViewSet)
router.register('payslips', PayslipViewSet, basename='payslip')

urlpatterns = [
    path('', include(router.urls)),
]
