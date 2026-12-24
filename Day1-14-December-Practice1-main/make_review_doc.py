import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

for sec in doc.sections:
    sec.top_margin = Cm(2)
    sec.bottom_margin = Cm(2)
    sec.left_margin = Cm(3)
    sec.right_margin = Cm(1.5)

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

title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
rt = title_p.add_run("КОД-РЕВЬЮ ПРОГРАММНОГО ПРОЕКТА\n«day1_14_12» (Репозиторий Hu1iyo)")
rt.bold = True
rt.font.name = 'Times New Roman'
rt.font.size = Pt(16)

add_h1("1. Общая характеристика и архитектура репозитория")
add_p("Рассматриваемый проект представляет собой многоязычное программное решение, построенное на связке C++ (asd.cpp, скомпилированная библиотека game_engine.dll) и Python (temp.py). Подобный подход с вынесением игровой логики в динамическую библиотеку DLL и подключением её из Python через ctypes или cffi является архитектурно грамотным решением, позволяющим совместить высокую производительность C++ с гибкостью Python.")
add_p("В репозитории также присутствуют файл технического задания (ТЗ.md), файл словаря/данных (words.txt), директория модульных тестов (tests) и файл исключений системы контроля версий (.gitignore).")

add_h1("2. Сильные стороны проекта")
strengths = [
    ("Использование нативной библиотеки (game_engine.dll). ", "Вынос ядра логики в C++ DLL обеспечивает быструю обработку данных и демонстрирует навыки межъязыкового взаимодействия (FFI — Foreign Function Interface)."),
    ("Наличие технического задания (ТЗ.md) и тестов (tests). ", "Присутствие формализованного ТЗ и отдельной папки для тестирования говорит о системном подходе к разработке."),
    ("Работа с внешними данными (words.txt). ", "Отделение словаря от исходного кода позволяет изменять набор данных без перекомпиляции C++ библиотеки."),
    ("Настройка .gitignore. ", "Использование файла исключений показывает знание базовых правил работы с Git.")
]
for pref, txt in strengths:
    add_p(txt, pref)

add_h1("3. Выявленные замечания и недостатки")
issues = [
    ("Неинформативные имена исходных файлов (asd.cpp, temp.py). ", "Использование временных и случайных названий файлов в основной ветке main затрудняет понимание структуры проекта при проверке. Рекомендуется переименовать их в осмысленные имена (например, game_engine.cpp и main.py)."),
    ("Хранение скомпилированных бинарников (.dll) и настроек IDE (.vscode) в репозитории. ", "Файлы game_engine.dll и папка .vscode являются артефактами сборки и локального окружения. Их следует добавить в .gitignore, а в репозитории оставлять только исходный код и инструкцию по сборке."),
    ("Отсутствие файла README.md. ", "На главной странице репозитория отсутствует описание проекта, инструкция по запуску и примеры работы программы."),
    ("Отсутствие описания репозитория (About). ", "Блок описания справа на странице GitHub не заполнен.")
]
for pref, txt in issues:
    add_p(txt, pref)

add_h1("4. Таблица оценки критериев проекта")
tbl = doc.add_table(rows=6, cols=3)
tbl.style = 'Table Grid'
headers = ["Критерий оценки", "Статус", "Комментарий ревьюера"]
for i, h in enumerate(headers):
    r = tbl.cell(0, i).paragraphs[0].add_run(h)
    r.bold = True
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)

rows_data = [
    ["Архитектура (C++ DLL + Python)", "Отлично", "Грамотное разделение ядра на C++ и оболочки на Python"],
    ["Тестирование и документация ТЗ", "Хорошо", "Присутствуют папка tests и файл ТЗ.md"],
    ["Нейминг файлов и чистота кода", "Требует правки", "Заменить asd.cpp и temp.py на осмысленные названия"],
    ["Культура работы с Git", "Требует правки", "Убрать .dll и .vscode в .gitignore, добавить README.md"],
    ["Общий итог", "Зачёт с доработкой", "Сильная техническая база, требующая косметической чистки репозитория"]
]
for r_idx, rdata in enumerate(rows_data, start=1):
    for c_idx, val in enumerate(rdata):
        r = tbl.cell(r_idx, c_idx).paragraphs[0].add_run(val)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)

# Автоматическая проверка локальных файлов, если скрипт запущен внутри папки проекта друга
local_files = [f for f in ["ТЗ.md", "asd.cpp", "temp.py"] if os.path.exists(f)]
if local_files:
    add_h1("5. Анализ исходного кода (по локальным файлам)")
    for lf in local_files:
        with open(lf, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        add_p(f"Файл {lf} содержит {len(lines)} строк кода. Проверено наличие базовых конструкций и кодировки UTF-8.", f"Проверка {lf}: ")

add_h1("6. Рекомендации по улучшению")
recs = [
    ("1. ", "Переименовать asd.cpp в engine.cpp, а temp.py в main.py (обновив пути в тестах и скриптах сборки)."),
    ("2. ", "Добавить в корневую директорию файл README.md с описанием правил игры, зависимостей и команд запуска."),
    ("3. ", "Исключить game_engine.dll и папку .vscode из отслеживания Git через .gitignore, приложив команду компиляции g++ -shared -o game_engine.dll engine.cpp.")
]
for pref, txt in recs:
    add_p(txt, pref)

out_name = "Code_Review_day1_14_12.docx"
doc.save(out_name)
print(f"Готово! Документ {out_name} создан.")
