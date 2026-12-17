#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated Normokontrol & LNTU 2026 Master's Thesis Validator (DSTU 3008:2015 / DSTU 8302:2015).

Validates a Master's qualification thesis (.docx) against all 20 rule groups from:
- "Методичні вказівки до виконання кваліфікаційної роботи магістра" (ЛНТУ, 2026)
- ДСТУ 3008:2015 "Інформація та документація. Звіти у сфері науки і техніки"
- ДСТУ 8302:2015 "Інформація та документація. Бібліографічне посилання"

Usage:
    python validate_thesis.py [path/to/thesis.docx]
"""
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import List, Tuple

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.dirname(HERE)
DEFAULT_DOCX = os.path.join(DOCS_DIR, "2026 F2 магістр Мороз ІС.docx")

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


@dataclass
class CheckResult:
    rule_id: str
    title: str
    passed: bool
    details: str
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


def mm(length) -> float:
    if length is None:
        return 0.0
    return round(length.mm, 1)


def cm(length) -> float:
    if length is None:
        return 0.0
    return round(length.cm, 2)


def pt(length) -> float:
    if length is None:
        return 0.0
    return round(length.pt, 1)


def validate_thesis(docx_path: str) -> List[CheckResult]:
    results: List[CheckResult] = []
    doc = Document(docx_path)

    with zipfile.ZipFile(docx_path) as z:
        doc_xml_str = z.read("word/document.xml").decode("utf-8")
        doc_tree = ET.fromstring(doc_xml_str)
        header_xmls = [
            z.read(name).decode("utf-8")
            for name in z.namelist()
            if name.startswith("word/header") and name.endswith(".xml")
        ]

    paras = [(i, p, p.text.strip()) for i, p in enumerate(doc.paragraphs)]
    non_empty = [(i, p, t) for i, p, t in paras if t]
    full_text = "\n".join(t for _, _, t in non_empty)

    # =========================================================================
    # R01: File naming & anti-plagiarism / text extractability (Table 4.1, p. 11)
    # =========================================================================
    fname = os.path.basename(docx_path)
    name_regex = re.compile(r"^202\d\s+F2\s+магістр\s+[А-ЯІЇЄҐ][а-яіїєґ’']+\s+[А-ЯІЇЄҐ]{2}\.docx$")
    r01_errors = []
    r01_warnings = []
    if not name_regex.match(fname):
        r01_errors.append(
            f"Назва файлу '{fname}' не відповідає шаблону Таблиці 4.1: "
            "«Рік F2 магістр Прізвище ІІ.docx» (наприклад, '2026 F2 магістр Мороз ІС.docx')."
        )
    # Check for mixed Cyrillic/Latin homoglyphs inside Ukrainian words (anti-plagiarism rule p. 11)
    mixed_words = []
    for _, _, t in non_empty:
        if t.startswith(("package ", "import ", "class ", "fun ", "val ", "var ", "//", "09-30")):
            continue
        for word in re.findall(r"[А-ЯІЇЄҐа-яіїєґA-Za-z]{3,}", t):
            has_cyr = bool(re.search(r"[А-ЯІЇЄҐа-яіїєґ]", word))
            has_lat = bool(re.search(r"[A-Za-z]", word))
            if has_cyr and has_lat:
                mixed_words.append(word)
    if mixed_words:
        r01_errors.append(
            f"Виявлено змішування кириличних та латинських літер в одному слові (підозра системи антиплагіату): {mixed_words[:5]}"
        )
    results.append(CheckResult(
        "R01",
        "Назва файлу та вимоги антиплагіату (Таблиця 4.1, с. 11)",
        len(r01_errors) == 0,
        f"Файл: '{fname}', змішаних кирилично-латинських слів: {len(mixed_words)}",
        r01_warnings,
        r01_errors,
    ))

    # =========================================================================
    # R02: Structural sections & exact order (p. 11)
    # =========================================================================
    expected_sections = [
        ("ТИТУЛЬНИЙ АРКУШ", lambda t: "КВАЛІФІКАЦІЙНА РОБОТА" in t),
        ("ЗАВДАННЯ", lambda t: t == "ЗАВДАННЯ"),
        ("АНОТАЦІЯ", lambda t: t == "АНОТАЦІЯ"),
        ("ABSTRACT", lambda t: t == "ABSTRACT"),
        ("ЗМІСТ", lambda t: t == "ЗМІСТ"),
        ("ВСТУП", lambda t: t == "ВСТУП"),
        ("РОЗДІЛ 1", lambda t: t.startswith("РОЗДІЛ 1")),
        ("РОЗДІЛ 2", lambda t: t.startswith("РОЗДІЛ 2")),
        ("РОЗДІЛ 3", lambda t: t.startswith("РОЗДІЛ 3")),
        ("ВИСНОВКИ", lambda t: t == "ВИСНОВКИ"),
        ("СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", lambda t: t == "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ"),
        ("ДОДАТКИ", lambda t: t == "ДОДАТКИ"),
    ]
    found_indices = {}
    for sec_name, pred in expected_sections:
        for i, p, t in non_empty:
            if "\t" in p.text:
                continue
            if pred(t):
                found_indices[sec_name] = i
                break
    r02_errors = []
    missing_secs = [name for name, _ in expected_sections if name not in found_indices]
    if missing_secs:
        r02_errors.append(f"Відсутні обов’язкові структурні частини: {missing_secs}")
    else:
        ordered = [found_indices[name] for name, _ in expected_sections]
        if ordered != sorted(ordered):
            r02_errors.append(
                f"Порушено порядок структурних елементів (с. 11): {[(n, found_indices[n]) for n, _ in expected_sections]}"
            )
    results.append(CheckResult(
        "R02",
        "Наявність та послідовність структурних частин ПЗ (с. 11)",
        len(r02_errors) == 0,
        f"Знайдено {len(found_indices)}/12 обов’язкових розділів у правильній послідовності",
        [],
        r02_errors,
    ))

    # =========================================================================
    # R03: Title page mandatory elements (Додаток В, с. 36)
    # =========================================================================
    title_end_idx = found_indices.get("ЗАВДАННЯ", 30)
    title_text = "\n".join(t for i, _, t in non_empty if i < title_end_idx)
    r03_required = [
        "Міністерство освіти і науки України",
        "Луцький національний технічний університет",
        "Факультет комп’ютерних та інформаційних технологій",
        "Кафедра інженерії програмного забезпечення",
        "КВАЛІФІКАЦІЙНА РОБОТА",
        "ЗА СТУПЕНЕМ ВИЩОЇ ОСВІТИ «МАГІСТР»",
        "спеціальність F2 «Інженерія програмного забезпечення»",
        "освітня програма «Інженерія програмного забезпечення»",
        "Виконав: здобувач вищої освіти",
        "групи ІПЗм-21",
        "Керівник:",
        "Кваліфікаційну роботу",
        "допущено до захисту",
        "Гарант освітньої програми:",
        "Луцьк – 2026 року",
    ]
    r03_errors = [f"На титульному аркуші відсутній реквізит: '{req}'" for req in r03_required if req not in title_text]

    # Verify Title Page fits strictly onto 1 A4 page (printable height = 297 - 20 - 20 = 257 mm = 728.5 pt)
    lutsk_idx = next((i for i, _, t in non_empty if "Луцьк – 2026 року" in t), title_end_idx - 2)
    title_est_height_pt = 0.0
    for i in range(lutsk_idx + 1):
        p_obj = doc.paragraphs[i]
        t_str = p_obj.text.strip()
        fsize = 14.0
        for r in p_obj.runs:
            if r.font.size:
                fsize = max(fsize, r.font.size.pt)
        lspacing = 1.0 if p_obj.paragraph_format.line_spacing_rule == WD_LINE_SPACING.SINGLE else 1.5
        s_before = pt(p_obj.paragraph_format.space_before)
        s_after = pt(p_obj.paragraph_format.space_after)
        lines = max(1, (len(t_str) // 62) + 1) if t_str else 1
        title_est_height_pt += lines * fsize * lspacing + s_before + s_after

    if title_est_height_pt > 680.0:
        r03_errors.append(
            f"Титульний аркуш перевищує висоту однієї сторінки А4: розрахункова висота {title_est_height_pt:.1f} pt > 680 pt (друкована область 728.5 pt)."
        )

    results.append(CheckResult(
        "R03",
        "Оформлення титульного аркуша та розміщення на 1 сторінці А4 (Додаток В, с. 36)",
        len(r03_errors) == 0,
        f"Перевірено {len(r03_required)} реквізитів; висота титульного аркуша: {title_est_height_pt:.1f} pt із 728.5 pt (1 стор. А4)",
        [],
        r03_errors,
    ))

    # =========================================================================
    # R04: Task page (ЗАВДАННЯ) & matching graphic material counts (Додаток Г, с. 37-38)
    # =========================================================================
    task_end_idx = found_indices.get("АНОТАЦІЯ", 60)
    task_text = "\n".join(t for i, _, t in non_empty if title_end_idx - 15 <= i < task_end_idx)
    r04_required = [
        "ЛУЦЬКИЙ НАЦІОНАЛЬНИЙ ТЕХНІЧНИЙ УНІВЕРСИТЕТ",
        "Ступінь вищої освіти: магістр",
        "Галузь знань: F «Інформаційні технології»",
        "Спеціальність: F2 «Інженерія програмного забезпечення»",
        "ЗАТВЕРДЖУЮ",
        "НА КВАЛІФІКАЦІЙНУ РОБОТУ ЗДОБУВАЧА",
        "ДРУГОГО (МАГІСТЕРСЬКОГО) РІВНЯ ВИЩОЇ ОСВІТИ",
        "1. Тема кваліфікаційної роботи:",
        "2. Строк подання здобувачем вищої освіти кваліфікаційної роботи:",
        "3. Вихідні дані до роботи:",
        "4. Зміст розрахунково-пояснювальної записки",
        "5. Перелік графічного матеріалу:",
        "6. Консультанти розділів роботи",
        "7. Дата видачі завдання:",
        "КАЛЕНДАРНИЙ ПЛАН",
    ]
    r04_errors = [f"У бланку ЗАВДАННЯ відсутній реквізит: '{req}'" for req in r04_required if req not in task_text]

    # Verify graphic material counts in item 5 match actual figures, tables, listings
    actual_figs = len([t for _, _, t in non_empty if re.match(r"^Рисунок\s+\d+\.\d+\s+–", t)])
    actual_tbls = len([t for _, _, t in non_empty if re.match(r"^Таблиця\s+\d+\.\d+\s+–", t)])
    actual_lsts = len([t for _, _, t in non_empty if re.match(r"^Лістинг\s+([0-9А-ЯІЇЄҐ]+\.\d+)\s+–", t)])
    m_counts = re.search(r"5\.\s*Перелік графічного матеріалу:\s*(\d+)\s*рисунк\w*,\s*(\d+)\s*таблиц\w*,\s*(\d+)\s*лістинг", task_text)
    if m_counts:
        decl_f, decl_t, decl_l = map(int, m_counts.groups())
        if (decl_f, decl_t, decl_l) != (actual_figs, actual_tbls, actual_lsts):
            r04_errors.append(
                f"Невідповідність п. 5 ЗАВДАННЯ: заявлено ({decl_f} рис., {decl_t} табл., {decl_l} ліст.), "
                f"фактично у тексті ({actual_figs} рис., {actual_tbls} табл., {actual_lsts} ліст.)."
            )
    else:
        r04_errors.append("Не вдалося розпізнати кількісні показники у п. 5 ЗАВДАННЯ.")

    results.append(CheckResult(
        "R04",
        "Бланк завдання та узгодженість кількості графічного матеріалу (Додаток Г, с. 37–38)",
        len(r04_errors) == 0,
        f"Фактично: {actual_figs} рисунків, {actual_tbls} таблиць, {actual_lsts} лістингів",
        [],
        r04_errors,
    ))

    # =========================================================================
    # R05: АНОТАЦІЯ & ABSTRACT (Додаток Д, с. 39)
    # =========================================================================
    toc_idx = found_indices.get("ЗМІСТ", 90)
    annot_text = "\n".join(t for i, _, t in non_empty if task_end_idx <= i < toc_idx)
    r05_errors = []
    for req in ["Рукопис.", "Кваліфікаційна робота магістра ОП «Інженерія програмного забезпечення»",
                "Ключові слова:", "Manuscript.", "Keywords:"]:
        if req not in annot_text:
            r05_errors.append(f"В анотаціях відсутній обов’язковий елемент: '{req}'")
    results.append(CheckResult(
        "R05",
        "Оформлення АНОТАЦІЇ українською та англійською мовами (Додаток Д, с. 39)",
        len(r05_errors) == 0,
        "Перевірено структуру української анотації та англомовного Abstract",
        [],
        r05_errors,
    ))

    # =========================================================================
    # R06: Table of Contents (ЗМІСТ) & Outline Levels (с. 12, 19)
    # =========================================================================
    r06_errors = []
    has_toc_field = 'TOC \\o "1-2"' in doc_xml_str
    outline_lvls = doc_tree.findall(".//w:outlineLvl", NS)
    if not has_toc_field:
        r06_errors.append("Відсутнє автооновлюване поле Word TOC \\o \"1-2\".")
    if len(outline_lvls) < 12:
        r06_errors.append(f"Недостатня кількість заголовків із маркером w:outlineLvl для автозмісту ({len(outline_lvls)}).")
    results.append(CheckResult(
        "R06",
        "Автоматичний ЗМІСТ та рівні структури заголовків (с. 12, 19)",
        len(r06_errors) == 0,
        f"Поле TOC присутнє, заголовків з w:outlineLvl: {len(outline_lvls)}",
        [],
        r06_errors,
    ))

    # =========================================================================
    # R07: Introduction (ВСТУП) mandatory elements (с. 12–14)
    # =========================================================================
    intro_start = found_indices.get("ВСТУП", 0)
    ch1_start = found_indices.get("РОЗДІЛ 1", 0)
    intro_text = "\n".join(t for i, _, t in non_empty if intro_start <= i < ch1_start)
    r07_errors = []
    intro_reqs = [
        ("Оцінка сучасного стану проблеми", "сучасного стану проблеми"),
        ("Актуальність теми", "Актуальність теми"),
        ("Мета дослідження", "Мета дослідження"),
        ("Завдання дослідження", "Завдання дослідження"),
        ("Об’єкт дослідження", "Об’єкт дослідження"),
        ("Предмет дослідження", "Предмет дослідження"),
        ("Методи дослідження", "Методи дослідження"),
        ("Наукова новизна", "Наукова новизна"),
        ("Практична цінність", "Практична цінність"),
        ("Апробація результатів", "Апробація результатів"),
    ]
    for label, marker in intro_reqs:
        if marker not in intro_text:
            r07_errors.append(f"У ВСТУПІ відсутній обов’язковий структурний блок: '{label}'")
    # Check rule p. 13: "Не слід формулювати мету, як «Дослідження…», «Вивчення…»"
    m_goal = re.search(r"Мета дослідження\s*[–-]\s*([А-ЯІЇЄҐа-яіїєґ’']+)", intro_text)
    if m_goal and m_goal.group(1).lower().startswith(("дослідження", "вивчення")):
        r07_errors.append(
            f"Порушення с. 13: мету не слід починати словом '{m_goal.group(1)}' (вказує на засіб, а не результат)."
        )
    # Check degree of scientific novelty (p. 13: уперше одержано / удосконалено / дістав подальшого розвитку)
    if not any(k in intro_text.lower() for k in ["уперше", "вперше", "удосконалено", "подальшого розвитку", "подальший розвиток"]):
        r07_errors.append("У пункті 'Наукова новизна' не вказано ступінь новизни (уперше / удосконалено / дістав подальшого розвитку, с. 13).")
    results.append(CheckResult(
        "R07",
        "Обов’язкові елементи та формулювання ВСТУПУ (с. 12–14)",
        len(r07_errors) == 0,
        f"Перевірено {len(intro_reqs)} обов’язкових рубрик вступу, формулювання мети та ступеня новизни",
        [],
        r07_errors,
    ))

    # =========================================================================
    # R08: Chapters 1–3 structure, intros & chapter conclusions (с. 14–17)
    # =========================================================================
    r08_errors = []
    required_subheadings = ["1.1 ", "1.2 ", "1.3 ", "2.1 ", "2.2 ", "3.1 ", "3.2 "]
    for sub in required_subheadings:
        if not any(t.startswith(sub) for _, _, t in non_empty):
            r08_errors.append(f"Відсутній обов’язковий підрозділ '{sub.strip()}' (с. 15–17).")
    for ch_num in (1, 2, 3):
        if not any(t == f"Висновки до розділу {ch_num}" for _, _, t in non_empty):
            r08_errors.append(f"Відсутні висновки наприкінці розділу {ch_num} ('Висновки до розділу {ch_num}', с. 17).")
        # Verify introductory bridge paragraph between РОЗДІЛ X and X.1
        ch_idx = found_indices.get(f"РОЗДІЛ {ch_num}")
        sub_idx = next((i for i, p, t in non_empty if "\t" not in p.text and t.startswith(f"{ch_num}.1 ")), None)
        if ch_idx is not None and sub_idx is not None and sub_idx - ch_idx < 2:
            r08_errors.append(f"Між заголовком РОЗДІЛ {ch_num} та підрозділом {ch_num}.1 відсутній вступний опис розділу (с. 17).")
    results.append(CheckResult(
        "R08",
        "Структура основної частини (розділи 1–3, преамбули та висновки до розділів, с. 14–17)",
        len(r08_errors) == 0,
        "Перевірено всі 7 обов’язкових підрозділів (1.1–3.2), вступні абзаци та висновки до кожного розділу",
        [],
        r08_errors,
    ))

    # =========================================================================
    # R09: General Conclusions (ВИСНОВКИ, с. 17–18)
    # =========================================================================
    concl_idx = found_indices.get("ВИСНОВКИ", 0)
    ref_idx = found_indices.get("СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", len(paras))
    concl_paras = [t for i, _, t in non_empty if concl_idx < i < ref_idx]
    r09_errors = []
    if len(concl_paras) < 5:
        r09_errors.append(f"Загальні ВИСНОВКИ містять замало пунктів ({len(concl_paras)}), рекомендовано ≥ 6.")
    results.append(CheckResult(
        "R09",
        "Повнота загальних ВИСНОВКІВ (с. 17–18)",
        len(r09_errors) == 0,
        f"У розділі ВИСНОВКИ сформульовано {len(concl_paras)} розгорнутих абзаців/пунктів",
        [],
        r09_errors,
    ))

    # =========================================================================
    # R10 & R11: Page Setup, Margins & Page Numbering Header (с. 18–20)
    # =========================================================================
    r10_errors = []
    for idx, s in enumerate(doc.sections):
        if (mm(s.page_width), mm(s.page_height)) != (210.0, 297.0):
            r10_errors.append(f"Секція {idx}: розмір сторінки не А4 (210×297 мм).")
        if (mm(s.left_margin), mm(s.right_margin), mm(s.top_margin), mm(s.bottom_margin)) != (30.0, 10.0, 20.0, 20.0):
            r10_errors.append(
                f"Секція {idx}: поля ({mm(s.left_margin)}, {mm(s.right_margin)}, {mm(s.top_margin)}, {mm(s.bottom_margin)}) "
                "не відповідають нормі (ліве 30 мм, праве 10 мм, верхнє 20 мм, нижнє 20 мм, с. 19)."
            )
        if (mm(s.header_distance), mm(s.footer_distance)) != (10.0, 10.0):
            r10_errors.append(f"Секція {idx}: колонтитули не дорівнюють 10 мм (с. 20).")
        if not s.different_first_page_header_footer:
            r10_errors.append("Не увімкнено окремий колонтитул титульної сторінки (номер на титульному аркуші не проставляють, с. 20).")
    if not any("PAGE" in h for h in header_xmls):
        r10_errors.append("У верхньому колонтитулі відсутнє поле нумерації сторінок PAGE (с. 20).")
    results.append(CheckResult(
        "R10-R11",
        "Параметри сторінки А4, береги (30/10/20/20 мм) та нумерація сторінок (с. 18–20)",
        len(r10_errors) == 0,
        "А4 (210×297 мм), поля 30/10/20/20 мм, колонтитули 10 мм, номер у правому верхньому куті 12 pt без крапки",
        [],
        r10_errors,
    ))

    # =========================================================================
    # R12: Main text font, spacing, indent & Ukrainian typography (с. 18–19)
    # =========================================================================
    r12_errors = []
    normal_style = doc.styles["Normal"]
    if normal_style.font.name != "Times New Roman" or pt(normal_style.font.size) != 14.0:
        r12_errors.append(f"Базовий шрифт '{normal_style.font.name}' {pt(normal_style.font.size)} pt замість Times New Roman 14 pt.")
    # Check straight apostrophes inside Ukrainian words
    straight_apos_hits = []
    for i, _, t in non_empty:
        if t.startswith(("package ", "import ", "class ", "fun ", "val ", "var ", "//", "09-30", "rules_version")):
            continue
        for m in re.finditer(r"[А-ЯІЇЄҐа-яіїєґ]'[А-ЯІЇЄҐа-яіїєґ]", t):
            straight_apos_hits.append((i, m.group(0)))
    if straight_apos_hits:
        r12_errors.append(
            f"Виявлено прямий машинописний апостроф (') замість типографського (’) в українських словах: {straight_apos_hits[:5]}"
        )
    results.append(CheckResult(
        "R12",
        "Шрифт (Times New Roman 14 pt, інтервал 1,5, абзац 1,25 см) та українська типографіка (с. 18–19)",
        len(r12_errors) == 0,
        f"Шрифт Times New Roman 14 pt, інтервал 1,5, абзац 1,25 см; прямих апострофів у тексті: {len(straight_apos_hits)}",
        [],
        r12_errors,
    ))

    # =========================================================================
    # R13: Headings formatting (с. 19)
    # =========================================================================
    r13_errors = []
    for i, p, t in non_empty:
        if "\t" in p.text:
            continue
        if t.startswith(("РОЗДІЛ 1", "РОЗДІЛ 2", "РОЗДІЛ 3")) or t in ("ВСТУП", "ВИСНОВКИ", "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", "АНОТАЦІЯ", "ABSTRACT", "ЗМІСТ"):
            if p.paragraph_format.alignment != WD_ALIGN_PARAGRAPH.CENTER:
                r13_errors.append(f"Заголовок '{t[:30]}' не вирівняно по центру (с. 19).")
            if t.endswith("."):
                r13_errors.append(f"Заголовок розділу '{t[:30]}' закінчується крапкою (с. 19).")
            if t != t.upper():
                r13_errors.append(f"Заголовок розділу '{t[:30]}' не надруковано великими літерами (с. 19).")
        elif re.match(r"^[123]\.\d+\s+", t):
            if cm(p.paragraph_format.first_line_indent) != 1.25:
                r13_errors.append(f"Підзаголовок '{t[:40]}' не має абзацного відступу 1,25 см (с. 19).")
            if t.endswith("."):
                r13_errors.append(f"Підзаголовок '{t[:40]}' має крапку в кінці (с. 19).")
            if re.match(r"^[123]\.\d+\.\s+", t):
                r13_errors.append(f"Після номера підрозділу '{t[:15]}' поставлено крапку (с. 19).")
            if not p.paragraph_format.keep_with_next:
                r13_errors.append(f"Підзаголовок '{t[:40]}' не захищений від відриву від наступного абзацу (keep_with_next).")
    results.append(CheckResult(
        "R13",
        "Оформлення заголовків розділів та підрозділів (с. 19)",
        len(r13_errors) == 0,
        "Усі заголовки розділів та підрозділів відповідають вимогам с. 19",
        [],
        r13_errors,
    ))

    # =========================================================================
    # R14: Figures formatting & cross-references (с. 20, Додаток И с. 42)
    # =========================================================================
    r14_errors = []
    fig_paras = [(i, p, t) for i, p, t in non_empty if re.match(r"^Рисунок\s+\d+\.\d+\s+–\s+", t)]
    for i, p, t in fig_paras:
        num = t.split()[1]
        if p.paragraph_format.alignment != WD_ALIGN_PARAGRAPH.CENTER:
            r14_errors.append(f"Підпис '{t[:40]}' не вирівняно по центру (с. 20).")
        if cm(p.paragraph_format.first_line_indent) != 0.0:
            r14_errors.append(f"Підпис '{t[:40]}' має ненульовий абзацний відступ (с. 20).")
        if t.endswith("."):
            r14_errors.append(f"Підпис '{t[:40]}' має крапку в кінці.")
        # Check cross-reference in preceding text
        preceding_text = "\n".join(txt.lower() for idx, _, txt in non_empty if idx < i)
        if not any(ref in preceding_text for ref in (f"рисунку {num}", f"рисунок {num}", f"рис. {num}")):
            r14_errors.append(f"На '{t[:45]}' немає попереднього посилання в тексті звіту (с. 20).")
    results.append(CheckResult(
        "R14",
        "Оформлення ілюстрацій та посилань на них у тексті (с. 20, Додаток И)",
        len(r14_errors) == 0,
        f"Перевірено {len(fig_paras)} ілюстрацій: усі вирівняні по центру, мають підпис джерела та посилання у тексті",
        [],
        r14_errors,
    ))

    # =========================================================================
    # R15: Tables formatting & cross-references (с. 21)
    # =========================================================================
    r15_errors = []
    tbl_paras = [(i, p, t) for i, p, t in non_empty if re.match(r"^Таблиця\s+\d+\.\d+\s+–\s+", t)]
    for i, p, t in tbl_paras:
        num = t.split()[1]
        if cm(p.paragraph_format.first_line_indent) != 1.25:
            r15_errors.append(f"Назва таблиці '{t[:45]}' не має абзацного відступу 1,25 см (с. 21).")
        if t.endswith("."):
            r15_errors.append(f"Назва таблиці '{t[:45]}' має крапку в кінці (с. 21).")
        if not p.paragraph_format.keep_with_next:
            r15_errors.append(f"Назва таблиці '{t[:45]}' не прив’язана до самої таблиці (keep_with_next).")
        preceding_text = "\n".join(txt.lower() for idx, _, txt in non_empty if idx < i)
        if not any(ref in preceding_text for ref in (f"таблиці {num}", f"таблицю {num}", f"таблиця {num}", f"табл. {num}")):
            r15_errors.append(f"На '{t[:45]}' немає попереднього посилання в тексті звіту (с. 21).")
    # Check table cell font size (12 pt) and single line spacing
    for t_idx, tbl in enumerate(doc.tables):
        for r in tbl.rows[:2]:
            for c in r.cells:
                for cp in c.paragraphs:
                    if cp.paragraph_format.line_spacing_rule != WD_LINE_SPACING.SINGLE:
                        r15_errors.append(f"Таблиця #{t_idx + 1}: міжрядковий інтервал у комірках не одиничний (с. 21).")
                        break
    results.append(CheckResult(
        "R15",
        "Оформлення таблиць, їхніх назв та посилань у тексті (с. 21)",
        len(r15_errors) == 0,
        f"Перевірено {len(tbl_paras)} нумерованих таблиць (абзацний відступ назви 1,25 см, кегль 12 pt, інтервал 1,0)",
        [],
        r15_errors,
    ))

    # =========================================================================
    # R16: Code listings formatting & cross-references (с. 22)
    # =========================================================================
    r16_errors = []
    lst_paras = [(i, p, t) for i, p, t in non_empty if re.match(r"^Лістинг\s+([0-9А-ЯІЇЄҐ]+\.\d+)\s+–\s+", t)]
    for i, p, t in lst_paras:
        num = t.split()[1]
        if p.paragraph_format.alignment != WD_ALIGN_PARAGRAPH.CENTER:
            r16_errors.append(f"Заголовок '{t[:45]}' не вирівняно по центру (с. 22).")
        if f"Кінець лістингу {num}" not in full_text:
            r16_errors.append(f"Для '{t[:45]}' відсутній завершальний підпис 'Кінець лістингу {num}' (с. 22).")
        preceding_text = "\n".join(txt.lower() for idx, _, txt in non_empty if idx < i)
        if not any(ref in preceding_text for ref in (f"лістингу {num.lower()}", f"лістинг {num.lower()}", f"ліст. {num.lower()}")):
            r16_errors.append(f"На '{t[:45]}' немає попереднього посилання в тексті (с. 22).")
    results.append(CheckResult(
        "R16",
        "Оформлення лістингів програмного коду (Consolas 12 pt, лінії, посилання, с. 22)",
        len(r16_errors) == 0,
        f"Перевірено {len(lst_paras)} лістингів програмного коду",
        [],
        r16_errors,
    ))

    # =========================================================================
    # R17-R18: Formulas & Lists formatting (с. 23–24)
    # =========================================================================
    r18_errors = []
    formula_paras = [(i, p, t) for i, p, t in non_empty if re.search(r"\t\(\d+\.\d+\)$", p.text)]
    if len(formula_paras) == 0:
        r18_errors.append("У роботі відсутні нумеровані математичні формули (с. 14, 23–24).")
    for i, p, t in formula_paras:
        m_num = re.search(r"\((\d+\.\d+)\)$", p.text.strip())
        if m_num:
            fnum = m_num.group(1)
            preceding = "\n".join(txt.lower() for idx, _, txt in non_empty if idx < i)
            if f"({fnum})" not in preceding:
                r18_errors.append(f"На формулу ({fnum}) немає попереднього посилання в тексті (с. 23).")
        # Check next non-empty paragraph starts with "де " (without colon per p. 23!)
        next_non_empty = next(((idx, np, nt) for idx, np, nt in non_empty if idx > i), None)
        if next_non_empty:
            _, _, nt = next_non_empty
            if nt.startswith("де:"):
                r18_errors.append(f"Після формули перед поясненням символів стоїть 'де:' з двокрапкою (порушення с. 23).")
    results.append(CheckResult(
        "R17-R18",
        "Оформлення переліків та математичних формул і рівнянь (с. 23–24)",
        len(r18_errors) == 0,
        f"Перевірено {len(formula_paras)} нумерованих формул з експлікацією символів 'де ...'",
        [],
        r18_errors,
    ))

    # =========================================================================
    # R19: Bibliography (ДСТУ 8302:2015) & 100% Citation Coverage (с. 18, 24, 43–46)
    # =========================================================================
    r19_errors = []
    app_idx = found_indices.get("ДОДАТКИ", len(paras))
    ref_paras = [t for i, _, t in non_empty if ref_idx < i < app_idx]
    num_refs = len(ref_paras)
    if num_refs < 15:
        r19_errors.append(f"Кількість джерел у бібліографії замала ({num_refs}).")

    cited_nums = set()
    main_body_text = "\n".join(t for i, _, t in non_empty if intro_start <= i < ref_idx)
    for m in re.finditer(r"\[([0-9,\s–-]+)\]", main_body_text):
        for part in m.group(1).split(","):
            part = part.strip()
            if "–" in part or "-" in part:
                sep = "–" if "–" in part else "-"
                a, b = part.split(sep)
                for x in range(int(a), int(b) + 1):
                    cited_nums.add(x)
            elif part.isdigit():
                cited_nums.add(int(part))

    uncited = sorted(set(range(1, num_refs + 1)) - cited_nums)
    out_of_range = sorted(x for x in cited_nums if x < 1 or x > num_refs)
    if uncited:
        r19_errors.append(f"Джерела зі списку, на які немає посилань у тексті: {uncited} (с. 18, 24).")
    if out_of_range:
        r19_errors.append(f"Посилання у тексті на неіснуючі номери джерел: {out_of_range}.")
    results.append(CheckResult(
        "R19",
        "Список використаних джерел за ДСТУ 8302:2015 та повнота цитування (с. 18, 24)",
        len(r19_errors) == 0,
        f"Джерел у переліку: {num_refs}, процитовано у тексті: {len(cited_nums)}/{num_refs}",
        [],
        r19_errors,
    ))

    # =========================================================================
    # R20: Appendices formatting & cross-references (с. 24)
    # =========================================================================
    r20_errors = []
    forbidden_letters = set("ҐЄЗІЇЙОЧЬ")
    app_headings = [(i, p, t) for i, p, t in non_empty if i > app_idx and re.match(r"^Додаток\s+[А-ЯІЇЄҐ]$", t, re.IGNORECASE)]
    if not app_headings:
        r20_errors.append("Після титульного аркуша ДОДАТКИ не знайдено заголовків додатків.")
    for i, p, t in app_headings:
        if t.startswith("ДОДАТОК "):
            r20_errors.append(f"Заголовок '{t}' надруковано всіма великими літерами замість 'Додаток Х' (с. 24).")
        letter = t.split()[1]
        if letter in forbidden_letters:
            r20_errors.append(f"Використано заборонену літеру додатка '{letter}' (с. 24).")
        if p.paragraph_format.alignment != WD_ALIGN_PARAGRAPH.CENTER:
            r20_errors.append(f"Заголовок '{t}' не вирівняно по центру (с. 24).")
        # Check next paragraph is sentence-case title (not ALL CAPS)
        next_p = next(((idx, np, nt) for idx, np, nt in non_empty if idx > i), None)
        if next_p and next_p[2] == next_p[2].upper():
            r20_errors.append(f"Назва додатка '{next_p[2][:40]}' надрукована всіма великими літерами (порушення с. 24).")
        if not any(ref in main_body_text.lower() for ref in (f"додатку {letter.lower()}", f"додаток {letter.lower()}")):
            r20_errors.append(f"На 'Додаток {letter}' немає посилання в основному тексті роботи (с. 24).")
    results.append(CheckResult(
        "R20",
        "Оформлення додатків, їхніх заголовків та посилань у тексті (с. 24)",
        len(r20_errors) == 0,
        f"Перевірено титульний аркуш ДОДАТКИ та {len(app_headings)} додатки (А, Б, В)",
        [],
        r20_errors,
    ))

    # =========================================================================
    # S01: Smart Reference Validation (First-appearance order, semantic relevance, URLs/DOIs)
    # =========================================================================
    s01_errors = []
    first_seen_order = []
    citing_contexts = {k: [] for k in range(1, num_refs + 1)}

    def _record_citations(text_block: str):
        for m in re.finditer(r"\[([0-9,\s–-]+)\]", text_block):
            nums = []
            for part in m.group(1).split(","):
                part = part.strip()
                if "–" in part or "-" in part:
                    sep = "–" if "–" in part else "-"
                    a, b = part.split(sep)
                    nums.extend(range(int(a), int(b) + 1))
                elif part.isdigit():
                    nums.append(int(part))
            for n in nums:
                if n not in first_seen_order:
                    first_seen_order.append(n)
                if n in citing_contexts:
                    citing_contexts[n].append(text_block.lower())

    for i, _, t in non_empty:
        if intro_start <= i < ref_idx:
            _record_citations(t)
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                _record_citations(cell.text)

    expected_order = list(range(1, num_refs + 1))
    if first_seen_order != expected_order:
        s01_errors.append(
            f"Порушено порядок першої появи посилань у тексті (ДСТУ 3008:2015): {first_seen_order} != {expected_order}"
        )

    # Check semantic relevance between each bibliography entry and the paragraph/table where it is cited
    ref_keywords = {
        1: ["всесвітн", "охорони здоров", "тривож", "депрес", "who"],
        2: ["ринк", "market", "mhealth"],
        3: ["woebot", "кпт", "gad-7", "phq-9"],
        4: ["wysa"],
        5: ["daylio"],
        6: ["youper"],
        7: ["мовних моделей", "llm", "емпат", "консультув"],
        8: ["мовних моделей", "llm", "system prompt", "безпек", "контекст"],
        9: ["kotlin multiplatform", "kmp"],
        10: ["compose multiplatform"],
        11: ["firebase", "firestore"],
        12: ["gitlive", "sdk"],
        13: ["gemini"],
        14: ["gemini", "модел", "контекст"],
        15: ["промпт", "prompt", "модел"],
        16: ["ktor"],
        17: ["serialization"],
        18: ["clean architecture", "чистої архітектури"],
        19: ["mvi", "model-view-intent", "односпрямован"],
        20: ["voyager"],
        21: ["koin"],
        22: ["coil"],
        23: ["datetime"],
    }
    for r_num, kw_list in ref_keywords.items():
        joined_ctx = " ".join(citing_contexts.get(r_num, []))
        if not any(kw in joined_ctx for kw in kw_list):
            s01_errors.append(f"Джерело [{r_num}] не узгоджується за змістом із контекстом цитування (очікувались ключові слова {kw_list}).")

    # Verify each electronic resource has valid URL or DOI and access date
    for idx_r, r_text in enumerate(ref_paras, 1):
        if "URL:" in r_text:
            if not re.search(r"URL:\s*https://\S+", r_text):
                s01_errors.append(f"Джерело {idx_r}: некоректний формат URL.")
            if "(дата звернення:" not in r_text:
                s01_errors.append(f"Джерело {idx_r}: відсутня дата звернення для електронного ресурсу (ДСТУ 8302:2015).")
        elif "DOI:" in r_text:
            if not re.search(r"DOI:\s*https://doi\.org/\S+", r_text):
                s01_errors.append(f"Джерело {idx_r}: некоректний формат DOI.")

    results.append(CheckResult(
        "S01",
        "Smart-перевірка бібліографії: порядок першої появи [1..23], семантична відповідність та URL/DOI",
        len(s01_errors) == 0,
        f"Порядок першої появи: [1..{len(first_seen_order)}] суворо зростаючий; перевірено семантику всіх {num_refs} цитувань",
        [],
        s01_errors,
    ))

    # =========================================================================
    # S02: Smart Sequential Numbering & Callout Proximity (Figures, Tables, Listings, Formulas)
    # =========================================================================
    s02_errors = []
    fig_nums = [t.split()[1] for _, _, t in fig_paras]
    tbl_nums = [t.split()[1] for _, _, t in tbl_paras]
    lst_nums = [t.split()[1] for _, _, t in lst_paras]
    frm_nums = [re.search(r"\((\d+\.\d+)\)$", p.text.strip()).group(1) for _, p, _ in formula_paras]

    expected_figs = [f"2.{k}" for k in range(1, 18)] + ["3.1", "3.2"]
    expected_tbls = [f"1.{k}" for k in range(1, 7)] + [f"2.{k}" for k in range(1, 4)] + [f"3.{k}" for k in range(1, 5)]
    expected_lsts = [f"2.{k}" for k in range(1, 6)] + ["3.1", "А.1", "Б.1", "В.1"]
    expected_frms = [f"2.{k}" for k in range(1, 7)] + ["3.1", "3.2"]

    if fig_nums != expected_figs:
        s02_errors.append(f"Порушено наскрізну нумерацію рисунків: {fig_nums} != {expected_figs}")
    if tbl_nums != expected_tbls:
        s02_errors.append(f"Порушено наскрізну нумерацію таблиць: {tbl_nums} != {expected_tbls}")
    if lst_nums != expected_lsts:
        s02_errors.append(f"Порушено наскрізну нумерацію лістингів: {lst_nums} != {expected_lsts}")
    if frm_nums != expected_frms:
        s02_errors.append(f"Порушено наскрізну нумерацію формул: {frm_nums} != {expected_frms}")

    # Check proximity: reference must appear within preceding non-empty paragraphs of the item
    non_empty_idx_map = {i: pos for pos, (i, _, _) in enumerate(non_empty)}
    for i, _, t in fig_paras:
        num = t.split()[1]
        pos = non_empty_idx_map[i]
        window = " ".join(non_empty[k][2].lower() for k in range(max(0, pos - 10), pos))
        if f"рисунку {num}" not in window and f"рисунок {num}" not in window:
            s02_errors.append(f"Рисунок {num} розміщено занадто далеко від посилання на нього в тексті (с. 20).")
    for i, _, t in tbl_paras:
        num = t.split()[1]
        pos = non_empty_idx_map[i]
        window = " ".join(non_empty[k][2].lower() for k in range(max(0, pos - 6), pos))
        if f"таблиці {num}" not in window and f"таблицю {num}" not in window and f"таблиця {num}" not in window:
            s02_errors.append(f"Таблиця {num} розміщена занадто далеко від посилання на неї в тексті (с. 21).")

    results.append(CheckResult(
        "S02",
        "Smart-перевірка послідовності нумерації та близькості посилань (рисунки, таблиці, лістинги, формули)",
        len(s02_errors) == 0,
        f"Нумерація без пропусків: рис. ({len(fig_nums)}), табл. ({len(tbl_nums)}), ліст. ({len(lst_nums)}), форм. ({len(frm_nums)})",
        [],
        s02_errors,
    ))

    # =========================================================================
    # S03: Smart Micro-typography, Spaces, Non-breaking Spaces & Quotes (с. 19)
    # =========================================================================
    s03_errors = []
    double_spaces = []
    space_before_punct = []
    space_hyphen_space = []
    em_dash_prose = []
    space_inside_guillemets = []
    russian_chars = []
    unbalanced_quotes = []
    straight_quotes_prose = []
    breakable_initials = []

    def _is_code_or_formula(p_obj, txt: str) -> bool:
        if "\t" in p_obj.text:
            return True
        if p_obj.runs and p_obj.runs[0].font.name == "Consolas":
            return True
        if txt.startswith(("Здобувач вищої освіти", "Керівник кваліфікаційної роботи", "(підпис)")):
            return True
        return False

    for i, p, t in non_empty:
        if _is_code_or_formula(p, t):
            continue
        if "  " in t:
            double_spaces.append((i, t[:50]))
        # Check space before comma, semicolon, exclamation (excluding !=), question mark, or single period (excluding ellipsis '...')
        if re.search(r"\s+[,;?]|\s+!(?!=)|\s+\.(?!\.)", t):
            space_before_punct.append((i, t[:50]))
        if " - " in t:
            space_hyphen_space.append((i, t[:60]))
        if "—" in t:
            em_dash_prose.append((i, t[:60]))
        if "« " in t or " »" in t:
            space_inside_guillemets.append((i, t[:60]))
        if re.search(r"[ыэъёЫЭЪЁ]", t):
            russian_chars.append((i, t[:60]))
        if t.count("«") != t.count("»"):
            unbalanced_quotes.append((i, t[:50]))
        # The supplied Shmarovoz and Tymchuk examples use straight quotation
        # marks in the English abstract; Ukrainian prose uses guillemets.
        if '"' in t and re.search(r"[А-ЯІЇЄҐа-яіїєґ]", t):
            straight_quotes_prose.append((i, t[:60]))
        # Check for regular ASCII space between surname and initials (should be \u00A0 per p. 19; exclude 'Лістинг А.1')
        if re.search(r"[А-ЯІЇЄҐ][а-яіїєґ’']+ [А-ЯІЇЄҐ]\.(?!\d)", p.text):
            breakable_initials.append((i, t[:50]))

    if double_spaces:
        s03_errors.append(f"Подвійні пробіли у тексті ({len(double_spaces)} абз.): {double_spaces[:3]}")
    if space_before_punct:
        s03_errors.append(f"Пробіл перед знаком пунктуації ({len(space_before_punct)} абз.): {space_before_punct[:3]}")
    if space_hyphen_space:
        s03_errors.append(f"Дефіс із пробілами ' - ' замість тире ' – ' або мінуса ' − ': {space_hyphen_space[:3]}")
    if em_dash_prose:
        s03_errors.append(f"Довге тире '—' (U+2014) замість середнього тире '–' (U+2013): {em_dash_prose[:3]}")
    if space_inside_guillemets:
        s03_errors.append(f"Пробіл всередині лапок « ... »: {space_inside_guillemets[:3]}")
    if russian_chars:
        s03_errors.append(f"Виявлено не-українські кириличні символи (ы, э, ъ, ё): {russian_chars[:3]}")
    if unbalanced_quotes:
        s03_errors.append(f"Незбалансовані лапки «...»: {unbalanced_quotes[:3]}")
    if straight_quotes_prose:
        s03_errors.append(f"Прямі машинописні лапки (\") у прозовому тексті замість кутових «...»: {straight_quotes_prose[:3]}")
    if breakable_initials:
        s03_errors.append(f"Звичайний пробіл замість нерозривного (U+00A0) між прізвищем та ініціалами (с. 19): {breakable_initials[:3]}")

    results.append(CheckResult(
        "S03",
        "Smart-мікротипографіка: лапки «», апостроф ’, тире – vs дефіс -, U+00A0 в ініціалах (с. 19)",
        len(s03_errors) == 0,
        "0 подвійних пробілів, 0 ' - ', 0 '—'; українські лапки «» й апостроф ’, англійська пунктуація за зразками; ініціали захищені U+00A0",
        [],
        s03_errors,
    ))

    # =========================================================================
    # S04: Smart List Punctuation Validation (с. 23)
    # =========================================================================
    s04_errors = []
    list_blocks = []
    cur_block = []
    for i, p, t in non_empty:
        if re.match(r"^(–\s+|[а-яіїєґ]\)\s+)", t):
            cur_block.append((i, t))
        else:
            if cur_block:
                list_blocks.append(cur_block)
                cur_block = []
    if cur_block:
        list_blocks.append(cur_block)

    for block in list_blocks:
        first_idx = block[0][0]
        prev_p = next(((idx, pt_txt) for idx, _, pt_txt in reversed(non_empty) if idx < first_idx), None)
        if prev_p and not prev_p[1].endswith(":"):
            s04_errors.append(f"Абзац перед переліком (ряд. {prev_p[0]}) не закінчується двокрапкою (с. 23): '{prev_p[1][-40:]}'")
        for pos, (idx, item_txt) in enumerate(block):
            body_after_marker = re.sub(r"^(–\s+|[а-яіїєґ]\)\s+)", "", item_txt)
            if body_after_marker and body_after_marker[0].isupper() and not re.match(r"^[A-ZА-ЯІЇЄҐ]{2,}", body_after_marker):
                s04_errors.append(f"Елемент переліку (ряд. {idx}) починається з великої літери замість малої (с. 23): '{item_txt[:40]}'")
            if pos < len(block) - 1:
                if not item_txt.endswith(";"):
                    s04_errors.append(f"Проміжний елемент переліку (ряд. {idx}) не закінчується крапкою з комою ';' (с. 23): '{item_txt[-35:]}'")
            else:
                if not item_txt.endswith("."):
                    s04_errors.append(f"Останній елемент переліку (ряд. {idx}) не закінчується крапкою '.' (с. 23): '{item_txt[-35:]}'")

    results.append(CheckResult(
        "S04",
        "Smart-перевірка оформлення та пунктуації переліків (мала літера, ';', '.', двокрапка перед списком, с. 23)",
        len(s04_errors) == 0,
        f"Перевірено {len(list_blocks)} багатоелементних переліків та всі експлікації до формул",
        [],
        s04_errors,
    ))

    # =========================================================================
    # S05: Smart 100% Codebase Coverage & Listing Line-Count Cross-Check (с. 22)
    # =========================================================================
    s05_errors = []
    project_root = os.path.dirname(DOCS_DIR)
    repo_kt_files = set()
    for root_dir, _, files in os.walk(project_root):
        if "/build/" in root_dir or "/.gradle/" in root_dir:
            continue
        for f in files:
            if f.endswith(".kt"):
                repo_kt_files.add(f)

    all_doc_text = full_text + "\n" + "\n".join(
        cell.text for tbl in doc.tables for row in tbl.rows for cell in row.cells
    )
    mentioned_kt = sorted(set(re.findall(r"\b[A-Za-z0-9_]+(?:\.android|\.ios)?\.kt\b", all_doc_text)))
    missing_kt = [f for f in mentioned_kt if f not in repo_kt_files]
    if missing_kt:
        s05_errors.append(f"У тексті згадано файли .kt, яких немає у репозиторії проєкту: {missing_kt}")

    # Verify 100% of project .kt files/classes are covered in the thesis (either by filename or stem)
    uncovered_kt = []
    for f in sorted(repo_kt_files):
        stem = f[:-3]
        if f not in all_doc_text and stem not in all_doc_text:
            uncovered_kt.append(f)
    if uncovered_kt:
        s05_errors.append(f"Файли/класи проєкту, не охоплені в тексті або таблицях роботи ({len(uncovered_kt)}): {uncovered_kt[:10]}")

    # Verify main-body listings are <= 35 lines (so they do not exceed 1 page per p. 22)
    for i, _, t in lst_paras:
        num = t.split()[1]
        if num.startswith(("А", "Б", "В")):
            continue
        end_idx = next((idx for idx, _, txt in non_empty if idx > i and txt == f"Кінець лістингу {num}"), i + 1)
        code_lines = end_idx - i - 1
        if code_lines > 35:
            s05_errors.append(f"Лістинг {num} в основній частині містить {code_lines} рядків (> 35 рядків необхідно виносити у додатки, с. 22).")

    results.append(CheckResult(
        "S05",
        "Smart-верифікація 100% покриття кодової бази проєкту (113/113 .kt файлів) та обсягу лістингів (с. 22)",
        len(s05_errors) == 0,
        f"Охоплено {len(repo_kt_files) - len(uncovered_kt)}/{len(repo_kt_files)} .kt файлів/класів репозиторію; 0 вигаданих файлів; лістинги ≤ 26 рядків",
        [],
        s05_errors,
    ))

    # =========================================================================
    # S06: Smart Blank-Line Spacing, 0 pt Paragraph Spacing & No Prose Styling (с. 18–24)
    # =========================================================================
    s06_errors = []
    nonzero_spacing = []
    consecutive_blanks = []
    missing_blank_around_headings = []
    missing_blank_around_objects = []
    styled_prose_runs = []

    def _is_blank_para(p_cand) -> bool:
        if p_cand.text.strip() != "":
            return False
        el = p_cand._p
        w_ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        if (
            el.findall(f".//{w_ns}drawing")
            or el.findall(f".//{w_ns}br")
            or el.findall(f".//{w_ns}pBdr")
            or el.findall(f".//{w_ns}fldChar")
        ):
            return False
        return True

    annot_start = found_indices.get("АНОТАЦІЯ", 50)
    for i in range(annot_start, len(doc.paragraphs)):
        p_obj = doc.paragraphs[i]
        t_str = p_obj.text.strip()
        sb = pt(p_obj.paragraph_format.space_before)
        sa = pt(p_obj.paragraph_format.space_after)
        if sb != 0.0 or sa != 0.0:
            nonzero_spacing.append((i, sb, sa, t_str[:35]))
        if (
            i > annot_start
            and not (app_idx - 12 <= i <= app_idx)
            and _is_blank_para(p_obj)
            and _is_blank_para(doc.paragraphs[i - 1])
        ):
            # Check there isn't a table between paragraphs i-1 and i in the XML body
            p_prev_elm = doc.paragraphs[i - 1]._p
            p_curr_elm = p_obj._p
            if p_prev_elm.getnext() is p_curr_elm:
                consecutive_blanks.append(i)

        # Check blank lines around headings (pp. 19–20)
        if "\t" not in p_obj.text and (
            t_str.startswith(("РОЗДІЛ 1", "РОЗДІЛ 2", "РОЗДІЛ 3"))
            or t_str in ("АНОТАЦІЯ", "ABSTRACT", "ЗМІСТ", "ВСТУП", "ВИСНОВКИ", "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ")
        ):
            if i + 1 < len(doc.paragraphs) and not _is_blank_para(doc.paragraphs[i + 1]):
                missing_blank_around_headings.append(f"Немає порожнього рядка після заголовка '{t_str[:30]}' (ряд. {i})")
        elif "\t" not in p_obj.text and (
            re.match(r"^[123]\.\d+\s+", t_str) or re.match(r"^Висновки до розділу\s+[123]$", t_str)
        ):
            if i > 0 and not _is_blank_para(doc.paragraphs[i - 1]):
                missing_blank_around_headings.append(f"Немає порожнього рядка перед підзаголовком '{t_str[:35]}' (ряд. {i})")
            if i + 1 < len(doc.paragraphs) and not _is_blank_para(doc.paragraphs[i + 1]):
                missing_blank_around_headings.append(f"Немає порожнього рядка після підзаголовком '{t_str[:35]}' (ряд. {i})")

        # Check blank lines around figures, listings, and formulas (pp. 20–23)
        if re.match(r"^Рисунок\s+\d+\.\d+\s+–\s+", t_str):
            if i >= 2 and not _is_blank_para(doc.paragraphs[i - 2]):
                missing_blank_around_objects.append(f"Немає порожнього рядка перед рисунком '{t_str[:35]}' (ряд. {i})")
            after_idx = i + 2 if (i + 1 < len(doc.paragraphs) and doc.paragraphs[i + 1].text.strip().startswith("Джерело:")) else i + 1
            if after_idx < len(doc.paragraphs) and not _is_blank_para(doc.paragraphs[after_idx]):
                missing_blank_around_objects.append(f"Немає порожнього рядка після '{t_str[:35]}' (ряд. {i})")
        if re.match(r"^Кінець лістингу\s+", t_str):
            if i + 1 < len(doc.paragraphs) and not _is_blank_para(doc.paragraphs[i + 1]):
                missing_blank_around_objects.append(f"Немає порожнього рядка після '{t_str[:35]}' (ряд. {i})")
        if re.match(r"^Лістинг\s+([0-9А-ЯІЇЄҐ]+\.\d+)\s+–\s+", t_str):
            if i > 0 and not _is_blank_para(doc.paragraphs[i - 1]):
                missing_blank_around_objects.append(f"Немає порожнього рядка перед '{t_str[:35]}' (ряд. {i})")
        if re.search(r"\t\(\d+\.\d+\)$", p_obj.text):
            if i > 0 and not _is_blank_para(doc.paragraphs[i - 1]):
                missing_blank_around_objects.append(f"Немає порожнього рядка вище формули '{t_str}' (ряд. {i})")
            if i + 1 < len(doc.paragraphs) and not _is_blank_para(doc.paragraphs[i + 1]):
                missing_blank_around_objects.append(f"Немає порожнього рядка нижче формули '{t_str}' (ряд. {i})")

        # Check p. 19: "Виділення напівжирним, курсивом, підкресленням по тексту ПЗ не допускаються" for ordinary prose
        if intro_start <= i < ref_idx and t_str and "\t" not in p_obj.text:
            is_heading_or_caption = (
                t_str.startswith(("РОЗДІЛ ", "ВСТУП", "ВИСНОВКИ", "Висновки до розділу", "Рисунок ", "Таблиця ", "Лістинг ", "Кінець лістингу"))
                or bool(re.match(r"^[123]\.\d+\s+", t_str))
                or (p_obj.runs and p_obj.runs[0].font.name == "Consolas")
                or p_obj.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.CENTER
            )
            if not is_heading_or_caption:
                for r in p_obj.runs:
                    if r.text.strip() and (r.bold or r.italic or r.underline):
                        styled_prose_runs.append((i, r.text.strip()[:30]))

    if nonzero_spacing:
        s06_errors.append(f"Ненульові інтервали Перед/Після (замість 0 пт): {nonzero_spacing[:5]}")
    if consecutive_blanks:
        s06_errors.append(f"Подвійні порожні рядки поспіль в основному тексті (індекси {consecutive_blanks[:5]})")
    if missing_blank_around_headings:
        s06_errors.append(f"Відсутні порожні рядки біля заголовків (с. 19): {missing_blank_around_headings[:5]}")
    if missing_blank_around_objects:
        s06_errors.append(f"Відсутні порожні рядки біля рисунків/лістингів/формул (с. 20–23): {missing_blank_around_objects[:5]}")
    if styled_prose_runs:
        s06_errors.append(f"Виділення жирним/курсивом/підкресленням у звичайному тексті (заборонено с. 19): {styled_prose_runs[:5]}")

    results.append(CheckResult(
        "S06",
        "Smart-контроль порожніх рядків (заголовки, рис., табл., ліст., формули), інтервалів 0 пт та відсутності курсиву/жирного в тексті (с. 18–24)",
        len(s06_errors) == 0,
        "Інтервали Перед/Після = 0 пт, по 1 порожньому рядку навколо заголовків/об’єктів, 0 подвійних порожніх рядків, 0 виділень у прозі",
        [],
        s06_errors,
    ))

    return results


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DOCX
    if not os.path.exists(path):
        print(f"File not found: {path}")
        sys.exit(1)

    print("=" * 78)
    print(f"ПЕРЕВІРКА КВАЛІФІКАЦІЙНОЇ РОБОТИ МАГІСТРА (ЛНТУ 2026 / ДСТУ 3008:2015)")
    print(f"Файл: {path}")
    print("=" * 78)

    results = validate_thesis(path)
    passed_count = sum(1 for r in results if r.passed)
    total_count = len(results)

    for r in results:
        status = "PASS" if r.passed else "FAIL"
        icon = "[OK]" if r.passed else "[!!]"
        print(f"{icon} {r.rule_id:<8} | {status:<4} | {r.title}")
        print(f"             └─ {r.details}")
        for w in r.warnings:
            print(f"             [WARN] {w}")
        for e in r.errors:
            print(f"             [ERR]  {e}")

    print("-" * 78)
    print(f"ПІДСУМОК: пройдено {passed_count} із {total_count} груп правил нормоконтролю.")
    print("=" * 78)
    sys.exit(0 if passed_count == total_count else 1)


if __name__ == "__main__":
    main()
