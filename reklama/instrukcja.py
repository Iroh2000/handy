"""Папка для коллег: build/dla_kolegow с файлом расширения, гифкой и страницей-инструкцией (польский и русский).

python sborka.py ; python -X utf8 reklama/snimki.py ; python -X utf8 reklama/instrukcja.py
"""
import base64
import glob
import os
import shutil
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "build", "dla_kolegow")

T = {
    "pl": dict(
        name="Polski",
        lead="Mały majster w pasku bocznym VS Code. Jedno spojrzenie i wiesz, czy Claude Code jeszcze pracuje, czeka na Twoją odpowiedź, czy już skończył.",
        gif="Majster idzie, spawa, dostaje pomocników, macha flagą i kończy pracę",
        what="Co pokazuje",
        cards=[("working", "Pracuje", "Claude coś robi. Majster chodzi, kopie, spawa, pisze na laptopie."),
               ("helpers", "Ma pomocników", "Claude uruchomił pomocników. Przychodzą mali majstrzy, a podpis mówi ilu."),
               ("waiting", "Czeka na Ciebie", "Claude pyta o zgodę. Czerwona flaga, potem zegarek, a przy ikonie pojawia się liczba."),
               ("done", "Skończył", "Ciemne okulary i „done!”. Potem kawa, ryby albo drzemka.")],
        install="Instalacja",
        steps=["Zapisz plik <b>{vsix}</b> na swoim komputerze.",
               "W VS Code otwórz <b>Rozszerzenia</b> (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd>), kliknij <b>…</b> u góry panelu i wybierz <b>Install from VSIX…</b> (Zainstaluj z VSIX). Wskaż zapisany plik.",
               "Kliknij ikonę kasku po lewej stronie, potem <b>Connect to Claude Code</b> i potwierdź <b>Connect</b>.",
               "Napisz coś do Claude Code. Jeśli majster dalej śpi, otwórz nowy czat."],
        need="Potrzebny jest Claude Code, w VS Code albo w terminalu. Niczego więcej nie trzeba instalować.",
        bg="Tło zmienia okrągły przycisk z obrazkiem w rogu panelu: budowa, biuro, dom.",
        priv="Co Handy czyta, a czego nie",
        privacy=["Po połączeniu dopisuje swoje hooki do <code>settings.json</code> Claude Code. Innych hooków nie zmienia.",
                 "Zapisuje na Twoim komputerze, w folderze <code>.handy</code>: numer sesji, folder projektu, stan pracy i liczbę pomocników. Trzyma tam też kopię <code>settings.json</code> sprzed połączenia.",
                 "Nie czyta Twoich poleceń, odpowiedzi Claude ani kodu.",
                 "Niczego nigdzie nie wysyła."],
        off="Jak usunąć",
        remove="Naciśnij <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> i wybierz <b>Handy: Disconnect from Claude Code</b>. Potem odinstaluj Handy w Rozszerzeniach. Po ponownym uruchomieniu VS Code znika też folder <code>.handy</code>.",
        test="To wersja próbna",
        ask="Sprawdzona tylko na Windows. Daj znać, co nie działa, co jest niejasne i co Cię rozbawiło. Najbardziej pomoże zrzut ekranu panelu.",
        foot="Handy to niezależny projekt, niezwiązany z firmą Anthropic."),
    "ru": dict(
        name="Русский",
        lead="Маленький прораб в боковой панели VS Code. Один взгляд, и понятно: Claude Code ещё работает, ждёт вашего ответа или уже закончил.",
        gif="Прораб идёт, варит, получает помощников, машет флажком и заканчивает работу",
        what="Что он показывает",
        cards=[("working", "Работает", "Claude занят делом. Прораб ходит, копает, варит, печатает на ноутбуке."),
               ("helpers", "С помощниками", "Claude запустил помощников. Приходят маленькие прорабы, в подписи видно, сколько их."),
               ("waiting", "Ждёт вас", "Claude просит разрешения. Красный флажок, потом часы, а на значке появляется цифра."),
               ("done", "Закончил", "Тёмные очки и «done!». Потом кофе, рыбалка или сон.")],
        install="Установка",
        steps=["Сохраните файл <b>{vsix}</b> на свой компьютер.",
               "В VS Code откройте <b>Расширения</b> (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>X</kbd>), нажмите <b>…</b> вверху панели и выберите <b>Install from VSIX…</b> (Установить из VSIX). Укажите сохранённый файл.",
               "Нажмите значок с каской слева, затем <b>Connect to Claude Code</b> и подтвердите <b>Connect</b>.",
               "Напишите что-нибудь в Claude Code. Если прораб всё ещё спит, откройте новый чат."],
        need="Нужен Claude Code, в VS Code или в терминале. Больше ничего ставить не надо.",
        bg="Фон меняет круглая кнопка с картинкой в углу панели: стройка, офис, дом.",
        priv="Что Handy читает, а что нет",
        privacy=["При подключении добавляет свои хуки в <code>settings.json</code> Claude Code. Чужие хуки не меняет.",
                 "Записывает на вашем компьютере, в папке <code>.handy</code>: номер сессии, папку проекта, состояние работы и число помощников. Там же хранит копию <code>settings.json</code> до подключения.",
                 "Не читает ваши запросы, ответы Claude и код.",
                 "Никуда ничего не отправляет."],
        off="Как удалить",
        remove="Нажмите <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> и выберите <b>Handy: Disconnect from Claude Code</b>. Затем удалите Handy в Расширениях. После перезапуска VS Code исчезнет и папка <code>.handy</code>.",
        test="Это пробная версия",
        ask="Проверена только на Windows. Напишите, что не работает, что непонятно и что рассмешило. Лучше всего помогает снимок панели.",
        foot="Handy это независимый проект, с компанией Anthropic не связан."),
}

CSS = """
:root { --night: #14102b; --deep: #0e0b20; --line: #3a2f66; --text: #efeaff; --soft: #b9aee0; --vest: #cfec2c; --lamp: #ffb765; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--night); color: var(--text); font: 17px/1.55 "Segoe UI", system-ui, sans-serif; }
main { max-width: 980px; margin: 0 auto; padding: 24px 20px 56px; }
nav { display: flex; justify-content: flex-end; gap: 8px; }
nav button { padding: 6px 14px; border: 1px solid var(--line); border-radius: 4px; background: none; color: var(--soft); font: inherit; font-size: 15px; cursor: pointer; }
nav button[aria-pressed=true] { background: var(--vest); border-color: var(--vest); color: #1c2004; font-weight: 600; }
button:focus-visible { outline: 3px solid var(--lamp); outline-offset: 2px; }
.top { display: grid; grid-template-columns: 1fr 320px; gap: 48px; align-items: center; margin: 16px 0 56px; }
.top img { width: 100%; border-radius: 8px; }
h1 { margin: 0 0 12px; font-size: 64px; line-height: 1; font-weight: 800; letter-spacing: -0.02em; }
.lead { margin: 0; font-size: 21px; max-width: 30em; }
h2 { margin: 48px 0 16px; font-size: 27px; line-height: 1.2; }
.cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; }
.cards img { display: block; width: 100%; aspect-ratio: 5 / 6; object-fit: cover; object-position: 50% 88%; border-radius: 6px; }
.cards h3 { margin: 12px 0 4px; font-size: 18px; }
.cards p { margin: 0; font-size: 15px; color: var(--soft); }
ol, ul { margin: 0; padding-left: 1.4em; max-width: 44em; }
li { margin: 0 0 10px; padding-left: 4px; }
li::marker { color: var(--vest); font-weight: 700; }
p { max-width: 46em; }
kbd, code { padding: 1px 6px; border-radius: 4px; background: var(--deep); font: 0.88em Consolas, monospace; }
.ask { margin-top: 48px; padding: 20px 24px; border-radius: 8px; background: var(--deep); }
.ask h2 { margin: 0 0 6px; font-size: 21px; }
.ask p { margin: 0; }
footer { margin-top: 40px; font-size: 14px; color: var(--soft); }
[hidden] { display: none !important; }
@media (max-width: 760px) { .top { grid-template-columns: 1fr; gap: 24px; } .top img { max-width: 320px; } .cards { grid-template-columns: 1fr 1fr; } h1 { font-size: 48px; } }
"""


def data(name, mime):
    with open(os.path.join(HERE, name), "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def section(lang, t, vsix):
    cards = "".join(f'<div><img data-src="{k}" alt=""><h3>{h}</h3><p>{p}</p></div>' for k, h, p in t["cards"])
    steps = "".join(f"<li>{s.format(vsix=vsix)}</li>" for s in t["steps"])
    privacy = "".join(f"<li>{s}</li>" for s in t["privacy"])
    return f"""<article lang="{lang}" id="{lang}">
<div class="top"><div><h1>Handy</h1><p class="lead">{t['lead']}</p></div><img data-src="gif" alt="{t['gif']}"></div>
<h2>{t['what']}</h2><div class="cards">{cards}</div>
<h2>{t['install']}</h2><ol>{steps}</ol><p>{t['need']}</p><p>{t['bg']}</p>
<h2>{t['priv']}</h2><ul>{privacy}</ul>
<h2>{t['off']}</h2><p>{t['remove']}</p>
<div class="ask"><h2>{t['test']}</h2><p>{t['ask']}</p></div>
<footer>{t['foot']}</footer></article>"""


if __name__ == "__main__":
    found = [f for f in glob.glob(os.path.join(ROOT, "build", "handy-*.vsix")) if "lichnaya" not in f]
    vsix = max(found, key=os.path.getmtime)
    with zipfile.ZipFile(vsix) as z:                                    # токен и лимиты коллегам не отдаём
        bad = [n for n in z.namelist() if n.endswith("limits.js") or (n.endswith(".js") and b"credentials" in z.read(n))]
    if bad:
        raise SystemExit(f"Это личная сборка: {bad}")
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, "handy-*.vsix")):
        os.remove(f)
    pics = {"gif": data("handy.gif", "image/gif"), **{k: data(k + ".webp", "image/webp") for k in ("working", "waiting", "done", "helpers")}}
    buttons = "".join(f'<button data-lang="{k}">{t["name"]}</button>' for k, t in T.items())
    body = "".join(section(k, t, os.path.basename(vsix)) for k, t in T.items())
    js = """const pics = %s;
for (const im of document.querySelectorAll('img[data-src]')) im.src = pics[im.dataset.src];
function show(lang) {
  for (const a of document.querySelectorAll('article')) a.hidden = a.id !== lang;
  for (const b of document.querySelectorAll('nav button')) b.setAttribute('aria-pressed', b.dataset.lang === lang);
  document.documentElement.lang = lang;
}
for (const b of document.querySelectorAll('nav button')) b.addEventListener('click', () => show(b.dataset.lang));
show(location.hash === '#ru' || /^(ru|uk|be)/.test(navigator.language) ? 'ru' : 'pl');""" % __import__("json").dumps(pics)
    page = os.path.join(OUT, "Handy.html")
    with open(page, "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<!DOCTYPE html>\n<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
                f"<title>Handy</title><style>{CSS}</style></head><body><main><nav>{buttons}</nav>{body}</main><script>{js}</script></body></html>\n")
    shutil.copy(vsix, OUT)
    shutil.copy(os.path.join(HERE, "handy.gif"), OUT)
    for n in sorted(os.listdir(OUT)):
        print(n, f"{os.path.getsize(os.path.join(OUT, n)) / 1e6:.1f} MB")
