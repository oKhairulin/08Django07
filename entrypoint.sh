#!/bin/bash

# Функция для ожидания доступности базы данных
wait_for_db() {
    echo "⏳ Ожидание запуска базы данных..."
    while ! nc -z db 5432; do
        sleep 0.1
    done
    echo "✅ База данных запущена!"
}

# Функция для применения миграций
apply_migrations() {
    echo "🔄 Применение миграций..."
    python manage.py migrate --noinput
    echo "✅ Миграции применены!"
}

# Функция для создания суперпользователя
create_superuser() {
    echo "👤 Создание суперпользователя..."
    python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin')
    print('✅ Суперпользователь создан: admin/admin')
else:
    print('ℹ️ Суперпользователь уже существует')
"
}

# Функция для загрузки тестовых данных
load_fixtures() {
    echo "📦 Загрузка тестовых данных..."
    # python manage.py loaddata fixtures.json
    echo "✅ Тестовые данные загружены!"
}

# Основной скрипт
main() {
    echo "🚀 Запуск инициализации приложения..."
    
    # Ожидаем базу данных
    wait_for_db
    
    # Применяем миграции
    apply_migrations
    
    # Создаем суперпользователя
    create_superuser
    
    # Загружаем тестовые данные
    # load_fixtures
    
    echo "🎉 Инициализация завершена!"
    echo "📊 Админка: http://localhost:8000/admin (admin/admin)"
    echo "📚 API Docs: http://localhost:8000/api/swagger/"
    
    # Запускаем основную команду
    exec "$@"
}

# Запускаем основной скрипт
main "$@"
