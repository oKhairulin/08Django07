from rest_framework import permissions


class IsViewerOrAdmin(permissions.BasePermission):
    """Разрешение: Смотритель может перемещать сотрудников, администратор - все может"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            request.user.is_staff or 
            request.user.has_perm('employees.change_employee')
        )


class IsAdmin(permissions.BasePermission):
    """Разрешение только для администраторов"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_staff


class CanViewEmployee(permissions.BasePermission):
    """Разрешение на просмотр сотрудников для всех аутентифицированных пользователей"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    