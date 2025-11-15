from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from .models import Employee, SkillCategory, Skill, EmployeeSkill

User = get_user_model()


class HomePageTests(TestCase):
    """Тестирование главной страницы"""
    
    def setUp(self):
        """Настройка клиента для тестов"""
        self.client = Client()
        self.home_url = reverse('home')
    
    def test_home_page_status_code(self):
        """Тест доступности главной страницы"""
        response = self.client.get(self.home_url)
        self.assertEqual(response.status_code, 200)
    
    def test_home_page_template(self):
        """Тест использования правильного шаблона"""
        response = self.client.get(self.home_url)
        self.assertTemplateUsed(response, 'employees/home.html')
    
    def test_home_page_context(self):
        """Тест контекста главной страницы"""
        response = self.client.get(self.home_url)
        self.assertIn('title', response.context)
        self.assertEqual(response.context['title'], 'Главная страница')


class EmployeeListTests(TestCase):
    """Тестирование страницы списка сотрудников"""
    
    def setUp(self):
        """Настройка тестовых данных"""
        self.client = Client()
        self.employee_list_url = reverse('employee_list')
        
        # Создаем тестового пользователя 1
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            first_name='Иван',
            last_name='Петров'
        )
        
        # Создаем навыки и категории
        dev_category = SkillCategory.objects.create(name='backend', description='Бэкенд')
        test_category = SkillCategory.objects.create(name='testing', description='Тестирование')
        
        java_skill = Skill.objects.create(category=dev_category, name='Java')
        python_skill = Skill.objects.create(category=dev_category, name='Python') 
        testing_skill = Skill.objects.create(category=test_category, name='Manual Testing')
        
        # Создаем тестового пользователя 2
        self.user2 = User.objects.create_user(
            username='testuser2',
            password='testpass123',
            first_name='Мария',
            last_name='Сидорова'
        )
        
        # Добавляем навыки сотрудникам
        EmployeeSkill.objects.create(employee=self.user, skill=java_skill, level=8)
        EmployeeSkill.objects.create(employee=self.user2, skill=testing_skill, level=7)
    
    def test_employee_list_authenticated(self):
        """Тест доступа к списку сотрудников для авторизованных пользователей"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.employee_list_url)
        self.assertEqual(response.status_code, 200)
    
    def test_employee_list_unauthenticated(self):
        """Тест запрета доступа к списку сотрудников для неавторизованных пользователей"""
        response = self.client.get(self.employee_list_url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, f'/login/?next={self.employee_list_url}')
    
    def test_employee_list_template(self):
        """Тест использования правильного шаблона"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.employee_list_url)
        self.assertTemplateUsed(response, 'employees/employee_list.html')
    
    def test_employee_list_context(self):
        """Тест контекста страницы списка сотрудников"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.employee_list_url)
        self.assertIn('employees', response.context)
        employees = list(response.context['employees'])
        self.assertEqual(len(employees), 2)
        self.assertIn(self.user, employees)
        self.assertIn(self.user2, employees)


class EmployeeDetailTests(TestCase):
    """Тестирование страницы детальной информации о сотруднике"""
    
    def setUp(self):
        """Настройка тестовых данных"""
        self.client = Client()
        
        # Создаем пользователей 1 и 2
        self.user1 = User.objects.create_user(
            username='user1',
            password='testpass123',
            first_name='Иван',
            last_name='Петров'
        )
        self.user2 = User.objects.create_user(
            username='user2', 
            password='testpass123',
            first_name='Мария',
            last_name='Сидорова'
        )
        
        # Создаем навыки
        dev_category = SkillCategory.objects.create(name='backend', description='Бэкенд')
        java_skill = Skill.objects.create(category=dev_category, name='Java')
        EmployeeSkill.objects.create(employee=self.user1, skill=java_skill, level=8)
        
        self.detail_url_1 = reverse('employee_detail', kwargs={'pk': self.user1.pk})
        self.detail_url_2 = reverse('employee_detail', kwargs={'pk': self.user2.pk})
    
    def test_employee_detail_own_card(self):
        """Тест доступа к своей карточке сотрудника"""
        self.client.login(username='user1', password='testpass123')
        response = self.client.get(self.detail_url_1)
        self.assertEqual(response.status_code, 200)
    
    def test_employee_detail_other_card_authenticated(self):
        """Тест доступа к чужой карточке для авторизованного пользователя"""
        self.client.login(username='user1', password='testpass123')
        response = self.client.get(self.detail_url_2)
        self.assertEqual(response.status_code, 200)
    
    def test_employee_detail_unauthenticated(self):
        """Тест запрета доступа к карточке для неавторизованного пользователя"""
        response = self.client.get(self.detail_url_1)
        self.assertEqual(response.status_code, 302)
    
    def test_employee_detail_template(self):
        """Тест использования правильного шаблона"""
        self.client.login(username='user1', password='testpass123')
        response = self.client.get(self.detail_url_1)
        self.assertTemplateUsed(response, 'employees/employee_detail.html')
    
    def test_employee_detail_context(self):
        """Тест контекста страницы информации"""
        self.client.login(username='user1', password='testpass123')
        response = self.client.get(self.detail_url_1)
        self.assertIn('employee', response.context)
        self.assertEqual(response.context['employee'], self.user1)
        self.assertIn('title', response.context)


class EmployeeCardTests(TestCase):
    """Тестирование страницы карточки сотрудника"""
    
    def setUp(self):
        """Настройка тестовых данных"""
        self.client = Client()
        
        # Создаем обычного пользователя
        self.regular_user = User.objects.create_user(
            username='regular',
            password='testpass123',
            first_name='Обычный',
            last_name='Пользователь'
        )
        
        # Создаем пользователя с правами HR
        self.hr_user = User.objects.create_user(
            username='hr_user',
            password='testpass123',
            first_name='HR',
            last_name='Сотрудник'
        )
        
        # Добавляем права пользователя HR
        view_permission = Permission.objects.get(codename='view_employee')
        self.hr_user.user_permissions.add(view_permission)
        
        self.card_url = reverse('employee_card', kwargs={'pk': self.regular_user.pk})
    
    def test_employee_card_hr_access(self):
        """Тест доступа к карточке сотрудника для HR"""
        self.client.login(username='hr_user', password='testpass123')
        response = self.client.get(self.card_url)
        self.assertEqual(response.status_code, 200)
    
    def test_employee_card_regular_user_denied(self):
        """Тест запрета доступа к карточке сотрудника для обычного пользователя"""
        self.client.login(username='regular', password='testpass123')
        response = self.client.get(self.card_url)
        self.assertEqual(response.status_code, 403)
    
    def test_employee_card_unauthenticated(self):
        """Тест запрета доступа к карточке для неавторизованного пользователя"""
        response = self.client.get(self.card_url)
        self.assertEqual(response.status_code, 302)
    
    def test_employee_card_template(self):
        """Тест использования правильного шаблона"""
        self.client.login(username='hr_user', password='testpass123')
        response = self.client.get(self.card_url)
        self.assertTemplateUsed(response, 'employees/employee_card.html')
    
    def test_employee_card_context(self):
        """Тест контекста страницы карточки сотрудника"""
        self.client.login(username='hr_user', password='testpass123')
        response = self.client.get(self.card_url)
        self.assertIn('employee', response.context)
        self.assertEqual(response.context['employee'], self.regular_user)
        