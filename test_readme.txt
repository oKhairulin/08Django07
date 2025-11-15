1. Тесты для проверки доступности и контекста Главной страницы


    test_home_page_status_code() - проверка доступности (200)

    test_home_page_template() - проверка шаблона

    test_home_page_context() - проверка контекста (title)

2. Тесты для проверки доступности и контекста списка пользователей


    test_employee_list_authenticated() - доступ для авторизованных

    test_employee_list_unauthenticated() - редирект для неавторизованных

    test_employee_list_template() - проверка шаблона

    test_employee_list_context() - проверка контекста (employees, title)

3. Тесты для проверки прав доступа до страниц с подробной информацией о пользователях


    test_employee_detail_own_card() - доступ к своей карточке

    test_employee_detail_other_card_authenticated() - доступ к чужой карточке

    test_employee_detail_unauthenticated() - запрет для неавторизованных

    test_employee_detail_template() - проверка шаблона

    test_employee_detail_context() - проверка контекста

4. Тесты для проверки прав доступа до страниц с подробной информацией о пользователе Карточка сотрудника


    test_employee_card_hr_access() - доступ для HR

    test_employee_card_regular_user_denied() - запрет для обычных пользователей

    test_employee_card_unauthenticated() - запрет для неавторизованных

    test_employee_card_template() - проверка шаблона

    test_employee_card_context() - проверка контекста

5. Тест проверяющий работу валидатора запрещающего занимать соседние столы для тестировщиков и разработчиков


    test_developer_can_occupy_non_adjacent_workplace() - несоседние места разрешены

    test_tester_can_occupy_non_adjacent_workplace() - несоседние места разрешены

    test_developer_cannot_occupy_adjacent_workplace() - соседние места запрещены

    test_tester_cannot_occupy_adjacent_workplace() - соседние места запрещены

    test_different_positions_can_occupy_adjacent_workplaces() - разные должности разрешены

    test_position_property() - проверка свойства position

    test_empty_workplace_validation() - валидация пустых мест


    python manage.py test employees
# Результат: 17 тестов - OK

    python manage.py test workplaces  
# Результат: 7 тестов - OK