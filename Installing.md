# Installing (Установка и запуск)

## Требования
- Python
- Docker Desktop
- FastAPI
- Redis

  Подробнее о требуемых библиотеках в requirements.txt

## Как запустить (Windows 10-11)
1. Скачайте или склонируйте репозиторий.
2. Скачайте и запустите Docker Desktop.
3. Запустите через PowerShell Redis:
    docker run -d --name redis-local -p 6379:6379 redis

4. Откройте терминал и перейдите в папку 'FastAPI':
   cd путь/до/папки/FastAPI
   
5. Запустите веб-приложения на локальном хосте:
   python -m uvicorn main:app --reload
