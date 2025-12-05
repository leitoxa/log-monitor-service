# Log Monitor Service

🔔 Микросервис для мониторинга лог-файлов с уведомлениями в Telegram и веб-интерфейсом для управления.

## 🎯 Возможности

- ✅ Автоматический мониторинг папки с логами
- ✅ Определение ошибок по настраиваемым паттернам (regex)
- ✅ Мгновенные уведомления в Telegram
- ✅ Отслеживание только новых ошибок (без дубликатов)
- ✅ Windows Service с автозапуском
- ✅ Автономный .exe файл (Python не требуется на целевой машине)
- ✅ **Веб-интерфейс для управления** 🌐

## 🚀 Быстрый старт

### 1. Клонировать репозиторий

```bash
git clone <repository-url>
cd logservice
```

### 2. Установить зависимости

```bash
pip install -r requirements.txt
```

### 3. Настроить Telegram бота

1. Создайте бота через [@BotFather](https://t.me/botfather)
2. Получите Bot Token
3. Узнайте Chat ID через [@userinfobot](https://t.me/userinfobot)
4. Отредактируйте `config.json`:

```json
{
  "telegram_bot_token": "YOUR_BOT_TOKEN",
  "telegram_chat_id": "YOUR_CHAT_ID",
  "log_directory": "C:\\Logs"
}
```

### 4. Запустить веб-интерфейс

```bash
# Windows
start_web.bat

# Или вручную
python web_server.py
```

Откройте браузер: `http://localhost:5000`

## 📦 Сборка .exe файла

```bash
build.bat
```

Создаст автономный файл `dist\LogMonitorService.exe`

## 🔧 Установка как Windows Service

```bash
# От имени Администратора
install_service.bat
```

Управление:
```bash
net start LogMonitorService
net stop LogMonitorService
```

Удаление:
```bash
uninstall_service.bat
```

## 🌐 Веб-интерфейс

### Возможности

- **Dashboard**: Мониторинг в реальном времени, статус службы, статистика
- **Settings**: Визуальное редактирование конфигурации
- **Errors**: История обнаруженных ошибок с фильтрацией

### API Endpoints

| Endpoint | Method | Описание |
|----------|--------|----------|
| `/api/status` | GET | Статус службы |
| `/api/service/start` | POST | Запустить мониторинг |
| `/api/service/stop` | POST | Остановить мониторинг |
| `/api/config` | GET/POST | Управление конфигурацией |
| `/api/errors` | GET | История ошибок |
| `/api/test-notification` | POST | Тест уведомления |

## 📁 Структура проекта

```
logservice/
├── log_monitor_service.py    # Основная логика мониторинга
├── windows_service.py         # Windows Service wrapper
├── main.py                    # Консольный режим
├── web_server.py              # Flask REST API сервер
├── config.json                # Конфигурация
├── requirements.txt           # Зависимости Python
│
├── templates/                 # HTML шаблоны
│   └── index.html
│
├── static/                    # Статические файлы
│   ├── style.css
│   └── app.js
│
├── Logs/                      # Папка для мониторинга
│
├── build.bat                  # Сборка .exe
├── install_service.bat        # Установка службы
├── uninstall_service.bat      # Удаление службы
└── start_web.bat              # Запуск веб-интерфейса
```

## ⚙️ Конфигурация

`config.json`:

```json
{
  "log_directory": "C:\\Logs",
  "telegram_bot_token": "YOUR_BOT_TOKEN",
  "telegram_chat_id": "YOUR_CHAT_ID",
  "check_interval_seconds": 60,
  "error_patterns": [
    "ERROR",
    "EXCEPTION",
    "CRITICAL",
    "FATAL"
  ],
  "log_file_extensions": [".log", ".txt"]
}
```

## 🔔 Формат уведомлений

```
🔔 Log Monitor Alert

⚠️ ERROR обнаружена в логах

📁 Файл: application.log
🕐 Время: 2025-12-01 08:45:32
🚨 Уровень: ERROR

📝 Сообщение:
Database connection failed: timeout

Строка #1247
```

## 🛠️ Технологии

- **Python 3.8+**
- **Flask** - веб-сервер и REST API
- **Requests** - HTTP запросы к Telegram API
- **Watchdog** - мониторинг файловой системы
- **PyWin32** - интеграция с Windows Services
- **PyInstaller** - создание автономных .exe

## 📝 Требования

### Для разработки:
- Python 3.8 или выше
- Windows 10/11 или Windows Server

### Для использования .exe:
- Только Windows (Python не требуется)

## 🐛 Решение проблем

### Служба не запускается

Проверьте Event Viewer:
- Windows Logs → Application
- Найдите события от "LogMonitorService"

### Уведомления не приходят

1. Проверьте Bot Token и Chat ID
2. Убедитесь, что бот не заблокирован
3. Используйте "Test Notification" в веб-интерфейсе

## 📄 Лицензия

MIT License

## 🤝 Вклад

Pull requests приветствуются! Для крупных изменений сначала откройте issue для обсуждения.

## 📧 Контакты

Проблемы и вопросы: [GitHub Issues](https://github.com/yourusername/logservice/issues)
