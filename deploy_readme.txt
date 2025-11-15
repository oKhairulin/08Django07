Задание 1: Swagger документация

    Создана папка api/ с настройками
    Настроены endpoints: /api/swagger/, /api/redoc/, /api/schema/
    Документация доступна по URL

Задание 2: CORS для открытого API

    CORS_ALLOW_ALL_ORIGINS = True настроено
    corsheaders в INSTALLED_APPS
    CorsMiddleware в начале MIDDLEWARE
    test_cors.html работает корректно

Задание 3: Docker инфраструктура

    Создан Dockerfile
    Создан docker-compose.yml с PostgreSQL
    Созданы entrypoint.sh, .dockerignore
    Готово к запуску через docker-compose up

Задание 4: Документация запуска

    Создан DEPLOYMENT.md с инструкциями
    Описаны оба способа запуска (Docker и локальный)
    Указаны учетные данные и URL
