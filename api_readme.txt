1. Настройки Django REST Framework

DRF установлен и настроен в settings.py
Добавлены в INSTALLED_APPS: rest_framework, rest_framework_simplejwt, corsheaders
Настроены REST_FRAMEWORK settings с JWT аутентификацией
Настроена пагинация (PAGE_SIZE: 10)

2. Создание методов API
    2.1 Получение списка всех сотрудников с пагинацией по 10
        Эндпоинт: GET /api/employees/
        Сериализатор: EmployeeListSerializer
        Пагинация: 10 записей на страницу

    2.2 Получение списка с фильтрацией
        Фильтрация по навыкам: ?skills=1,2
        Фильтрация по стажу: ?min_experience=365, ?max_experience=100
        Фильтрация по должности: ?position=developer
        Поиск: ?search=Иван
        Реализовано в EmployeeFilterBackend

    2.3 Получение подробной информации о сотруднике
        Эндпоинт: GET /api/employees/{id}/
        Сериализатор: EmployeeDetailSerializer
        Включает: основные данные, изображения, навыки, стаж

    2.4 Добавление информации о сотруднике
        Эндпоинт: POST /api/employees/create/
        Сериализатор: EmployeeCreateUpdateSerializer
        Права доступа: только для администраторов

    2.5 Изменение информации о сотруднике
        Эндпоинт: PUT /api/employees/{id}/update/
        Сериализатор: EmployeeCreateUpdateSerializer
        Права доступа: только для администраторов

    2.6 Удаление информации о сотруднике
        Эндпоинт: DELETE /api/employees/{id}/delete/
        Права доступа: только для администраторов

    2.7 JWT Авторизация пользователей
        Эндпоинты: /api/token/, /api/token/refresh/
        Настроена в REST_FRAMEWORK settings
        Работает (проверено через тестовую страницу)

3. Пользователи системы и права доступа
    3.1 Посетитель - может просматривать каталог
        Может: GET /api/employees/, GET /api/employees/{id}/
        Не может: POST, PUT, DELETE, перемещение
        Права: permissions.IsAuthenticated

    3.2 Смотритель - может перемещать сотрудников
        Эндпоинт: POST /api/employees/move-workplace/
        Права: пользователи с правом employees.change_employee
        Может перемещать сотрудников между столами

    3.3 Администратор - полный CRUD доступ
        Права: permissions.IsAdminUser
        Может: все CRUD операции + перемещение
        Эндпоинты: create, update, delete, move-workplace

Использованы правильные паттерны (Generic Views, Serializers). Структура проекта соответствует Django conventions
Тестирование Django REST Framework API
http://127.0.0.1:8000/api-test/

http://127.0.0.1:8000/api/employees/

http://127.0.0.1:8000/api/employees/create/

http://127.0.0.1:8000/api/employees/move-workplace/

http://127.0.0.1:8000/api-debug/

лог: 123
прл: 123
