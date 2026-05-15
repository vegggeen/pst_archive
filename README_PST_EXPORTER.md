# PST to Notebook LM Exporter

Инструмент для извлечения данных из PST файлов (Microsoft Outlook) и экспорта в форматы, совместимые с Google Notebook LM.

## Требования

### Установка зависимостей

**Debian/Ubuntu:**
```bash
sudo apt-get install pst-utils libpst-dev
```

**CentOS/RHEL:**
```bash
sudo yum install libpst
```

**macOS (Homebrew):**
```bash
brew install libpst
```

## Использование

### Базовое использование

```bash
# Экспорт PST файла в оба формата (TXT + JSON)
python3 pst_exporter.py -i archive.pst

# Экспорт только в текстовый формат
python3 pst_exporter.py -i archive.pst -f text

# Экспорт только в JSON формат
python3 pst_exporter.py -i archive.pst -f json

# Рекурсивный режим (сохраняет структуру папок)
python3 pst_exporter.py -i archive.pst -r

# Обработка нескольких файлов
python3 pst_exporter.py -i "*.pst" -f both
```

### Параметры командной строки

| Параметр | Описание |
|----------|----------|
| `-i, --input` | PST файл или шаблон (например, *.pst) |
| `-f, --format` | Формат вывода: `text`, `json`, или `both` (по умолчанию) |
| `-r, --recursive` | Использовать рекурсивный формат извлечения |
| `-k, --keep-temp` | Сохранить временные файлы после обработки |

## Выходные форматы

### Текстовый формат (.txt)
Единый файл со всеми письмами, разделенными заголовками. Удобно для прямого импорта в Notebook LM.

Структура:
```
================================================================================
Файл: email_001.eml
Путь: /path/to/temp/archive/email_001.eml
================================================================================

From: sender@example.com
To: recipient@example.com
Subject: Тема письма
Date: Mon, 1 Jan 2024 10:00:00 +0000

Текст письма...
```

### JSON формат (.json)
Структурированный файл с метаданными для каждого письма. Полезно для программного анализа.

Структура:
```json
[
  {
    "file": "email_001.eml",
    "path": "/path/to/temp/archive/email_001.eml",
    "content": "полное содержимое письма..."
  }
]
```

## Импорт в Google Notebook LM

1. **Запустите скрипт** для экспорта PST файла:
   ```bash
   python3 pst_exporter.py -i your_archive.pst -f both
   ```

2. **Найдите выходные файлы** в директории `export_<имя_файла>/`

3. **Загрузите в Notebook LM**:
   - Откройте [Notebook LM](https://notebooklm.google.com/)
   - Создайте новый проект или откройте существующий
   - Нажмите "Add source" → "Text file"
   - Загрузите `.txt` или `.json` файл

## Структура выходных данных

После обработки PST файла создаются следующие директории:

```
/path/to/pst/
├── archive.pst                    # Исходный файл
├── temp_archive/                  # Временные файлы (можно удалить)
│   ├── Inbox/
│   │   ├── email_001.eml
│   │   └── email_002.eml
│   └── Sent/
│       └── email_003.eml
└── export_archive/                # Финальный экспорт
    ├── emails_20240101_120000.txt # Текстовый файл
    └── emails_20240101_120000.json # JSON файл
```

## Примечания

- Скрипт использует утилиту `readpst` из пакета `pst-utils`
- Поддерживается UTF-8 кодировка для корректного отображения кириллицы
- Включаются удаленные элементы при использовании флага `-r`
- Параллельная обработка (4 потока) для ускорения конвертации

## Лицензия

MIT License
