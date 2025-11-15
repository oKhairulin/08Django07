from django.urls import path, include
from django.views.generic import TemplateView
from django.contrib.auth import views as auth_views
from . import views
from .api_views import (
    EmployeeListView, EmployeeDetailView, EmployeeCreateView,
    EmployeeUpdateView, EmployeeDeleteView, move_employee_workplace,
    CurrentUserView
)

app_name = 'employees'

urlpatterns = [
    # HTML
    path('', views.home, name='home'),
    path('login/', auth_views.LoginView.as_view(template_name='employees/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/<int:pk>/', views.employee_detail, name='employee_detail'),
    path('employees/<int:pk>/card/', views.employee_card, name='employee_card'),
    
    # API endpoints
    path('api/employees/', EmployeeListView.as_view(), name='employee-list'),
    path('api/employees/<int:pk>/', EmployeeDetailView.as_view(), name='employee-detail'),
    path('api/employees/create/', EmployeeCreateView.as_view(), name='employee-create'),
    path('api/employees/<int:pk>/update/', EmployeeUpdateView.as_view(), name='employee-update'),
    path('api/employees/<int:pk>/delete/', EmployeeDeleteView.as_view(), name='employee-delete'),
    path('api/employees/move-workplace/', move_employee_workplace, name='employee-move-workplace'),
    path('api/user/current/', CurrentUserView.as_view(), name='current-user'),
    path('api-test/', TemplateView.as_view(template_name='test_api.html'), name='api_test'),
    path('api-debug/', TemplateView.as_view(template_name='api_debug.html'), name='api_debug'),
]
