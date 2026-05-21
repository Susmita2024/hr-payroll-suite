from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

handler403 = 'apps.employee.views.handler_403'
handler404 = 'apps.employee.views.handler_404'
handler500 = 'apps.employee.views.handler_500'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.employee.auth_urls')),
    path('', include('apps.leave.html_urls')),
    path('', include('apps.payroll.html_urls')),
    path('api/employees/', include('apps.employee.urls')),
    path('api/leave/', include('apps.leave.urls')),
    path('api/payroll/', include('apps.payroll.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
