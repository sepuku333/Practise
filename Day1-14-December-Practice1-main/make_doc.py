import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

doc = Document()

# Поля страницы (ГОСТ)
for sec in doc.sections:
    sec.top_margin = Cm(2)
    sec.bottom_margin = Cm(2)
    sec.left_margin = Cm(3)
    sec.right_margin = Cm(1.5)

# Базовый стиль Times New Roman 14 пт
style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(14)
style.font.color.rgb = RGBColor(0, 0, 0)

def add_h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = 'Times New Roman'
    r.font.size = Pt(16)
    r.font.color.rgb = RGBColor(0, 0, 0)

def add_p(text, bold_prefix=""):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(4)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = 'Times New Roman'
        rb.font.size = Pt(14)
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)

def add_code_box(title, code_text):
    add_h1(title)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.style = 'Table Grid'
    cell = tbl.cell(0, 0)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(code_text.strip())
    r.font.name = 'Courier New'
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(0, 0, 0)

# Заголовок документа
title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
rt = title_p.add_run("АЛГОРИТМ РАЗРАБОТКИ И ОПИСАНИЕ ПРОГРАММНОГО ПРОДУКТА\n«PROJECT GAMESAW»")
rt.bold = True
rt.font.name = 'Times New Roman'
rt.font.size = Pt(16)

add_h1("1. Назначение и общая логика работы")
add_p("Программа «Project GameSaw» предназначена для автоматического определения комплектующих компьютера пользователя (процессора, видеокарты и объёма оперативной памяти) и подбора видеоигр из базы магазина Steam, которые запустятся на данной конфигурации.")
add_p("Программа состоит из двух модулей на разных языках программирования: системного модуля на C# (отвечает за диагностику оборудования Windows) и веб-сервера на Python (отвечает за получение данных из интернета, расчёт производительности и отображение интерфейса в браузере).")

add_h1("2. Пошаговый алгоритм работы программы")
steps = [
    ("Шаг 1. ", "Пользователь запускает исполняемый файл Project_GameSaw.exe."),
    ("Шаг 2. ", "Модуль на C# (Program.cs) через системные запросы PowerShell (WMI) считывает точные названия процессора (CPU), видеокарты (GPU) и объём оперативной памяти (RAM в ГБ)."),
    ("Шаг 3. ", "Собранные параметры кодируются для безопасной передачи в адресной строке и передаются как аргументы командной строки при запуске Python-скрипта server.py."),
    ("Шаг 4. ", "Веб-сервер на Python (Flask) запускается на локальном порту 5000 и автоматически открывает вкладку в браузере."),
    ("Шаг 5. ", "Модуль оценки анализирует названия CPU, GPU и объём RAM, присваивая компьютеру общий индекс мощности от 5 до 100 баллов."),
    ("Шаг 6. ", "В многопоточном режиме сервер обращается к открытому API Steam, загружает обложки, скриншоты, жанры и системные требования игр, после чего сравнивает их с мощностью ПК пользователя."),
    ("Шаг 7. ", "На сайте отображаются только подходящие игры с прогнозом FPS и настроек графики. Пользователь может фильтровать список по графике, FPS, жанрам, менять регион Steam, искать новые игры в базе и открывать страницу детального сравнения компонентов.")
]
for pref, txt in steps:
    add_p(txt, pref)

add_h1("3. Этапы разработки проекта")
stages = [
    ("Этап 1. Проектирование архитектуры. ", "Разделение задач между двумя языками: C# выбран для работы с системными компонентами Windows без сторонних библиотек, Python — для быстрой работы с сетью, JSON и генерации веб-страниц."),
    ("Этап 2. Реализация системного сканера (Program.cs). ", "Написание функции выполнения команд PowerShell из C# с перехватом стандартного потока вывода и очисткой строк."),
    ("Этап 3. Разработка алгоритма оценки железа (server.py). ", "Создание функций eval_gpu, eval_cpu и evaluate_hw, которые определяют класс оборудования по ключевым моделям и формируют итоговый балл."),
    ("Этап 4. Интеграция с API Steam и парсинг требований. ", "Подключение к https://steampowered.com и storesearch, очистка HTML-тегов из системных требований, добавление кэширования и многопоточности."),
    ("Этап 5. Создание веб-интерфейса и детальной страницы. ", "Верстка главной страницы с фильтрами (графика, FPS, жанр, регион, поиск) и страницы теста конкретной игры с визуальными шкалами и фоновыми артами."),
    ("Этап 6. Модульное тестирование. ", "Написание отдельных тестовых программ TestProgram.cs и test_server.py для проверки корректности работы всех функций.")
]
for pref, txt in stages:
    add_p(txt, pref)

add_h1("4. Структура файлов проекта")
tbl = doc.add_table(rows=5, cols=3)
tbl.style = 'Table Grid'
headers = ["Имя файла", "Язык", "Назначение в проекте"]
for i, h in enumerate(headers):
    c = tbl.cell(0, i)
    r = c.paragraphs[0].add_run(h)
    r.bold = True
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)

rows_data = [
    ["Program.cs", "C#", "Автоматический сбор характеристик CPU, GPU и RAM и запуск сервера"],
    ["server.py", "Python", "Локальный веб-сервер Flask, работа с API Steam, оценка ПК и HTML-интерфейс"],
    ["TestProgram.cs", "C#", "Модульные тесты для проверки системных функций C#"],
    ["test_server.py", "Python", "Модульные тесты (unittest) для проверки расчётов, парсера и маршрутов Flask"]
]
for row_idx, rdata in enumerate(rows_data, start=1):
    for col_idx, val in enumerate(rdata):
        c = tbl.cell(row_idx, col_idx)
        r = c.paragraphs[0].add_run(val)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)

add_h1("5. Команды для установки, сборки и запуска")
cmds = """1. Установка необходимых библиотек Python:
pip install flask requests

2. Компиляция основной программы C# (встроенным компилятором Windows):
C:\\Windows\\Microsoft.NET\\Framework64\\v4.0.30319\\csc.exe /out:Project_GameSaw.exe Program.cs

3. Запуск основной программы:
.\\Project_GameSaw.exe

4. Запуск модульных тестов Python:
python test_server.py

5. Компиляция и запуск модульных тестов C#:
C:\\Windows\\Microsoft.NET\\Framework64\\v4.0.30319\\csc.exe /out:TestSuite.exe TestProgram.cs; .\\TestSuite.exe"""
add_code_box("Список команд терминала PowerShell:", cmds)

# Автоматически подтягиваем актуальный код из ваших файлов в папке!
for fname, title in [
    ("Program.cs", "6. Листинг файла Program.cs (C#)"),
    ("server.py", "7. Листинг файла server.py (Python)"),
    ("TestProgram.cs", "8. Листинг теста TestProgram.cs (C#)"),
    ("test_server.py", "9. Листинг теста test_server.py (Python)")
]:
    if os.path.exists(fname):
        with open(fname, "r", encoding="utf-8") as f:
            add_code_box(title, f.read())

out_name = "Algoritm_Razrabotki_Project_GameSaw.docx"
doc.save(out_name)
print(f"Готово! Файл {out_name} успешно создан в текущей папке.")
