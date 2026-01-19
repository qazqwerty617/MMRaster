# Multi-Exchange Futures Arbitrage Bot

Топовый бот для мониторинга арбитража между фьючерсными рынками.

## 🚀 Возможности

- ⚡ **Быстрый мониторинг** через REST API (задержка 0.05 секунд)
- 🔄 **Мониторинг двух пар**:
  - MEXC Futures ↔ AsterDEX Futures
  - Gate.io Futures ↔ AsterDEX Futures
- 📊 **Автоматический поиск** общих торговых пар
- 📱 **Telegram уведомления** при спреде ≥ 8%
- 🛡️ **Cooldown система** - защита от спама (60 сек)
- 📝 **Детальное логирование**

## 📦 Установка

### 1. Установите зависимости

```bash
pip install -r requirements.txt
```

### 2. Проверьте конфигурацию

Откройте `config.yaml` и убедитесь, что настройки корректны:

```yaml
telegram:
  bot_token: "8426267933:AAG2xA5IAmBN-QSIAJyaoq2_-JRT9zX12EE"
  chat_id: -1003582014728
  topic_id: 2998

spread:
  min_threshold_percent: 8.0
  alert_cooldown_seconds: 60

polling:
  interval_seconds: 0.05
```

## 🏃 Запуск

```bash
python main.py
```

## 📊 Формат уведомлений

Бот отправляет уведомления в Telegram в следующем формате:

**Пример для LONG возможности:**

```
🟢 LONG Arbitrage Alert

🔹 Symbol: BTC/USDT
📊 Spread: 9.5%

💱 Exchanges:
• MEXC: 45000.0000
• AsterDEX: 49275.0000

📝 Strategy:
Buy MEXC @ 45000.0000, Sell AsterDEX @ 49275.0000

⏰ 15:30:45
```

**Пример для SHORT возможности:**

```
🔴 SHORT Arbitrage Alert

🔹 Symbol: ETH/USDT
📊 Spread: 8.2%

💱 Exchanges:
• Gate.io: 3250.0000
• AsterDEX: 3000.0000

📝 Strategy:
Sell Gate.io @ 3250.0000, Buy AsterDEX @ 3000.0000

⏰ 15:31:20
```

## 🛠️ Структура проекта

```
MMRaster/
├── main.py                      # Главный файл бота
├── config.yaml                  # Конфигурация
├── requirements.txt             # Зависимости
├── spread_detector.py          # Логика детекции спреда
├── telegram_notifier.py        # Telegram уведомления
└── exchanges/
    ├── __init__.py
    ├── asterdex_client.py      # AsterDEX API клиент
    ├── mexc_client.py          # MEXC API клиент
    └── gateio_client.py        # Gate.io API клиент
```

## ⚙️ Настройки

### Изменить порог спреда

В `config.yaml`:

```yaml
spread:
  min_threshold_percent: 10.0  # Изменить на нужное значение
```

### Изменить скорость опроса

В `config.yaml`:

```yaml
polling:
  interval_seconds: 0.1  # Изменить задержку (в секундах)
```

### Изменить cooldown

В `config.yaml`:

```yaml
spread:
  alert_cooldown_seconds: 120  # 2 минуты между алертами
```

## 📝 Логи

Бот пишет логи в два места:

- **Консоль** - для мониторинга в реальном времени
- **arbitrage_bot.log** - файл с полной историей

## 🔧 Troubleshooting

### Бот не отправляет уведомления

1. Проверьте токен бота в `config.yaml`
2. Убедитесь что бот добавлен в группу/топик
3. Проверьте `chat_id` и `topic_id`

### Ошибки подключения к API

- Проверьте интернет соединение
- Убедитесь что биржи доступны
- Проверьте логи для деталей

### Бот слишком быстро потребляет API

Увеличьте `polling.interval_seconds` в конфиге

## 📊 Мониторинг

Чтобы убедиться что бот работает:

1. После запуска вы получите сообщение "Arbitrage Bot Started" в Telegram
2. В консоли будут появляться сообщения о проверках
3. При обнаружении спреда > 8% придет уведомление

## 🛑 Остановка бота

Нажмите `Ctrl+C` в консоли где запущен бот

## 📈 Статус

- ✅ REST API интеграция (0.05s задержка)
- ✅ MEXC futures поддержка
- ✅ Gate.io futures поддержка
- ✅ AsterDEX futures поддержка
- ✅ Telegram уведомления с топиком
- ✅ Система cooldown
- ✅ Автоматическое сопоставление символов
- ✅ Обработка ошибок
- ✅ Логирование
