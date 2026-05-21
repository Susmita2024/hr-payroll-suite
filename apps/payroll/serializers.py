from rest_framework import serializers
from .models import PayrollPeriod, Payslip


class PayrollPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayrollPeriod
        fields = '__all__'


class PayslipSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payslip
        fields = '__all__'
        read_only_fields = ['gross_pay', 'net_pay', 'generated_at']
