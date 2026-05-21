from django.urls import path

from .views import (
    leave_request_list,
    leave_request_create,
    pending_leaves,
    approve_leave,
    reject_leave,
)

urlpatterns = [
    path('leave/requests/', leave_request_list, name='leave-request-list'),
    path('leave/requests/new/', leave_request_create, name='leave-request-create'),
    path('leave/pending/', pending_leaves, name='pending-leaves'),
    path('leave/<int:leave_id>/approve/', approve_leave, name='leave-approve'),
    path('leave/<int:leave_id>/reject/', reject_leave, name='leave-reject'),
]
