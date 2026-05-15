#!/usr/bin/env python3
"""
PST to Text/JSON Exporter for Notebook LM

Этот скрипт извлекает данные из PST файлов (Outlook) и экспортирует их
в форматы, подходящие для импорта в Google Notebook LM:
- Текстовые файлы (.txt)
- JSON файлы (.json)

Требования:
- readpst (pst-utils пакет) должен быть установлен
"""

import os
import sys
import subprocess
import json
import argparse
from pathlib import Path
from datetime import datetime


def check_readpst():
    """Проверяет наличие readpst в системе"""
    try:
        result = subprocess.run(['readpst', '-V'], capture_output=True, text=True)
        if result.returncode == 0:
            return True
    except FileNotFoundError:
        pass
    return False


def extract_pst_to_mbox(pst_file, output_dir):
    """Извлекает PST файл в mbox формат используя readpst"""
    print(f"Обработка файла: {pst_file}")
    
    # Создаем выходную директорию
    os.makedirs(output_dir, exist_ok=True)
    
    # Используем readpst для конвертации в mbox формат
    cmd = [
        'readpst',
        '-M',  # MH формат (rfc822)
        '-o', output_dir,
        '-j', '4',  # Параллельные потоки
        '-8',  # UTF-8 кодировка
        str(pst_file)
    ]
    
    print(f"Выполнение команды: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"Ошибка при обработке PST: {result.stderr}")
        return False
    
    print("Конвертация завершена успешно")
    return True


def extract_pst_recursive(pst_file, output_dir):
    """Извлекает PST файл в рекурсивном формате (лучше для структуры)"""
    print(f"Обработка файла: {pst_file} (рекурсивный режим)")
    
    os.makedirs(output_dir, exist_ok=True)
    
    cmd = [
        'readpst',
        '-r',  # Рекурсивный формат
        '-D',  # Включая удаленные элементы
        '-o', output_dir,
        '-j', '4',
        '-8',
        str(pst_file)
    ]
    
    print(f"Выполнение команды: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"Ошибка при обработке PST: {result.stderr}")
        return False
    
    print("Конвертация завершена успешно")
    return True


def convert_emails_to_text(input_dir, output_file):
    """Конвертирует извлеченные письма в единый текстовый файл"""
    emails_content = []
    
    # Ищем все файлы писем
    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.endswith('.eml') or file.endswith('.msg'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        emails_content.append({
                            'file': file,
                            'path': file_path,
                            'content': content
                        })
                except Exception as e:
                    print(f"Ошибка чтения {file_path}: {e}")
    
    # Сохраняем в JSON
    json_output = output_file.replace('.txt', '.json')
    with open(json_output, 'w', encoding='utf-8') as f:
        json.dump(emails_content, f, ensure_ascii=False, indent=2)
    print(f"JSON файл сохранен: {json_output}")
    
    # Сохраняем в TXT
    with open(output_file, 'w', encoding='utf-8') as f:
        for email in emails_content:
            f.write("=" * 80 + "\n")
            f.write(f"Файл: {email['file']}\n")
            f.write(f"Путь: {email['path']}\n")
            f.write("=" * 80 + "\n\n")
            f.write(email['content'])
            f.write("\n\n")
    
    print(f"Текстовый файл сохранен: {output_file}")
    print(f"Всего писем обработано: {len(emails_content)}")
    return len(emails_content)


def process_pst_file(pst_file, output_format='both', recursive=False):
    """Основная функция обработки PST файла"""
    pst_path = Path(pst_file)
    
    if not pst_path.exists():
        print(f"Ошибка: Файл {pst_file} не найден")
        return False
    
    # Создаем директорию для временных файлов
    temp_dir = pst_path.parent / f"temp_{pst_path.stem}"
    output_base = pst_path.parent / f"export_{pst_path.stem}"
    
    os.makedirs(temp_dir, exist_ok=True)
    os.makedirs(output_base, exist_ok=True)
    
    # Извлекаем данные
    if recursive:
        success = extract_pst_recursive(pst_file, temp_dir)
    else:
        success = extract_pst_to_mbox(pst_file, temp_dir)
    
    if not success:
        return False
    
    # Конвертируем в нужный формат
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if output_format in ['text', 'both']:
        txt_file = output_base / f"emails_{timestamp}.txt"
        convert_emails_to_text(temp_dir, str(txt_file))
    
    if output_format == 'json':
        txt_file = output_base / f"emails_{timestamp}.txt"
        convert_emails_to_text(temp_dir, str(txt_file))
        # JSON уже создается в функции convert_emails_to_text
    
    # Очищаем временные файлы (опционально)
    # import shutil
    # shutil.rmtree(temp_dir)
    
    print(f"\nЭкспорт завершен! Файлы сохранены в: {output_base}")
    return True


def main():
    parser = argparse.ArgumentParser(
        description='Экспорт данных из PST файлов для Notebook LM',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  %(prog)s -i archive.pst
  %(prog)s -i archive.pst -f json
  %(prog)s -i archive.pst -f both -r
  %(prog)s -i "*.pst" -f text
  
Форматы для Notebook LM:
  - text: Единый текстовый файл со всеми письмами
  - json: Структурированный JSON с метаданными
  - both: Оба формата (рекомендуется)
        """
    )
    
    parser.add_argument('-i', '--input', required=True, 
                       help='PST файл или шаблон (например, *.pst)')
    parser.add_argument('-f', '--format', choices=['text', 'json', 'both'],
                       default='both', help='Формат вывода (по умолчанию: both)')
    parser.add_argument('-r', '--recursive', action='store_true',
                       help='Использовать рекурсивный формат извлечения')
    parser.add_argument('-k', '--keep-temp', action='store_true',
                       help='Сохранить временные файлы')
    
    args = parser.parse_args()
    
    # Проверка наличия readpst
    if not check_readpst():
        print("Ошибка: readpst не найден. Установите пакет pst-utils:")
        print("  Debian/Ubuntu: sudo apt-get install pst-utils")
        print("  CentOS/RHEL: sudo yum install libpst")
        sys.exit(1)
    
    # Поиск PST файлов
    import glob
    if '*' in args.input or '?' in args.input:
        pst_files = glob.glob(args.input)
        if not pst_files:
            print(f"Файлы по шаблону '{args.input}' не найдены")
            sys.exit(1)
    else:
        pst_files = [args.input]
    
    print(f"Найдено PST файлов: {len(pst_files)}")
    
    # Обработка каждого файла
    for pst_file in pst_files:
        print(f"\n{'='*60}")
        process_pst_file(pst_file, args.format, args.recursive)
    
    print(f"\n{'='*60}")
    print("Все файлы обработаны!")


if __name__ == '__main__':
    main()
