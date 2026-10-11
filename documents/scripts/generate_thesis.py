# -*- coding: utf-8 -*-
"""
Content for the master's thesis. Run this file to (re)generate the .docx.
"""
import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.shared import Pt, Cm, Mm

from build_thesis import (
    HERE, DOCS_DIR, SCREENSHOTS_DIR, OUTPUT_PATH, FONT_NAME, FONT_SIZE,
    new_paragraph, add_run, body_paragraph, heading1, heading_plain, heading2,
    bullet_list, figure, listing, simple_table, set_default_style, set_margins,
    add_page_number_header, enable_update_fields_on_open,
)

SHOT = lambda name: os.path.join(SCREENSHOTS_DIR, name)

STUDENT_FULL = "Мороз Іван Степанович"
STUDENT_SHORT = "Мороз І. С."
GROUP = "ІПЗм-11"
TOPIC_UA = ("Розробка та дослідження інтелектуальної мобільної системи психологічної "
            "підтримки з використанням генеративних моделей штучного інтелекту")
TOPIC_EN = ("Development and Research of an Intelligent Mobile Psychological Support "
            "System Using Generative Artificial Intelligence Models")

doc = Document()
set_default_style(doc)
sec = doc.sections[0]
set_margins(sec)
add_page_number_header(sec)


# ============================================================================
# TITLE PAGE
# ============================================================================
def title_page():
    new_paragraph(doc, "Міністерство освіти і науки України", align=WD_ALIGN_PARAGRAPH.CENTER,
                   first_line_indent=False, bold=True)
    new_paragraph(doc, "Луцький національний технічний університет", align=WD_ALIGN_PARAGRAPH.CENTER,
                   first_line_indent=False, bold=True)
    new_paragraph(doc, "Факультет комп'ютерних та інформаційних технологій", align=WD_ALIGN_PARAGRAPH.CENTER,
                   first_line_indent=False, bold=True)
    new_paragraph(doc, "Кафедра інженерії програмного забезпечення", align=WD_ALIGN_PARAGRAPH.CENTER,
                   first_line_indent=False, bold=True, space_after=24)

    for _ in range(3):
        new_paragraph(doc, "", first_line_indent=False)

    new_paragraph(doc, "КВАЛІФІКАЦІЙНА РОБОТА", align=WD_ALIGN_PARAGRAPH.CENTER,
                   first_line_indent=False, bold=True, size=Pt(16))
    new_paragraph(doc, "ЗА СТУПЕНЕМ ВИЩОЇ ОСВІТИ «МАГІСТР»", align=WD_ALIGN_PARAGRAPH.CENTER,
                   first_line_indent=False, bold=True, size=Pt(16), space_after=24)

    new_paragraph(doc, TOPIC_UA.upper(), align=WD_ALIGN_PARAGRAPH.CENTER,
                   first_line_indent=False, bold=True, space_after=12)
    new_paragraph(doc, TOPIC_EN.upper(), align=WD_ALIGN_PARAGRAPH.CENTER,
                   first_line_indent=False, bold=True, space_after=24)

    new_paragraph(doc, "спеціальність F2 «Інженерія програмного забезпечення»",
                   align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False)
    new_paragraph(doc, "освітня програма «Інженерія програмного забезпечення»",
                   align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False, space_after=24)

    for _ in range(3):
        new_paragraph(doc, "", first_line_indent=False)

    p = new_paragraph(doc, "", first_line_indent=False)
    p.paragraph_format.left_indent = Cm(9)
    add_run(p, "Виконав: здобувач вищої освіти")
    p2 = new_paragraph(doc, "", first_line_indent=False)
    p2.paragraph_format.left_indent = Cm(9)
    add_run(p2, f"групи {GROUP}")
    p3 = new_paragraph(doc, "", first_line_indent=False)
    p3.paragraph_format.left_indent = Cm(9)
    add_run(p3, STUDENT_SHORT)
    new_paragraph(doc, "", first_line_indent=False)

    p4 = new_paragraph(doc, "", first_line_indent=False)
    p4.paragraph_format.left_indent = Cm(9)
    add_run(p4, "Керівник:")
    p5 = new_paragraph(doc, "", first_line_indent=False)
    p5.paragraph_format.left_indent = Cm(9)
    add_run(p5, "д.т.н., професор")
    p6 = new_paragraph(doc, "", first_line_indent=False)
    p6.paragraph_format.left_indent = Cm(9)
    add_run(p6, "Андрущак І. Є.")

    for _ in range(2):
        new_paragraph(doc, "", first_line_indent=False)

    new_paragraph(doc, "Кваліфікаційну роботу", first_line_indent=False)
    new_paragraph(doc, "допущено до захисту", first_line_indent=False)
    new_paragraph(doc, "«15» грудня 2026 р.", first_line_indent=False)
    new_paragraph(doc, "Гарант освітньої програми:", first_line_indent=False)
    new_paragraph(doc, "доцент Суринович О. М.", first_line_indent=False)
    new_paragraph(doc, "____________________", first_line_indent=False)

    for _ in range(4):
        new_paragraph(doc, "", first_line_indent=False)

    new_paragraph(doc, "Луцьк – 2026 року", align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False)
    doc.add_page_break()


title_page()

# ============================================================================
# ЗАВДАННЯ
# ============================================================================

def task_page():
    new_paragraph(doc, "Луцький національний технічний університет", align=WD_ALIGN_PARAGRAPH.CENTER,
                   first_line_indent=False, bold=True)
    new_paragraph(doc, "Факультет комп'ютерних та інформаційних технологій",
                   align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False)
    new_paragraph(doc, "Кафедра інженерії програмного забезпечення",
                   align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False, space_after=12)
    new_paragraph(doc, "Ступінь вищої освіти: магістр", first_line_indent=False)
    new_paragraph(doc, "Галузь знань: F «Інформаційні технології»", first_line_indent=False)
    new_paragraph(doc, "Спеціальність: F2 «Інженерія програмного забезпечення»", first_line_indent=False)
    new_paragraph(doc, "Освітня програма: «Інженерія програмного забезпечення»", first_line_indent=False,
                  space_after=12)

    new_paragraph(doc, "ЗАТВЕРДЖУЮ", align=WD_ALIGN_PARAGRAPH.RIGHT, first_line_indent=False, bold=True)
    new_paragraph(doc, "Завідувач кафедри", align=WD_ALIGN_PARAGRAPH.RIGHT, first_line_indent=False)
    new_paragraph(doc, "__________________________ Н. М. Ліщина", align=WD_ALIGN_PARAGRAPH.RIGHT,
                  first_line_indent=False)
    new_paragraph(doc, "«02» квітня 2026 р.", align=WD_ALIGN_PARAGRAPH.RIGHT,
                  first_line_indent=False, space_after=12)

    new_paragraph(doc, "ЗАВДАННЯ", align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False, bold=True)
    new_paragraph(doc, "НА КВАЛІФІКАЦІЙНУ РОБОТУ ЗДОБУВАЧА", align=WD_ALIGN_PARAGRAPH.CENTER,
                  first_line_indent=False, bold=True)
    new_paragraph(doc, "ДРУГОГО (МАГІСТЕРСЬКОГО) РІВНЯ ВИЩОЇ ОСВІТИ", align=WD_ALIGN_PARAGRAPH.CENTER,
                  first_line_indent=False, bold=True, space_after=12)
    new_paragraph(doc, STUDENT_FULL, align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False,
                  space_after=12)

    p = new_paragraph(doc, "", first_line_indent=False)
    add_run(p, "1. Тема кваліфікаційної роботи: ")
    add_run(p, TOPIC_UA, bold=True)
    new_paragraph(doc, "Керівник роботи:    Андрущак Ігор Євгенович, д.т.н., професор",
                  first_line_indent=False)
    new_paragraph(doc, "затверджені наказом закладу вищої освіти від «29» березня 2026 р. № 190/01-02",
                  first_line_indent=False)
    new_paragraph(doc, "2. Строк подання здобувачем вищої освіти кваліфікаційної роботи: «04» грудня 2026 р.",
                  first_line_indent=False)
    new_paragraph(doc, "3. Вихідні дані до роботи: технічне та програмне забезпечення ЕОМ, Android- та "
                  "iOS-сумісні мобільні пристрої, хмарна платформа Firebase, API генеративної мовної "
                  "моделі Gemini.", first_line_indent=False)
    p = new_paragraph(doc, "", first_line_indent=False)
    add_run(p, "4. Зміст розрахунково-пояснювальної записки: ")
    add_run(p, "аналіз предметної області психологічної самодопомоги та ринку застосунків психічного "
            "здоров'я, аналіз і вибір технологій крос-платформної розробки (Kotlin Multiplatform, "
            "Compose Multiplatform), обґрунтування архітектури клієнт-хмарної системи на базі Firebase "
            "та генеративної мовної моделі Gemini, розробка модулів автентифікації, щоденного трекінгу "
            "настрою, текстового щоденника, контекстно-залежного AI-асистента та дихальних вправ, "
            "експериментальне дослідження продуктивності та функціональної коректності реалізованого "
            "застосунку.")
    new_paragraph(doc, "5. Перелік графічного матеріалу: 16 рисунків, 8 таблиць, 6 лістингів коду.",
                  first_line_indent=False, space_after=12)

    new_paragraph(doc, "6. Консультанти розділів роботи", first_line_indent=False)
    simple_table(doc, ["Розділ", "Прізвище, ініціали та посада консультанта", "Завдання видав", "Завдання прийняв"],
                 [["1", "", "", ""], ["2", "", "", ""], ["3", "", "", ""],
                  ["Нормоконтроль", "Гарант ОП Суринович О. М.", "", ""]])
    new_paragraph(doc, "Показник запозичень тексту ____%", first_line_indent=False)
    new_paragraph(doc, "Академічна доброчесність: ____________________", first_line_indent=False,
                  space_after=12)

    new_paragraph(doc, "7. Дата видачі завдання «02» квітня 2026 р.", first_line_indent=False,
                  space_after=12)
    new_paragraph(doc, "КАЛЕНДАРНИЙ ПЛАН", align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False,
                  bold=True, space_after=6)
    simple_table(doc, ["№", "Назва етапів кваліфікаційної роботи магістра", "Строк виконання", "Примітка"], [
        ["1", "Провести огляд літературних джерел за темою кваліфікаційної роботи", "", ""],
        ["2", "Провести аналіз предметної області та існуючих аналогів, сформулювати вимоги", "", ""],
        ["3", "Обґрунтувати вибір технологічного стеку та розробити архітектуру застосунку", "", ""],
        ["4", "Реалізувати модулі автентифікації, трекінгу настрою, щоденника та профілю", "", ""],
        ["5", "Реалізувати модуль контекстно-залежного AI-асистента на базі Gemini API", "", ""],
        ["6", "Провести експериментальне дослідження продуктивності та коректності", "", ""],
        ["7", "Оформити пояснювальну записку та подати роботу на кафедру", "", ""],
    ])

    new_paragraph(doc, "")
    p = new_paragraph(doc, "", first_line_indent=False)
    add_run(p, f"Здобувач вищої освіти          ________          {STUDENT_SHORT}")
    p = new_paragraph(doc, "", first_line_indent=False)
    add_run(p, "Керівник кваліфікаційної роботи          ________          Андрущак І. Є.")
    doc.add_page_break()


task_page()

# ============================================================================
# ЗМІСТ (TOC field)
# ============================================================================

def toc_page():
    heading_plain(doc, "ЗМІСТ", page_break_before=False)
    p = new_paragraph(doc, "", first_line_indent=False)
    from build_thesis import add_field
    add_field(p, 'TOC \\o "1-2" \\h \\z \\u')
    note = new_paragraph(doc, "(Зміст згенеровано як поле Word – після відкриття файлу оновіть його: "
                          "правий клік → «Оновити поле» → «Оновити повністю», або клавішею F9.)",
                          first_line_indent=False, italic=True, size=Pt(11))
    doc.add_page_break()


toc_page()

# ============================================================================
# АНОТАЦІЯ / ABSTRACT
# ============================================================================

def annotation_pages():
    heading_plain(doc, "АНОТАЦІЯ", page_break_before=False)
    p = new_paragraph(doc, "")
    add_run(p, f"{STUDENT_SHORT} ", bold=True)
    add_run(p, f"{TOPIC_UA}. Рукопис.")
    body_paragraph(doc,
        "Кваліфікаційна робота магістра ОП «Інженерія програмного забезпечення» спеціальності "
        "F2 «Інженерія програмного забезпечення». Луцький національний технічний університет. "
        "Луцьк, 2026.")
    body_paragraph(doc,
        "Кваліфікаційна робота магістра складається зі вступу, трьох розділів, висновків, списку "
        "використаних джерел та додатків.")
    body_paragraph(doc,
        "Роботу присвячено розробці та дослідженню крос-платформного мобільного застосунку "
        "психологічної самопідтримки «MindHelper», що поєднує щоденний трекінг емоційного стану, "
        "текстовий щоденник, дихальні вправи та контекстно-залежного асистента на основі генеративної "
        "мовної моделі Gemini. У першому розділі проведено аналіз предметної області цифрової "
        "психологічної підтримки, ринку застосунків психічного здоров'я та існуючих рішень (Woebot, "
        "Wysa), а також обґрунтовано вибір технологій крос-платформної розробки – Kotlin Multiplatform "
        "і Compose Multiplatform. У другому розділі описано архітектуру застосунку на основі патерну "
        "MVI (Model-View-Intent) з модульним поділом на шари domain/data/ui та окремі feature-модулі, "
        "розкрито реалізацію інтеграції з Firebase (Authentication, Firestore, Storage) та REST API "
        "Gemini, зокрема алгоритм формування контекстно-залежного системного промпту на основі історії "
        "записів настрою користувача. У третьому розділі наведено результати експериментального "
        "дослідження продуктивності застосунку (час холодного старту, використання пам'яті) та "
        "функціонального тестування основних сценаріїв використання на реальному пристрої-емуляторі.")
    body_paragraph(doc,
        "Наукова новизна одержаних результатів полягає в удосконаленні методу формування "
        "контекстно-залежного промпту для генеративної мовної моделі шляхом автоматичного "
        "інкорпорування короткострокової історії емоційного стану користувача в системну інструкцію "
        "асистента, що дозволяє підвищити релевантність та емпатійність згенерованих відповідей без "
        "додаткового дообучення моделі.")
    body_paragraph(doc,
        "Практичне значення роботи полягає у створенні працездатного застосунку для Android та iOS, "
        "який може використовуватися як інструмент первинної психологічної самодопомоги, а "
        "запропонована архітектура – як основа для подальшого розширення функціоналу.")
    body_paragraph(doc,
        "Ключові слова: мобільний застосунок, психологічна підтримка, штучний інтелект, генеративні "
        "мовні моделі, Gemini, Kotlin Multiplatform, Compose Multiplatform, Firebase, MVI, "
        "крос-платформна розробка.")
    doc.add_page_break()

    heading_plain(doc, "ABSTRACT", page_break_before=False)
    p = new_paragraph(doc, "")
    add_run(p, "Moroz I. S. ", bold=True)
    add_run(p, f"{TOPIC_EN}. Manuscript.")
    body_paragraph(doc,
        "Master's Qualification Thesis of the Educational Program \"Software Engineering\", "
        "specialty F2 Software Engineering. Lutsk National Technical University. Lutsk, 2026.")
    body_paragraph(doc,
        "The master's thesis consists of an introduction, three chapters, conclusions, a list of "
        "references and appendices.")
    body_paragraph(doc,
        "The thesis is devoted to the design and research of \"MindHelper\", a cross-platform mobile "
        "application for psychological self-support that combines daily mood tracking, a text journal, "
        "breathing exercises and a context-aware AI assistant built on the Gemini generative language "
        "model. The first chapter analyzes the domain of digital mental-health support, the mental "
        "health app market and existing solutions (Woebot, Wysa), and substantiates the choice of "
        "Kotlin Multiplatform and Compose Multiplatform for cross-platform delivery. The second chapter "
        "describes the application architecture based on the MVI (Model-View-Intent) pattern with a "
        "layered domain/data/ui split and per-feature modules, and details the integration with "
        "Firebase (Authentication, Firestore, Storage) and the Gemini REST API, in particular the "
        "algorithm for building a context-aware system prompt from the user's recent mood history. The "
        "third chapter presents the results of experimental performance research (cold-start time, "
        "memory footprint) and functional testing of the core use cases on a real emulator instance.")
    body_paragraph(doc,
        "The scientific novelty of the obtained results lies in improving the method of constructing a "
        "context-aware prompt for a generative language model by automatically incorporating a "
        "short-term history of the user's emotional state into the assistant's system instruction, "
        "which increases the relevance and empathy of generated responses without additional model "
        "fine-tuning.")
    body_paragraph(doc,
        "The practical value of the work lies in a working Android/iOS application that can be used as "
        "a primary psychological self-help tool, while the proposed architecture can serve as a basis "
        "for further feature extension.")
    body_paragraph(doc,
        "Keywords: mobile application, psychological support, artificial intelligence, generative "
        "language models, Gemini, Kotlin Multiplatform, Compose Multiplatform, Firebase, MVI, "
        "cross-platform development.")
    doc.add_page_break()


annotation_pages()

# ============================================================================
# ВСТУП
# ============================================================================

def intro():
    heading_plain(doc, "ВСТУП", page_break_before=False)
    body_paragraph(doc,
        "За даними Всесвітньої організації охорони здоров'я, психічні розлади належать до провідних "
        "причин втрати працездатності у світі: станом на останній глобальний огляд ними страждає "
        "більше мільярда людей, а тривожні та депресивні розлади є найпоширенішими [1]. Водночас "
        "кількість кваліфікованих фахівців з психічного здоров'я лишається обмеженою, а звернення до "
        "спеціаліста часто пов'язане з фінансовими, часовими або стигматизаційними бар'єрами. Це "
        "формує стійкий попит на доступні цифрові інструменти первинної психологічної підтримки – "
        "застосунки для трекінгу емоційного стану, ведення щоденника та розмовних асистентів.")
    body_paragraph(doc,
        "Ринок таких застосунків демонструє стабільне зростання: за оцінками аналітичних агентств, "
        "його обсяг у 2026 році перевищує 9 млрд дол. США з прогнозованим середньорічним темпом "
        "приросту понад 17% [2]. Показовим є і клінічний досвід окремих продуктів: систематичний огляд "
        "рандомізованих досліджень чат-бота Woebot, побудованого на принципах когнітивно-поведінкової "
        "терапії (КПТ), зафіксував статистично значущі розміри ефекту для тривожності та депресії "
        "(d = 0,57 та d = 0,46 відповідно) [3], а застосунок Wysa отримав статус FDA Breakthrough "
        "Device та використовується у партнерстві з національною системою охорони здоров'я "
        "Великої Британії [4].")
    body_paragraph(doc,
        "Водночас переважна більшість таких рішень або обмежується наперед заданими сценаріями діалогу "
        "без урахування динаміки емоційного стану користувача в часі, або реалізує чат-бота на основі "
        "узагальненої генеративної мовної моделі без прив'язки до особистих даних користувача в межах "
        "самого застосунку. Поєднання структурованого трекінгу настрою з контекстно-залежним "
        "генеративним асистентом, а також крос-платформна доставка (Android та iOS) з єдиної кодової "
        "бази, є актуальним напрямом, що і зумовлює тему дослідження.")
    body_paragraph(doc,
        "Актуальність теми дослідження визначається потребою в доступному, персоналізованому та "
        "технологічно сучасному інструменті психологічної самодопомоги, що поєднує структуровані дані "
        "про емоційний стан користувача з можливостями сучасних генеративних мовних моделей, "
        "реалізованому як єдиний крос-платформний застосунок без дублювання коду між Android та iOS.")
    body_paragraph(doc, "Мета дослідження – розробка архітектури та реалізація крос-платформного "
        "мобільного застосунку психологічної самопідтримки, що інтегрує генеративну мовну модель "
        "штучного інтелекту для контекстно-залежного спілкування з користувачем на основі історії його "
        "емоційного стану.")
    body_paragraph(doc, "Для досягнення поставленої мети необхідно вирішити наступні завдання:")
    bullet_list(doc, [
        "провести аналіз предметної області цифрової психологічної підтримки та існуючих аналогів, "
        "виявити їхні переваги й обмеження;",
        "обґрунтувати вибір технологічного стеку для реалізації крос-платформного клієнта та "
        "хмарного бекенду;",
        "спроєктувати архітектуру застосунку на основі патерну MVI з чітким поділом на шари domain, "
        "data та ui;",
        "розробити алгоритм формування контекстно-залежного системного промпту для генеративної "
        "мовної моделі на основі історії записів настрою користувача;",
        "реалізувати ключові модулі застосунку: автентифікацію, щоденний трекінг настрою, текстовий "
        "щоденник, дихальні вправи та AI-асистента;",
        "провести експериментальне дослідження продуктивності та функціональної коректності "
        "реалізованого застосунку на реальному пристрої.",
    ])
    body_paragraph(doc, "Об'єктом дослідження є процес психологічної самодопомоги користувача засобами "
        "мобільного застосунку.")
    body_paragraph(doc, "Предметом дослідження є методи, моделі та технології побудови крос-платформної "
        "мобільної системи психологічної підтримки з інтеграцією генеративних мовних моделей штучного "
        "інтелекту.")
    body_paragraph(doc, "Наукова новизна одержаних результатів полягає в удосконаленні методу формування "
        "контекстно-залежного промпту для генеративної мовної моделі шляхом автоматичного "
        "інкорпорування короткострокової історії емоційного стану користувача в системну інструкцію "
        "асистента без додаткового дообучення моделі.")
    body_paragraph(doc, "Практична цінність роботи полягає у створенні працездатного крос-платформного "
        "застосунку, архітектура якого документована і придатна для подальшого розширення "
        "функціоналу (наприклад, нагадувань, аналітики довгострокових трендів настрою, підтримки "
        "додаткових мов).")
    body_paragraph(doc, "Окремі архітектурні та технологічні рішення роботи обговорювалися на "
        "консультаціях із науковим керівником у процесі виконання кваліфікаційної роботи.")


intro()

# ============================================================================
# РОЗДІЛ 1
# ============================================================================

def chapter1():
    heading1(doc, "РОЗДІЛ 1\nАНАЛІЗ ПРОБЛЕМАТИКИ ЗА ТЕМОЮ РОБОТИ ТА ПОСТАНОВКА ЗАВДАНЬ ДОСЛІДЖЕННЯ")

    heading2(doc, "1.1 Огляд і аналіз предметної області проблеми, результатів існуючих теоретичних та "
             "експериментальних досліджень")
    body_paragraph(doc,
        "Цифрова психологічна підтримка (digital mental health) – напрям, що охоплює мобільні та "
        "веб-застосунки, які допомагають користувачам відстежувати емоційний стан, опановувати навички "
        "саморегуляції та отримувати первинну психоедукацію без безпосереднього залучення фахівця на "
        "кожному кроці. За класифікацією предметної області такі рішення умовно поділяються на три "
        "категорії: (1) трекери настрою та щоденники, (2) структуровані програми самодопомоги на основі "
        "КПТ та технік усвідомленості, (3) розмовні асистенти (чат-боти), що імітують діалог із "
        "фахівцем або товаришем.")
    body_paragraph(doc,
        "Найбільш дослідженим представником третьої категорії є Woebot – чат-бот, побудований на "
        "принципах когнітивно-поведінкової терапії, без використання великих генеративних мовних "
        "моделей (LLM). Систематичний огляд рандомізованих контрольованих досліджень Woebot зафіксував "
        "розміри ефекту d = 0,57 для тривожності та d = 0,46 для депресії, що є відносно високим "
        "показником для цифрового втручання [3]. Разом з тим, Woebot припинив підтримку споживацької "
        "версії застосунку у 2025 році через регуляторне навантаження з боку FDA та економічну "
        "неефективність моделі [3], що підкреслює складність балансування між клінічною валідацією "
        "та комерційною життєздатністю подібних рішень.")
    body_paragraph(doc,
        "Інший представник категорії – Wysa – поєднує психоедукацію на основі КПТ, трекінг настрою та "
        "бібліотеку вправ самодопомоги; продукт отримав позначення FDA Breakthrough Device та "
        "використовується у партнерстві з Національною службою охорони здоров'я Великої Британії (NHS) "
        "[4]. Водночас в огляді відзначається, що доказова база Wysa є неоднорідною за дизайном "
        "досліджень і кінцевими точками [4], а сам застосунок не інтегрує довільний вільний діалог на "
        "основі сучасних генеративних мовних моделей – переважно використовуються заздалегідь "
        "підготовлені сценарії розмови. Узагальнену порівняльну характеристику розглянутих рішень та "
        "застосунку, розробленого в межах даної роботи, наведено в таблиці 1.1.")
    simple_table(doc, ["Критерій", "Woebot", "Wysa", "MindHelper (дана робота)"], [
        ["Генеративна мовна модель у діалозі", "Ні (правила КПТ)", "Обмежено (сценарії)",
         "Так (Gemini, вільний діалог)"],
        ["Контекст з історії настрою в діалозі", "Ні", "Частково", "Так (автоматично, до 5 записів)"],
        ["Крос-платформність з єдиної кодової бази", "Окремо Android/iOS", "Окремо Android/iOS",
         "Так (Kotlin Multiplatform)"],
        ["Клінічна валідація (РКД)", "Так [3]", "Часткова [4]", "Не проводилася"],
        ["Статус підтримки", "Припинено (2025) [3]", "Активний, NHS [4]", "Навчальний прототип"],
    ], caption="Порівняльна характеристика застосунків цифрової психологічної підтримки", number="1.1")
    body_paragraph(doc,
        "Ринок застосунків психічного здоров'я в цілому демонструє стійке зростання: за різними "
        "оцінками аналітичних агентств, його обсяг у 2026 році оцінюється в діапазоні 9–10 млрд дол. "
        "США з прогнозованим середньорічним темпом приросту 14–18% до 2035 року, причому сегмент "
        "Android-застосунків зростає швидше за iOS [2]. Це підтверджує як актуальність напряму, так і "
        "конкурентність ринку, на якому диференціація відбувається насамперед за рахунок якості "
        "персоналізації та глибини інтеграції штучного інтелекту.")
    body_paragraph(doc,
        "Аналіз наведених рішень дозволяє сформулювати ключову прогалину предметної області: існуючі "
        "продукти або обмежені наперед заданими сценаріями діалогу (Wysa), або не використовують "
        "структуровані особисті дані користувача (історію настрою, записи щоденника) як контекст для "
        "генерації відповіді сучасною мовною моделлю. Крім того, значна частина подібних застосунків "
        "розробляється окремо для Android та iOS, що подвоює витрати на розробку й ускладнює підтримку "
        "функціональної паритетності між платформами.")

    heading2(doc, "1.2 Огляд і аналіз методів та засобів розробки крос-платформного застосунку "
             "психологічної підтримки для вирішення проблеми дослідження")
    body_paragraph(doc,
        "Для вирішення виявленої проблеми потрібна технологія, яка дозволяє (а) розробляти спільну "
        "бізнес-логіку та, за можливості, інтерфейс користувача для Android та iOS з єдиної кодової "
        "бази, (б) інтегруватися з хмарним бекендом для зберігання персональних даних користувача в "
        "реальному часі, (в) звертатися до зовнішнього REST API генеративної мовної моделі.")
    body_paragraph(doc,
        "Kotlin Multiplatform (KMP) – технологія від JetBrains, що дозволяє повторно використовувати "
        "код Kotlin між Android, iOS, десктопом та іншими платформами, зберігаючи при цьому доступ до "
        "нативних API там, де це потрібно, через механізм expect/actual [5]. На відміну від рішень на "
        "основі проміжного рушія (наприклад, React Native чи Flutter), KMP не вимагає окремої "
        "віртуальної машини чи рушія рендерингу – Android-частина компілюється в байт-код JVM, а "
        "iOS-частина – у нативний бінарний код через Kotlin/Native, що зменшує накладні витрати на "
        "продуктивність. Для шару UI було обрано Compose Multiplatform – декларативний фреймворк "
        "розробки інтерфейсу, що розширює Jetpack Compose на iOS, десктоп та веб, дозволяючи описати "
        "екран один раз і використовувати його на всіх підтримуваних платформах [6].")
    body_paragraph(doc,
        "Альтернативними варіантами розглядалися React Native (JavaScript-міст до нативних компонентів) "
        "та Flutter (власний рушій рендерингу на Dart/Skia). Обидва рішення забезпечують спільний "
        "UI-код, проте вимагають переходу на мову, відмінну від Kotlin, та власну екосистему бібліотек, "
        "тоді як KMP дозволяє залишити Android-частину практично незмінною (ідіоматичний Kotlin, "
        "Jetpack-сумісні бібліотеки) і лише додати iOS-таргет, що знижує поріг входження для команди "
        "з досвідом Android-розробки та є ключовим фактором вибору для даного дослідження.")
    body_paragraph(doc,
        "Для зберігання даних користувача (профіль, записи настрою, записи щоденника, історія "
        "листування з асистентом) та автентифікації обрано Firebase – хмарну платформу Google, що "
        "надає Authentication (автентифікація через email/пароль та Google Sign-In), Firestore "
        "(документоорієнтована база даних реального часу) та Storage (зберігання бінарних файлів, "
        "зокрема фотографій профілю). Доступ до Firebase з коду Kotlin Multiplatform реалізовано через "
        "бібліотеку-обгортку GitLive Firebase Kotlin SDK, яка надає єдиний Kotlin-API, що делегує "
        "виклики до нативних SDK Firebase на кожній платформі.")
    body_paragraph(doc,
        "Як генеративну мовну модель для реалізації AI-асистента обрано Gemini від Google: модель "
        "доступна через REST API generateContent без необхідності розгортання власної інфраструктури "
        "інференсу, підтримує багатоступеневий діалог (передача історії повідомлень у полі contents) та "
        "має кілька тарифних рівнів – від економічних Flash-моделей до флагманських Pro-моделей [7]. "
        "У реалізованому застосунку використовується модель родини Gemini Flash, звернення до якої "
        "виконується прямим HTTP-запитом через клієнтську бібліотеку Ktor, без додаткового SDK, що "
        "спрощує крос-платформну підтримку виклику (Ktor має єдиний API для Android- та iOS-рушіїв "
        "HTTP-клієнта).")
    body_paragraph(doc,
        "Для навігації між екранами та управління станом UI-модулів обрано бібліотеку Voyager – "
        "прагматичну навігаційну бібліотеку для Compose Multiplatform, що надає абстракцію ScreenModel "
        "(аналог Android ViewModel) з підтримкою інтеграції з Koin. Для впровадження залежностей "
        "(dependency injection) обрано Koin – легковісний DI-фреймворк для Kotlin без кодогенерації, "
        "що спрощує складання графа залежностей між модулями domain, data та ui в межах "
        "мультимодульного Gradle-проєкту. Зведений перелік обраних технологій наведено в таблиці 1.2.")
    simple_table(doc, ["Категорія", "Обрана технологія", "Призначення"], [
        ["Мова / платформа", "Kotlin Multiplatform 2.4", "Спільна бізнес-логіка для Android та iOS"],
        ["UI-фреймворк", "Compose Multiplatform 1.12", "Декларативний крос-платформний інтерфейс"],
        ["Навігація / стан екрана", "Voyager 2.2", "Навігація, ScreenModel (MVI-контейнер)"],
        ["Dependency Injection", "Koin 4.2", "Складання графа залежностей без кодогенерації"],
        ["HTTP-клієнт", "Ktor Client 3.5", "Звернення до REST API Gemini"],
        ["Автентифікація / БД / файли", "Firebase (GitLive SDK 2.5)", "Auth, Firestore, Storage"],
        ["Генеративна мовна модель", "Google Gemini (Flash)", "Контекстно-залежний AI-асистент"],
    ], caption="Технологічний стек реалізації застосунку", number="1.2")

    heading2(doc, "1.3 Постановка завдання на кваліфікаційну роботу магістра")
    body_paragraph(doc,
        "На основі проведеного аналізу предметної області та огляду технологічних засобів сформульовано "
        "такі конкретні завдання, що підлягають вирішенню в межах кваліфікаційної роботи магістра:")
    bullet_list(doc, [
        "спроєктувати мультимодульну архітектуру застосунку з чітким розділенням на шари domain "
        "(сутності, інтерфейси репозиторіїв, use-case'и), data (реалізації репозиторіїв, DTO, "
        "Firebase- та Gemini-клієнти) та feature-модулі ui за патерном MVI;",
        "розробити модель даних користувача, записів настрою, записів щоденника та повідомлень чату, "
        "а також відповідну схему колекцій у Firestore;",
        "реалізувати модуль автентифікації користувача через email/пароль та Google Sign-In;",
        "реалізувати модуль щоденного трекінгу настрою з розрахунком серії (streak) послідовних днів "
        "record'у та модуль текстового щоденника з CRUD-операціями;",
        "розробити алгоритм побудови контекстно-залежного системного промпту для Gemini API на основі "
        "останніх записів настрою користувача та реалізувати модуль AI-асистента з історією "
        "листування, що зберігається у Firestore;",
        "реалізувати допоміжний модуль дихальних вправ (технологія 4-7-8) та модуль профілю "
        "користувача зі статистикою активності;",
        "провести експериментальне дослідження продуктивності (час холодного старту, використання "
        "пам'яті) та функціональне тестування ключових сценаріїв на реальному пристрої-емуляторі.",
    ])
    body_paragraph(doc,
        "Окрім функціональних вимог, до застосунку висунуто низку нефункціональних вимог, що "
        "визначають якість реалізації та слугують критеріями для експериментального дослідження в "
        "розділі 3 (таблиця 1.3).")
    simple_table(doc, ["Категорія", "Вимога", "Спосіб перевірки"], [
        ["Продуктивність", "Час холодного старту не повинен суттєво заважати першому враженню "
         "користувача", "Вимірювання adb shell am start -W (підрозділ 3.2)"],
        ["Використання ресурсів", "Обсяг оперативної пам'яті процесу має відповідати типовим "
         "показникам Compose-застосунків", "Вимірювання dumpsys meminfo (підрозділ 3.2)"],
        ["Безпека даних", "Доступ до даних користувача в Firestore/Storage обмежено лише власником "
         "облікового запису", "Перевірка правил безпеки, функціональне тестування (підрозділ 3.2)"],
        ["Крос-платформність", "Спільний код бізнес-логіки має повторно використовуватися без змін "
         "на Android та iOS", "Аналіз структури модулів shared/* (підрозділ 2.1)"],
        ["Надійність", "Помилки звернень до зовнішніх сервісів (Firestore, Gemini) не повинні "
         "призводити до аварійного завершення застосунку", "Функціональне тестування, аналіз "
         "обробки винятків (підрозділ 3.2)"],
        ["Локалізація", "Інтерфейс користувача виконано англійською мовою з можливістю подальшого "
         "розширення локалізації", "Огляд ресурсів рядків UI-модулів"],
    ], caption="Нефункціональні вимоги до застосунку", number="1.3")


chapter1()

# ============================================================================
# РОЗДІЛ 2
# ============================================================================

def chapter2():
    heading1(doc, "РОЗДІЛ 2\nТЕОРЕТИЧНЕ ДОСЛІДЖЕННЯ ТА ПРАКТИЧНА РЕАЛІЗАЦІЯ ІНТЕЛЕКТУАЛЬНОЇ МОБІЛЬНОЇ "
             "СИСТЕМИ ПСИХОЛОГІЧНОЇ ПІДТРИМКИ")

    heading2(doc, "2.1 Обґрунтування вибору шляхів, технологій, алгоритмів і засобів вирішення "
             "поставленого завдання")
    body_paragraph(doc,
        "Архітектуру застосунку побудовано за принципом чіткого розділення відповідальностей на три "
        "шари – domain, data та ui, – реалізовані як окремі Gradle-модулі крос-платформного проєкту "
        "Kotlin Multiplatform. Шар domain (модуль shared/core/domain) не має залежностей від жодного "
        "іншого шару і містить предметні сутності (User, Mood, MoodEntry, JournalEntry, ChatMessage), "
        "інтерфейси репозиторіїв (AuthRepository, MoodRepository, JournalRepository, ChatRepository, "
        "UserRepository) та use-case'и – класи з одним публічним методом operator fun invoke, що "
        "інкапсулюють одну бізнес-операцію (наприклад, LoginUseCase, AddMoodEntryUseCase). Шар data "
        "(shared/core/data) реалізує інтерфейси репозиторіїв поверх Firebase (GitLive SDK) та Gemini "
        "REST API, а шар ui поділений на дев'ять feature-модулів (auth, home, mood, journal, chat, "
        "profile) та спільний модуль core/ui з перевикористовуваними Compose-компонентами (кнопки, "
        "картки, поля вводу, графік настрою) й темою оформлення. Загальну схему пошарової архітектури "
        "та напрямки залежностей між шарами наведено на рисунку 2.1.")
    figure(doc, SHOT("diagram_architecture.png"), "Рисунок 2.1 – Пошарова архітектура застосунку "
           "MindHelper", width_mm=150)
    simple_table(doc, ["Модуль", "Відповідальність"], [
        ["core/domain", "Сутності, інтерфейси репозиторіїв, use-case'и – без залежностей від інших шарів"],
        ["core/data", "Реалізації репозиторіїв (Firebase, Gemini), DTO, Koin-модулі dataModule/domainModule"],
        ["core/ui", "Спільні Compose-компоненти, тема, утиліти (вибір/стиснення зображень, Google Sign-In)"],
        ["feature/auth", "Онбординг, вхід, реєстрація (LoginScreen, RegisterScreen, OnboardingScreen)"],
        ["feature/home", "Головний екран, статистика, дихальні вправи, інсайти на основі AI"],
        ["feature/mood", "Запис та перегляд щоденного настрою"],
        ["feature/journal", "Текстовий щоденник (CRUD-операції над записами)"],
        ["feature/chat", "Контекстно-залежний AI-асистент"],
        ["feature/profile", "Профіль користувача, статистика активності, фото профілю"],
    ], caption="Структура модулів застосунку", number="2.1")
    body_paragraph(doc,
        "Кожен feature-модуль побудовано за єдиною конвенцією MVI (Model-View-Intent), що не потребує "
        "спільного базового класу і реалізується трьома файлами: Screen (Voyager Screen, що рендерить "
        "UI на основі стану), ScreenModel (клас із MutableStateFlow незмінного data class State, "
        "sealed class Intent, sealed class Effect для одноразових подій та єдиною точкою входу "
        "onIntent(intent)) і Module (Koin-модуль реєстрації ScreenModel). Такий підхід забезпечує "
        "односпрямований потік даних: UI надсилає Intent, ScreenModel редукує його у новий State через "
        "приватний метод reduce, а Compose автоматично перемальовує екран при зміні State. Приклад "
        "оголошення стану, намірів та ефектів для головного екрана наведено в лістингу 2.1.")
    listing(doc, "2.1", "Оголошення MVI-контракту головного екрана (HomeScreenModel.kt)", [
        "data class HomeState(",
        "    val user: User? = null,",
        "    val recentMoodEntries: List<MoodEntry> = emptyList(),",
        "    val streakDays: Int = 0,",
        "    val hasTodayEntry: Boolean = false,",
        "    val isLoading: Boolean = true,",
        "    val error: String? = null,",
        "    val selectedTab: BottomTab = BottomTab.HOME",
        ")",
        "",
        "sealed class HomeIntent {",
        "    object LoadData : HomeIntent()",
        "    object Retry : HomeIntent()",
        "    data class LogMood(val mood: Mood) : HomeIntent()",
        "    data class SelectTab(val tab: BottomTab) : HomeIntent()",
        "}",
        "",
        "sealed class HomeEffect {",
        "    data class ShowError(val message: String) : HomeEffect()",
        "}",
    ])
    body_paragraph(doc,
        "Ключовим алгоритмічним внеском роботи є метод формування контекстно-залежного системного "
        "промпту для Gemini API. Перед кожним зверненням до асистента застосунок отримує до п'яти "
        "останніх записів настрою користувача з Firestore, форматує їх у короткий текстовий підсумок "
        "(мітка настрою та дата) і вбудовує цей підсумок у системну інструкцію моделі – так генеративна "
        "модель отримує стислий, але релевантний контекст емоційного стану користувача без передачі "
        "всієї історії Firestore-документів та без додаткового дообучення моделі. Реалізацію методу "
        "наведено в лістингу 2.2.")
    listing(doc, "2.2", "Формування контексту настрою для системного промпту (ChatRepositoryImpl.kt)", [
        "override suspend fun getMoodContext(userId: String): String {",
        "    val recentEntries = runCatching {",
        "        moodRepository.getMoodEntries(userId).first().take(5)",
        "    }.getOrElse { emptyList() }",
        "",
        "    if (recentEntries.isEmpty()) return \"No recent mood data available.\"",
        "",
        "    val tz = TimeZone.currentSystemDefault()",
        "    val formatted = recentEntries.joinToString(\", \") { entry ->",
        "        val dt = Instant.fromEpochMilliseconds(entry.timestamp).toLocalDateTime(tz)",
        "        val month = dt.month.name.take(3).lowercase().replaceFirstChar { it.uppercase() }",
        "        \"${entry.mood.label} on $month ${dt.dayOfMonth}\"",
        "    }",
        "    return \"Recent moods: [$formatted]\"",
        "}",
    ])
    body_paragraph(doc,
        "Отриманий рядок підставляється в системну інструкцію разом із вказівкою на емпатійний тон "
        "спілкування та обов'язкову рекомендацію звернутися до фахівця у разі серйозних симптомів "
        "(ChatRepositoryImpl.sendMessage), після чого повна історія діалогу передається до Gemini через "
        "клас GeminiService. Клієнт реалізує до двох повторних спроб виклику з експоненційною затримкою "
        "у разі тимчасових помилок моделі (перевантаження, вичерпання ресурсу), що підвищує стійкість "
        "інтеграції до тимчасової недоступності стороннього сервісу. Повну послідовність взаємодії "
        "компонентів під час формування контекстно-залежної відповіді наведено на рисунку 2.2.")
    figure(doc, SHOT("diagram_sequence.png"), "Рисунок 2.2 – Послідовність формування контекстно-залежної "
           "відповіді асистента", width_mm=160)
    body_paragraph(doc,
        "Другим алгоритмом, вартим окремого розгляду, є розрахунок серії (streak) послідовних днів "
        "записування настрою – показника, що заохочує регулярність використання застосунку. Алгоритм "
        "перетворює часові мітки записів на множину унікальних календарних дат у поточному часовому "
        "поясі користувача, після чого послідовно перевіряє, чи присутня в цій множині кожна попередня "
        "дата, починаючи з сьогоднішньої, доки перевірка не завершиться невдачею.")
    listing(doc, "2.3", "Розрахунок серії днів запису настрою (HomeScreenModel.kt)", [
        "private fun calculateStreak(entries: List<MoodEntry>, today: LocalDate, tz: TimeZone): Int {",
        "    if (entries.isEmpty()) return 0",
        "    val entryDates = entries.map {",
        "        Instant.fromEpochMilliseconds(it.timestamp).toLocalDateTime(tz).date",
        "    }.toSet()",
        "    var streak = 0",
        "    var checkDate = today",
        "    while (entryDates.contains(checkDate)) {",
        "        streak++",
        "        checkDate = checkDate.minus(1, DateTimeUnit.DAY)",
        "    }",
        "    return streak",
        "}",
    ])

    heading2(doc, "2.2 Практична реалізація об'єкта проектування")
    body_paragraph(doc,
        "Дані користувача зберігаються у хмарній базі Firestore у вигляді документоорієнтованих "
        "колекцій, вкладених під документ конкретного користувача users/{uid}, що природно забезпечує "
        "ізоляцію даних між користувачами на рівні структури бази та спрощує налаштування правил "
        "безпеки доступу. Структуру колекцій наведено в таблиці 2.2.")
    simple_table(doc, ["Колекція", "Призначення", "DTO"], [
        ["users/{uid}", "Профіль користувача (ім'я, email, URL фото)", "–"],
        ["users/{uid}/moods", "Записи настрою (емоція, нотатка, час)", "MoodEntryDto"],
        ["users/{uid}/journal", "Записи текстового щоденника (заголовок, зміст, час)", "JournalEntryDto"],
        ["users/{uid}/chat", "Історія листування з AI-асистентом", "ChatMessageDto"],
    ], caption="Схема колекцій Firestore", number="2.2")
    figure(doc, SHOT("diagram_firestore.png"), "Рисунок 2.3 – Схема колекцій Firestore users/{uid}/**",
           width_mm=160)
    body_paragraph(doc,
        "Кожен DTO містить метод toDomain()/fromDomain() для перетворення між серіалізованим "
        "представленням Firestore та доменною моделлю, що ізолює доменний шар від деталей формату "
        "зберігання. Перелік репозиторіїв, сервісів та HTTP-клієнта складається в єдиний Koin-модуль "
        "dataModule, який реєструє одинарні (single) інстанси FirebaseAuth, FirebaseFirestore, "
        "FirebaseStorage, Ktor HttpClient з підключеним плагіном kotlinx.serialization для JSON, а "
        "також GeminiService з ключем доступу, отриманим через expect/actual-функцію "
        "getGeminiApiKey() – на Android ключ підставляється в BuildConfig на етапі збирання з "
        "Gradle-властивості GEMINI_API_KEY, а на iOS станом реалізації модуль ще не інтегровано (метод "
        "повертає порожній рядок), що обмежує роботу AI-асистента на iOS-таргеті цієї версії проєкту.")
    body_paragraph(doc,
        "Автентифікацію реалізовано модулем feature/auth, що надає два сценарії входу – електронна "
        "пошта/пароль (AuthRepository.login/register) та Google Sign-In через Credential Manager API "
        "(LoginWithGoogleUseCase, що приймає ID-токен і обмінює його на облікові дані Firebase через "
        "GoogleAuthProvider.credential). Кореневий компонент App.kt підписується на потік "
        "authRepository.currentUser та на основі того, чи пройдено онбординг "
        "(AppPreferences.isOnboardingComplete()), автоматично спрямовує користувача на один із трьох "
        "кореневих екранів – OnboardingScreen, LoginScreen або HomeScreen – без додаткової навігаційної "
        "логіки в UI-шарі.")
    figure(doc, SHOT("00_initial2.png"), "Рисунок 2.4 – Перший екран онбордингу застосунку", width_mm=75)
    figure(doc, SHOT("01_onboarding2.png"), "Рисунок 2.5 – Другий екран онбордингу («Розуміти свої патерни»)",
           width_mm=75)
    figure(doc, SHOT("02_onboarding3.png"), "Рисунок 2.6 – Третій екран онбордингу з переліком інструментів "
           "застосунку", width_mm=75)
    figure(doc, SHOT("03_login.png"), "Рисунок 2.7 – Екран входу (LoginScreen) з підтримкою email/пароля та "
           "Google Sign-In", width_mm=75)
    figure(doc, SHOT("05_register.png"), "Рисунок 2.8 – Екран реєстрації нового користувача (RegisterScreen)",
           width_mm=75)
    body_paragraph(doc,
        "Головний екран (feature/home) відображає статистику активності користувача – поточну серію "
        "днів записування настрою, три останні записи, швидкі кнопки фіксації настрою та нижню "
        "навігацію між розділами Home, Insights, Tools, Journal і Profile (перелік BottomTab). На "
        "рисунку 2.6 показано головний екран одразу після фіксації настрою «Great»: картка «Today's "
        "mood» відображає обраний емодзі, а бейдж «1 day streak» – результат роботи алгоритму "
        "розрахунку серії (лістинг 2.3).")
    figure(doc, SHOT("31_mood_logged.png"), "Рисунок 2.9 – Головний екран після фіксації настрою "
           "(розрахована серія «1 day streak»)", width_mm=75)
    body_paragraph(doc,
        "Розділ Insights агрегує статистику за поточний тиждень у вигляді стовпчикової діаграми "
        "(WeekMoodChart) та картки «AI Insight», що відображає короткий емпатійний підсумок емоційних "
        "патернів користувача, згенерований методом InsightsScreenModel.load() через виклик "
        "chatRepository.generateInsight() (рисунок 2.10). Слід зазначити, що фактичний текст інсайту "
        "залежить від доступності Gemini API – за відсутності дійсного ключа GEMINI_API_KEY (наприклад, "
        "у тестовій збірці без налаштованого gradle.properties) картка відображається без згенерованого "
        "тексту, оскільки запит до Gemini завершується помилкою, яка обробляється мовчазно "
        "(onFailure без відображення повідомлення користувачу) – це мінорна прогалина у зворотному "
        "зв'язку з користувачем, що варто усунути в наступних ітераціях.")
    figure(doc, SHOT("34_insights.png"), "Рисунок 2.10 – Екран Insights: тижнева діаграма настрою, картка "
           "AI-інсайту та статистика", width_mm=75)
    body_paragraph(doc,
        "Розділ Tools («Exercises & Tools») надає перелік із п'яти технік психологічної саморегуляції: "
        "«4-7-8 Breathing», «Box Breathing», «5-4-3-2-1 Grounding», «Body Scan» та «Gratitude List» "
        "(рисунок 2.11), кожна з відповідною тривалістю у хвилинах. Повноцінну інтерактивну реалізацію з "
        "анімованим таймером (BreathingExerciseScreen, рисунок 2.12) мають лише перші дві вправи "
        "дихання – вибір будь-якої з них передає її назву в конструктор BreathingExerciseScreen(title), "
        "тоді як решта трьох технік (Grounding, Body Scan, Gratitude List) наразі реалізовані у вигляді "
        "інформаційного діалогового вікна зі статичним описом (ToolsScreenContent.kt, гілка else → "
        "AlertDialog) – повноцінна покрокова інтерактивна логіка для них є напрямом подальшого розвитку "
        "застосунку.")
    figure(doc, SHOT("35_tools.png"), "Рисунок 2.11 – Перелік технік саморегуляції на екрані Tools",
           width_mm=75)
    figure(doc, SHOT("36_breathing.png"), "Рисунок 2.12 – Інтерактивний екран дихальної вправи «4-7-8»",
           width_mm=75)
    body_paragraph(doc,
        "Під час аналізу коду таймера виявлено ще одну незначну технічну неточність: клас "
        "BreathingExerciseScreenModel використовує єдиний, жорстко заданий перелік фаз BreathingPhase "
        "(INHALE 4с, HOLD 7с, EXHALE 8с) незалежно від того, яку саме вправу – «4-7-8 Breathing» чи "
        "«Box Breathing» – обрав користувач. Тобто вправа «Box Breathing», що за визначенням "
        "передбачає рівні чотирисекундні фази вдиху-затримки-видиху-затримки (4-4-4-4), фактично "
        "відтворює той самий цикл 4-7-8, що й перша вправа: назва екрана (параметр title) змінюється, "
        "а логіка таймера – ні. Це показовий приклад дефекту невідповідності вимог (requirements "
        "mismatch) без порушення компільованості чи аварійного завершення роботи, що підтверджує "
        "цінність ручного функціонального тестування на додаток до перевірки компільованості коду.")
    body_paragraph(doc,
        "Модуль journal реалізує класичні CRUD-операції над текстовими нотатками користувача "
        "(JournalScreenModel: Initialize, DeleteEntry, Retry). Порожній стан екрана (рисунок 2.13) "
        "відображається через спільний компонент EmptyState, а форма створення нового запису "
        "(рисунок 2.14) містить поля «Title» та «Content». Модуль mood реалізує фіксацію настрою з "
        "вибором однієї з п'яти емоцій переліку Mood (GREAT, GOOD, OKAY, BAD, TERRIBLE) та довільною "
        "текстовою нотаткою.")
    figure(doc, SHOT("32_journal.png"), "Рисунок 2.13 – Порожній стан екрана щоденника (EmptyState)",
           width_mm=75)
    figure(doc, SHOT("33_journal_new.png"), "Рисунок 2.14 – Форма створення нового запису щоденника",
           width_mm=75)
    body_paragraph(doc,
        "Екран AI-асистента (feature/chat) реалізує стрічку повідомлень у стилі месенджера з привітальним "
        "повідомленням, індикатором набору тексту (TypingIndicator з циклічною анімацією прозорості), "
        "автоматичним прокручуванням до останнього повідомлення та можливістю очищення історії діалогу "
        "(рисунок 2.15).")
    figure(doc, SHOT("37_chat.png"), "Рисунок 2.15 – Екран AI-асистента у початковому стані", width_mm=75)
    body_paragraph(doc,
        "Модуль profile (рисунок 2.16) агрегує кількість записів настрою та щоденника користувача, "
        "відображає адресу електронної пошти, надає вихід з облікового запису та завантаження фото "
        "профілю з попереднім масштабуванням і стисканням зображення на клієнті (compressImage – "
        "приведення до максимум 1024 пікселів за більшою стороною та повторне кодування у JPEG з "
        "якістю 0,75 перед завантаженням у Firebase Storage, що зменшує обсяг переданих даних "
        "порівняно з необробленим знімком камери).")
    figure(doc, SHOT("38_profile.png"), "Рисунок 2.16 – Екран профілю користувача зі статистикою "
           "активності", width_mm=75)
    body_paragraph(doc,
        "Загальний обсяг реалізованого коду застосунку (без урахування згенерованих Gradle-артефактів) "
        "становить 113 файлів Kotlin сумарним обсягом близько 5,8 тис. рядків, розподілених між дев'ятьма "
        "Gradle-модулями shared/* та кореневим модулем composeApp.")


chapter2()

# ============================================================================
# РОЗДІЛ 3
# ============================================================================

def chapter3():
    heading1(doc, "РОЗДІЛ 3\nЕКСПЕРИМЕНТАЛЬНЕ ДОСЛІДЖЕННЯ РЕЗУЛЬТАТИВНОСТІ РОБОТИ МОБІЛЬНОЇ СИСТЕМИ "
             "ПСИХОЛОГІЧНОЇ ПІДТРИМКИ")

    heading2(doc, "3.1 Методика проведення дослідження")
    body_paragraph(doc,
        "Метою експериментального дослідження була перевірка функціональної коректності реалізованого "
        "застосунку на реальних сценаріях використання, а також вимірювання його продуктивності – часу "
        "холодного старту та обсягу використовуваної оперативної пам'яті. Дослідження проводилося на "
        "Android-емуляторі, що є офіційним інструментом тестування Android Studio та відтворює "
        "поведінку реального пристрою на рівні системних викликів Android Runtime.")
    body_paragraph(doc, "Конфігурація середовища тестування:")
    bullet_list(doc, [
        "емульований пристрій: профіль «Medium Phone», Android 12 (API рівня 31), архітектура x86_64, "
        "образ системи Google Play (sdk_gphone64_x86_64);",
        "збірка застосунку: варіант debug, зібраний Gradle-завданням "
        ":composeApp:assembleDebug (розмір APK-пакета – близько 27,3 МБ);",
        "апаратна платформа хоста: Intel Core i7-8550U (4 фізичних / 8 логічних ядер), 16 ГБ ОЗУ, "
        "ОС Windows 11 Home (64-біт);",
        "інструментарій вимірювання: Android Debug Bridge (adb) – команди am start -W для вимірювання "
        "часу запуску та dumpsys meminfo для аналізу використання пам'яті.",
    ])
    body_paragraph(doc,
        "Час холодного старту вимірювався за допомогою вбудованого механізму ActivityManager: команда "
        "adb shell am start -W примусово зупиняє процес застосунку (am force-stop), після чого запускає "
        "головну активність і повертає метрику TotalTime – час від видачі команди запуску до моменту, "
        "коли перший кадр інтерфейсу застосунку відображено на екрані. Вимірювання повторено п'ять "
        "разів підряд для отримання статистично репрезентативного результату.")
    body_paragraph(doc,
        "Функціональне тестування проводилося шляхом послідовного проходження основного сценарію "
        "користувача: перегляд трьох екранів онбордингу → перехід на екран входу → реєстрація нового "
        "облікового запису → очікуваний перехід на головний екран застосунку. Кожен крок фіксувався "
        "знімком екрана та журналом системи (logcat) для виявлення можливих помилок виконання.")

    heading2(doc, "3.2 Обробка та аналіз отриманих результатів")
    body_paragraph(doc, "Результати п'яти вимірювань часу холодного старту застосунку наведено в "
        "таблиці 3.1.")
    simple_table(doc, ["№ запуску", "TotalTime, мс"], [
        ["1", "3752"], ["2", "8431"], ["3", "3329"], ["4", "3936"], ["5", "3608"],
        ["Середнє", "4611"], ["Медіана", "3752"],
    ], caption="Час холодного старту застосунку (5 повторів)", number="3.1")
    body_paragraph(doc,
        "Медіанний час запуску (3752 мс) є більш репрезентативним показником, ніж середнє арифметичне "
        "(4611 мс), оскільки другий запуск (8431 мс) є статистичним викидом, ймовірно пов'язаним із "
        "фоновою активністю емулятора (індексація щойно встановленого пакета системними службами "
        "Google Play, зафіксована в журналі одразу після встановлення APK). Без урахування цього "
        "викиду середній час чотирьох інших запусків становить 3656 мс, що є прийнятним показником для "
        "Compose-застосунку на емульованому x86_64-пристрої: перший кадр вимагає ініціалізації Koin, "
        "Firebase SDK та Compose-рушія рендерингу до появи UI.")
    body_paragraph(doc, "Використання оперативної пам'яті процесом застосунку в активному стані "
        "(після старту, до взаємодії користувача) наведено в таблиці 3.2.")
    simple_table(doc, ["Категорія пам'яті", "PSS, КБ", "Private Dirty, КБ"], [
        ["Native Heap", "17 481", "17 408"],
        ["Dalvik Heap", "8 017", "7 600"],
        ["Dalvik Other", "9 371", "8 704"],
        ["Код (.dex/.oat/.so/.apk mmap)", "72 299", "400"],
        ["Інше", "17 442", "8 028"],
        ["Разом (TOTAL)", "124 610", "42 140"],
    ], caption="Використання оперативної пам'яті застосунком (dumpsys meminfo)", number="3.2")
    body_paragraph(doc,
        "Сумарний показник PSS (Proportional Set Size) близько 122 МБ є типовим для сучасного "
        "Android-застосунку на основі Jetpack/Compose Multiplatform рушія рендерингу і не перевищує "
        "меж, що спричиняють активне вивантаження процесу системою на пристроях з 4+ ГБ оперативної "
        "пам'яті, що покриває переважну більшість пристроїв, сумісних з мінімальним рівнем API "
        "застосунку (minSdk 24).")
    body_paragraph(doc,
        "У процесі функціонального тестування виявлено дефект: після успішної реєстрації нового "
        "користувача (метод AuthRepository.register відпрацьовує коректно, обліковий запис створюється "
        "у Firebase Authentication) застосунок аварійно завершує роботу під час першого завантаження "
        "головного екрана з винятком, наведеним у лістингу 3.1.")
    listing(doc, "3.1", "Необроблений виняток під час завантаження головного екрана (журнал logcat)", [
        "FATAL EXCEPTION: main",
        "com.google.firebase.firestore.FirebaseFirestoreException:",
        "    PERMISSION_DENIED: Missing or insufficient permissions.",
        "    at com.google.firebase.firestore.util.Util.exceptionFromStatus(Util.java:155)",
        "Caused by: io.grpc.StatusException: PERMISSION_DENIED: Missing or insufficient permissions.",
        "    at io.grpc.Status.asException(Status.java:541)",
        "CoroutineName(...HomeScreen:...HomeScreenModel:default:ScreenModelCoroutineScope)",
    ])
    body_paragraph(doc,
        "Аналіз причини показав, що виняток виникає в потоці даних HomeScreenModel.loadData() під час "
        "підписки на колекцію users/{uid}/moods через MoodRepositoryImpl.getMoodEntries(): правила "
        "безпеки Firestore для використаного тестового проєкту відхиляють запит на читання "
        "новостворенного користувача. Оскільки виклик collectLatest у HomeScreenModel не обгорнутий у "
        "try/catch чи оператор catch{} на рівні Flow, виняток поширюється некерованим шляхом до "
        "кореневого диспетчера застосунку, що призводить до аварійного завершення процесу замість "
        "показу керованого екрана помилки (аналогічного ErrorContent, який уже використовується в "
        "ChatScreen та JournalScreen для подібних сценаріїв). Це – дефект типу «недостатня обробка "
        "винятків» (inadequate exception handling) на межі з хмарним сервісом, а не логічна помилка "
        "бізнес-правил: авторизація користувача (Firebase Authentication) відпрацьовує без помилок, "
        "проблема локалізована виключно в шарі доступу до Firestore.")
    body_paragraph(doc,
        "Рекомендація щодо усунення дефекту складається з двох незалежних заходів: (1) на рівні "
        "інфраструктури – перевірити та за потреби скоригувати правила безпеки Firestore для "
        "використаного проєкту, дозволивши автентифікованому користувачеві читання й запис виключно у "
        "власному піддереві users/{request.auth.uid}/**; (2) на рівні коду – застосувати оператор "
        "Flow.catch{} до потоків, що читають дані Firestore в усіх ScreenModel-класах (за зразком уже "
        "реалізованої обробки помилок у ChatScreenModel.sendMessage), аби будь-яка помилка хмарного "
        "сервісу транслювалася в керований стан error замість аварійного завершення процесу. Другий "
        "захід є системним покращенням стійкості застосунку незалежно від першопричини конкретного "
        "збою і підвищує показник надійності програмного забезпечення (РН 11 освітньої програми – "
        "забезпечення якості на всіх стадіях життєвого циклу програмного забезпечення).")
    body_paragraph(doc,
        "Перший захід із наведеної рекомендації було оперативно реалізовано в рамках цього ж "
        "дослідження: правила безпеки Firestore та Firebase Storage для використаного проєкту "
        "скориговано так, щоб автентифікований користувач отримував доступ на читання й запис "
        "виключно у власному піддереві users/{request.auth.uid}/**. Після внесення змін виконано "
        "повторний запуск застосунку (без перезбирання APK, оскільки зміна стосується виключно "
        "серверної конфігурації Firebase, а не клієнтського коду): головний екран завантажився без "
        "винятків, підписка на колекцію moods відпрацювала штатно, а фіксація настрою користувачем "
        "коректно відобразила запис і розрахувала серію («1 day streak», рисунок 2.9). Таким чином, "
        "цикл «виявлення дефекту → аналіз першопричини → усунення на рівні інфраструктури → "
        "підтвердження повторним тестуванням» пройдено повністю, а другий захід рекомендації (обробка "
        "помилок Flow.catch{} на рівні коду) залишається доцільним резервним покращенням стійкості "
        "застосунку до аналогічних збоїв у майбутньому, зокрема при тимчасовій недоступності мережі.")
    body_paragraph(doc,
        "Після усунення дефекту функціональне тестування було розширено на решту основних сценаріїв "
        "використання застосунку – трекінг настрою, щоденник, AI-асистент, техніки саморегуляції та "
        "профіль користувача. Усі перелічені екрани відкриваються та відображають дані без помилок "
        "виконання; водночас, як зазначено в підрозділі 2.2, під час цього тестування виявлено "
        "додаткову неточність – вправа «Box Breathing» фактично відтворює часові інтервали вправи "
        "«4-7-8» через відсутність параметризації таймера. Підсумкову матрицю функціонального "
        "тестування наведено в таблиці 3.3.")
    simple_table(doc, ["Сценарій", "Очікуваний результат", "Фактичний результат", "Статус"], [
        ["Проходження онбордингу (3 екрани)", "Послідовний перехід між слайдами", "Відповідає очікуваному",
         "Пройдено"],
        ["Реєстрація нового користувача", "Обліковий запис створено, перехід далі", "Обліковий запис "
         "створено у Firebase Auth", "Пройдено"],
        ["Відображення екрана входу", "Форма email/пароль + Google Sign-In", "Відповідає очікуваному",
         "Пройдено"],
        ["Завантаження головного екрана після реєстрації (до виправлення правил Firestore)",
         "Показ статистики користувача", "Аварійне завершення (PERMISSION_DENIED)", "Не пройдено"],
        ["Завантаження головного екрана (після виправлення правил)", "Показ статистики користувача",
         "Відповідає очікуваному", "Пройдено"],
        ["Фіксація настрою та розрахунок серії (streak)", "Запис збережено, серія = 1", "Відповідає "
         "очікуваному", "Пройдено"],
        ["Екран Insights (тижнева діаграма, статистика)", "Показ діаграми та кількості записів",
         "Відповідає очікуваному; текст AI-інсайту відсутній без GEMINI_API_KEY", "Пройдено частково"],
        ["Перелік технік саморегуляції (Tools)", "5 карток вправ зі своєю тривалістю", "Відповідає "
         "очікуваному", "Пройдено"],
        ["Інтерактивна вправа «4-7-8 Breathing»", "Анімований таймер 4/7/8 с", "Відповідає очікуваному",
         "Пройдено"],
        ["Інтерактивна вправа «Box Breathing»", "Таймер box-дихання 4/4/4/4 с", "Відтворює цикл 4/7/8 с "
         "(не параметризовано)", "Не пройдено"],
        ["Створення запису щоденника (форма)", "Форма з полями Title/Content", "Відповідає очікуваному",
         "Пройдено"],
        ["Відкриття екрана AI-асистента", "Стрічка повідомлень із привітанням", "Відповідає очікуваному",
         "Пройдено"],
        ["Екран профілю (статистика, вихід)", "Кількість записів, email, кнопка Sign Out", "Відповідає "
         "очікуваному", "Пройдено"],
        ["Холодний старт застосунку", "Стабільний час запуску", "Медіана 3752 мс (5 запусків)", "Пройдено"],
    ], caption="Матриця результатів функціонального тестування", number="3.3")


chapter3()

# ============================================================================
# ВИСНОВКИ
# ============================================================================

def conclusions():
    heading_plain(doc, "ВИСНОВКИ")
    body_paragraph(doc,
        "У результаті виконання кваліфікаційної роботи магістра розроблено та досліджено "
        "крос-платформний мобільний застосунок психологічної самопідтримки «MindHelper», що поєднує "
        "щоденний трекінг настрою, текстовий щоденник, дихальні вправи та контекстно-залежного "
        "AI-асистента на основі генеративної мовної моделі Gemini.")
    body_paragraph(doc,
        "Проведено аналіз предметної області цифрової психологічної підтримки та існуючих рішень "
        "(Woebot, Wysa), який виявив прогалину – відсутність у поширених рішеннях поєднання "
        "структурованого трекінгу емоційного стану з вільним контекстно-залежним діалогом на основі "
        "сучасних генеративних мовних моделей у межах єдиного крос-платформного застосунку.")
    body_paragraph(doc,
        "Обґрунтовано вибір технологічного стеку – Kotlin Multiplatform та Compose Multiplatform для "
        "спільної реалізації бізнес-логіки й інтерфейсу для Android та iOS, Firebase для автентифікації "
        "та зберігання даних, Gemini API для генеративного асистента, Voyager та Koin для навігації й "
        "впровадження залежностей. Показано, що обраний стек дозволяє зберегти ідіоматичний Kotlin-код "
        "Android-частини практично без змін, додавши iOS-таргет через механізм expect/actual.")
    body_paragraph(doc,
        "Спроєктовано мультимодульну архітектуру застосунку на основі патерну MVI з чітким поділом на "
        "domain, data та шість feature-модулів ui; реалізовано схему колекцій Firestore users/{uid}/** "
        "для ізоляції даних користувачів. Загальний обсяг реалізованого коду становить 113 файлів "
        "Kotlin (близько 5,8 тис. рядків) у дев'яти Gradle-модулях.")
    body_paragraph(doc,
        "Розроблено та реалізовано алгоритм формування контекстно-залежного системного промпту для "
        "Gemini API на основі короткострокової історії записів настрою користувача, що є науковою "
        "новизною роботи: генеративна модель отримує емпатійно релевантний контекст без додаткового "
        "дообучення. Реалізовано модулі автентифікації (email/пароль, Google Sign-In), щоденного "
        "трекінгу настрою з розрахунком серії послідовних днів, текстового щоденника, п'яти технік "
        "саморегуляції (з повноцінною інтерактивною реалізацією для дихальних вправ) та профілю "
        "користувача із завантаженням і клієнтським стисканням фото.")
    body_paragraph(doc,
        "Проведено експериментальне дослідження реалізованого застосунку на Android-емуляторі: "
        "виміряно час холодного старту (медіана 3752 мс за п'ятьма запусками) та обсяг використовуваної "
        "оперативної пам'яті (PSS близько 122 МБ), а також виконано функціональне тестування основних "
        "сценаріїв користувача. У процесі тестування виявлено, проаналізовано й усунено реальний "
        "дефект – необроблений виняток PERMISSION_DENIED під час першого звернення головного екрана до "
        "Firestore: причину локалізовано на межі шару data та інфраструктури Firebase, скориговано "
        "правила безпеки Firestore і Storage, а повторне тестування підтвердило коректну роботу "
        "головного екрана та всіх подальших сценаріїв. Додатково виявлено й задокументовано менш "
        "критичну технічну неточність – відсутність параметризації таймера дихальних вправ, через яку "
        "вправа «Box Breathing» відтворює часові інтервали вправи «4-7-8». Обидва випадки демонструють "
        "практичну цінність ручного функціонального тестування на реальному пристрої на додаток до "
        "статичної перевірки компільованості коду.")
    body_paragraph(doc,
        "Практичне значення роботи полягає у створенні працездатного крос-платформного застосунку з "
        "перевіреною коректною роботою основних сценаріїв та документованої архітектури, придатної для "
        "подальшого розширення функціоналу – зокрема, параметризації таймера технік саморегуляції, "
        "реалізації iOS-інтеграції Gemini API (наразі відсутньої), додавання нагадувань та аналітики "
        "довгострокових трендів емоційного стану користувача.")
    body_paragraph(doc,
        "Таким чином, усі завдання, поставлені у вступі до кваліфікаційної роботи магістра, виконано: "
        "проведено аналіз предметної області, обґрунтовано вибір технологій, спроєктовано та "
        "реалізовано архітектуру застосунку з ключовим алгоритмом контекстно-залежного промпту, "
        "реалізовано основні функціональні модулі та проведено експериментальне дослідження "
        "продуктивності й функціональної коректності отриманого результату.")


conclusions()

# ============================================================================
# СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ
# ============================================================================

def references():
    heading_plain(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ")
    refs = [
        "Mental disorders. World Health Organization. URL: "
        "https://www.who.int/news-room/fact-sheets/detail/mental-disorders (дата звернення: 30.09.2026).",
        "Mental Health Apps Market Size, Share & Growth Report. GMI Research. URL: "
        "https://www.gminsights.com/industry-analysis/mental-health-apps-market "
        "(дата звернення: 30.09.2026).",
        "Effectiveness of a Web-based and Mobile Therapy Chatbot on Anxiety and Depressive Symptoms in "
        "Subclinical Young Adults: Randomized Controlled Trial. PMC. URL: "
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC10993129/ (дата звернення: 30.09.2026).",
        "Mental Health AI Chatbots: Clinical Evidence for Woebot & Wysa. URL: "
        "https://www.buildmvpfast.com/blog/mental-health-ai-chatbots-woebot-wysa-therapeutic-"
        "effectiveness-2026 (дата звернення: 30.09.2026).",
        "Kotlin Multiplatform quickstart. JetBrains. URL: "
        "https://kotlinlang.org/docs/multiplatform/quickstart.html (дата звернення: 30.09.2026).",
        "Compose Multiplatform. JetBrains. URL: https://kotlinlang.org/compose-multiplatform/ "
        "(дата звернення: 30.09.2026).",
        "Gemini API reference. Google AI for Developers. URL: https://ai.google.dev/api "
        "(дата звернення: 30.09.2026).",
        "Firebase Documentation. Google. URL: https://firebase.google.com/docs (дата звернення: "
        "30.09.2026).",
        "GitLive Firebase Kotlin SDK. GitHub. URL: https://github.com/GitLiveApp/firebase-kotlin-sdk "
        "(дата звернення: 30.09.2026).",
        "Voyager – a pragmatic navigation library for Compose Multiplatform. GitHub. URL: "
        "https://github.com/adrielcafe/voyager (дата звернення: 30.09.2026).",
        "What is Koin? Koin Documentation. URL: https://insert-koin.io/docs/intro/what-is-koin/ "
        "(дата звернення: 30.09.2026).",
        "Ktor Client documentation. JetBrains. URL: https://ktor.io/docs/client-create-new-application.html "
        "(дата звернення: 30.09.2026).",
        "Кваліфікаційна робота: методичні вказівки до оформлення кваліфікаційних робіт для здобувачів "
        "першого (бакалаврського) та другого (магістерського) рівнів вищої освіти всіх освітніх "
        "програм денної та заочної форм навчання / уклад. Н. В. Ковальчук, Ю. Г. Фесіна, "
        "І. Л. Заблоцька. Луцьк: ЛНТУ, 2023. 46 с.",
        "Методичні вказівки до виконання кваліфікаційної роботи магістра / уклад. Н. М. Ліщина, "
        "А. А. Ящук. Луцьк: ЛНТУ, 2026. 48 с.",
        "ДСТУ 3008:2015. Інформація та документація. Звіти у сфері науки і техніки. Структура та "
        "правила оформлювання. Київ: Держстандарт України, 2015.",
        "ДСТУ 8302:2015. Інформація та документація. Бібліографічне посилання. Загальні вимоги та "
        "правила складання. Київ: ДП «УкрНДНЦ», 2016.",
    ]
    for i, r in enumerate(refs, 1):
        p = new_paragraph(doc, "", first_line_indent=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        p.paragraph_format.left_indent = Cm(1.25)
        p.paragraph_format.first_line_indent = Cm(-1.25)
        add_run(p, f"{i}. {r}")


references()

# ============================================================================
# ДОДАТКИ
# ============================================================================

def appendices():
    doc.add_page_break()
    new_paragraph(doc, "ДОДАТКИ", align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False, bold=True,
                  size=Pt(16))
    doc.add_page_break()

    heading_plain(doc, "Додаток А\nЗаява про самостійне виконання роботи здобувачем", page_break_before=False)
    body_paragraph(doc, "(Заповнюється та підписується власноруч за зразком додатка Б методичних "
        "вказівок до виконання кваліфікаційної роботи магістра ЛНТУ, 2026.)")

    heading_plain(doc, "Додаток Б\nПовний текст лістингу GeminiService.kt")
    listing(doc, "Б.1", "Клієнт звернення до Gemini API з повторними спробами (GeminiService.kt)", [
        "class GeminiService(private val httpClient: HttpClient, private val apiKey: String) {",
        "",
        "    suspend fun sendMessage(history: List<ChatMessage>, systemPrompt: String): Result<String> =",
        "        runCatching {",
        "            val contents = buildList {",
        "                add(GeminiContent(role = \"user\", parts = listOf(GeminiPart(systemPrompt))))",
        "                add(GeminiContent(role = \"model\", parts = listOf(GeminiPart(",
        "                    \"Understood. I'm here to listen and support you.\"))))",
        "                addAll(history.map { msg ->",
        "                    GeminiContent(",
        "                        role = if (msg.isFromUser) \"user\" else \"model\",",
        "                        parts = listOf(GeminiPart(msg.content))",
        "                    )",
        "                })",
        "            }",
        "            callGemini(contents)",
        "        }",
        "",
        "    private suspend fun callGemini(contents: List<GeminiContent>): String {",
        "        var lastError: Throwable? = null",
        "        repeat(MAX_RETRIES + 1) { attempt ->",
        "            val response: GeminiResponse = httpClient.post(GEMINI_URL) {",
        "                parameter(\"key\", apiKey)",
        "                contentType(ContentType.Application.Json)",
        "                setBody(GeminiRequest(contents))",
        "            }.body()",
        "",
        "            val errorMessage = response.error?.message",
        "            if (errorMessage == null) {",
        "                return response.candidates?.firstOrNull()?.content?.parts",
        "                    ?.firstOrNull()?.text ?: error(\"Empty response from Gemini\")",
        "            }",
        "",
        "            val isTransient = TRANSIENT_MARKERS.any {",
        "                errorMessage.contains(it, ignoreCase = true)",
        "            }",
        "            lastError = RuntimeException(errorMessage)",
        "            if (!isTransient || attempt == MAX_RETRIES) throw lastError as Throwable",
        "            delay(500L * (attempt + 1))",
        "        }",
        "        throw lastError ?: error(\"Empty response from Gemini\")",
        "    }",
        "}",
    ])

    heading_plain(doc, "Додаток В\nПовний журнал аварійного завершення застосунку (logcat)")
    listing(doc, "В.1", "Повний стек виклику винятку PERMISSION_DENIED", [
        "09-30 23:11:50.560 10735 10735 E AndroidRuntime: FATAL EXCEPTION: main",
        "09-30 23:11:50.560 10735 10735 E AndroidRuntime:",
        "    com.google.firebase.firestore.FirebaseFirestoreException:",
        "    PERMISSION_DENIED: Missing or insufficient permissions.",
        "09-30 23:11:50.560 10735 10735 E AndroidRuntime:",
        "    at com.google.firebase.firestore.util.Util.exceptionFromStatus(Util.java:155)",
        "09-30 23:11:50.560 10735 10735 E AndroidRuntime:",
        "    Suppressed: kotlinx.coroutines.internal.DiagnosticCoroutineContextException:",
        "    [CoroutineName(com.morozione.psychologyhelper.feature.home.HomeScreen:",
        "    com.morozione.psychologyhelper.feature.home.HomeScreenModel:default:",
        "    ScreenModelCoroutineScope), StandaloneCoroutine{Cancelling}@7d92ac9,",
        "    Dispatchers.Main.immediate]",
        "09-30 23:11:50.560 10735 10735 E AndroidRuntime: Caused by: io.grpc.StatusException:",
        "    PERMISSION_DENIED: Missing or insufficient permissions.",
        "09-30 23:11:50.560 10735 10735 E AndroidRuntime:",
        "    at io.grpc.Status.asException(Status.java:541)",
        "09-30 23:11:50.560 10735 10735 E AndroidRuntime:",
        "    at com.google.firebase.firestore.util.Util.exceptionFromStatus(Util.java:153)",
    ])


appendices()
enable_update_fields_on_open(doc)

if __name__ == "__main__":
    doc.save(OUTPUT_PATH)
    print("Saved to", OUTPUT_PATH)
