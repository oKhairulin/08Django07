from django.test import TestCase
from django.core.exceptions import ValidationError
from workplaces.models import Workplace
from employees.models import Employee, SkillCategory, Skill, EmployeeSkill
from django.contrib.auth import get_user_model

User = get_user_model()


class WorkplaceValidatorTests(TestCase):
    """Тестирование валидатора рабочих мест"""
    
    def setUp(self):
        """Настройка тестовых данных"""
        # Создаем категории навыков
        dev_category = SkillCategory.objects.create(name='backend', description='Бэкенд')
        test_category = SkillCategory.objects.create(name='testing', description='Тестирование')
        
        # Создаем навыки
        java_skill = Skill.objects.create(category=dev_category, name='Java')
        testing_skill = Skill.objects.create(category=test_category, name='Manual Testing')
        
        # Создаем пользователей
        self.dev_user = User.objects.create_user(
            username='developer1',
            password='testpass123',
            first_name='Разработчик',
            last_name='Тестовый'
        )
        
        self.tester_user = User.objects.create_user(
            username='tester1',
            password='testpass123',
            first_name='Тестировщик',
            last_name='Тестовый'
        )
        
        self.dev_user2 = User.objects.create_user(
            username='developer2',
            password='testpass123',
            first_name='Разработчик2',
            last_name='Тестовый'
        )
        
        self.tester_user2 = User.objects.create_user(
            username='tester2',
            password='testpass123',
            first_name='Тестировщик2',
            last_name='Тестовый'
        )
        
        # Добавляем навыки сотрудникам
        EmployeeSkill.objects.create(employee=self.dev_user, skill=java_skill, level=8)
        EmployeeSkill.objects.create(employee=self.tester_user, skill=testing_skill, level=7)
        EmployeeSkill.objects.create(employee=self.dev_user2, skill=java_skill, level=6)
        EmployeeSkill.objects.create(employee=self.tester_user2, skill=testing_skill, level=9)
        
        # Создаем рабочие места
        self.workplace1 = Workplace.objects.create(desk_number=1)
        self.workplace2 = Workplace.objects.create(desk_number=2)
        self.workplace3 = Workplace.objects.create(desk_number=3)
        self.workplace4 = Workplace.objects.create(desk_number=10)
        
    def test_developer_can_occupy_non_adjacent_workplace(self):
        """Тест: разработчик может занимать несоседнее рабочее место"""
        # Занимаем рабочее место 1 разработчиком
        self.workplace1.set_employee(self.dev_user)
        
        # Занимаем рабочее место 10 другим разработчиком (несоседнее)
        self.workplace4.set_employee(self.dev_user2)
        
        try:
            self.workplace4.full_clean()
        except ValidationError:
            self.fail("Разработчик должен иметь возможность занимать несоседнее рабочее место")
    
    def test_tester_can_occupy_non_adjacent_workplace(self):
        """Тест: тестировщик может занимать несоседнее рабочее место"""
        # Занимаем рабочее место 1 тестировщиком
        self.workplace1.set_employee(self.tester_user)
        
        # Занимаем рабочее место 10 другим тестировщиком (несоседнее)
        self.workplace4.set_employee(self.tester_user2)
        
        try:
            self.workplace4.full_clean()
        except ValidationError:
            self.fail("Тестировщик должен иметь возможность занимать несоседнее рабочее место")
    
    def test_developer_cannot_occupy_adjacent_workplace(self):
        """Тест: разработчик не может занимать соседнее рабочее место с другим разработчиком"""
        # Занимаем рабочее место 1 разработчиком
        self.workplace1.set_employee(self.dev_user)
        
        # Попытка занять рабочее место 2 другим разработчиком
        self.workplace2.employee = self.dev_user2
        
        with self.assertRaises(ValidationError) as context:
            self.workplace2.full_clean()
        
        self.assertIn('разработчик', str(context.exception).lower())
    
    def test_tester_cannot_occupy_adjacent_workplace(self):
        """Тест: тестировщик не может занимать соседнее рабочее место с другим тестировщиком"""
        # Занимаем рабочее место 2 тестировщиком
        self.workplace2.set_employee(self.tester_user)
        
        # Попытка занять рабочее место 1 другим тестировщиком
        self.workplace1.employee = self.tester_user2
        
        with self.assertRaises(ValidationError) as context:
            self.workplace1.full_clean()
        
        self.assertIn('тестировщик', str(context.exception).lower())
    
    def test_different_positions_can_occupy_adjacent_workplaces(self):
        """Тест: разработчик и тестировщик могут занимать соседние рабочие места"""
        # Занимаем рабочее место 1 разработчиком
        self.workplace1.set_employee(self.dev_user)
    
        # Попытка занять рабочее место 2 тестировщиком
        self.workplace2.employee = self.tester_user
    
        try:
            self.workplace2.full_clean()
            # Если валидация прошла - сохраняем
            self.workplace2.save()
            self.tester_user.workplace = self.workplace2
            self.tester_user.save()
        except ValidationError as e:
            self.fail(f"Разработчик и тестировщик должны иметь возможность занимать соседние рабочие места. Ошибка: {e}")
    
    def test_position_property(self):
        """Тест свойства место у сотрудника"""
        self.assertEqual(self.dev_user.position, 'developer')
        self.assertEqual(self.tester_user.position, 'tester')
        self.assertEqual(self.dev_user.get_employee_position_display(), 'Разработчик')
        self.assertEqual(self.tester_user.get_employee_position_display(), 'Тестировщик')
    
    def test_empty_workplace_validation(self):
        """Тест: пустое рабочее место проходит валидацию без ошибок"""
        try:
            self.workplace1.full_clean()
        except ValidationError:
            self.fail("Пустое рабочее место должно проходить валидацию")
