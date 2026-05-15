import os
import sys
import subprocess
import json
import shutil
import argparse
from pathlib import Path

def find_readpst():
    """Поиск исполняемого файла readpst в Windows"""
    # Проверяем PATH
    exe_name = "readpst.exe" if os.name == 'nt' else "readpst"
    
    # Пытаемся найти в текущей директории
    if os.path.exists(exe_name):
        return os.path.abspath(exe_name)
    
    # Пытаемся найти через where (Windows) или which (Linux/Mac)
    try:
        if os.name == 'nt':
            result = subprocess.run(["where", exe_name], capture_output=True, text=True)
        else:
            result = subprocess.run(["which", exe_name], capture_output=True, text=True)
        
        if result.returncode == 0:
            return result.stdout.strip().split('\n')[0].strip()
    except Exception:
        pass
    
    return None

def extract_pst(pst_file, output_dir, mode="S"):
    """
    Извлекает данные из PST файла используя readpst.
    mode: 'S' - раздельные файлы (рекомендуется для Notebook LM), 
          'M' - mbox формат.
    """
    readpst_path = find_readpst()
    
    if not readpst_path:
        print("❌ ОШИБКА: Утилита 'readpst' не найдена!")
        print("   Пожалуйста, установите libpst:")
        print("   1. Через Chocolatey: choco install libpst")
        print("   2. Или скачайте readpst.exe и положите в папку со скриптом.")
        sys.exit(1)

    print(f"🔍 Найдена утилита: {readpst_path}")
    print(f"📂 Обработка файла: {pst_file}")
    
    # Создаем уникальную папку для вывода внутри output_dir
    # Используем имя файла без расширения
    file_name = Path(pst_file).stem
    safe_name = "".join([c for c in file_name if c.isalnum() or c in (' ', '-', '_')]).rstrip()
    target_folder = os.path.join(output_dir, f"export_{safe_name}")
    
    if os.path.exists(target_folder):
        shutil.rmtree(target_folder)
    os.makedirs(target_folder, exist_ok=True)

    # Формируем команду
    # -o: выходная папка
    # -e .txt: расширение для текстовых файлов (письма)
    # -S: раздельный режим (каждое письмо отдельным файлом) - ИДЕАЛЬНО ДЛЯ NOTEBOOK LM
    # -q: тихий режим (меньше мусора в логе)
    cmd = [
        readpst_path,
        "-o", target_folder,
        "-e", ".txt",
        "-S", 
        "-q",
        pst_file
    ]

    print(f"🚀 Запуск конвертации (режим раздельных файлов)...")
    
    try:
        # В Windows важно корректно передавать аргументы с пробелами
        # shell=False безопаснее, но требует списка аргументов
        process = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            encoding='utf-8', 
            errors='ignore' # Игнорируем ошибки кодировки в логах утилиты
        )
        
        if process.returncode != 0:
            print(f"⚠️ Предупреждение при выполнении: {process.stderr}")
        else:
            print("✅ Конвертация завершена успешно!")
            
        # Подсчет результатов
        txt_files = [f for f in os.listdir(target_folder) if f.endswith('.txt')]
        print(f"📊 Извлечено файлов: {len(txt_files)}")
        
        if len(txt_files) > 0:
            print(f"📁 Результаты сохранены в: {target_folder}")
            print("   Для импорта в Notebook LM загрузите всю эту папку или отдельные .txt файлы.")
        else:
            print("⚠️ Файлы не были извлечены. Возможно, PST пуст или защищен паролем.")
            
        return target_folder

    except FileNotFoundError:
        print("❌ Ошибка: Не удалось запустить процесс. Проверьте путь к файлу.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Экспорт PST в текст для Google Notebook LM (Windows)")
    parser.add_argument("-i", "--input", required=True, help="Путь к PST файлу или папке с PST файлами")
    parser.add_argument("-o", "--output", default="./pst_export_result", help="Папка для результатов (по умолчанию: ./pst_export_result)")
    
    args = parser.parse_args()

    input_path = args.input
    output_base = args.output

    # Нормализация путей для Windows
    input_path = os.path.normpath(input_path)
    output_base = os.path.normpath(output_base)

    if not os.path.exists(input_path):
        print(f"❌ Ошибка: Путь не найден: {input_path}")
        print("   Проверьте, правильно ли указан путь к сетевой папке или диску.")
        sys.exit(1)

    # Создаем базовую папку вывода
    os.makedirs(output_base, exist_ok=True)

    files_to_process = []
    
    if os.path.isfile(input_path):
        if input_path.lower().endswith('.pst'):
            files_to_process.append(input_path)
        else:
            print("❌ Указанный файл не имеет расширения .pst")
            sys.exit(1)
    elif os.path.isdir(input_path):
        print(f"📂 Сканирование папки: {input_path}")
        for root, dirs, files in os.walk(input_path):
            for file in files:
                if file.lower().endswith('.pst'):
                    files_to_process.append(os.path.join(root, file))
        
        if not files_to_process:
            print("❌ PST файлы не найдены в указанной папке.")
            sys.exit(1)
        print(f"🔎 Найдено файлов: {len(files_to_process)}")
    else:
        # Попытка обработать как wildcard (glob), если передано через cmd
        import glob
        matches = glob.glob(input_path)
        if matches:
            files_to_process = [f for f in matches if f.lower().endswith('.pst')]
        if not files_to_process:
            print(f"❌ Файлы не найдены по шаблону: {input_path}")
            sys.exit(1)

    print("="*50)
    for pst in files_to_process:
        print(f"Обрабатывается: {pst}")
        extract_pst(pst, output_base)
        print("="*50)

    print("\n🎉 Все готово! Файлы можно загружать в Notebook LM.")

if __name__ == "__main__":
    # Устанавливаем кодировку UTF-8 для консоли Windows, если возможно
    if os.name == 'nt':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except AttributeError:
            # Для старых версий Python
            import codecs
            sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
            
    main()