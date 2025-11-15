from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Prefetch
from .models import Employee, EmployeeImage
from .serializers import (
    EmployeeListSerializer, 
    EmployeeDetailSerializer,
    EmployeeCreateUpdateSerializer,
    WorkplaceMoveSerializer
)
from .filters import EmployeeFilterBackend


class EmployeeListView(generics.ListAPIView):
    """API для получения списка сотрудников с пагинацией и фильтрацией"""
    serializer_class = EmployeeListSerializer
    filter_backends = [EmployeeFilterBackend]
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = Employee.objects.select_related('workplace').prefetch_related(
            Prefetch(
                'images',
                queryset=EmployeeImage.objects.order_by('order'),
                to_attr='ordered_images'
            )
        ).order_by('-hire_date')
        return queryset


class EmployeeDetailView(generics.RetrieveAPIView):
    """API для получения детальной информации о сотруднике"""
    serializer_class = EmployeeDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = Employee.objects.select_related('workplace').prefetch_related(
            Prefetch(
                'images',
                queryset=EmployeeImage.objects.order_by('order'),
                to_attr='ordered_images'
            ),
            'employeeskill_set__skill__category'
        )
        return queryset


class EmployeeCreateView(generics.CreateAPIView):
    """API для создания нового сотрудника"""
    serializer_class = EmployeeCreateUpdateSerializer
    permission_classes = [permissions.IsAdminUser]


class EmployeeUpdateView(generics.UpdateAPIView):
    """API для обновления информации о сотруднике"""
    serializer_class = EmployeeCreateUpdateSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        return Employee.objects.all()


class EmployeeDeleteView(generics.DestroyAPIView):
    """API для удаления сотрудника"""
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        return Employee.objects.all()
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(
            {"message": "Сотрудник успешно удален"},
            status=status.HTTP_200_OK
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def move_employee_workplace(request):
    """API для перемещения сотрудника между рабочими местами"""
    serializer = WorkplaceMoveSerializer(data=request.data)
    
    if serializer.is_valid():
        employee = serializer.validated_data['employee']
        workplace = serializer.validated_data['workplace']
        
        # Проверяем права доступа
        if not (request.user.is_staff or request.user.has_perm('employees.change_employee')):
            return Response(
                {"error": "Недостаточно прав для перемещения сотрудников"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            # Сохраняем старое рабочее место
            old_workplace = employee.workplace
            
            # Перемещаем сотрудника прямой подход
            if employee.workplace:
                old_workplace = employee.workplace
                old_workplace.employee = None
                old_workplace.save()
            
            employee.workplace = workplace
            employee.save()
            
            return Response({
                "message": f"Сотрудник {employee.get_full_name()} успешно перемещен",
                "employee": employee.get_full_name(),
                "old_workplace": old_workplace.desk_number if old_workplace else None,
                "new_workplace": workplace.desk_number
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CurrentUserView(generics.RetrieveAPIView):
    """API для получения информации о текущем пользователе"""
    serializer_class = EmployeeDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user
    