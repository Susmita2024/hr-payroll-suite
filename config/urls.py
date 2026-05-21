from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.employee.auth_urls')),
    path('api/employees/', include('apps.employee.urls')),
    path('api/leave/', include('apps.leave.urls')),
    path('api/payroll/', include('apps.payroll.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
