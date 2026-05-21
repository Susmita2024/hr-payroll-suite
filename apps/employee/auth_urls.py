from django.urls import path
from .views import login_view, logout_view, dashboard_view, employee_list_view

urlpatterns = [
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('employees/', employee_list_view, name='employee-list'),
]
