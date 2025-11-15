from rest_framework import filters
from django.db.models import Q


class EmployeeFilterBackend(filters.BaseFilterBackend):
    """Фильтрация для сотрудников"""
    def filter_queryset(self, request, queryset, view):
        # Фильтрация по навыкам
        skills = request.query_params.get('skills')
        if skills:
            skill_ids = [int(id) for id in skills.split(',')]
            queryset = queryset.filter(employeeskill__skill_id__in=skill_ids).distinct()
        
        # Фильтрация по минимальному стажу
        min_experience = request.query_params.get('min_experience')
        if min_experience:
            from django.utils import timezone
            from datetime import timedelta
            min_date = timezone.now().date() - timedelta(days=int(min_experience))
            queryset = queryset.filter(hire_date__lte=min_date)
        
        # Фильтрация по максимальному стажу
        max_experience = request.query_params.get('max_experience')
        if max_experience:
            from django.utils import timezone
            from datetime import timedelta
            max_date = timezone.now().date() - timedelta(days=int(max_experience))
            queryset = queryset.filter(hire_date__gte=max_date)
        
        # Фильтрация по должности
        position = request.query_params.get('position')
        if position:
            positions = {
                'developer': ['frontend', 'backend'],
                'tester': ['testing'],
                'manager': ['management']
            }
            
            if position in positions:
                categories = positions[position]
                queryset = queryset.filter(
                    employeeskill__skill__category__name__in=categories
                ).distinct()
            elif position == 'other':
                all_categories = ['frontend', 'backend', 'testing', 'management']
                queryset = queryset.exclude(
                    employeeskill__skill__category__name__in=all_categories
                )
        
        # Поиск по имени, фамилии, имяни пользователя
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(username__icontains=search) |
                Q(patronymic__icontains=search)
            )
        
        return queryset
    