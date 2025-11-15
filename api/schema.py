from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from django.urls import path

# URL patterns для API документации
urlpatterns = [
    # Генерация схемы OpenAPI
    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    # Swagger документация
    path('swagger/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    # ReDoc документация
    path('redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]
