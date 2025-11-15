from django.urls import path, include
from .schema import urlpatterns as schema_urls

urlpatterns = [
    # Документация API
    path('', include(schema_urls)),
    # API endpoints
    path('employees/', include('employees.urls')),
    path('workplaces/', include('workplaces.urls')),
]
