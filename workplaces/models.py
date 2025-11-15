from django.db import models
from django.core.exceptions import ValidationError


class Workplace(models.Model):
    desk_number = models.IntegerField(
        unique=True,
        verbose_name='Номер стола'
    )
    additional_info = models.TextField(
        verbose_name='Дополнительная информация',
        blank=True
    )
    
    class Meta:
        verbose_name = 'Рабочее место'
        verbose_name_plural = 'Рабочие места'
        ordering = ['desk_number']
    
    def clean(self):
        # Проверка уникальности Номера стола
        if Workplace.objects.filter(desk_number=self.desk_number).exclude(pk=self.pk).exists():
            raise ValidationError(f'Стол с номером {self.desk_number} уже существует')
        
        # Проверка соседних рабочих мест для тестировщиков и разработчиков
        self._validate_adjacent_workplaces()
    
    def _validate_adjacent_workplaces(self):
        """Проверяет что тестировщики и разработчики не сидят рядом"""
        # Проверяем только если у рабочего места есть сотрудник
        if hasattr(self, 'employee') and self.employee is not None:
            current_employee = self.employee
            current_desk = self.desk_number
            
            # Получаем соседние рабочие места
            adjacent_desks = [current_desk - 1, current_desk + 1]
            adjacent_workplaces = Workplace.objects.filter(
                desk_number__in=adjacent_desks
            ).exclude(pk=self.pk).select_related('employee')
            
            for workplace in adjacent_workplaces:
                # Безопасная проверка наличия сотрудника
                if hasattr(workplace, 'employee') and workplace.employee is not None:
                    adjacent_employee = workplace.employee
                    
                    # Проверяем являются ли сотрудники разработчиками или тестировщиками
                    current_is_tester = current_employee.is_tester()
                    current_is_developer = current_employee.is_developer()
                    adjacent_is_tester = adjacent_employee.is_tester() 
                    adjacent_is_developer = adjacent_employee.is_developer()
                    
                    # Запрещаем только одинаковые должности сидеть рядом
                    if (current_is_tester and adjacent_is_tester) or \
                       (current_is_developer and adjacent_is_developer):
                        raise ValidationError(
                            f"{current_employee.get_employee_position_display()} не может работать "
                            f"рядом с другим {current_employee.get_employee_position_display()}. "
                            f"Стол {workplace.desk_number} занят {adjacent_employee.get_employee_position_display()}"
                        )
    
    @property 
    def number(self):
        """Алиас для desk_number для совместимости с тестами"""
        return self.desk_number
    
    def set_employee(self, employee):
        """Устанавливает сотрудника на рабочее место"""
        from employees.models import Employee
        
        # Снимаем сотрудника с предыдущего рабочего места
        if employee.workplace:
            old_workplace = employee.workplace
            old_workplace.employee = None
            old_workplace.save()
        
        # Назначаем на новое рабочее место
        self.employee = employee
        self.save()
        
        # Обновляем связь у сотрудника
        employee.workplace = self
        employee.save()
        