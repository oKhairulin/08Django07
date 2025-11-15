from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from .models import Employee, Skill, SkillCategory, EmployeeSkill, EmployeeImage


class SkillCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillCategory
        fields = ['id', 'name', 'description']


class SkillSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.get_name_display', read_only=True)
    
    class Meta:
        model = Skill
        fields = ['id', 'name', 'category', 'category_name', 'description']


class EmployeeSkillSerializer(serializers.ModelSerializer):
    skill_name = serializers.CharField(source='skill.name', read_only=True)
    skill_category = serializers.CharField(source='skill.category.name', read_only=True)
    
    class Meta:
        model = EmployeeSkill
        fields = ['id', 'skill', 'skill_name', 'skill_category', 'level']


class EmployeeImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeeImage
        fields = ['id', 'image', 'order']


class EmployeeListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка сотрудников"""
    workplace_number = serializers.IntegerField(source='workplace.desk_number', read_only=True)
    main_image = serializers.SerializerMethodField()
    position_display = serializers.CharField(source='get_employee_position_display', read_only=True)
    experience_days = serializers.IntegerField(source='get_experience_days', read_only=True)
    
    class Meta:
        model = Employee
        fields = [
            'id', 'username', 'first_name', 'last_name', 'patronymic',
            'workplace_number', 'main_image', 'position_display', 
            'experience_days', 'hire_date'
        ]
    
    def get_main_image(self, obj):
        main_image = obj.get_main_image()
        if main_image and main_image.image:
            return self.context['request'].build_absolute_uri(main_image.image.url)
        return None


class EmployeeDetailSerializer(serializers.ModelSerializer):
    """Сериализатор для детальной информации о сотруднике"""
    workplace_number = serializers.IntegerField(source='workplace.desk_number', read_only=True)
    images = EmployeeImageSerializer(many=True, read_only=True)
    skills = EmployeeSkillSerializer(source='employeeskill_set', many=True, read_only=True)
    position_display = serializers.CharField(source='get_employee_position_display', read_only=True)
    experience_days = serializers.IntegerField(source='get_experience_days', read_only=True)
    
    class Meta:
        model = Employee
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'patronymic',
            'gender', 'workplace', 'workplace_number', 'hire_date', 'description',
            'images', 'skills', 'position_display', 'experience_days',
            'date_joined', 'last_login', 'is_staff', 'is_active'
        ]
        read_only_fields = ['date_joined', 'last_login']


class EmployeeCreateUpdateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания и обновления сотрудников"""
    password = serializers.CharField(write_only=True, required=False)
    skills_data = serializers.ListField(child=serializers.DictField(), write_only=True, required=False)
    
    class Meta:
        model = Employee
        fields = [
            'id', 'username', 'email', 'password', 'first_name', 'last_name', 
            'patronymic', 'gender', 'workplace', 'hire_date', 'description',
            'is_staff', 'is_active', 'skills_data'
        ]
    
    def validate_password(self, value):
        if value:
            try:
                validate_password(value)
            except DjangoValidationError as e:
                raise serializers.ValidationError(list(e.messages))
        return value
    
    def create(self, validated_data):
        skills_data = validated_data.pop('skills_data', [])
        password = validated_data.pop('password', None)
        
        employee = Employee(**validated_data)
        if password:
            employee.set_password(password)
        employee.save()
        
        # Создаем навыки сотрудника
        for skill_item in skills_data:
            EmployeeSkill.objects.create(
                employee=employee,
                skill_id=skill_item['skill_id'],
                level=skill_item['level']
            )
        
        return employee
    
    def update(self, instance, validated_data):
        skills_data = validated_data.pop('skills_data', None)
        password = validated_data.pop('password', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        if password:
            instance.set_password(password)
        
        instance.save()
        
        # Обновляем навыки если есть
        if skills_data is not None:
            # Удаляем старые навыки
            instance.employeeskill_set.all().delete()
            # Создаем новые навыки
            for skill_item in skills_data:
                EmployeeSkill.objects.create(
                    employee=instance,
                    skill_id=skill_item['skill_id'],
                    level=skill_item['level']
                )
        
        return instance


class WorkplaceMoveSerializer(serializers.Serializer):
    """Сериализатор для перемещения сотрудника между столами"""
    employee_id = serializers.IntegerField()
    new_workplace_id = serializers.IntegerField()
    
    def validate(self, data):
        from employees.models import Employee
        from workplaces.models import Workplace
        
        employee_id = data['employee_id']
        workplace_id = data['new_workplace_id']
        
        try:
            employee = Employee.objects.get(id=employee_id)
        except Employee.DoesNotExist:
            raise serializers.ValidationError({"employee_id": "Сотрудник не найден"})
        
        try:
            workplace = Workplace.objects.get(id=workplace_id)
        except Workplace.DoesNotExist:
            raise serializers.ValidationError({"new_workplace_id": "Рабочее место не найдено"})
        
        data['employee'] = employee
        data['workplace'] = workplace
        
        return data
    