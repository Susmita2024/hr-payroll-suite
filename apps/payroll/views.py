from rest_framework import viewsets
from .models import PayrollPeriod, Payslip
from .serializers import PayrollPeriodSerializer, PayslipSerializer


class PayrollPeriodViewSet(viewsets.ModelViewSet):
    queryset = PayrollPeriod.objects.all()
    serializer_class = PayrollPeriodSerializer


class PayslipViewSet(viewsets.ModelViewSet):
    queryset = Payslip.objects.select_related('employee', 'period').all()
    serializer_class = PayslipSerializer
