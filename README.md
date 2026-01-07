# VPS Monitor Bot

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-3776ab?style=for-the-badge&logo=python&logoColor=white)
![Aiogram](https://img.shields.io/badge/Aiogram-3.x-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Telegram-бот для мониторинга VPS/VDS серверов с интеграцией systemd**

[Возможности](#-возможности) •
[Установка](#-установка) •
[Настройка](#%EF%B8%8F-настройка) •
[Команды](#-команды-бота) •
[Архитектура](#-архитектура)

</div>

---

## ✨ Возможности

- **Мониторинг ресурсов** — CPU, RAM, диск с настраиваемыми порогами
- **Systemd интеграция** — отслеживание статуса сервисов, перезапуск через бота
- **Сетевой мониторинг** — проверка доступности внешних хостов (ping)
- **Умные алерты** — уведомления с cooldown (без спама)
- **История событий** — все алерты сохраняются в SQLite
- **Безопасность** — доступ только для админа, whitelist сервисов

## 📦 Установка

### Требования

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) — менеджер пакетов
- Debian/Ubuntu с systemd

### Быстрый старт

```bash
# Клонируйте репозиторий
git clone https://github.com/yourusername/vps-monitor.git
cd vps-monitor

# Установите зависимости
uv sync

# Создайте конфигурацию
cp .env.example .env
nano .env
```

## ⚙️ Настройка

Отредактируйте файл `.env`:

```env
# Обязательные параметры
BOT_TOKEN=123456:ABC-DEF...      # Токен от @BotFather
ADMIN_ID=123456789               # Ваш Telegram ID

# Пороги алертов (%)
CPU_THRESHOLD=90
MEMORY_THRESHOLD=90
DISK_THRESHOLD=90

# Интервал проверки (секунды)
CHECK_INTERVAL=30

# Сервисы для мониторинга
WATCHED_SERVICES=nginx,postgresql,redis

# Хосты для ping
PING_HOSTS=8.8.8.8,1.1.1.1

# Cooldown алертов (секунды)
ALERT_COOLDOWN=300
```

> **Как узнать свой Telegram ID?** Напишите боту [@userinfobot](https://t.me/userinfobot)

## 🚀 Запуск

### Тестовый запуск

```bash
uv run python -m vps_monitor
```

### Systemd сервис (рекомендуется)

```bash
# Скопируйте unit-файл
sudo cp vps-monitor.service /etc/systemd/system/

# Отредактируйте пути если нужно
sudo nano /etc/systemd/system/vps-monitor.service

# Включите и запустите
sudo systemctl daemon-reload
sudo systemctl enable vps-monitor
sudo systemctl start vps-monitor

# Проверьте статус
sudo systemctl status vps-monitor
```

## 🤖 Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Приветствие и список команд |
| `/status` | Текущие метрики сервера |
| `/services` | Статус отслеживаемых сервисов |
| `/restart <name>` | Перезапуск сервиса |
| `/stop <name>` | Остановка сервиса |
| `/start_service <name>` | Запуск сервиса |
| `/alerts [N]` | Последние N алертов (по умолчанию 10) |
| `/ping` | Проверка доступности сети |
| `/help` | Справка |

### Примеры использования

```
/status              — показать CPU, RAM, Disk
/services            — статус nginx, postgresql, redis
/restart nginx       — перезапустить nginx
/alerts 5            — последние 5 алертов
```

## 🏗 Архитектура

```
src/vps_monitor/
├── __main__.py           # Точка входа
├── config.py             # Pydantic Settings
│
├── bot/
│   ├── bot.py            # Bot + Dispatcher
│   ├── handlers/         # Обработчики команд
│   │   ├── status.py     # /status, /start, /help
│   │   ├── services.py   # /services, /restart
│   │   └── alerts.py     # /alerts, /ping
│   └── middlewares/
│       └── auth.py       # Проверка admin_id
│
├── monitors/
│   ├── base.py           # Базовый класс монитора
│   ├── cpu.py            # CPU Monitor
│   ├── memory.py         # Memory Monitor
│   ├── disk.py           # Disk Monitor
│   ├── systemd.py        # Systemd Monitor
│   └── network.py        # Network Monitor (ping)
│
├── services/
│   ├── alerter.py        # Отправка алертов
│   ├── scheduler.py      # Фоновые проверки
│   └── systemd.py        # Управление сервисами
│
└── database/
    ├── db.py             # aiosqlite connection
    ├── models.py         # Dataclasses
    └── repository.py     # CRUD операции
```

## 🔒 Безопасность

- **Авторизация** — только пользователь с `ADMIN_ID` может использовать бота
- **Whitelist сервисов** — можно перезапускать только сервисы из `WATCHED_SERVICES`
- **Cooldown алертов** — защита от спама одинаковыми уведомлениями
- **Systemd hardening** — unit-файл с ограничениями (`ProtectSystem`, `NoNewPrivileges`)

## 📊 Пример алерта

```
⚠️ ALERT: CPU

📊 Значение: 95.2%
🚨 Порог: 90%

CPU превысил порог: 95.2% >= 90%
```

## 🛠 Технологии

- **[aiogram 3.x](https://aiogram.dev/)** — асинхронный Telegram Bot API
- **[psutil](https://psutil.readthedocs.io/)** — сбор системных метрик
- **[pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)** — типизированная конфигурация
- **[aiosqlite](https://aiosqlite.omnilib.dev/)** — асинхронный SQLite
- **[uv](https://docs.astral.sh/uv/)** — быстрый менеджер пакетов

## 📝 Лицензия

MIT License. Смотрите [LICENSE](LICENSE) для деталей.


