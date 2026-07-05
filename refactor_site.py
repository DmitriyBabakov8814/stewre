#!/usr/bin/env python3
"""One-shot site cleanup: restore Zitar layout patterns, remove bad breaks."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HTML_FILES = list(ROOT.glob('*.html'))

REPLACEMENTS = [
    ('Проекти-<br>рование', 'Проектирование'),
    ('Механо-<br>обработка', 'Механообработка'),
    ('МЕХАНО-<br>ОБРАБОТКА', 'МЕХАНООБРАБОТКА'),
    ('info@<br>td-mz.ru', 'info@td-mz.ru'),
    ('classИмя', 'className'),
]

PRODUCTS_MAIN = """            <section class="first js-section">
                <div class="wrapper">
                    <div class="first__inner">
                        <div class="first__top js-scroll-custom">
                            <ul class="first__list">
                                <li class="first__item"><h1 class="h1">Продукция</h1></li>
                            </ul>
                        </div>
                        <p class="first__descr">Литейная продукция, грохоты, конвейеры и оборудование собственного производства.</p>
                        <button class="first__btn btn-back js-back"><svg width="30" height="24" viewBox="0 0 30 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M12 24L14.1 21.9L5.7 13.5L30 13.5L30 10.5L5.7 10.5L14.1 2.1L12 3.33738e-07L-8.58275e-07 12L12 24Z" fill="#22252A"></path></svg></button>
                        <div class="first__lines"><div class="first__lines-item"></div><div class="first__lines-item"></div><div class="first__lines-item"></div><div class="first__lines-item"></div><div class="first__lines-item"></div></div>
                    </div>
                </div>
            </section>
            <section class="product_detail js-section">
                <div class="pd-items">
                    <a href="#" data-modal-open="form" class="pd-itm js-modal-form-open"><div class="wrapper"><div class="first__inner"><span class="pdi-descr">Литьё деталей</span></div></div></a>
                    <a href="#" data-modal-open="form" class="pd-itm js-modal-form-open"><div class="wrapper"><div class="first__inner"><span class="pdi-descr">Грохоты</span></div></div></a>
                    <a href="#" data-modal-open="form" class="pd-itm js-modal-form-open"><div class="wrapper"><div class="first__inner"><span class="pdi-descr">Конвейеры</span></div></div></a>
                    <a href="#" data-modal-open="form" class="pd-itm js-modal-form-open"><div class="wrapper"><div class="first__inner"><span class="pdi-descr">Вибросита</span></div></div></a>
                    <a href="#" data-modal-open="form" class="pd-itm js-modal-form-open"><div class="wrapper"><div class="first__inner"><span class="pdi-descr">Вибропитатели</span></div></div></a>
                    <a href="#" data-modal-open="form" class="pd-itm js-modal-form-open"><div class="wrapper"><div class="first__inner"><span class="pdi-descr">Центрифуги</span></div></div></a>
                </div>
            </section>"""

NEWS_MAIN = """            <section class="first js-section">
                <div class="wrapper">
                    <div class="first__inner">
                        <div class="first__top js-scroll-custom">
                            <ul class="first__list">
                                <li class="first__item"><h1 class="h1">Новости</h1></li>
                            </ul>
                        </div>
                        <p class="first__descr">Актуальные события, отгрузки и достижения Машзавода «Квант».</p>
                        <button class="first__btn btn-back js-back"><svg width="30" height="24" viewBox="0 0 30 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M12 24L14.1 21.9L5.7 13.5L30 13.5L30 10.5L5.7 10.5L14.1 2.1L12 3.33738e-07L-8.58275e-07 12L12 24Z" fill="#22252A"></path></svg></button>
                        <div class="first__lines"><div class="first__lines-item"></div><div class="first__lines-item"></div><div class="first__lines-item"></div><div class="first__lines-item"></div><div class="first__lines-item"></div></div>
                    </div>
                </div>
            </section>
            <section class="theses js-section" data-theme="gray">
                <div class="wrapper">
                    <div class="theses__inner">
                        <ol class="theses__list">
                            <li class="theses__item js-theses-item"><div class="theses__count">24.06.2026</div><h3 class="theses__title h2">МЗ «Квант» отгрузил валки валкового грохота</h3></li>
                            <li class="theses__item js-theses-item"><div class="theses__count">06.04.2026</div><h3 class="theses__title h2">Очередная отгрузка в Казахстан</h3></li>
                            <li class="theses__item js-theses-item"><div class="theses__count">26.03.2026</div><h3 class="theses__title h2">Обучающий интенсив для сотрудников</h3></li>
                            <li class="theses__item js-theses-item"><div class="theses__count">20.03.2026</div><h3 class="theses__title h2">Комплексная поставка запчастей для химического предприятия</h3></li>
                            <li class="theses__item js-theses-item"><div class="theses__count">22.01.2026</div><h3 class="theses__title h2">Отгрузка звеньев разливочного конвейера</h3></li>
                            <li class="theses__item js-theses-item"><div class="theses__count">19.11.2025</div><h3 class="theses__title h2">Нам 15 лет!</h3></li>
                            <li class="theses__item js-theses-item"><div class="theses__count">17.11.2025</div><h3 class="theses__title h2">Первая партия продукции отправлена ПАО «Северсталь»</h3></li>
                            <li class="theses__item js-theses-item"><div class="theses__count">19.11.2025</div><h3 class="theses__title h2">Машзавод «Квант» на выставке «Металл-Экспо»</h3></li>
                        </ol>
                    </div>
                </div>
            </section>"""

CONTACTS_MAIN = """            <section class="first js-section">
                <div class="wrapper">
                    <div class="first__inner">
                        <div class="first__top js-scroll-custom">
                            <ul class="first__list">
                                <li class="first__item"><h1 class="h1">Контакты</h1></li>
                            </ul>
                        </div>
                        <p class="first__descr">Свяжитесь с нами по телефону, электронной почте или посетите производство в Магнитогорске.</p>
                        <button class="first__btn btn-back js-back"><svg width="30" height="24" viewBox="0 0 30 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M12 24L14.1 21.9L5.7 13.5L30 13.5L30 10.5L5.7 10.5L14.1 2.1L12 3.33738e-07L-8.58275e-07 12L12 24Z" fill="#22252A"></path></svg></button>
                        <div class="first__lines"><div class="first__lines-item"></div><div class="first__lines-item"></div><div class="first__lines-item"></div><div class="first__lines-item"></div><div class="first__lines-item"></div></div>
                    </div>
                </div>
            </section>
            <section class="theses js-section" data-theme="gray">
                <div class="wrapper">
                    <div class="theses__inner">
                        <ol class="theses__list">
                            <li class="theses__item"><div class="theses__count">01</div><h3 class="theses__title h2"><a href="tel:+73519580866">+7 (3519) 58-08-66</a></h3></li>
                            <li class="theses__item"><div class="theses__count">02</div><h3 class="theses__title h2"><a href="mailto:info@td-mz.ru">info@td-mz.ru</a></h3></li>
                            <li class="theses__item"><div class="theses__count">03</div><h3 class="theses__title h2">Магнитогорск, ул. Елькина, 16</h3></li>
                        </ol>
                        <div style="margin-top:48px"><button class="btn blue js-modal-form-open" data-modal-open="form">Получить консультацию</button></div>
                    </div>
                </div>
            </section>"""

CASTING_PD = [
    'Отливка чугунная', 'Отливка стальная', 'Корпус насоса',
    'Звено конвейера', 'Фланец DN200', 'Крышка подшипника',
]


def strip_kvant_pd_classes(text: str) -> str:
    text = re.sub(r'\s+kvant-pd[-\w]*', '', text)
    text = re.sub(r'<span class="pdi-sub">[^<]*</span>', '', text)
    text = re.sub(
        r'<a class="first__link h1" href="services-design\.html">\s*<!--[^>]*-->\s*Проектирование\s*</a>',
        '<a class="first__link h1" href="services-design.html">Проектирование</a>',
        text,
        flags=re.DOTALL,
    )
    return text


def fix_file(path: Path) -> None:
    text = path.read_text(encoding='utf-8')
    original = text
    for old, new in REPLACEMENTS:
        text = text.replace(old, new)
    text = strip_kvant_pd_classes(text)

    if path.name == 'products.html':
        text = re.sub(
            r'<main class="main" id="main">.*?</main>',
            f'<main class="main" id="main">\n{PRODUCTS_MAIN}\n        </main>',
            text,
            flags=re.DOTALL,
        )
    elif path.name == 'news.html':
        text = re.sub(
            r'<main class="main" id="main">.*?</main>',
            f'<main class="main" id="main">\n{NEWS_MAIN}\n        </main>',
            text,
            flags=re.DOTALL,
        )
    elif path.name == 'contacts.html':
        text = re.sub(
            r'<main class="main" id="main">.*?</main>',
            f'<main class="main" id="main">\n{CONTACTS_MAIN}\n        </main>',
            text,
            flags=re.DOTALL,
        )
    elif path.name == 'services-casting.html':
        for i, label in enumerate(CASTING_PD):
            text = re.sub(
                r'(<a href="#" data-modal-open="form" class="pd-itm js-modal-form-open">\s*<div class="wrapper">\s*<div class="first__inner">\s*<span class="pdi-descr">)[^<]+',
                rf'\1{label}',
                text,
                count=1,
            )

    text = text.replace('</main></main>', '</main>')
    if text != original:
        path.write_text(text, encoding='utf-8')
        print('fixed', path.name)


def main() -> None:
    for f in HTML_FILES:
        fix_file(f)
    print('done')


if __name__ == '__main__':
    main()
