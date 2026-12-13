"""Interface strings. Key = English text; add a row for every new string."""
from __future__ import annotations

import json
from functools import cache
from pathlib import Path

LANGS = {"en": "English", "uk": "Українська", "it": "Italiano",
         "de": "Deutsch", "es": "Español", "fr": "Français", "pl": "Polski"}
# uk/it live in _T below; the other languages are one JSON file each in locale/
FILE_LANGS = ("de", "es", "fr", "pl")

_T: dict[str, dict[str, str]] = {
    "Made by {author}": {"uk": "Створив {author}", "it": "Creato da {author}"},
    "What should I call you?": {"uk": "Як до тебе звертатися?", "it": "Come ti chiami?"},
    "Pick your first free service:": {"uk": "Вибери перший безкоштовний сервіс:", "it": "Scegli il primo servizio gratuito:"},
    "Fastest": {"uk": "Найшвидший", "it": "Il più veloce"},
    "Smartest & most generous": {"uk": "Найрозумніший і найщедріший", "it": "Il più intelligente e generoso"},
    "Replies almost instantly · strong open models (GPT-OSS, Qwen) · smaller daily limit":
        {"uk": "Відповідає майже миттєво · сильні відкриті моделі (GPT-OSS, Qwen) · менший денний ліміт",
         "it": "Risponde quasi all'istante · modelli aperti potenti (GPT-OSS, Qwen) · limite giornaliero più basso"},
    "Big free limits · understands photos and documents · long memory · needs a Google account":
        {"uk": "Великі безкоштовні ліміти · розуміє фото й документи · довга пам'ять · потрібен Google-акаунт",
         "it": "Limiti gratuiti ampi · capisce foto e documenti · memoria lunga · serve un account Google"},
    "You can add the other services later as backups.":
        {"uk": "Інші сервіси можна додати пізніше як запасні.", "it": "Gli altri servizi si possono aggiungere dopo come riserva."},
    "Get a free key here: {url}": {"uk": "Безкоштовний ключ тут: {url}", "it": "Chiave gratuita qui: {url}"},
    "Create an account, press “Create API key”, copy it and paste it below. It is stored in your system's secure vault.":
        {"uk": "Створи акаунт, натисни «Create API key», скопіюй і встав нижче. Ключ збережеться в захищеному сховищі системи.",
         "it": "Crea un account, premi «Create API key», copiala e incollala qui sotto. Viene salvata nel portachiavi sicuro del sistema."},
    "Paste key (hidden)": {"uk": "Встав ключ (не видно)", "it": "Incolla la chiave (nascosta)"},
    "Checking the key…": {"uk": "Перевіряю ключ…", "it": "Controllo la chiave…"},
    "Key works ✓": {"uk": "Ключ працює ✓", "it": "La chiave funziona ✓"},
    "The key didn't work: {err}": {"uk": "Ключ не спрацював: {err}", "it": "La chiave non funziona: {err}"},
    "No key for {p}. Run: lanterna key set {id}": {"uk": "Немає ключа для {p}. Запусти: lanterna key set {id}", "it": "Nessuna chiave per {p}. Esegui: lanterna key set {id}"},
    "Type a message. /exit to quit, /new for a new chat.":
        {"uk": "Пиши повідомлення. /exit — вийти, /new — нова розмова.", "it": "Scrivi un messaggio. /exit per uscire, /new per una nuova chat."},
    "New chat.": {"uk": "Нова розмова.", "it": "Nuova chat."},
    "Network problem: {err}": {"uk": "Проблема з мережею: {err}", "it": "Problema di rete: {err}"},
    "Error: {err}": {"uk": "Помилка: {err}", "it": "Errore: {err}"},
    "Bye!": {"uk": "До зустрічі!", "it": "Ciao!"},
    "Saved.": {"uk": "Збережено.", "it": "Salvato."},
    "Looking for free models…": {"uk": "Шукаю безкоштовні моделі…", "it": "Cerco modelli gratuiti…"},
    "No free models found. Add a key: lanterna key set groq":
        {"uk": "Безкоштовних моделей не знайдено. Додай ключ: lanterna key set groq",
         "it": "Nessun modello gratuito trovato. Aggiungi una chiave: lanterna key set groq"},
    "Service": {"uk": "Сервіс", "it": "Servizio"},
    "Model": {"uk": "Модель", "it": "Modello"},
    "Score": {"uk": "Оцінка", "it": "Punteggio"},
    "Status": {"uk": "Стан", "it": "Stato"},
    "ok": {"uk": "працює", "it": "funziona"},
    "limited": {"uk": "ліміт", "it": "limite"},
    "untested": {"uk": "не перевірено", "it": "non testato"},
    "switched to {m}": {"uk": "Тепер відповідає {m}", "it": "ora risponde {m}"},
    "All free models are busy or out of limits. Try again in a minute.":
        {"uk": "Усі безкоштовні моделі зайняті або вичерпали ліміт. Спробуй за хвилину.",
         "it": "Tutti i modelli gratuiti sono occupati o al limite. Riprova tra un minuto."},
    # full-screen terminal app
    "Welcome to Lanterna": {"uk": "Вітаю в Lanterna", "it": "Benvenuto in Lanterna"},
    "A friendly assistant on free AI models.": {"uk": "Дружній помічник на безкоштовних моделях ШІ.", "it": "Un assistente amichevole sui modelli IA gratuiti."},
    "Lanterna is free and open source.": {"uk": "Lanterna безкоштовна і з відкритим кодом.", "it": "Lanterna è gratuita e open source."},
    "Your name": {"uk": "Твоє ім'я", "it": "Il tuo nome"},
    "Next": {"uk": "Далі", "it": "Avanti"},
    "Back": {"uk": "Назад", "it": "Indietro"},
    "Choose": {"uk": "Вибрати", "it": "Scegli"},
    "Cancel": {"uk": "Скасувати", "it": "Annulla"},
    "Close": {"uk": "Закрити", "it": "Chiudi"},
    "Save": {"uk": "Зберегти", "it": "Salva"},
    "Key for {p}": {"uk": "Ключ для {p}", "it": "Chiave per {p}"},
    "1. Sign in or create a free account.": {"uk": "1. Увійди або створи безкоштовний акаунт.", "it": "1. Accedi o crea un account gratuito."},
    "2. Create an API key and copy it.": {"uk": "2. Створи API-ключ і скопіюй його.", "it": "2. Crea una chiave API e copiala."},
    "3. Paste it here.": {"uk": "3. Встав його сюди.", "it": "3. Incollala qui."},
    "Paste the key here": {"uk": "Встав ключ сюди", "it": "Incolla qui la chiave"},
    "Paste a key first.": {"uk": "Спершу встав ключ.", "it": "Prima incolla una chiave."},
    "Your key stays on this computer, in the system's secure vault.":
        {"uk": "Ключ лишається на цьому комп'ютері, у захищеному сховищі системи.",
         "it": "La chiave resta su questo computer, nel portachiavi sicuro del sistema."},
    "Open the site": {"uk": "Відкрити сайт", "it": "Apri il sito"},
    "Check the key": {"uk": "Перевірити ключ", "it": "Controlla la chiave"},
    "New chat": {"uk": "Нова розмова", "it": "Nuova chat"},
    "Delete chat": {"uk": "Видалити розмову", "it": "Elimina chat"},
    "Delete this chat?": {"uk": "Видалити цю розмову?", "it": "Eliminare questa chat?"},
    "Delete": {"uk": "Видалити", "it": "Elimina"},
    "Settings": {"uk": "Налаштування", "it": "Impostazioni"},
    "Models": {"uk": "Моделі", "it": "Modelli"},
    "About": {"uk": "Про програму", "it": "Informazioni"},
    "Quit": {"uk": "Вийти", "it": "Esci"},
    "Message Lanterna…": {"uk": "Напиши Lanterna…", "it": "Scrivi a Lanterna…"},
    "Thinking…": {"uk": "Думаю…", "it": "Sto pensando…"},
    "Hi, {name}! Ask me anything.": {"uk": "Привіт, {name}! Питай що завгодно.", "it": "Ciao, {name}! Chiedimi quello che vuoi."},
    "Hi! Ask me anything.": {"uk": "Привіт! Питай що завгодно.", "it": "Ciao! Chiedimi quello che vuoi."},
    "Wait for the reply to finish.": {"uk": "Зачекай, доки відповідь закінчиться.", "it": "Aspetta che la risposta finisca."},
    "No working key. Add one in Settings (Ctrl+S).": {"uk": "Немає робочого ключа. Додай його в Налаштуваннях (Ctrl+S).", "it": "Nessuna chiave valida. Aggiungine una nelle Impostazioni (Ctrl+S)."},
    "Language": {"uk": "Мова", "it": "Lingua"},
    "Name": {"uk": "Ім'я", "it": "Nome"},
    "Keys": {"uk": "Ключі", "it": "Chiavi"},
    "Add": {"uk": "Додати", "it": "Aggiungi"},
    "Change": {"uk": "Змінити", "it": "Cambia"},
    "Remove": {"uk": "Прибрати", "it": "Rimuovi"},
    "not set": {"uk": "немає", "it": "non impostata"},
    "Show models": {"uk": "Показати моделі", "it": "Mostra modelli"},
    "Free models right now": {"uk": "Безкоштовні моделі зараз", "it": "Modelli gratuiti adesso"},
    "Search again": {"uk": "Шукати знову", "it": "Cerca di nuovo"},
    "Now using: {m}": {"uk": "Зараз працює: {m}", "it": "In uso ora: {m}"},
    "Star on GitHub": {"uk": "Зірка на GitHub", "it": "Stella su GitHub"},
    # stage 4: tools, files, memory, reminders
    "Checking the weather": {"uk": "Дивлюся погоду", "it": "Controllo il meteo"},
    "Searching the web": {"uk": "Шукаю в інтернеті", "it": "Cerco sul web"},
    "Reading a page": {"uk": "Читаю сторінку", "it": "Leggo una pagina"},
    "Calculating": {"uk": "Рахую", "it": "Calcolo"},
    "Counting dates": {"uk": "Рахую дати", "it": "Calcolo le date"},
    "Saving to memory": {"uk": "Запам'ятовую", "it": "Salvo in memoria"},
    "Updating memory": {"uk": "Оновлюю пам'ять", "it": "Aggiorno la memoria"},
    "Setting a reminder": {"uk": "Ставлю нагадування", "it": "Imposto un promemoria"},
    "Checking reminders": {"uk": "Дивлюся нагадування", "it": "Controllo i promemoria"},
    "Cancelling a reminder": {"uk": "Скасовую нагадування", "it": "Annullo un promemoria"},
    "Attach": {"uk": "Файл", "it": "Allega"},
    "Attach a file or photo": {"uk": "Додати файл або фото", "it": "Allega un file o una foto"},
    "Type or paste the path. Photos, PDF, Word, text and code files work.":
        {"uk": "Введи або встав шлях. Підходять фото, PDF, Word, текстові файли й код.",
         "it": "Scrivi o incolla il percorso. Vanno bene foto, PDF, Word, testo e codice."},
    "File not found.": {"uk": "Файл не знайдено.", "it": "File non trovato."},
    "To understand photos, add a free Gemini key in Settings.":
        {"uk": "Щоб розуміти фото, додай безкоштовний ключ Gemini в Налаштуваннях.",
         "it": "Per capire le foto, aggiungi una chiave Gemini gratuita nelle Impostazioni."},
    "Memory": {"uk": "Пам'ять", "it": "Memoria"},
    "Add a fact": {"uk": "Додати факт", "it": "Aggiungi un fatto"},
    "Nothing yet. Say “remember that…” in a chat.":
        {"uk": "Поки порожньо. Скажи в чаті «запам'ятай, що…».", "it": "Ancora niente. Scrivi «ricorda che…» in chat."},
    "Reminders": {"uk": "Нагадування", "it": "Promemoria"},
    "Reminder": {"uk": "Нагадування", "it": "Promemoria"},
    "No reminders. Say “remind me in 20 minutes…” in a chat.":
        {"uk": "Нагадувань немає. Скажи в чаті «нагадай через 20 хвилин…».",
         "it": "Nessun promemoria. Scrivi «ricordami tra 20 minuti…» in chat."},
}


@cache
def catalog(lang: str) -> dict[str, str | list[str]]:
    """English text -> translation: uk/it from _T, the others from locale/<lang>.json, English only the forms of
    strings with a count (_EN). The window app gets it whole, so a string translated only on the Python side
    still shows translated there."""
    if lang == "en":
        return dict(_EN)
    if lang not in FILE_LANGS:
        return {k: v[lang] for k, v in _T.items() if lang in v}
    try:
        return json.loads((Path(__file__).with_name("locale") / f"{lang}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


# A string with a count can have a list of forms instead of one text: [one, other], and in uk and pl
# [one, few, many] ("1 файл", "3 файли", "5 файлів"). The count is the n= (or count=) of t(). The window
# picks the same form (plural() in app.js).
FORMS = {"uk": 3, "pl": 3}                          # the others: 2


def plural(n: int, lang: str) -> int:
    """Which form a whole number takes, as CLDR counts: 0 = one; uk and pl: 1 = few (2-4, but not 12-14),
    2 = many (5-20, 25…, and 11-14); the other languages: 1 = everything but one (French: 0 is one too)."""
    n = abs(int(n))
    d, h = n % 10, n % 100
    if lang in ("uk", "pl"):
        if (n == 1) if lang == "pl" else (d == 1 and h != 11):
            return 0
        return 1 if 2 <= d <= 4 and not 12 <= h <= 14 else 2
    return 0 if n == 1 or (n == 0 and lang == "fr") else 1


def _count(v) -> int:
    """The count a placeholder holds: a number, or a number already written as text ("1 059")."""
    try:
        return abs(int(v))
    except (TypeError, ValueError):
        digits = "".join(c for c in str(v) if c.isdigit())
        return int(digits) if digits else 0


def _raw(text: str, lang: str) -> str | list[str]:
    if lang == "en":
        return _EN.get(text, text)
    if lang in FILE_LANGS:
        return catalog(lang).get(text, text)
    return _T.get(text, {}).get(lang, text)


def forms(text: str, lang: str = "en") -> list[str]:
    """Every form of a string in a language, not filled in (a string without a count has one)."""
    s = _raw(text, lang)
    return list(s) if isinstance(s, list) else [s]


def t(text: str, lang: str = "en", **kw) -> str:
    s = _raw(text, lang)
    if isinstance(s, list):                         # the form for the count: "1 file", "2 files"
        s = s[min(plural(_count(kw.get("n", kw.get("count", 0))), lang), len(s) - 1)]
    return s.format(**kw) if kw else s


# Chat names written by a fast side model (0.5.0)
_T.update({
    "Chats": {"uk": "Розмови", "it": "Chat"},
    "Suggest what to ask next": {"uk": "Підказувати, що спитати далі", "it": "Suggerisci cosa chiedere dopo"},
    "Up to 3 buttons under an answer with follow-up questions, written by a fast online model (not Gemini, and not in Local mode). One small extra request per answer.": {"uk": "До 3 кнопок під відповіддю з наступними питаннями. Їх пише швидка онлайн-модель (не Gemini і не в локальному режимі). Один маленький додатковий запит на відповідь.", "it": "Fino a 3 pulsanti sotto la risposta con le domande successive, scritti da un modello online veloce (non Gemini, e non in modalità Locale). Una piccola richiesta in più per risposta."},
    "Older messages are summarized for the model": {"uk": "Старіші повідомлення стиснуто в короткий підсумок для моделі", "it": "I messaggi più vecchi sono riassunti per il modello"},
    "Remember long chats": {"uk": "Пам'ятати довгі чати", "it": "Ricorda le chat lunghe"},
    "When a chat gets long, a fast model writes a short summary of its older part, so Lanterna still remembers it. The summary stays on this device. One small extra request every 10 messages.": {"uk": "Коли чат стає довгим, швидка модель пише короткий підсумок його старішої частини, і Lanterna все одно це пам'ятає. Підсумок лишається на цьому пристрої. Один маленький додатковий запит на кожні 10 повідомлень.", "it": "Quando una chat diventa lunga, un modello veloce scrive un breve riassunto della parte più vecchia, così Lanterna se la ricorda ancora. Il riassunto resta su questo dispositivo. Una piccola richiesta in più ogni 10 messaggi."},
    "A short summary of the older part of this chat": {"uk": "Короткий підсумок старішої частини цього чату", "it": "Un breve riassunto della parte più vecchia di questa chat"},
    "Questions for you:": {"uk": "Кілька питань до тебе:", "it": "Qualche domanda per te:"},
    "Send answers": {"uk": "Надіслати відповіді", "it": "Invia le risposte"},
    "Skip": {"uk": "Пропустити", "it": "Salta"},
    "My answers to your questions:": {"uk": "Мої відповіді на твої питання:", "it": "Le mie risposte alle tue domande:"},
    "(skipped)": {"uk": "(пропущено)", "it": "(saltata)"},
    "Skip the questions: do it your way and tell me what you assumed.": {"uk": "Пропусти питання: зроби на свій розсуд і скажи, що ти припустив.", "it": "Salta le domande: fai come credi e dimmi cosa hai supposto."},
    "Ask before big tasks": {"uk": "Уточнювати складні задачі", "it": "Chiedi prima dei compiti grandi"},
    "Before a big task (a program, a plan, a project) the model may first ask you 1-4 short questions with options. Your answers become its instructions.": {"uk": "Перед великою задачею (програма, план, проєкт) модель може спершу поставити 1–4 короткі питання з варіантами. Твої відповіді стають її інструкцією.", "it": "Prima di un compito grande (un programma, un piano, un progetto) il modello può farti 1-4 brevi domande con opzioni. Le tue risposte diventano le sue istruzioni."},
    "Edit": {"uk": "Змінити", "it": "Modifica"},
    "Save chat": {"uk": "Зберегти чат", "it": "Salva la chat"},
    "Saved to {name}": {"uk": "Збережено: {name}", "it": "Salvato: {name}"},
    "Show in folder": {"uk": "Показати в папці", "it": "Mostra nella cartella"},
    "Save a backup of all chats": {"uk": "Зберегти копію всіх чатів", "it": "Salva una copia di tutte le chat"},
    "All chats, memory and reminders in one JSON file in Downloads. It is plain text: keep it somewhere safe.": {"uk": "Усі чати, пам'ять і нагадування в одному JSON-файлі в Завантаженнях. Це звичайний текст: зберігай його в надійному місці.", "it": "Tutte le chat, la memoria e i promemoria in un file JSON in Download. È testo semplice: tienilo in un posto sicuro."},
    "Nothing to save yet.": {"uk": "Поки нема чого зберігати.", "it": "Ancora niente da salvare."},
    "Saved from Lanterna on {date}": {"uk": "Збережено з Lanterna {date}", "it": "Salvato da Lanterna il {date}"},
    "You": {"uk": "Ти", "it": "Tu"},
    "Remembered: {fact}": {"uk": "Запам'ятала: {fact}", "it": "Ho memorizzato: {fact}"},
    "Removed from memory.": {"uk": "Прибрала з пам'яті.", "it": "Tolto dalla memoria."},
    "Learn about me from chats": {"uk": "Запам'ятовувати про мене з чатів", "it": "Impara su di me dalle chat"},
    "When you tell something about yourself (job, city, what you like), a fast model adds it to Memory. You see each new fact and can undo it. Never passwords or numbers. Off by default.": {"uk": "Коли ти розповідаєш щось про себе (робота, місто, що любиш), швидка модель додає це в Пам'ять. Ти бачиш кожен новий факт і можеш його скасувати. Паролі й номери — ніколи. Вимкнено за замовчуванням.", "it": "Quando racconti qualcosa di te (lavoro, città, cosa ti piace), un modello veloce lo aggiunge alla Memoria. Vedi ogni nuovo fatto e puoi annullarlo. Mai password o numeri. Disattivato di default."},
    "Quick question": {"uk": "Швидке питання", "it": "Domanda veloce"},
    "Attach a screenshot": {"uk": "Додати знімок екрана", "it": "Allega uno screenshot"},
    "Open in Lanterna": {"uk": "Відкрити в Lanterna", "it": "Apri in Lanterna"},
    "Finish setting up Lanterna in the main window first.": {"uk": "Спершу заверши налаштування Lanterna в головному вікні.", "it": "Prima completa la configurazione di Lanterna nella finestra principale."},
    "Always at hand": {"uk": "Завжди під рукою", "it": "Sempre a portata di mano"},
    "Keep Lanterna in the tray": {"uk": "Тримати Lanterna в треї", "it": "Tieni Lanterna nell'area di notifica"},
    "Closing the window keeps Lanterna running next to the clock: reminders and regular tasks still work, and the hotkey opens a quick question. Quit from the tray icon's menu.": {"uk": "Коли закриваєш вікно, Lanterna лишається працювати біля годинника: нагадування й регулярні завдання працюють, а гаряча клавіша відкриває швидке питання. Вийти можна через меню значка в треї.", "it": "Chiudendo la finestra Lanterna resta attiva accanto all'orologio: promemoria e attività regolari funzionano e il tasto rapido apre una domanda veloce. Esci dal menu dell'icona."},
    "Start with Windows": {"uk": "Запускати разом з Windows", "it": "Avvia con Windows"},
    "Lanterna starts hidden in the tray when you sign in to Windows.": {"uk": "Lanterna запускається прихованою в треї, коли ти входиш у Windows.", "it": "Lanterna si avvia nascosta nell'area di notifica quando accedi a Windows."},
    "Quick question hotkey": {"uk": "Гаряча клавіша швидкого питання", "it": "Tasto rapido per la domanda veloce"},
    "Another app already uses this hotkey. Pick another one.": {"uk": "Цю комбінацію вже зайняла інша програма. Вибери іншу.", "it": "Un'altra app usa già questa combinazione. Scegline un'altra."},
    "Off": {"uk": "Вимкнено", "it": "Disattivato"},
    "Open Lanterna": {"uk": "Відкрити Lanterna", "it": "Apri Lanterna"},
    "Ask about my screen": {"uk": "Спитати про мій екран", "it": "Chiedi del mio schermo"},
    "Lanterna keeps running in the tray. To quit, right-click its icon and choose Quit.": {"uk": "Lanterna працює далі в треї. Щоб вийти, клацни правою кнопкою по значку й вибери «Вийти».", "it": "Lanterna resta attiva nell'area di notifica. Per uscire, clic destro sull'icona e scegli Esci."},
    "Regular tasks": {"uk": "Регулярні завдання", "it": "Attività regolari"},
    "Lanterna does these on its own and sends you the result. They run while Lanterna is open or in the tray and stay on this computer.": {"uk": "Lanterna виконує їх сама й надсилає тобі результат. Вони працюють, поки Lanterna відкрита або в треї, і лишаються на цьому комп'ютері.", "it": "Lanterna le svolge da sola e ti manda il risultato. Funzionano mentre Lanterna è aperta o nell'area di notifica e restano su questo computer."},
    "No regular tasks. Say “every morning at 8 tell me the weather” in a chat, or add one here.": {"uk": "Регулярних завдань немає. Напиши в чаті «щоранку о 8 кажи погоду» або додай тут.", "it": "Nessuna attività regolare. Scrivi in chat «ogni mattina alle 8 dimmi il meteo» o aggiungine una qui."},
    "Add a task": {"uk": "Додати завдання", "it": "Aggiungi un'attività"},
    "What should Lanterna do? For example: the weather in Kyiv for today": {"uk": "Що має робити Lanterna? Наприклад: погода в Києві на сьогодні", "it": "Cosa deve fare Lanterna? Per esempio: il meteo di oggi a Roma"},
    "Only tell me if… (optional), for example: it will rain": {"uk": "Казати, тільки якщо… (необов'язково), наприклад: буде дощ", "it": "Dimmelo solo se… (facoltativo), per esempio: pioverà"},
    "Run now": {"uk": "Запустити зараз", "it": "Esegui ora"},
    "Pause": {"uk": "Пауза", "it": "Pausa"},
    "Resume": {"uk": "Продовжити", "it": "Riprendi"},
    "paused": {"uk": "на паузі", "it": "in pausa"},
    "next: {time}": {"uk": "наступне: {time}", "it": "prossima: {time}"},
    "Nothing to tell this time.": {"uk": "Цього разу нема про що казати.", "it": "Niente da dire questa volta."},
    "You already have 10 regular tasks. Delete one first.": {"uk": "У тебе вже 10 регулярних завдань. Спершу видали одне.", "it": "Hai già 10 attività regolari. Prima eliminane una."},
    "The task didn't work this time. Check the internet and the model keys.": {"uk": "Цього разу завдання не вдалося. Перевір інтернет і ключі моделей.", "it": "Questa volta l'attività non è riuscita. Controlla internet e le chiavi dei modelli."},
    "Every day": {"uk": "Щодня", "it": "Ogni giorno"},
    "On weekdays": {"uk": "По буднях", "it": "Nei giorni feriali"},
    "Every week": {"uk": "Щотижня", "it": "Ogni settimana"},
    "Every hour": {"uk": "Щогодини", "it": "Ogni ora"},
    "Every day at {time}": {"uk": "Щодня о {time}", "it": "Ogni giorno alle {time}"},
    "On weekdays at {time}": {"uk": "По буднях о {time}", "it": "Nei giorni feriali alle {time}"},
    "Every {day} at {time}": {"uk": "{day} о {time}", "it": "{day} alle {time}"},
    "Every hour at :{mm}": {"uk": "Щогодини о :{mm}", "it": "Ogni ora al minuto {mm}"},
    "Regular task": {"uk": "Регулярне завдання", "it": "Attività regolare"},
    "Adding a regular task: {x}": {"uk": "Додаю регулярне завдання: {x}", "it": "Aggiungo un'attività regolare: {x}"},
    "Looking at the regular tasks": {"uk": "Дивлюся регулярні завдання", "it": "Guardo le attività regolari"},
    "Deleting a regular task": {"uk": "Видаляю регулярне завдання", "it": "Elimino un'attività regolare"},
    "Adding a regular task": {"uk": "Додаю регулярне завдання", "it": "Aggiungo un'attività regolare"},
    "Checking regular tasks": {"uk": "Перевіряю регулярні завдання", "it": "Controllo le attività regolari"},
    "Monday": {"uk": "понеділок", "it": "lunedì"},
    "Tuesday": {"uk": "вівторок", "it": "martedì"},
    "Wednesday": {"uk": "середа", "it": "mercoledì"},
    "Thursday": {"uk": "четвер", "it": "giovedì"},
    "Friday": {"uk": "п'ятниця", "it": "venerdì"},
    "Saturday": {"uk": "субота", "it": "sabato"},
    "Sunday": {"uk": "неділя", "it": "domenica"},
    "Voice input": {"uk": "Голосове введення", "it": "Input vocale"},
    "Press the microphone next to the message box (or F2), speak, and press it again: your words appear in the box.": {"uk": "Натисни мікрофон біля поля повідомлення (або F2), скажи, що треба, і натисни ще раз: слова з'являться в полі.", "it": "Premi il microfono accanto al riquadro del messaggio (o F2), parla e premilo di nuovo: le parole appaiono nel riquadro."},
    "Online (Groq Whisper)": {"uk": "Онлайн (Groq Whisper)", "it": "Online (Groq Whisper)"},
    "Fast and accurate. Your recording goes to Groq to be turned into text. Needs the Groq key.": {"uk": "Швидко й точно. Запис іде на Groq, щоб перетворитися на текст. Потрібен ключ Groq.", "it": "Veloce e preciso. La registrazione va a Groq per diventare testo. Serve la chiave Groq."},
    "On this computer (whisper.cpp)": {"uk": "На цьому комп'ютері (whisper.cpp)", "it": "Su questo computer (whisper.cpp)"},
    "Nothing leaves your PC. A one-time download: the speech engine and a model. Slower on older computers.": {"uk": "Нічого не залишає твій ПК. Одноразове завантаження: рушій мовлення і модель. На старих комп'ютерах повільніше.", "it": "Nulla lascia il tuo PC. Un download una tantum: il motore vocale e un modello. Più lento sui computer vecchi."},
    "Speech model": {"uk": "Модель мовлення", "it": "Modello vocale"},
    "Quick ({mb} MB)": {"uk": "Швидка ({mb} МБ)", "it": "Veloce ({mb} MB)"},
    "Better ({mb} MB)": {"uk": "Краща ({mb} МБ)", "it": "Migliore ({mb} MB)"},
    "Best, slow without a strong PC ({mb} MB)": {"uk": "Найкраща, повільна без потужного ПК ({mb} МБ)", "it": "La migliore, lenta senza un PC potente ({mb} MB)"},
    "Ready. Everything is on this computer.": {"uk": "Готово. Усе на цьому комп'ютері.", "it": "Pronto. Tutto è su questo computer."},
    "Download ({mb} MB)": {"uk": "Завантажити ({mb} МБ)", "it": "Scarica ({mb} MB)"},
    "Downloading… {done} of {total} MB": {"uk": "Завантажую… {done} з {total} МБ", "it": "Scarico… {done} di {total} MB"},
    "The download didn't work. Check the internet and try again.": {"uk": "Завантаження не вдалося. Перевір інтернет і спробуй ще раз.", "it": "Il download non è riuscito. Controlla internet e riprova."},
    "There is no ready speech engine for this system. Install whisper.cpp (the whisper-cli command) and Lanterna will use it.": {"uk": "Для цієї системи немає готового рушія мовлення. Встанови whisper.cpp (команда whisper-cli), і Lanterna ним скористається.", "it": "Per questo sistema non c'è un motore vocale pronto. Installa whisper.cpp (il comando whisper-cli) e Lanterna lo userà."},
    "Voice input (F2)": {"uk": "Голосове введення (F2)", "it": "Input vocale (F2)"},
    "Stop and turn into text": {"uk": "Зупинити й перетворити на текст", "it": "Ferma e trasforma in testo"},
    "Turn on voice input in Settings first.": {"uk": "Спершу ввімкни голосове введення в Налаштуваннях.", "it": "Prima attiva l'input vocale nelle Impostazioni."},
    "Download the speech engine in Settings → Voice input first.": {"uk": "Спершу завантаж рушій мовлення в Налаштуваннях → Голосове введення.", "it": "Prima scarica il motore vocale in Impostazioni → Input vocale."},
    "Online voice input needs the Groq key (Settings → Keys).": {"uk": "Для онлайн-голосу потрібен ключ Groq (Налаштування → Ключі).", "it": "L'input vocale online richiede la chiave Groq (Impostazioni → Chiavi)."},
    "No microphone found.": {"uk": "Мікрофон не знайдено.", "it": "Nessun microfono trovato."},
    "Couldn't reach the speech service. Check the internet.": {"uk": "Не вдалося зв'язатися зі службою мовлення. Перевір інтернет.", "it": "Impossibile raggiungere il servizio vocale. Controlla internet."},
    "The speech engine didn't work this time.": {"uk": "Цього разу рушій мовлення не спрацював.", "it": "Questa volta il motore vocale non ha funzionato."},
    "I didn't hear anything. Try again a bit closer to the microphone.": {"uk": "Я нічого не почула. Спробуй ще раз трохи ближче до мікрофона.", "it": "Non ho sentito niente. Riprova un po' più vicino al microfono."},
    "Listening… Press F2 again to stop.": {"uk": "Слухаю… Натисни F2 ще раз, щоб зупинити.", "it": "Ascolto… Premi di nuovo F2 per fermare."},
    "Turning speech into text…": {"uk": "Перетворюю мовлення на текст…", "it": "Trasformo la voce in testo…"},
    "MCP servers": {"uk": "MCP-сервери", "it": "Server MCP"},
    "Add outside tools made by other people: a program on this computer or a web address. Lanterna asks before each use of a tool.": {"uk": "Додай сторонні інструменти, які зробили інші люди: програму на цьому комп'ютері або вебадресу. Lanterna питає перед кожним використанням інструмента.", "it": "Aggiungi strumenti esterni fatti da altre persone: un programma su questo computer o un indirizzo web. Lanterna chiede prima di ogni uso di uno strumento."},
    "Use MCP servers": {"uk": "Використовувати MCP-сервери", "it": "Usa i server MCP"},
    "Off by default. Turning it on first shows what can go wrong.": {"uk": "Типово вимкнено. Перед увімкненням покаже, що може піти не так.", "it": "Disattivato di default. Prima di attivarlo mostra cosa può andare storto."},
    "Before you turn on MCP servers": {"uk": "Перш ніж увімкнути MCP-сервери", "it": "Prima di attivare i server MCP"},
    "MCP servers are made by other people, not by Lanterna. Add only servers you trust: from the official MCP list or from a company you already use.": {"uk": "MCP-сервери роблять інші люди, не Lanterna. Додавай лише ті, яким довіряєш: з офіційного списку MCP або від компанії, якою вже користуєшся.", "it": "I server MCP sono fatti da altre persone, non da Lanterna. Aggiungi solo quelli di cui ti fidi: dalla lista ufficiale MCP o da un'azienda che già usi."},
    "A program server runs on your computer with your rights: it can read and change your files and use the internet.": {"uk": "Сервер-програма працює на твоєму комп'ютері з твоїми правами: може читати й змінювати файли та користуватися інтернетом.", "it": "Un server-programma gira sul tuo computer con i tuoi permessi: può leggere e modificare i file e usare internet."},
    "What a tool is asked goes to that server. A web address gets it over the internet.": {"uk": "Те, що просять в інструмента, йде на цей сервер. Вебадреса отримує це через інтернет.", "it": "Ciò che si chiede a uno strumento va a quel server. Un indirizzo web lo riceve via internet."},
    "A server can send back text that tries to trick the assistant. Lanterna marks it as outside data, but read each card before you confirm.": {"uk": "Сервер може повернути текст, що намагається обдурити асистента. Lanterna позначає його як сторонні дані, але читай кожну картку перед підтвердженням.", "it": "Un server può restituire testo che cerca di ingannare l'assistente. Lanterna lo segna come dati esterni, ma leggi ogni scheda prima di confermare."},
    "Before every tool call Lanterna shows a card and waits for your Confirm, unless you let that tool run without asking.": {"uk": "Перед кожним викликом інструмента Lanterna показує картку й чекає твого «Підтвердити», якщо ти не дозволив цьому інструменту працювати без питань.", "it": "Prima di ogni chiamata a uno strumento Lanterna mostra una scheda e aspetta la tua conferma, a meno che tu non abbia permesso a quello strumento di funzionare senza chiedere."},
    "Keys and tokens for servers are kept in the system's secure store, not in files.": {"uk": "Ключі й токени для серверів зберігаються в захищеному сховищі системи, а не у файлах.", "it": "Chiavi e token dei server restano nell'archivio sicuro del sistema, non nei file."},
    "I understand the risks": {"uk": "Я розумію ризики", "it": "Capisco i rischi"},
    "Turn on": {"uk": "Увімкнути", "it": "Attiva"},
    "Add a server": {"uk": "Додати сервер", "it": "Aggiungi un server"},
    "A program on this computer": {"uk": "Програма на цьому комп'ютері", "it": "Un programma su questo computer"},
    "A web address": {"uk": "Вебадреса", "it": "Un indirizzo web"},
    "Name, for example: Memory": {"uk": "Назва, наприклад: Пам'ять", "it": "Nome, per esempio: Memoria"},
    "Command, for example: npx -y @modelcontextprotocol/server-memory": {"uk": "Команда, наприклад: npx -y @modelcontextprotocol/server-memory", "it": "Comando, per esempio: npx -y @modelcontextprotocol/server-memory"},
    "Key variable (optional), for example: GITHUB_TOKEN": {"uk": "Змінна для ключа (необов'язково), наприклад: GITHUB_TOKEN", "it": "Variabile della chiave (facoltativa), per esempio: GITHUB_TOKEN"},
    "Key or token (optional)": {"uk": "Ключ або токен (необов'язково)", "it": "Chiave o token (facoltativo)"},
    "Or paste the JSON from the server's page ({\"mcpServers\": …})": {"uk": "Або встав JSON зі сторінки сервера ({\"mcpServers\": …})", "it": "Oppure incolla il JSON dalla pagina del server ({\"mcpServers\": …})"},
    "Add from JSON": {"uk": "Додати з JSON", "it": "Aggiungi dal JSON"},
    "Add this server?": {"uk": "Додати цей сервер?", "it": "Aggiungere questo server?"},
    "Lanterna will start this program with your rights each time it opens:": {"uk": "Lanterna запускатиме цю програму з твоїми правами щоразу, коли відкривається:", "it": "Lanterna avvierà questo programma con i tuoi permessi ogni volta che si apre:"},
    "Lanterna will send tool requests to this address:": {"uk": "Lanterna надсилатиме запити інструментів на цю адресу:", "it": "Lanterna invierà le richieste degli strumenti a questo indirizzo:"},
    "Add it only if you trust where it comes from.": {"uk": "Додавай, лише якщо довіряєш джерелу.", "it": "Aggiungilo solo se ti fidi della fonte."},
    "{n} tools": {"uk": ["{n} інструмент", "{n} інструменти", "{n} інструментів"], "it": ["{n} strumento", "{n} strumenti"]},
    "Starting…": {"uk": "Запускаю…", "it": "Avvio…"},
    "Didn't start: {error}": {"uk": "Не запустився: {error}", "it": "Non è partito: {error}"},
    "Tools: tick the ones that may run without asking": {"uk": "Інструменти: познач ті, що можуть працювати без питань", "it": "Strumenti: spunta quelli che possono funzionare senza chiedere"},
    "Restart": {"uk": "Перезапустити", "it": "Riavvia"},
    "No servers yet.": {"uk": "Серверів ще немає.", "it": "Ancora nessun server."},
    "Added: {n}": {"uk": "Додано: {n}", "it": "Aggiunti: {n}"},
    "MCP servers are off.": {"uk": "MCP-сервери вимкнено.", "it": "I server MCP sono disattivati."},
    "Up to 12 servers.": {"uk": "Не більше 12 серверів.", "it": "Al massimo 12 server."},
    "Use an https:// address (http:// only for localhost).": {"uk": "Використовуй адресу https:// (http:// лише для localhost).", "it": "Usa un indirizzo https:// (http:// solo per localhost)."},
    "Type the command that starts the server.": {"uk": "Введи команду, яка запускає сервер.", "it": "Scrivi il comando che avvia il server."},
    "Name the variable for the key, for example GITHUB_TOKEN.": {"uk": "Вкажи назву змінної для ключа, наприклад GITHUB_TOKEN.", "it": "Indica il nome della variabile per la chiave, per esempio GITHUB_TOKEN."},
    "That isn't valid JSON.": {"uk": "Це не схоже на правильний JSON.", "it": "Non è un JSON valido."},
    "No servers found in that JSON.": {"uk": "У цьому JSON немає серверів.", "it": "Nessun server trovato in quel JSON."},
    "Command or https:// address": {"uk": "Команда або адреса https://", "it": "Comando o indirizzo https://"},
    "Name (optional)": {"uk": "Назва (необов'язково)", "it": "Nome (facoltativo)"},
    "Turn off": {"uk": "Вимкнути MCP-сервери", "it": "Disattiva i server MCP"},
    "MCP servers are made by other people. A program server runs with your rights (files, internet); what a tool is asked goes to that server; a server can send text that tries to trick the assistant. Lanterna asks before every call. Turn on?": {"uk": "MCP-сервери роблять інші люди. Сервер-програма працює з твоїми правами (файли, інтернет); те, що просять в інструмента, йде на цей сервер; сервер може повернути текст, що намагається обдурити асистента. Lanterna питає перед кожним викликом. Увімкнути?", "it": "I server MCP sono fatti da altre persone. Un server-programma gira con i tuoi permessi (file, internet); ciò che si chiede a uno strumento va a quel server; un server può restituire testo che cerca di ingannare l'assistente. Lanterna chiede prima di ogni chiamata. Attivare?"},
    "Use {name}": {"uk": "Використати {name}", "it": "Usa {name}"},
    "Used {name}": {"uk": "Використано {name}", "it": "Usato {name}"},
    "MCP server: {s}": {"uk": "MCP-сервер: {s}", "it": "Server MCP: {s}"},
    "a web address": {"uk": "вебадреса", "it": "un indirizzo web"},
    "a program on this computer": {"uk": "програма на цьому комп'ютері", "it": "un programma su questo computer"},
    "What goes to the server:": {"uk": "Що піде на сервер:", "it": "Cosa va al server:"},
    "Another app already uses {old}, so the quick question opens with {new}. You can change it in Settings.": {"uk": "{old} уже зайняла інша програма, тож швидке питання відкривається через {new}. Змінити можна в Налаштуваннях.", "it": "Un'altra app usa già {old}, quindi la domanda veloce si apre con {new}. Puoi cambiarla nelle Impostazioni."},
    "Search chats": {"uk": "Пошук у чатах", "it": "Cerca nelle chat"},
    "Found: {n}": {"uk": "Знайдено: {n}", "it": "Trovate: {n}"},
    "Nothing found.": {"uk": "Нічого не знайдено.", "it": "Nessun risultato."},
    "Text you copied": {"uk": "Скопійований текст", "it": "Testo copiato"},
    "Translate": {"uk": "Переклади", "it": "Traduci"},
    "Explain": {"uk": "Поясни", "it": "Spiega"},
    "Fix mistakes": {"uk": "Виправ помилки", "it": "Correggi gli errori"},
    "The text was cut to the first {n} characters.": {"uk": "Текст обрізано до перших {n} символів.", "it": "Il testo è stato tagliato ai primi {n} caratteri."},
    "Offer help with text you just copied": {"uk": "Пропонувати допомогу зі щойно скопійованим текстом", "it": "Offri aiuto con il testo appena copiato"},
    "Copy some text, then press the hotkey: the quick window offers Translate, Explain and Fix mistakes. Lanterna looks at the clipboard only at that moment, and sends nothing until you press a button.": {"uk": "Скопіюй текст і натисни гарячу клавішу: швидке вікно запропонує «Переклади», «Поясни» і «Виправ помилки». Lanterna дивиться в буфер обміну лише в цю мить і нічого не надсилає, поки не натиснеш кнопку.", "it": "Copia del testo e premi la scorciatoia: la finestra veloce propone Traduci, Spiega e Correggi gli errori. Lanterna guarda gli appunti solo in quel momento e non invia nulla finché non premi un pulsante."},
    "Translate this text into English. If it is already in English, translate it into the language I usually write in. Answer with the translation only:": {"uk": "Переклади цей текст українською. Якщо він уже українською — переклади англійською. Відповідай лише перекладом:", "it": "Traduci questo testo in italiano. Se è già in italiano, traducilo in inglese. Rispondi solo con la traduzione:"},
    "Explain simply what this text means:": {"uk": "Поясни простими словами, що означає цей текст:", "it": "Spiega in modo semplice cosa significa questo testo:"},
    "Fix the spelling and grammar in this text. Keep its language and meaning, and answer with the corrected text only:": {"uk": "Виправ правопис і граматику в цьому тексті. Збережи мову й зміст і відповідай лише виправленим текстом:", "it": "Correggi ortografia e grammatica in questo testo. Mantieni lingua e significato e rispondi solo con il testo corretto:"},
    "Files attached earlier in this chat (again): {names}": {"uk": "Файли, прикріплені раніше в цьому чаті (знову): {names}", "it": "File allegati prima in questa chat (di nuovo): {names}"},
    "Couldn't do the regular task “{task}” this time. Lanterna will try again next time.": {"uk": "Цього разу не вдалося виконати регулярне завдання «{task}». Lanterna спробує наступного разу.", "it": "Questa volta non è stato possibile fare l'attività regolare «{task}». Lanterna riproverà la prossima volta."},
    "All free models are out of limits for now. The first one is back in about {time}.": {"uk": "Усі безкоштовні моделі поки вичерпали ліміт. Перша повернеться приблизно через {time}.", "it": "Tutti i modelli gratuiti sono al limite per ora. Il primo torna tra circa {time}."},
    "Tip: add a key for one more free service (Settings → Keys) to get more answers a day.": {"uk": "Порада: додай ключ ще одного безкоштовного сервісу (Налаштування → Ключі), і відповідей на день стане більше.", "it": "Consiglio: aggiungi la chiave di un altro servizio gratuito (Impostazioni → Chiavi) per avere più risposte al giorno."},
    "{h} h {m} min": {"uk": "{h} год {m} хв", "it": "{h} h {m} min"},
    "{m} min": {"uk": "{m} хв", "it": "{m} min"},
    "Every month": {"uk": "Щомісяця", "it": "Ogni mese"},
    "Snooze 10 min": {"uk": "Відкласти на 10 хв", "it": "Rimanda di 10 min"},
    "I'll remind you again in 10 minutes.": {"uk": "Нагадаю ще раз за 10 хвилин.", "it": "Te lo ricordo di nuovo tra 10 minuti."},
    "F8: snooze 10 min": {"uk": "F8 — відкласти на 10 хв", "it": "F8: rimanda di 10 min"},
    "{place}: {min}…{max}°C, chance of rain {rain}%": {"uk": "{place}: {min}…{max}°C, імовірність дощу {rain}%", "it": "{place}: {min}…{max}°C, probabilità di pioggia {rain}%"},
    "Couldn't get the weather for {place} right now.": {"uk": "Зараз не вдалося дізнатися погоду для {place}.", "it": "Ora non riesco a sapere il meteo per {place}."},
    "Good morning, {name}!": {"uk": "Доброго ранку, {name}!", "it": "Buongiorno, {name}!"},
    "Good morning!": {"uk": "Доброго ранку!", "it": "Buongiorno!"},
    "Today is {day}.": {"uk": "Сьогодні {day}.", "it": "Oggi è {day}."},
    "Today:": {"uk": "Сьогодні:", "it": "Oggi:"},
    "Today": {"uk": "Сьогодні", "it": "Oggi"},
    "Nothing planned for today.": {"uk": "На сьогодні нічого не заплановано.", "it": "Niente in programma per oggi."},
    "Add a reminder": {"uk": "Додати нагадування", "it": "Aggiungi un promemoria"},
    "Remind me": {"uk": "Нагадай мені", "it": "Ricordami"},
    "Clear sky": {"uk": "Ясно", "it": "Sereno"},
    "Partly cloudy": {"uk": "Мінлива хмарність", "it": "Parzialmente nuvoloso"},
    "Cloudy": {"uk": "Хмарно", "it": "Nuvoloso"},
    "Fog": {"uk": "Туман", "it": "Nebbia"},
    "Rain": {"uk": "Дощ", "it": "Pioggia"},
    "Snow": {"uk": "Сніг", "it": "Neve"},
    "Thunderstorm": {"uk": "Гроза", "it": "Temporale"},
    "chance of rain {n}%": {"uk": "дощ {n}%", "it": "pioggia {n}%"},
    "Morning summary": {"uk": "Ранкове зведення", "it": "Riepilogo del mattino"},
    "Once a day at this time: the weather in your city, today's reminders and regular tasks. Made on this computer without a model; only the weather is asked from Open-Meteo.": {"uk": "Раз на день у цей час: погода у твоєму місті, нагадування і регулярні завдання на сьогодні. Складається на цьому комп'ютері без моделі; лише погоду Lanterna питає в Open-Meteo.", "it": "Una volta al giorno a quest'ora: il meteo nella tua città, i promemoria e le attività regolari di oggi. Fatto su questo computer senza modello; solo il meteo viene chiesto a Open-Meteo."},
    "City for the weather (optional)": {"uk": "Місто для погоди (необов'язково)", "it": "Città per il meteo (facoltativo)"},
    "Show it now": {"uk": "Показати зараз", "it": "Mostra ora"},
    "Saved": {"uk": "Збережено", "it": "Salvato"},
    "Converting currency": {"uk": "Рахую валюту", "it": "Converto la valuta"},
    "Converting units": {"uk": "Переводжу одиниці", "it": "Converto le unità"},
    "Turning audio into text": {"uk": "Перетворюю аудіо на текст", "it": "Trascrivo l'audio"},
    "{name}: this audio format can be turned into text only online (Groq). Save it as MP3 or WAV, or switch voice input to Groq in Settings.": {"uk": "{name}: цей формат аудіо можна перетворити на текст лише онлайн (Groq). Збережи його як MP3 або WAV, або вибери Groq у Налаштуваннях → Голосове введення.", "it": "{name}: questo formato audio si può trascrivere solo online (Groq). Salvalo come MP3 o WAV, oppure scegli Groq nelle Impostazioni → Input vocale."},
    "To turn an audio file into text, set up voice input in Settings → Voice input (online with Groq, or on this computer).": {"uk": "Щоб перетворити аудіофайл на текст, налаштуй голосове введення в Налаштуваннях → Голосове введення (онлайн через Groq або на цьому комп'ютері).", "it": "Per trascrivere un file audio, configura l'input vocale in Impostazioni → Input vocale (online con Groq o su questo computer)."},
    "Couldn't turn {name} into text: {error}": {"uk": "Не вдалося перетворити {name} на текст: {error}", "it": "Non sono riuscito a trascrivere {name}: {error}"},
    "(no speech found)": {"uk": "(мовлення не знайдено)", "it": "(nessun parlato trovato)"},
    "Read aloud": {"uk": "Прочитати вголос", "it": "Leggi ad alta voce"},
    "Reading aloud": {"uk": "Читання вголос", "it": "Lettura ad alta voce"},
    "Download Piper first: Settings → Reading aloud.": {"uk": "Спершу завантаж Piper: Налаштування → Читання вголос.", "it": "Prima scarica Piper: Impostazioni → Lettura ad alta voce."},
    "Couldn't read it aloud this time.": {"uk": "Цього разу не вдалося прочитати вголос.", "it": "Questa volta non sono riuscito a leggerlo."},
    "Piper can't work in a folder whose name has non-Latin letters. Choose Windows voices in Settings → Reading aloud.": {"uk": "Piper не працює в папці, у назві якої є не латинські літери. Вибери голоси Windows у Налаштуваннях → Читання вголос.", "it": "Piper non funziona in una cartella con lettere non latine nel nome. Scegli le voci di Windows in Impostazioni → Lettura ad alta voce."},
    "This window can't speak. Choose Piper in Settings → Reading aloud.": {"uk": "Це вікно не вміє говорити. Вибери Piper у Налаштуваннях → Читання вголос.", "it": "Questa finestra non sa parlare. Scegli Piper in Impostazioni → Lettura ad alta voce."},
    "There is no Windows voice for this language. Add one in Windows Settings → Time & language → Speech, or choose Piper in Settings → Reading aloud.": {"uk": "Для цієї мови немає голосу Windows. Додай його в Параметрах Windows → Час і мова → Мовлення або вибери Piper у Налаштуваннях → Читання вголос.", "it": "Non c'è una voce di Windows per questa lingua. Aggiungila in Impostazioni di Windows → Data/ora e lingua → Voce, oppure scegli Piper in Impostazioni → Lettura ad alta voce."},
    "Press {i} under an answer to hear it. Code and links are skipped.": {"uk": "Натисни {i} під відповіддю, щоб її почути. Код і посилання пропускаються.", "it": "Premi {i} sotto una risposta per ascoltarla. Codice e link vengono saltati."},
    "Windows voices": {"uk": "Голоси Windows", "it": "Voci di Windows"},
    "The voices already on your computer. Nothing to download, works offline. More voices: Windows Settings → Time & language → Speech.": {"uk": "Голоси, які вже є на комп'ютері. Нічого не треба завантажувати, працює без інтернету. Більше голосів: Параметри Windows → Час і мова → Мовлення.", "it": "Le voci già presenti sul computer. Niente da scaricare, funziona offline. Altre voci: Impostazioni di Windows → Data/ora e lingua → Voce."},
    "The voices already on your computer. Nothing to download, works offline.": {"uk": "Голоси, які вже є на комп'ютері. Нічого не треба завантажувати, працює без інтернету.", "it": "Le voci già presenti sul computer. Niente da scaricare, funziona offline."},
    "Piper (natural voices)": {"uk": "Piper (природні голоси)", "it": "Piper (voci naturali)"},
    "A separate free program with more natural voices, offline after a one-time download from its own page. It has its own license (GPL), so it is not part of Lanterna.": {"uk": "Окрема безкоштовна програма з природнішими голосами. Працює без інтернету після одноразового завантаження з її власної сторінки. У неї своя ліцензія (GPL), тому вона не входить до Lanterna.", "it": "Un programma gratuito separato con voci più naturali, offline dopo un unico download dalla sua pagina. Ha una sua licenza (GPL), quindi non fa parte di Lanterna."},
    "Read each new answer aloud": {"uk": "Читати кожну нову відповідь уголос", "it": "Leggi ad alta voce ogni nuova risposta"},
    "Starts by itself when an answer is ready. Press ■ to stop.": {"uk": "Починає сама, коли відповідь готова. Натисни ■, щоб зупинити.", "it": "Parte da sola quando la risposta è pronta. Premi ■ per fermare."},
    "Try it": {"uk": "Спробувати", "it": "Prova"},
    "More voices": {"uk": "Більше голосів", "it": "Altre voci"},
    "Men's and women's voices in {n} languages. Listen to one first, then download it (20–140 MB). Everything stays on this computer.": {"uk": "Чоловічі й жіночі голоси {n} мовами. Спершу прослухай, потім завантаж (20–140 МБ). Усе лишається на цьому комп'ютері.", "it": "Voci maschili e femminili in {n} lingue. Prima ascoltale, poi scaricale (20–140 MB). Tutto resta su questo computer."},
    "Voices: {n}": {"uk": "Голосів: {n}", "it": "Voci: {n}"},
    "high quality": {"uk": "висока якість", "it": "alta qualità"},
    "{mb} MB": {"uk": "{mb} МБ", "it": "{mb} MB"},
    "{done} of {total} MB": {"uk": "{done} з {total} МБ", "it": "{done} di {total} MB"},
    "Downloaded": {"uk": "Завантажено", "it": "Scaricata"},
    "Couldn't play the sample. Check the internet.": {"uk": "Не вдалося прослухати зразок. Перевір інтернет.", "it": "Non sono riuscito a riprodurre l'esempio. Controlla Internet."},
    "{name} is ready. It reads this language now.": {"uk": "{name}: готово. Тепер цей голос читає цією мовою.", "it": "{name}: pronta. Ora legge in questa lingua."},
    "amused": {"uk": "весело", "it": "divertito"},
    "angry": {"uk": "сердито", "it": "arrabbiato"},
    "disgusted": {"uk": "з огидою", "it": "disgustato"},
    "drunk": {"uk": "п'яно", "it": "ubriaco"},
    "neutral": {"uk": "спокійно", "it": "neutro"},
    "sleepy": {"uk": "сонно", "it": "assonnato"},
    "surprised": {"uk": "здивовано", "it": "sorpreso"},
    "whisper": {"uk": "пошепки", "it": "sussurro"},
    "Speed": {"uk": "Швидкість", "it": "Velocità"},
    "Slower": {"uk": "Повільніше", "it": "Più lenta"},
    "Normal": {"uk": "Звичайна", "it": "Normale"},
    "Faster": {"uk": "Швидше", "it": "Più veloce"},
    "Listen": {"uk": "Прослухати", "it": "Ascolta"},
    "Voice: {lang}": {"uk": "Голос: {lang}", "it": "Voce: {lang}"},
    "female voice": {"uk": "жіночий голос", "it": "voce femminile"},
    "male voice": {"uk": "чоловічий голос", "it": "voce maschile"},
    "Voice:": {"uk": "Голос:", "it": "Voce:"},
    "Speed:": {"uk": "Швидкість:", "it": "Velocità:"},
    "Piper has no ready download for this system.": {"uk": "Для цієї системи Piper не має готового завантаження.", "it": "Piper non ha un download pronto per questo sistema."},
    "Hello! This is how Lanterna sounds.": {"uk": "Привіт! Ось так звучить Lanterna.", "it": "Ciao! Ecco come suona Lanterna."},
    "Reading aloud is off. Turn it on in Settings → Reading aloud.": {"uk": "Читання вголос вимкнене. Увімкни його в Налаштуваннях → Читання вголос.", "it": "La lettura ad alta voce è spenta. Attivala in Impostazioni → Lettura ad alta voce."},
    "No speech program found. Install speech-dispatcher (spd-say), or choose Piper in Settings → Reading aloud.": {"uk": "Програму мовлення не знайдено. Встанови speech-dispatcher (spd-say) або вибери Piper у Налаштуваннях → Читання вголос.", "it": "Nessun programma vocale trovato. Installa speech-dispatcher (spd-say) o scegli Piper in Impostazioni → Lettura ad alta voce."},
    "F3 reads the last answer aloud; F3 again stops. Code and links are skipped.": {"uk": "F3 читає вголос останню відповідь; ще раз F3 — зупинка. Код і посилання пропускаються.", "it": "F3 legge ad alta voce l'ultima risposta; di nuovo F3 la ferma. Codice e link vengono saltati."},
    "System voice (spd-say)": {"uk": "Голос системи (spd-say)", "it": "Voce di sistema (spd-say)"},
    "General": {"uk": "Загальне", "it": "Generale"},
    "Voice": {"uk": "Голос", "it": "Voce"},
    "Account": {"uk": "Обліковий запис", "it": "Account"},
    "Memory and reminders": {"uk": "Пам'ять і нагадування", "it": "Memoria e promemoria"},
    "Computer and tools": {"uk": "Комп'ютер та інструменти", "it": "Computer e strumenti"},
    "Find a setting": {"uk": "Знайти налаштування", "it": "Trova un'impostazione"},
    "No setting with these words.": {"uk": "Немає налаштування з такими словами.", "it": "Nessuna impostazione con queste parole."},
    "Whole file": {"uk": "Весь файл", "it": "File intero"},
    "Long files: only the parts that fit your question go to the model. Press to send the whole file.": {"uk": "Довгі файли: моделі йдуть лише частини, що стосуються питання. Натисни, щоб надіслати весь файл.", "it": "File lunghi: al modello vanno solo le parti utili alla domanda. Premi per inviare il file intero."},
    "Only the parts of {names} that fit your question": {"uk": "Лише частини {names}, що стосуються питання", "it": "Solo le parti di {names} utili alla domanda"},
    "Exchange rates from the National Bank of Ukraine (nothing about you)": {"uk": "Курси валют від Національного банку України (нічого про тебе)", "it": "Tassi di cambio dalla Banca nazionale dell'Ucraina (niente su di te)"},
    "Second opinion": {"uk": "Друга думка", "it": "Secondo parere"},
    "The same question to another model, to compare. The first answer stays.": {"uk": "Те саме питання іншій моделі, щоб порівняти. Перша відповідь залишиться.", "it": "La stessa domanda a un altro modello, per confrontare. La prima risposta resta."},
    "No other model is free right now. Add a key for one more free service in Settings → Keys, or try later.": {"uk": "Зараз немає іншої вільної моделі. Додай ключ ще одного безкоштовного сервісу в Налаштуваннях → Ключі або спробуй пізніше.", "it": "Ora non c'è un altro modello libero. Aggiungi una chiave di un altro servizio gratuito in Impostazioni → Chiavi, o riprova più tardi."},
    "Two second opinions are enough for one question.": {"uk": "Двох других думок для одного питання досить.", "it": "Due secondi pareri bastano per una domanda."},
    "A second opinion: the same question to another model, without the first answer": {"uk": "Друга думка: те саме питання іншій моделі, без першої відповіді", "it": "Secondo parere: la stessa domanda a un altro modello, senza la prima risposta"},
    "Looking through earlier chats: {x}": {"uk": "Шукаю в минулих чатах: {x}", "it": "Cerco nelle chat precedenti: {x}"},
    "Looking through earlier chats": {"uk": "Шукаю в минулих чатах", "it": "Cerco nelle chat precedenti"},
    "Reading an earlier chat": {"uk": "Читаю минулий чат", "it": "Leggo una chat precedente"},
    "Words looked up in your earlier chats on this computer: {q}": {"uk": "Слова, які шукали в твоїх минулих чатах на цьому комп'ютері: {q}", "it": "Parole cercate nelle tue chat precedenti su questo computer: {q}"},
    "The text of your earlier chat #{id}": {"uk": "Текст твого минулого чату №{id}", "it": "Il testo della tua chat precedente n. {id}"},
    "Role of this chat": {"uk": "Роль цього чату", "it": "Ruolo di questa chat"},
    "No role": {"uk": "Без ролі", "it": "Nessun ruolo"},
    "Role": {"uk": "Роль", "it": "Ruolo"},
    "Lanterna as usual.": {"uk": "Lanterna як завжди.", "it": "Lanterna come sempre."},
    "Tutor": {"uk": "Репетитор", "it": "Tutor"},
    "Translator": {"uk": "Перекладач", "it": "Traduttore"},
    "Proofreader": {"uk": "Коректор", "it": "Correttore"},
    "Explains step by step and asks you questions instead of giving the answer straight away.": {"uk": "Пояснює крок за кроком і ставить тобі питання, а не дає відповідь одразу.", "it": "Spiega passo per passo e ti fa domande invece di dare subito la risposta."},
    "Translates every message: from your language into English, from any other into yours.": {"uk": "Перекладає кожне повідомлення: з твоєї мови англійською, з будь-якої іншої — твоєю.", "it": "Traduce ogni messaggio: dalla tua lingua in inglese, da qualsiasi altra nella tua."},
    "Corrects spelling, grammar and punctuation and lists the changes.": {"uk": "Виправляє правопис, граматику й пунктуацію та перелічує зміни.", "it": "Corregge ortografia, grammatica e punteggiatura ed elenca le modifiche."},
    "Your own instructions for every chat are in Settings → Chats.": {"uk": "Твої власні інструкції для всіх чатів — у Налаштуваннях → Чати.", "it": "Le tue istruzioni per tutte le chat sono in Impostazioni → Chat."},
    "Instructions and roles": {"uk": "Інструкції та ролі", "it": "Istruzioni e ruoli"},
    "Tell Lanterna how to answer in every chat: about you, the tone, the length. For example: “Answer briefly. I study at a technical school, explain in simple words.”": {"uk": "Скажи Lanterna, як відповідати в усіх чатах: про себе, тон, довжину. Наприклад: «Відповідай коротко. Я вчуся в технікумі, пояснюй простими словами.»", "it": "Di' a Lanterna come rispondere in tutte le chat: chi sei, il tono, la lunghezza. Per esempio: «Rispondi in breve. Studio all'istituto tecnico, spiega con parole semplici.»"},
    "Your instructions (optional)": {"uk": "Твої інструкції (необов'язково)", "it": "Le tue istruzioni (facoltativo)"},
    "A role changes how Lanterna answers in one chat: Tutor, Translator, Proofreader or one of your own helpers. Pick it with the {i} button under the message box.": {"uk": "Роль змінює, як Lanterna відповідає в одному чаті: Репетитор, Перекладач, Коректор або один із твоїх помічників. Вибери її кнопкою {i} під полем повідомлення.", "it": "Un ruolo cambia come Lanterna risponde in una chat: Tutor, Traduttore, Correttore o uno dei tuoi assistenti. Sceglilo con il pulsante {i} sotto la casella del messaggio."},
    "F6 picks the role of the open chat: Tutor, Translator, Proofreader, one of your own helpers or none.": {"uk": "F6 вибирає роль відкритого чату: Репетитор, Перекладач, Коректор, один із твоїх помічників або без ролі.", "it": "F6 sceglie il ruolo della chat aperta: Tutor, Traduttore, Correttore, uno dei tuoi assistenti o nessuno."},
    # your own helpers (roles you write yourself): the window and the terminal
    "My helpers": {"uk": "Мої помічники", "it": "I miei assistenti"},
    "New helper": {"uk": "Новий помічник", "it": "Nuovo assistente"},
    "Change the helper": {"uk": "Змінити помічника", "it": "Modifica l'assistente"},
    "Icon": {"uk": "Значок", "it": "Icona"},
    "Instructions": {"uk": "Інструкції", "it": "Istruzioni"},
    "For example: Chef": {"uk": "Наприклад: Кухар", "it": "Per esempio: Cuoco"},
    "Who it is, what it does and how it answers. For example: “You are a chef. Suggest simple recipes from what I have at home, with the steps and the time.”": {"uk": "Хто це, що робить і як відповідає. Наприклад: «Ти кухар. Пропонуй прості рецепти з того, що є вдома, з кроками й часом.»", "it": "Chi è, cosa fa e come risponde. Per esempio: «Sei un cuoco. Proponi ricette semplici con quello che ho in casa, con i passaggi e i tempi.»"},
    "Example questions (optional)": {"uk": "Приклади запитань (необов'язково)", "it": "Domande di esempio (facoltativo)"},
    "They show as buttons in a new chat with this helper.": {"uk": "У новому чаті з цим помічником вони стануть кнопками.", "it": "In una nuova chat con questo assistente diventano pulsanti."},
    "Give the helper a name.": {"uk": "Дай помічникові ім'я.", "it": "Dai un nome all'assistente."},
    "You already have a helper with this name.": {"uk": "У тебе вже є помічник із таким ім'ям.", "it": "Hai già un assistente con questo nome."},
    "You already have {n} helpers. Delete one first.": {"uk": ["У тебе вже {n} помічник. Спершу видали одного.", "У тебе вже {n} помічники. Спершу видали одного.", "У тебе вже {n} помічників. Спершу видали одного."], "it": ["Hai già {n} assistente. Prima eliminane uno.", "Hai già {n} assistenti. Prima eliminane uno."]},
    "Delete the helper «{name}»? Chats with it go on without a role.": {"uk": "Видалити помічника «{name}»? Чати з ним працюватимуть далі без ролі.", "it": "Eliminare l'assistente «{name}»? Le chat che lo usano continuano senza ruolo."},
    "Person": {"uk": "Людина", "it": "Persona"},
    "Study": {"uk": "Навчання", "it": "Studio"},
    "Books": {"uk": "Книги", "it": "Libri"},
    "Languages": {"uk": "Мови", "it": "Lingue"},
    "Writing": {"uk": "Письмо", "it": "Scrittura"},
    "Ideas": {"uk": "Ідеї", "it": "Idee"},
    "Talk": {"uk": "Розмова", "it": "Conversazione"},
    "Math": {"uk": "Математика", "it": "Matematica"},
    "Numbers": {"uk": "Цифри", "it": "Numeri"},
    "Art": {"uk": "Мистецтво", "it": "Arte"},
    "Photos": {"uk": "Фото", "it": "Foto"},
    "Games": {"uk": "Ігри", "it": "Giochi"},
    "Health": {"uk": "Здоров'я", "it": "Salute"},
    "Family": {"uk": "Родина", "it": "Famiglia"},
    "Plans": {"uk": "Плани", "it": "Piani"},
    "Letters": {"uk": "Листи", "it": "Lettere"},
    "Repairs": {"uk": "Ремонт", "it": "Riparazioni"},
    "Favourites": {"uk": "Улюблене", "it": "Preferiti"},
    # only the terminal and lanterna ask
    "A helper is a role you write yourself: for example a chef, an English teacher or a fitness coach. Pick it for a chat with F6.": {"uk": "Помічник — це роль, яку ти описуєш власноруч: наприклад, кухар, учитель англійської чи фітнес-тренер. Вибери її для чату клавішею F6.", "it": "Un assistente è un ruolo che scrivi tu: per esempio un cuoco, un insegnante di inglese o un personal trainer. Sceglilo per una chat con F6."},
    "Your own helpers: make, change or delete them in Settings → Chats.": {"uk": "Твої власні помічники: створюй, змінюй і видаляй їх у Налаштуваннях → Розмови.", "it": "I tuoi assistenti: creali, modificali o eliminali in Impostazioni → Chat."},
    "{name} answers in this chat. Try one:": {"uk": "У цьому чаті відповідає {name}. Спробуй:", "it": "In questa chat risponde {name}. Prova una domanda:"},
    "Deleted": {"uk": "Видалено", "it": "Eliminato"},
    "There is no role or helper called «{name}». You have: {list}.": {"uk": "Ролі чи помічника «{name}» немає. Є такі: {list}.", "it": "Non c'è nessun ruolo o assistente chiamato «{name}». Hai: {list}."},
    "Picture you copied": {"uk": "Скопійована картинка", "it": "Immagine copiata"},
    "Ask about it": {"uk": "Запитати про неї", "it": "Chiedi su questa"},
    "Explain what is in this picture:": {"uk": "Поясни, що на цій картинці:", "it": "Spiega cosa c'è in questa immagine:"},
    "Translate the text in this picture into English. If it is already in English, translate it into the language I usually write in. Answer with the translation only.": {"uk": "Переклади текст на цій картинці українською. Якщо він уже українською, переклади англійською. Відповідай лише перекладом.", "it": "Traduci il testo di questa immagine in italiano. Se è già in italiano, traducilo in inglese. Rispondi solo con la traduzione."},
    "A picture you copied or snipped (Win+Shift+S) works too: Explain, Translate or Ask about it.": {"uk": "Скопійована картинка чи фрагмент екрана (Win+Shift+S) теж підходить: «Поясни», «Переклади» або «Запитати про неї».", "it": "Funziona anche con un'immagine copiata o ritagliata (Win+Maiusc+S): Spiega, Traduci o Chiedi su questa."},
    "Backups": {"uk": "Резервні копії", "it": "Backup"},
    "Back up now": {"uk": "Зробити копію зараз", "it": "Fai un backup ora"},
    "Backup saved: {name}": {"uk": "Копію збережено: {name}", "it": "Backup salvato: {name}"},
    "Change password": {"uk": "Змінити пароль", "it": "Cambia password"},
    "Default": {"uk": "Типова", "it": "Predefinita"},
    "Folder": {"uk": "Папка", "it": "Cartella"},
    "Last one: {when}": {"uk": "Остання: {when}", "it": "L'ultimo: {when}"},
    "New password": {"uk": "Новий пароль", "it": "Nuova password"},
    "Nothing to restore: everything in this backup is already here.": {"uk": "Нічого відновлювати: усе з цієї копії вже є тут.", "it": "Niente da ripristinare: tutto ciò che c'è in questo backup è già qui."},
    "Once a week Lanterna saves all chats, memory, reminders and regular tasks in one encrypted file. The last {n} are kept. With the password you can open a backup on any computer; without it nobody can, not even Lanterna.": {"uk": "Раз на тиждень Lanterna зберігає всі чати, пам'ять, нагадування й регулярні завдання в одному зашифрованому файлі. Зберігаються останні {n}. З паролем копію можна відкрити на будь-якому комп'ютері; без нього — ніхто, навіть Lanterna.", "it": "Una volta a settimana Lanterna salva tutte le chat, la memoria, i promemoria e le attività regolari in un unico file cifrato. Si tengono gli ultimi {n}. Con la password puoi aprire un backup su qualsiasi computer; senza, nessuno può, nemmeno Lanterna."},
    "Password (at least {n} characters)": {"uk": "Пароль (щонайменше {n} символів)", "it": "Password (almeno {n} caratteri)"},
    "Restore": {"uk": "Відновити", "it": "Ripristina"},
    "Restore from a backup…": {"uk": "Відновити з копії…", "it": "Ripristina da un backup…"},
    "Restoring…": {"uk": "Відновлюю…", "it": "Ripristino…"},
    "Saving the first backup…": {"uk": "Зберігаю першу копію…", "it": "Salvo il primo backup…"},
    "Set a password to turn on weekly backups. Lanterna keeps only a key made from it, in the Windows secure store, like your API keys. If you forget the password, the backups can't be opened.": {"uk": "Задай пароль, щоб увімкнути щотижневі копії. Lanterna зберігає лише ключ, зроблений з нього, у захищеному сховищі Windows, як і твої API-ключі. Якщо забудеш пароль, копії не відкрити.", "it": "Imposta una password per attivare i backup settimanali. Lanterna tiene solo una chiave ricavata da essa, nell'archivio sicuro di Windows, come le tue chiavi API. Se dimentichi la password, i backup non si possono aprire."},
    "Show backups ({n})": {"uk": "Показати копії ({n})", "it": "Mostra i backup ({n})"},
    "The password is wrong.": {"uk": "Пароль неправильний.", "it": "La password è sbagliata."},
    "The password needs at least {n} characters.": {"uk": "У паролі має бути щонайменше {n} символів.", "it": "La password deve avere almeno {n} caratteri."},
    "The same password again": {"uk": "Той самий пароль ще раз", "it": "La stessa password di nuovo"},
    "The two passwords are different.": {"uk": "Паролі різні.", "it": "Le due password sono diverse."},
    "This backup was made with another password (or on another computer). Type its password:": {"uk": "Цю копію зроблено з іншим паролем (або на іншому комп'ютері). Введи її пароль:", "it": "Questo backup è stato fatto con un'altra password (o su un altro computer). Scrivi la sua password:"},
    "Turn off weekly backups? The backups already saved stay in their folder.": {"uk": "Вимкнути щотижневі копії? Уже збережені копії залишаться в папці.", "it": "Disattivare i backup settimanali? I backup già salvati restano nella loro cartella."},
    "Weekly backups are on.": {"uk": "Щотижневі копії увімкнено.", "it": "I backup settimanali sono attivi."},
    "This file isn't a Lanterna backup, or it is damaged.": {"uk": "Цей файл не є копією Lanterna або пошкоджений.", "it": "Questo file non è un backup di Lanterna, o è danneggiato."},
    "Lanterna can't write to this folder. Choose another one.": {"uk": "Lanterna не може записувати в цю папку. Вибери іншу.", "it": "Lanterna non può scrivere in questa cartella. Scegline un'altra."},
    "Set a backup password first.": {"uk": "Спершу задай пароль для копій.", "it": "Prima imposta una password per i backup."},
    "Backup file path (.lanterna-backup or .json)": {"uk": "Шлях до файлу копії (.lanterna-backup або .json)", "it": "Percorso del file di backup (.lanterna-backup o .json)"},
    "Its password (if it was made elsewhere)": {"uk": "Її пароль (якщо зроблена деінде)", "it": "La sua password (se fatto altrove)"},
    "There is no such file.": {"uk": "Такого файлу немає.", "it": "Non esiste questo file."},
    "Turn off backups": {"uk": "Вимкнути копії", "it": "Disattiva i backup"},
    "Private chat": {"uk": "Приватний чат", "it": "Chat privata"},
    "Private chat: not saved, memory not used": {"uk": "Приватний чат: не зберігається, пам'ять не використовується", "it": "Chat privata: non salvata, memoria non usata"},
    "It isn't saved, and memory and your other chats aren't used. It disappears when you leave it.": {"uk": "Він не зберігається, а пам'ять та інші твої чати не використовуються. Зникне, щойно ти з нього вийдеш.", "it": "Non viene salvata, e la memoria e le tue altre chat non vengono usate. Sparisce quando la lasci."},
    "Private chat: it isn't saved, and memory and your other chats aren't used": {"uk": "Приватний чат: він не зберігається, а пам'ять та інші твої чати не використовуються", "it": "Chat privata: non viene salvata, e la memoria e le tue altre chat non vengono usate"},
    "The input is too big (more than 20 MB).": {"uk": "Вхідні дані завеликі (понад 20 МБ).", "it": "L'input è troppo grande (più di 20 MB)."},
    "Nothing to ask. Example: lanterna ask \"why is the sky blue?\" or: git diff | lanterna ask \"write a commit message\"": {"uk": "Немає що спитати. Приклад: lanterna ask \"чому небо блакитне?\" або: git diff | lanterna ask \"напиши повідомлення коміту\"", "it": "Niente da chiedere. Esempio: lanterna ask \"perché il cielo è blu?\" oppure: git diff | lanterna ask \"scrivi un messaggio di commit\""},
    "Ready-made servers": {"uk": "Готові сервери", "it": "Server pronti"},
    "checked, with the version fixed: their code doesn't change until a Lanterna update": {"uk": "перевірені, з закріпленою версією: їхній код не зміниться до оновлення Lanterna", "it": "verificati, con la versione fissata: il loro codice non cambia fino a un aggiornamento di Lanterna"},
    "Files in a folder": {"uk": "Файли в папці", "it": "File in una cartella"},
    "Reads, searches and edits files, only inside the folder you pick.": {"uk": "Читає, шукає й змінює файли, лише всередині папки, яку ти вибереш.", "it": "Legge, cerca e modifica file, solo dentro la cartella che scegli."},
    "Git repository": {"uk": "Git-репозиторій", "it": "Repository Git"},
    "Status, history, diffs and commits, only in the Git repository you pick.": {"uk": "Стан, історія, зміни й коміти, лише в Git-репозиторії, який ти вибереш.", "it": "Stato, cronologia, differenze e commit, solo nel repository Git che scegli."},
    "Web browser": {"uk": "Веббраузер", "it": "Browser web"},
    "Opens pages in its own browser window, reads, clicks and fills them in. A fresh profile each time: none of your sign-ins, nothing saved.": {"uk": "Відкриває сторінки в окремому вікні браузера, читає їх, натискає й заповнює. Щоразу чистий профіль: без твоїх входів в акаунти, нічого не зберігається.", "it": "Apre le pagine in una sua finestra del browser, le legge, clicca e le compila. Ogni volta un profilo nuovo: nessun tuo accesso, niente salvato."},
    "Step-by-step thinking": {"uk": "Покрокове мислення", "it": "Ragionamento passo passo"},
    "Helps the model plan a hard problem in numbered steps. It runs on this computer and sends nothing anywhere.": {"uk": "Допомагає моделі спланувати складну задачу пронумерованими кроками. Працює на цьому комп'ютері й нікуди нічого не надсилає.", "it": "Aiuta il modello a pianificare un problema difficile in passi numerati. Funziona su questo computer e non invia nulla."},
    "Added": {"uk": "Додано", "it": "Aggiunto"},
    "Pick a folder and add": {"uk": "Вибрати папку й додати", "it": "Scegli una cartella e aggiungi"},
    "Needs {name}": {"uk": "Потрібен {name}", "it": "Serve {name}"},
    "Needs {name} {v} or newer": {"uk": "Потрібен {name} {v} або новіший", "it": "Serve {name} {v} o più recente"},
    "Uses {name}": {"uk": "Використовує {name}", "it": "Usa {name}"},
    "Update to {v}": {"uk": "Оновити до {v}", "it": "Aggiorna a {v}"},
    "No version fixed: each start may run newer code that nobody checked. Add @version to the package to fix it.": {"uk": "Версію не закріплено: кожен запуск може взяти новіший код, який ніхто не перевіряв. Додай @версію до пакета, щоб закріпити.", "it": "Nessuna versione fissata: ogni avvio può eseguire codice più nuovo che nessuno ha controllato. Aggiungi @versione al pacchetto per fissarla."},
    "Added. The first start can take a minute: it downloads the server.": {"uk": "Додано. Перший запуск може тривати хвилину: сервер завантажується.", "it": "Aggiunto. Il primo avvio può richiedere un minuto: scarica il server."},
    "Pick a folder first.": {"uk": "Спершу вибери папку.", "it": "Prima scegli una cartella."},
    "Unknown server.": {"uk": "Невідомий сервер.", "it": "Server sconosciuto."},
    "For a folder one, type the folder in the box below first.": {"uk": "Для серверів із папкою спершу впиши папку в поле нижче.", "it": "Per quelli con cartella, scrivi prima la cartella nel campo qui sotto."},
    "{p} answered, but not the way it should. The service may have changed or closed; try another one.": {"uk": "{p} відповів, але не так, як мав би. Можливо, сервіс змінився або закрився; спробуй інший.", "it": "{p} ha risposto, ma non come dovrebbe. Il servizio potrebbe essere cambiato o chiuso; provane un altro."},
    "Quick sign-up with Google or GitHub.": {"uk": "Швидка реєстрація через Google або GitHub.", "it": "Registrazione veloce con Google o GitHub."},
    "Needs a Google account. On the free plan Google may use what you send to improve its models.": {"uk": "Потрібен акаунт Google. На безкоштовному плані Google може використовувати те, що ти надсилаєш, щоб покращувати свої моделі.", "it": "Serve un account Google. Con il piano gratuito Google può usare ciò che invii per migliorare i suoi modelli."},
    "Only its free models are used: 50 requests a day.": {"uk": "Використовуються лише його безкоштовні моделі: 50 запитів на день.", "it": "Si usano solo i suoi modelli gratuiti: 50 richieste al giorno."},
    "Needs a phone number. On the free plan Mistral may use what you send to train its models.": {"uk": "Потрібен номер телефону. На безкоштовному плані Mistral може використовувати те, що ти надсилаєш, щоб навчати свої моделі.", "it": "Serve un numero di telefono. Con il piano gratuito Mistral può usare ciò che invii per addestrare i suoi modelli."},
    "Needs a phone number. Free for personal use and testing, about 40 requests a minute.": {"uk": "Потрібен номер телефону. Безкоштовно для особистого користування й тестів, приблизно 40 запитів на хвилину.", "it": "Serve un numero di telefono. Gratis per uso personale e prove, circa 40 richieste al minuto."},
    "Only its free GLM Flash models are used, so nothing is ever charged.": {"uk": "Використовуються лише його безкоштовні моделі GLM Flash, тож нічого ніколи не списується.", "it": "Si usano solo i suoi modelli gratuiti GLM Flash, quindi non paghi mai nulla."},
    "1,000 free requests a month, for personal use only.": {"uk": "1000 безкоштовних запитів на місяць, лише для особистого користування.", "it": "1.000 richieste gratuite al mese, solo per uso personale."},
    "10,000 free neurons a day, a few dozen answers. Lanterna stops before they run out, so nothing is charged, even on a paid plan.": {"uk": "Безкоштовно 10 000 нейронів на день, це кілька десятків відповідей. Lanterna зупиняється раніше, ніж вони закінчаться, тож нічого не списується навіть на платному тарифі.", "it": "Gratis 10.000 neuroni al giorno, qualche decina di risposte. Lanterna si ferma prima che finiscano, quindi non si paga nulla, nemmeno con un piano a pagamento."},
    "Paste the API token (Workers AI template)": {"uk": "Встав API-токен (шаблон Workers AI)", "it": "Incolla il token API (modello Workers AI)"},
    "Lanterna couldn't find your Account ID. Paste it after the token, with a space: it is on Cloudflare's Workers AI page.": {"uk": "Lanterna не знайшла твій Account ID. Встав його після токена через пробіл: він є на сторінці Workers AI у Cloudflare.", "it": "Lanterna non ha trovato il tuo Account ID. Incollalo dopo il token, separato da uno spazio: si trova nella pagina Workers AI di Cloudflare."},
    "Yours": {"uk": "Ваші", "it": "I tuoi"},
    "Browse": {"uk": "Огляд", "it": "Esplora"},
    "Search": {"uk": "Пошук", "it": "Cerca"},
    "Add your own": {"uk": "Додати свій", "it": "Aggiungi il tuo"},
    "Popular connectors": {"uk": "Найпопулярніші конектори", "it": "Connettori più usati"},
    "All connectors": {"uk": "Усі конектори", "it": "Tutti i connettori"},
    "Ready to connect": {"uk": "Готові до підключення", "it": "Pronti da collegare"},
    "All categories": {"uk": "Усі категорії", "it": "Tutte le categorie"},
    "Show all": {"uk": "Показати все", "it": "Mostra tutto"},
    "Show more": {"uk": "Показати ще", "it": "Mostra altri"},
    "Unavailable": {"uk": "Недоступно", "it": "Non disponibile"},
    "Made by the service itself": {"uk": "Від самого сервісу", "it": "Fatto dal servizio stesso"},
    "Made by {who}": {"uk": "Розробник: {who}", "it": "Sviluppatore: {who}"},
    "through {host}": {"uk": "через {host}", "it": "tramite {host}"},
    "No ready-made connector with these words.": {"uk": "Немає готового конектора з такими словами.", "it": "Nessun connettore pronto con queste parole."},
    "From the public MCP catalog": {"uk": "З відкритого каталогу MCP", "it": "Dal catalogo pubblico MCP"},
    "Made by other people and not checked by Lanterna. Add only what you trust: what a tool is asked goes to its maker.": {"uk": "Їх роблять інші люди, і Lanterna їх не перевіряла. Додавай лише те, чому довіряєш: те, що просять в інструмента, йде його розробнику.", "it": "Li fanno altre persone e Lanterna non li ha controllati. Aggiungi solo ciò di cui ti fidi: ciò che chiedi a uno strumento va a chi l'ha fatto."},
    "Searching…": {"uk": "Шукаю…", "it": "Cerco…"},
    "The public catalog didn't answer. Try again later.": {"uk": "Відкритий каталог не відповів. Спробуй пізніше.", "it": "Il catalogo pubblico non ha risposto. Riprova più tardi."},
    "Nothing found there either.": {"uk": "Там теж нічого не знайшлося.", "it": "Anche lì non c'è niente."},
    "Ask Lanterna how to connect “{q}”": {"uk": "Запитати Lanterna, як підключити «{q}»", "it": "Chiedi a Lanterna come collegare «{q}»"},
    "I want you to work with {q}. How can I connect it to you? If there is no connector, suggest another way.": {"uk": "Я хочу, щоб ти працював із {q}. Як мені підключити це до тебе? Якщо конектора немає, запропонуй інший спосіб.", "it": "Voglio che tu lavori con {q}. Come posso collegarlo a te? Se non c'è un connettore, proponi un altro modo."},
    "Ready · {n} tools": {"uk": ["Готово · {n} інструмент", "Готово · {n} інструменти", "Готово · {n} інструментів"], "it": ["Pronto · {n} strumento", "Pronto · {n} strumenti"]},
    "Waiting for you to sign in in the browser…": {"uk": "Чекаю, поки ти увійдеш у браузері…", "it": "Aspetto che tu acceda nel browser…"},
    "Sign-in failed: {error}": {"uk": "Вхід не вдався: {error}", "it": "Accesso non riuscito: {error}"},
    "Sign in to use it": {"uk": "Увійди, щоб користуватися", "it": "Accedi per usarlo"},
    "Connecting…": {"uk": "Підключаюся…", "it": "Mi collego…"},
    "Off: MCP servers are turned off": {"uk": "Вимкнено: MCP-сервери вимкнені", "it": "Spento: i server MCP sono disattivati"},
    "Open again": {"uk": "Відкрити ще раз", "it": "Apri di nuovo"},
    "Sign in": {"uk": "Увійти", "it": "Accedi"},
    "More": {"uk": "Більше", "it": "Altro"},
    "Tools": {"uk": "Інструменти", "it": "Strumenti"},
    "MCP servers are turned off, so these connectors don't work now.": {"uk": "MCP-сервери вимкнені, тому ці конектори зараз не працюють.", "it": "I server MCP sono disattivati, quindi questi connettori ora non funzionano."},
    "Built into Lanterna": {"uk": "Вбудовані в Lanterna", "it": "Integrati in Lanterna"},
    "Mail": {"uk": "Пошта", "it": "Posta"},
    "Not connected": {"uk": "Не підключено", "it": "Non collegato"},
    "Added by you": {"uk": "Додані тобою", "it": "Aggiunti da te"},
    "Nothing here yet. Find a connector in Browse and press +.": {"uk": "Тут поки порожньо. Знайди конектор в «Огляді» і натисни +.", "it": "Qui non c'è ancora niente. Trova un connettore in Esplora e premi +."},
    "Disconnect mail? The app password is removed from this computer.": {"uk": "Відключити пошту? Пароль застосунку буде видалено з цього комп'ютера.", "it": "Scollegare la posta? La password per le app viene tolta da questo computer."},
    "Remove {name}? Its sign-in is removed from this computer too.": {"uk": "Прибрати {name}? Вхід у нього теж буде видалено з цього комп'ютера.", "it": "Rimuovere {name}? Anche il suo accesso viene tolto da questo computer."},
    "A sign-in page for {name} opened in your browser. Sign in there and come back.": {"uk": "У браузері відкрилася сторінка входу в {name}. Увійди там і повертайся.", "it": "Nel browser si è aperta la pagina di accesso a {name}. Accedi lì e torna qui."},
    "Ask Lanterna for another way": {"uk": "Запитати Lanterna про інший спосіб", "it": "Chiedi a Lanterna un altro modo"},
    "Added {name}.": {"uk": "Додано {name}.", "it": "Aggiunto {name}."},
    "This server wants a key or token. Make one on its website and paste it here.": {"uk": "Цей сервер просить ключ або токен. Створи його на сайті сервера і встав сюди.", "it": "Questo server chiede una chiave o un token. Crealo sul suo sito e incollalo qui."},
    "Key or token": {"uk": "Ключ або токен", "it": "Chiave o token"},
    "Kept in the system's secure store, not in files.": {"uk": "Зберігається в захищеному сховищі системи, а не у файлах.", "it": "Conservato nell'archivio sicuro del sistema, non in file."},
    "Connect mail": {"uk": "Підключити пошту", "it": "Collega la posta"},
    "Lanterna connects to your mailbox with an app password: a separate password your mail service makes just for Lanterna. You can revoke it there any time. It is kept only in the system's secure store.": {"uk": "Lanterna підключається до твоєї пошти через пароль застосунку: окремий пароль, який твоя пошта створює саме для Lanterna. Його можна будь-коли відкликати там же. Він зберігається лише в захищеному сховищі системи.", "it": "Lanterna si collega alla tua casella con una password per le app: una password separata che il tuo servizio di posta crea solo per Lanterna. Puoi revocarla lì in qualsiasi momento. È conservata solo nell'archivio sicuro del sistema."},
    "Mail service": {"uk": "Поштовий сервіс", "it": "Servizio di posta"},
    "Email address": {"uk": "Адреса пошти", "it": "Indirizzo email"},
    "App password": {"uk": "Пароль застосунку", "it": "Password per le app"},
    "Servers": {"uk": "Сервери", "it": "Server"},
    "Lanterna reads without marking letters as read. Sorting, drafts and sending happen only after you confirm a card.": {"uk": "Lanterna читає, не позначаючи листи прочитаними. Сортування, чернетки й надсилання — лише після того, як ти підтвердиш картку.", "it": "Lanterna legge senza segnare le email come lette. Ordinare, bozze e invio avvengono solo dopo che confermi una scheda."},
    "Mail connected: {a}": {"uk": "Пошту підключено: {a}", "it": "Posta collegata: {a}"},
    "The mail service didn't accept the address or the app password. Check that it is an app password, not your usual one.": {"uk": "Пошта не прийняла адресу або пароль застосунку. Перевір, що це саме пароль застосунку, а не звичайний.", "it": "Il servizio di posta non ha accettato l'indirizzo o la password per le app. Controlla che sia una password per le app, non quella solita."},
    "Couldn't reach the mail server. Check the server name and your internet.": {"uk": "Не вдалося з'єднатися з поштовим сервером. Перевір назву сервера та інтернет.", "it": "Impossibile raggiungere il server di posta. Controlla il nome del server e la connessione."},
    "Check the email address.": {"uk": "Перевір адресу пошти.", "it": "Controlla l'indirizzo email."},
    "Paste the app password.": {"uk": "Встав пароль застосунку.", "it": "Incolla la password per le app."},
    "Check the server names.": {"uk": "Перевір назви серверів.", "it": "Controlla i nomi dei server."},
    "The system's secure store isn't available.": {"uk": "Захищене сховище системи недоступне.", "it": "L'archivio sicuro del sistema non è disponibile."},
    "Other mail": {"uk": "Інша пошта", "it": "Altra posta"},
    "Turn on 2-Step Verification in your Google account, then create an app password (16 letters).": {"uk": "Увімкни двоетапну перевірку в акаунті Google, потім створи пароль застосунку (16 літер).", "it": "Attiva la verifica in due passaggi nel tuo account Google, poi crea una password per le app (16 lettere)."},
    "In ukr.net mail settings, allow access for mail programs (IMAP) and create a password for outside programs.": {"uk": "У налаштуваннях пошти ukr.net дозволь доступ для поштових програм (IMAP) і створи пароль для зовнішніх програм.", "it": "Nelle impostazioni di ukr.net consenti l'accesso ai programmi di posta (IMAP) e crea una password per programmi esterni."},
    "In your Apple Account, under Sign-In and Security, create an app-specific password.": {"uk": "В Apple Account, у розділі «Вхід і безпека», створи пароль для застосунку.", "it": "Nell'Account Apple, in Accesso e sicurezza, crea una password specifica per l'app."},
    "In Yahoo account security, generate an app password.": {"uk": "У безпеці акаунта Yahoo створи пароль застосунку.", "it": "Nella sicurezza dell'account Yahoo genera una password per le app."},
    "Turn on IMAP access in Zoho Mail settings and create an app-specific password.": {"uk": "Увімкни доступ IMAP у налаштуваннях Zoho Mail і створи пароль для застосунку.", "it": "Attiva l'accesso IMAP nelle impostazioni di Zoho Mail e crea una password specifica per l'app."},
    "Use the IMAP and SMTP servers your mail service gives for mail programs.": {"uk": "Вкажи сервери IMAP і SMTP, які твоя пошта дає для поштових програм.", "it": "Usa i server IMAP e SMTP che il tuo servizio di posta indica per i programmi di posta."},
    "Sort {count} emails into folders": {"uk": ["Розкласти {count} лист по папках", "Розкласти {count} листи по папках", "Розкласти {count} листів по папках"], "it": "Ordinare {count} email nelle cartelle"},
    "Sorted {count} emails into folders": {"uk": ["Розкладено {count} лист по папках", "Розкладено {count} листи по папках", "Розкладено {count} листів по папках"], "it": ["Ordinata {count} email nelle cartelle", "Ordinate {count} email nelle cartelle"]},
    "Save a draft to {name}": {"uk": "Зберегти чернетку для {name}", "it": "Salva una bozza per {name}"},
    "Saved a draft to {name}": {"uk": "Чернетку для {name} збережено", "it": "Bozza per {name} salvata"},
    "Send an email to {name}": {"uk": "Надіслати лист {name}", "it": "Invia un'email a {name}"},
    "Sent an email to {name}": {"uk": "Лист {name} надіслано", "it": "Email a {name} inviata"},
    "Missing folders (in Gmail: labels) are created. Nothing is deleted.": {"uk": "Відсутні папки (у Gmail — ярлики) буде створено. Нічого не видаляється.", "it": "Le cartelle mancanti (in Gmail: etichette) vengono create. Non si cancella nulla."},
    "The whole letter, as it will be sent:": {"uk": "Увесь лист, як його буде надіслано:", "it": "L'intera email, come verrà inviata:"},
    "The draft:": {"uk": "Чернетка:", "it": "La bozza:"},
    "Mail, Notion, Jira, Canva and dozens more: all in one place.": {"uk": "Пошта, Notion, Jira, Canva і ще десятки — усе в одному місці.", "it": "Posta, Notion, Jira, Canva e decine di altri: tutto in un posto."},
    "Open Connectors": {"uk": "Відкрити конектори", "it": "Apri i connettori"},
    "Productivity": {"uk": "Продуктивність", "it": "Produttività"},
    "Mail and meetings": {"uk": "Пошта й зустрічі", "it": "Posta e riunioni"},
    "Design": {"uk": "Дизайн", "it": "Design"},
    "Development": {"uk": "Розробка", "it": "Sviluppo"},
    "Data and analytics": {"uk": "Дані й аналітика", "it": "Dati e analisi"},
    "Finance": {"uk": "Фінанси", "it": "Finanza"},
    "Sales and websites": {"uk": "Продажі й сайти", "it": "Vendite e siti"},
    "Search and research": {"uk": "Пошук і дослідження", "it": "Ricerca"},
    "Automation": {"uk": "Автоматизація", "it": "Automazione"},
    "Travel": {"uk": "Подорожі", "it": "Viaggi"},
    "Google lets only apps it has checked use its Gmail connector. Use Mail instead: it works with Gmail through an app password.": {"uk": "Google пускає до свого Gmail-конектора лише програми, які перевірив сам. Натомість скористайся «Поштою»: вона працює з Gmail через пароль застосунку.", "it": "Google consente il suo connettore Gmail solo alle app che ha verificato. Usa Posta: funziona con Gmail tramite una password per le app."},
    "Google lets only apps it has checked use its Calendar connector. Use Calendar instead: it reads Google Calendar through its private iCal link.": {"uk": "Google пускає до свого конектора Календаря лише програми, які перевірив сам. Натомість скористайся «Календарем»: він читає Google Календар через його приватне посилання iCal.", "it": "Google consente il suo connettore Calendar solo alle app che ha verificato. Usa invece Calendario: legge Google Calendar tramite il suo link iCal privato."},
    "Microsoft lets only apps registered with it read Outlook mail and OneDrive. Lanterna isn't one yet.": {"uk": "Microsoft дозволяє читати пошту Outlook і OneDrive лише зареєстрованим у нього програмам. Lanterna поки не з них.", "it": "Microsoft consente di leggere la posta di Outlook e OneDrive solo alle app registrate presso di lui. Lanterna per ora non lo è."},
    "Slack lets only apps it approved use its connector.": {"uk": "Slack пускає до свого конектора лише схвалені ним програми.", "it": "Slack consente il suo connettore solo alle app che ha approvato."},
    "Figma lets only a few apps it approved use its connector.": {"uk": "Figma пускає до свого конектора лише кілька схвалених нею програм.", "it": "Figma consente il suo connettore solo a poche app che ha approvato."},
    "HubSpot lets only apps registered with it use its connector.": {"uk": "HubSpot пускає до свого конектора лише зареєстровані в нього програми.", "it": "HubSpot consente il suo connettore solo alle app registrate presso di lui."},
    "Box lets only apps registered with it use its connector.": {"uk": "Box пускає до свого конектора лише зареєстровані в нього програми.", "it": "Box consente il suo connettore solo alle app registrate presso di lui."},
    "Docusign lets only apps registered with it use its connector.": {"uk": "Docusign пускає до свого конектора лише зареєстровані в нього програми.", "it": "Docusign consente il suo connettore solo alle app registrate presso di lui."},
    "PagerDuty lets only apps registered with it use its connector.": {"uk": "PagerDuty пускає до свого конектора лише зареєстровані в нього програми.", "it": "PagerDuty consente il suo connettore solo alle app registrate presso di lui."},
    "Smartsheet lets only apps registered with it use its connector.": {"uk": "Smartsheet пускає до свого конектора лише зареєстровані в нього програми.", "it": "Smartsheet consente il suo connettore solo alle app registrate presso di lui."},
    "WordPress.com didn't accept Lanterna's sign-in.": {"uk": "WordPress.com не прийняв вхід через Lanterna.", "it": "WordPress.com non ha accettato l'accesso di Lanterna."},
    "Similarweb lets only apps it approved use its connector.": {"uk": "Similarweb пускає до свого конектора лише схвалені ним програми.", "it": "Similarweb consente il suo connettore solo alle app che ha approvato."},
    "Mail (Gmail, Outlook, ukr.net…)": {"uk": "Пошта (Gmail, Outlook, ukr.net…)", "it": "Posta (Gmail, Outlook, ukr.net…)"},
    "Search, read, create and update pages and databases in your Notion workspace.": {"uk": "Шукай, читай, створюй і оновлюй сторінки та бази даних у своєму Notion.", "it": "Cerca, leggi, crea e aggiorna pagine e database nel tuo Notion."},
    "Find, create and update issues, projects and comments in Linear.": {"uk": "Знаходь, створюй і оновлюй задачі, проєкти й коментарі в Linear.", "it": "Trova, crea e aggiorna issue, progetti e commenti in Linear."},
    "Search and update Jira issues and Confluence pages.": {"uk": "Шукай і оновлюй задачі Jira та сторінки Confluence.", "it": "Cerca e aggiorna issue di Jira e pagine di Confluence."},
    "Work with tasks, projects and goals in Asana.": {"uk": "Працюй із задачами, проєктами й цілями в Asana.", "it": "Lavora con attività, progetti e obiettivi in Asana."},
    "Read and update boards, items and updates on monday.com.": {"uk": "Читай і оновлюй дошки, елементи й оновлення на monday.com.", "it": "Leggi e aggiorna board, elementi e aggiornamenti su monday.com."},
    "Search, create and update tasks, docs and lists in ClickUp.": {"uk": "Шукай, створюй і оновлюй задачі, документи й списки в ClickUp.", "it": "Cerca, crea e aggiorna attività, documenti ed elenchi in ClickUp."},
    "Add, find and complete your Todoist tasks and projects.": {"uk": "Додавай, знаходь і закривай свої задачі та проєкти в Todoist.", "it": "Aggiungi, trova e completa attività e progetti di Todoist."},
    "Read and change records, tables and bases in Airtable.": {"uk": "Читай і змінюй записи, таблиці й бази в Airtable.", "it": "Leggi e modifica record, tabelle e basi in Airtable."},
    "Read and edit Coda docs, tables and pages.": {"uk": "Читай і редагуй документи, таблиці й сторінки Coda.", "it": "Leggi e modifica documenti, tabelle e pagine di Coda."},
    "Read boards and create diagrams, notes and frames in Miro.": {"uk": "Читай дошки й створюй діаграми, нотатки та фрейми в Miro.", "it": "Leggi le board e crea diagrammi, note e frame in Miro."},
    "Search, create, autofill and export Canva designs.": {"uk": "Шукай, створюй, автозаповнюй і експортуй дизайни Canva.", "it": "Cerca, crea, compila in automatico ed esporta design di Canva."},
    "Make presentations, documents and web pages with Gamma.": {"uk": "Створюй презентації, документи й вебсторінки з Gamma.", "it": "Crea presentazioni, documenti e pagine web con Gamma."},
    "Find and create Lucidchart and Lucidspark diagrams.": {"uk": "Знаходь і створюй діаграми Lucidchart і Lucidspark.", "it": "Trova e crea diagrammi Lucidchart e Lucidspark."},
    "Make and save diagrams written in Mermaid.": {"uk": "Створюй і зберігай діаграми, написані в Mermaid.", "it": "Crea e salva diagrammi scritti in Mermaid."},
    "Draw hand-drawn style diagrams and sketches.": {"uk": "Малюй діаграми й ескізи, ніби від руки.", "it": "Disegna diagrammi e schizzi in stile a mano libera."},
    "Upload, find and transform images and videos in Cloudinary.": {"uk": "Завантажуй, знаходь і обробляй зображення та відео в Cloudinary.", "it": "Carica, trova e trasforma immagini e video in Cloudinary."},
    "Search and read files and folders in your Dropbox.": {"uk": "Шукай і читай файли та папки у своєму Dropbox.", "it": "Cerca e leggi file e cartelle nel tuo Dropbox."},
    "Search and read files kept in Egnyte.": {"uk": "Шукай і читай файли, що зберігаються в Egnyte.", "it": "Cerca e leggi i file conservati in Egnyte."},
    "Work with PDFs and send documents for signing with Lumin.": {"uk": "Працюй із PDF і надсилай документи на підпис через Lumin.", "it": "Lavora con i PDF e invia documenti da firmare con Lumin."},
    "Search your highlights and saved articles in Readwise and Reader.": {"uk": "Шукай свої виділення й збережені статті в Readwise і Reader.", "it": "Cerca evidenziazioni e articoli salvati in Readwise e Reader."},
    "Search your meeting notes and transcripts in Granola.": {"uk": "Шукай нотатки й розшифровки своїх зустрічей у Granola.", "it": "Cerca note e trascrizioni delle riunioni in Granola."},
    "Find meeting transcripts, summaries and action items.": {"uk": "Знаходь розшифровки зустрічей, підсумки й наступні кроки.", "it": "Trova trascrizioni, riassunti e azioni delle riunioni."},
    "Look up customer conversations, contacts and tickets in Intercom.": {"uk": "Переглядай розмови з клієнтами, контакти й тікети в Intercom.", "it": "Consulta conversazioni, contatti e ticket dei clienti in Intercom."},
    "See and book meetings in your Cal.com calendar.": {"uk": "Переглядай і бронюй зустрічі у своєму календарі Cal.com.", "it": "Vedi e prenota riunioni nel tuo calendario Cal.com."},
    "Read your repositories and save files there, after you confirm.": {"uk": "Читає твої репозиторії й зберігає туди файли — після твого підтвердження.", "it": "Legge i tuoi repository e vi salva file, dopo la tua conferma."},
    "Work with GitLab projects, issues and merge requests.": {"uk": "Працюй із проєктами, задачами й merge request у GitLab.", "it": "Lavora con progetti, issue e merge request di GitLab."},
    "Look into errors, issues and releases tracked in Sentry.": {"uk": "Розбирайся з помилками, проблемами й релізами в Sentry.", "it": "Esamina errori, problemi e release tracciati in Sentry."},
    "Check deployments, projects and logs on Vercel.": {"uk": "Перевіряй деплої, проєкти й логи на Vercel.", "it": "Controlla deploy, progetti e log su Vercel."},
    "Create, deploy and manage Netlify sites.": {"uk": "Створюй, публікуй і керуй сайтами на Netlify.", "it": "Crea, pubblica e gestisci siti Netlify."},
    "Manage Workers, KV, R2 and D1 in your Cloudflare account.": {"uk": "Керуй Workers, KV, R2 і D1 у своєму акаунті Cloudflare.", "it": "Gestisci Workers, KV, R2 e D1 nel tuo account Cloudflare."},
    "Read logs and analytics of your Cloudflare Workers.": {"uk": "Читай логи й аналітику своїх Cloudflare Workers.", "it": "Leggi log e statistiche dei tuoi Cloudflare Workers."},
    "Search Cloudflare's documentation.": {"uk": "Пошук у документації Cloudflare.", "it": "Cerca nella documentazione di Cloudflare."},
    "Manage Supabase projects, tables and SQL.": {"uk": "Керуй проєктами, таблицями й SQL у Supabase.", "it": "Gestisci progetti, tabelle e SQL di Supabase."},
    "Create and query Neon Postgres databases.": {"uk": "Створюй бази Neon Postgres і роби до них запити.", "it": "Crea e interroga database Neon Postgres."},
    "Create and manage Prisma Postgres databases.": {"uk": "Створюй і керуй базами Prisma Postgres.", "it": "Crea e gestisci database Prisma Postgres."},
    "Manage Stytch projects and sign-in settings.": {"uk": "Керуй проєктами Stytch і налаштуваннями входу.", "it": "Gestisci progetti Stytch e impostazioni di accesso."},
    "Create and change feature flags in LaunchDarkly.": {"uk": "Створюй і змінюй feature flags у LaunchDarkly.", "it": "Crea e modifica feature flag in LaunchDarkly."},
    "Read bug reports with screenshots, logs and network requests from Jam.": {"uk": "Читай звіти про баги зі скриншотами, логами й мережевими запитами з Jam.", "it": "Leggi segnalazioni di bug con screenshot, log e richieste di rete da Jam."},
    "Up-to-date documentation and code examples for libraries.": {"uk": "Свіжа документація й приклади коду для бібліотек.", "it": "Documentazione aggiornata ed esempi di codice per le librerie."},
    "Search models, datasets, papers and Spaces on Hugging Face.": {"uk": "Шукай моделі, датасети, статті й Spaces на Hugging Face.", "it": "Cerca modelli, dataset, articoli e Spaces su Hugging Face."},
    "Search Microsoft's official documentation.": {"uk": "Пошук в офіційній документації Microsoft.", "it": "Cerca nella documentazione ufficiale di Microsoft."},
    "Search AWS documentation, guides and announcements.": {"uk": "Пошук у документації, посібниках і новинах AWS.", "it": "Cerca documentazione, guide e annunci di AWS."},
    "Check open-source packages for security problems.": {"uk": "Перевіряй пакети з відкритим кодом на проблеми з безпекою.", "it": "Controlla i pacchetti open source per problemi di sicurezza."},
    "Ask about product analytics, feature flags and errors in PostHog.": {"uk": "Питай про продуктову аналітику, feature flags і помилки в PostHog.", "it": "Chiedi di analisi di prodotto, feature flag ed errori in PostHog."},
    "Look at charts, dashboards and experiments in Amplitude.": {"uk": "Переглядай графіки, дашборди й експерименти в Amplitude.", "it": "Guarda grafici, dashboard ed esperimenti in Amplitude."},
    "Query events, funnels and reports in Mixpanel.": {"uk": "Запитуй події, воронки й звіти в Mixpanel.", "it": "Interroga eventi, funnel e report in Mixpanel."},
    "Look at product usage and feedback in Pendo.": {"uk": "Переглядай використання продукту й відгуки в Pendo.", "it": "Guarda utilizzo del prodotto e feedback in Pendo."},
    "Run and read Hex projects and data notebooks.": {"uk": "Запускай і читай проєкти й ноутбуки даних у Hex.", "it": "Esegui e leggi progetti e notebook di dati in Hex."},
    "Query dashboards, metrics and logs in Grafana Cloud.": {"uk": "Запитуй дашборди, метрики й логи в Grafana Cloud.", "it": "Interroga dashboard, metriche e log in Grafana Cloud."},
    "Search logs, metrics, monitors and incidents in Datadog.": {"uk": "Шукай логи, метрики, монітори й інциденти в Datadog.", "it": "Cerca log, metriche, monitor e incidenti in Datadog."},
    "Query traces and events in Honeycomb.": {"uk": "Запитуй трейси й події в Honeycomb.", "it": "Interroga trace ed eventi in Honeycomb."},
    "Look up payments, customers and invoices in Stripe.": {"uk": "Переглядай платежі, клієнтів і рахунки в Stripe.", "it": "Consulta pagamenti, clienti e fatture in Stripe."},
    "Work with PayPal invoices, orders and transactions.": {"uk": "Працюй із рахунками, замовленнями й транзакціями PayPal.", "it": "Lavora con fatture, ordini e transazioni PayPal."},
    "Look at Square payments, orders, items and customers.": {"uk": "Переглядай платежі, замовлення, товари й клієнтів у Square.", "it": "Guarda pagamenti, ordini, articoli e clienti di Square."},
    "Look at spending, cards and bills in Ramp.": {"uk": "Переглядай витрати, картки й рахунки в Ramp.", "it": "Guarda spese, carte e fatture in Ramp."},
    "Read accounts and transactions in Mercury banking.": {"uk": "Читай рахунки й транзакції в банкінгу Mercury.", "it": "Leggi conti e transazioni su Mercury."},
    "Find leads, contacts and deals in the Close CRM.": {"uk": "Знаходь ліди, контакти й угоди в CRM Close.", "it": "Trova lead, contatti e trattative nel CRM Close."},
    "Search and update records, lists and notes in the Attio CRM.": {"uk": "Шукай і оновлюй записи, списки й нотатки в CRM Attio.", "it": "Cerca e aggiorna record, elenchi e note nel CRM Attio."},
    "Find people and companies and manage sequences in Apollo.": {"uk": "Знаходь людей і компанії та керуй розсилками в Apollo.", "it": "Trova persone e aziende e gestisci le sequenze in Apollo."},
    "Research companies and people with Clay.": {"uk": "Досліджуй компанії й людей за допомогою Clay.", "it": "Fai ricerche su aziende e persone con Clay."},
    "Look at email campaigns, flows and audiences in Klaviyo.": {"uk": "Переглядай розсилки, сценарії й аудиторії в Klaviyo.", "it": "Guarda campagne email, flussi e pubblici in Klaviyo."},
    "Edit Webflow sites, pages and CMS items.": {"uk": "Редагуй сайти, сторінки й CMS-елементи у Webflow.", "it": "Modifica siti, pagine ed elementi CMS di Webflow."},
    "Manage your Wix site, store and bookings.": {"uk": "Керуй своїм сайтом, магазином і бронюваннями на Wix.", "it": "Gestisci il tuo sito Wix, il negozio e le prenotazioni."},
    "Search your team's knowledge cards in Guru.": {"uk": "Шукай картки знань своєї команди в Guru.", "it": "Cerca le schede di conoscenza del tuo team in Guru."},
    "SEO data: backlinks, keywords and site traffic.": {"uk": "SEO-дані: зворотні посилання, ключові слова й трафік сайтів.", "it": "Dati SEO: backlink, parole chiave e traffico dei siti."},
    "Keyword, traffic and competitor data from Semrush.": {"uk": "Дані про ключові слова, трафік і конкурентів із Semrush.", "it": "Dati su parole chiave, traffico e concorrenti da Semrush."},
    "Web search and page extraction made for AI assistants.": {"uk": "Пошук в інтернеті й витяг сторінок, зроблені для ШІ-асистентів.", "it": "Ricerca web ed estrazione di pagine pensate per gli assistenti IA."},
    "Search the web, code and companies with Exa.": {"uk": "Шукай в інтернеті, коді й компаніях з Exa.", "it": "Cerca nel web, nel codice e tra le aziende con Exa."},
    "Read and crawl websites into clean text.": {"uk": "Читай і обходь сайти, перетворюючи їх на чистий текст.", "it": "Leggi e scansiona siti web trasformandoli in testo pulito."},
    "Run thousands of ready-made scrapers and tools from Apify Store.": {"uk": "Запускай тисячі готових скраперів та інструментів з Apify Store.", "it": "Esegui migliaia di scraper e strumenti pronti da Apify Store."},
    "Find scientific icons and templates in BioRender.": {"uk": "Знаходь наукові іконки й шаблони в BioRender.", "it": "Trova icone e modelli scientifici in BioRender."},
    "Search flights and compare prices.": {"uk": "Шукай авіарейси й порівнюй ціни.", "it": "Cerca voli e confronta i prezzi."},
    "Use thousands of apps through your Zapier actions.": {"uk": "Користуйся тисячами застосунків через свої дії в Zapier.", "it": "Usa migliaia di app tramite le tue azioni Zapier."},
    "Run your Make scenarios as tools.": {"uk": "Запускай свої сценарії Make як інструменти.", "it": "Esegui i tuoi scenari Make come strumenti."},
    "Use thousands of app APIs through Pipedream.": {"uk": "Користуйся API тисяч застосунків через Pipedream.", "it": "Usa le API di migliaia di app tramite Pipedream."},
    "Read, search and sort your mail into folders or labels; drafts and sending only after you confirm.": {"uk": "Читає, шукає й розкладає твою пошту по папках чи ярликах; чернетки й надсилання — лише після твого підтвердження.", "it": "Legge, cerca e ordina la tua posta in cartelle o etichette; bozze e invio solo dopo la tua conferma."},
    "Create folders and save files in your Google Drive, after you confirm.": {"uk": "Створює папки й зберігає файли на твоєму Google Диску — після твого підтвердження.", "it": "Crea cartelle e salva file nel tuo Google Drive, dopo la tua conferma."},
    "Delete the copy in Google Drive and set sync up again? The chats on your devices stay and go into the new copy. Other devices will then need the new password, or nothing if you sync without one.": {"uk": "Видалити копію в Google Drive і налаштувати синхронізацію заново? Чати на твоїх пристроях залишаться й потраплять у нову копію. Іншим пристроям тоді знадобиться новий пароль, або нічого, якщо синхронізуєш без пароля.", "it": "Eliminare la copia in Google Drive e configurare di nuovo la sincronizzazione? Le chat sui tuoi dispositivi restano e finiscono nella nuova copia. Gli altri dispositivi avranno poi bisogno della nuova password, o di niente se sincronizzi senza password."},
    "The copy in Google Drive was deleted on another device. Enter the new password from that device, or set sync up again here.": {"uk": "Копію в Google Drive видалили на іншому пристрої. Введи новий пароль з того пристрою або налаштуй синхронізацію заново тут.", "it": "La copia in Google Drive è stata eliminata su un altro dispositivo. Inserisci la nuova password di quel dispositivo, oppure configura di nuovo la sincronizzazione qui."},
    "The copy in Google Drive has a password. Enter it, or start over if you forgot it.": {"uk": "Копія в Google Drive захищена паролем. Введи його або почни заново, якщо забув.", "it": "La copia in Google Drive ha una password. Inseriscila, oppure ricomincia da capo se l'hai dimenticata."},
    "Lanterna uses only a hidden folder of its own in your Google Drive. You choose next: a sync password only you know, or just your Google account.": {"uk": "Lanterna використовує тільки свою приховану папку у твоєму Google Drive. Далі ти вибереш: пароль синхронізації, який знаєш лише ти, або просто акаунт Google.", "it": "Lanterna usa solo una sua cartella nascosta nel tuo Google Drive. Poi scegli tu: una password di sincronizzazione che conosci solo tu, o solo il tuo account Google."},
    "Sync without a password": {"uk": "Синхронізувати без пароля", "it": "Sincronizza senza password"},
    "Just your Google account: other devices only need to sign in. Anyone who gets into that account could read the chats, so API keys aren't synced this way: you add them on each device.": {"uk": "Лише акаунт Google: на інших пристроях достатньо увійти. Хто потрапить у цей акаунт, зможе прочитати чати, тому API-ключі так не синхронізуються: їх додаєш на кожному пристрої.", "it": "Solo il tuo account Google: sugli altri dispositivi basta accedere. Chi entra in quell'account potrebbe leggere le chat, quindi così le chiavi API non si sincronizzano: le aggiungi su ogni dispositivo."},
    "Forgot your password? Start over": {"uk": "Забув пароль? Почати заново", "it": "Password dimenticata? Ricomincia"},
    "Without a password: API keys stay on each device.": {"uk": "Без пароля: API-ключі залишаються на кожному пристрої.", "it": "Senza password: le chiavi API restano su ogni dispositivo."},
    "All commands": {"uk": "Усі команди", "it": "Tutti i comandi"},
    "Menu": {"uk": "Меню", "it": "Menu"},
    "Type to find a command…": {"uk": "Почни писати, щоб знайти команду…", "it": "Scrivi per trovare un comando…"},
    "No tools yet.": {"uk": "Інструментів поки немає.", "it": "Ancora nessuno strumento."},
    "Enter sends · Ctrl+P: all commands · Ctrl+N: new chat · /file and a path: attach a file": {"uk": "Enter — надіслати · Ctrl+P — усі команди · Ctrl+N — нова розмова · /file і шлях — додати файл", "it": "Invio invia · Ctrl+P: tutti i comandi · Ctrl+N: nuova chat · /file e un percorso: allega un file"},
    "Enter: choose · Tab: next · Esc: close": {"uk": "Enter — вибрати · Tab — далі · Esc — закрити", "it": "Invio: scegli · Tab: avanti · Esc: chiudi"},
    "Tab: next · ←/→: tabs · Esc: close": {"uk": "Tab — далі · ←/→ — вкладки · Esc — закрити", "it": "Tab: avanti · ←/→: schede · Esc: chiudi"},
    "Create {path} in {place}": {"uk": "Створити {path} у папці {place}", "it": "Creare {path} in {place}"},
    "Created {path} in {place}": {"uk": "Створено {path} у папці {place}", "it": "Creato {path} in {place}"},
    "Accent color": {"uk": "Колір акценту", "it": "Colore di accento"},
    "Text size": {"uk": "Розмір тексту", "it": "Dimensione del testo"},
    "Night light": {"uk": "Нічне світло", "it": "Luce notturna"},
    "Do not disturb": {"uk": "Не турбувати", "it": "Non disturbare"},
    "Icons": {"uk": "Значки", "it": "Icone"},
    "Mouse pointer": {"uk": "Вказівник миші", "it": "Puntatore del mouse"},
    "Pointer size": {"uk": "Розмір вказівника", "it": "Dimensione del puntatore"},
    "Theme of older apps": {"uk": "Тема старіших програм", "it": "Tema delle app meno recenti"},
    "Interface font": {"uk": "Шрифт інтерфейсу", "it": "Carattere dell'interfaccia"},
    "Seconds on the clock": {"uk": "Секунди на годиннику", "it": "Secondi nell'orologio"},
    "Weekday on the clock": {"uk": "День тижня на годиннику", "it": "Giorno della settimana nell'orologio"},
    "Battery percentage": {"uk": "Відсоток заряду", "it": "Percentuale della batteria"},
    "Animations": {"uk": "Анімації", "it": "Animazioni"},
    "Hot corner": {"uk": "Активний кут", "it": "Angolo attivo"},
    "Window buttons": {"uk": "Кнопки вікон", "it": "Pulsanti delle finestre"},
    "Wallpaper": {"uk": "Шпалери", "it": "Sfondo"},
    "Volume": {"uk": "Гучність", "it": "Volume"},
    "Sound off": {"uk": "Звук вимкнено", "it": "Audio disattivato"},
    "Transparency effects": {"uk": "Ефекти прозорості", "it": "Effetti di trasparenza"},
    "Accent color on Start and taskbar": {"uk": "Колір акценту в «Пуску» й на панелі завдань", "it": "Colore di accento in Start e sulla barra"},
    "Taskbar icons on the left": {"uk": "Значки панелі завдань ліворуч", "it": "Icone della barra a sinistra"},
    "Show file name extensions": {"uk": "Показувати розширення файлів", "it": "Mostra le estensioni dei file"},
    "Show hidden files": {"uk": "Показувати приховані файли", "it": "Mostra i file nascosti"},
    "on": {"uk": "увімк.", "it": "attivo"},
    "off": {"uk": "вимк.", "it": "disattivo"},
    "blue": {"uk": "синій", "it": "blu"},
    "teal": {"uk": "бірюзовий", "it": "verde acqua"},
    "green": {"uk": "зелений", "it": "verde"},
    "yellow": {"uk": "жовтий", "it": "giallo"},
    "orange": {"uk": "помаранчевий", "it": "arancione"},
    "red": {"uk": "червоний", "it": "rosso"},
    "pink": {"uk": "рожевий", "it": "rosa"},
    "purple": {"uk": "фіолетовий", "it": "viola"},
    "slate": {"uk": "сірий", "it": "ardesia"},
    "close": {"uk": "лише «закрити»", "it": "solo «chiudi»"},
    "minimize_close": {"uk": "«згорнути» й «закрити»", "it": "«riduci» e «chiudi»"},
    "all": {"uk": "усі три кнопки", "it": "tutti e tre i pulsanti"},
    "all_left": {"uk": "усі три кнопки ліворуч", "it": "tutti e tre a sinistra"},
    "Change: {name}": {"uk": "Змінити: {name}", "it": "Cambiare: {name}"},
    "Changed: {name}": {"uk": "Змінено: {name}", "it": "Cambiato: {name}"},
    "Change {count} settings of the look": {"uk": ["Змінити {count} налаштування вигляду системи", "Змінити {count} налаштування вигляду системи", "Змінити {count} налаштувань вигляду системи"], "it": "Cambiare l'aspetto ({count} impostazioni)"},
    "Changed {count} settings of the look": {"uk": ["Змінено {count} налаштування вигляду системи", "Змінено {count} налаштування вигляду системи", "Змінено {count} налаштувань вигляду системи"], "it": "Aspetto cambiato ({count} impostazioni)"},
    "Let Lanterna act on its own in this chat for {count} min": {"uk": "Дозволити Lanterna діяти самій у цій розмові на {count} хв", "it": "Lasciare che Lanterna agisca da sola in questa chat per {count} min"},
    "Lanterna acts on its own here for {count} min": {"uk": "Lanterna діє сама в цій розмові {count} хв", "it": "Lanterna agisce da sola qui per {count} min"},
    "The old values are kept: Undo puts them back.": {"uk": "Старі значення збережено: кнопка «Повернути як було» поверне їх.", "it": "I valori precedenti sono conservati: Ripristina li rimette."},
    "Without asking: files and folders (deleting only to the Recycle Bin), the look and settings, installing programs from the catalog. Still asks: removing programs, mail, GitHub, Google Drive, other services. Every change is in What Lanterna did, with Undo. You can stop it any time.": {"uk": "Без запитань: файли й папки (видалення — лише в Кошик), вигляд і налаштування системи, встановлення програм із каталогу. Як і раніше, питатиме: видалення програм, пошта, GitHub, Google Drive, інші сервіси. Кожна зміна є в «Що зробила Lanterna», з кнопкою «Повернути як було». Зупинити можна будь-коли.", "it": "Senza chiedere: file e cartelle (eliminati solo nel Cestino), aspetto e impostazioni, installazione di programmi dal catalogo. Chiede ancora: rimozione di programmi, posta, GitHub, Google Drive, altri servizi. Ogni modifica è in Cosa ha fatto Lanterna, con Ripristina. Puoi fermarla quando vuoi."},
    "on its own; Undo is in What Lanterna did": {"uk": "сама; «Повернути як було» — у «Що зробила Lanterna»", "it": "da sola; Ripristina è in Cosa ha fatto Lanterna"},
    "Lanterna acts on its own in this chat: {n} min left": {"uk": "Lanterna діє сама в цій розмові: залишилось {n} хв", "it": "Lanterna agisce da sola in questa chat: restano {n} min"},
    "Stop": {"uk": "Зупинити", "it": "Ferma"},
    "Didn't find it? Type its name in Search: Lanterna also looks in the public MCP catalog, which has thousands more servers made by other people.": {"uk": "Не знайшов? Введи назву в пошук: Lanterna шукає і у відкритому каталозі MCP, де ще тисячі серверів від інших людей.", "it": "Non l'hai trovato? Scrivi il nome in Cerca: Lanterna guarda anche nel catalogo pubblico MCP, con migliaia di altri server fatti da altre persone."},
    "Work with projects, to-dos, messages and schedules in Basecamp.": {"uk": "Працюй із проєктами, справами, повідомленнями й розкладами в Basecamp.", "it": "Lavora con progetti, cose da fare, messaggi e calendari in Basecamp."},
    "Read and edit your Craft documents.": {"uk": "Читай і редагуй свої документи в Craft.", "it": "Leggi e modifica i tuoi documenti Craft."},
    "Find, create and update stories and epics in Shortcut.": {"uk": "Знаходь, створюй і оновлюй історії та епіки в Shortcut.", "it": "Trova, crea e aggiorna storie ed epic in Shortcut."},
    "Make forms and read the answers in Jotform.": {"uk": "Створюй форми й читай відповіді в Jotform.", "it": "Crea moduli e leggi le risposte in Jotform."},
    "Search your meeting recordings, notes and summaries in Fathom.": {"uk": "Шукай записи зустрічей, нотатки й підсумки у Fathom.", "it": "Cerca registrazioni, note e riassunti delle riunioni in Fathom."},
    "Search your meeting transcripts and summaries in Otter.": {"uk": "Шукай розшифровки й підсумки зустрічей в Otter.", "it": "Cerca trascrizioni e riassunti delle riunioni in Otter."},
    "Find meeting notes, transcripts and action items from Krisp.": {"uk": "Знаходь нотатки, розшифровки й завдання зі зустрічей у Krisp.", "it": "Trova note, trascrizioni e azioni delle riunioni da Krisp."},
    "Make flowcharts, mind maps and wireframes in Whimsical.": {"uk": "Створюй блок-схеми, карти думок і макети у Whimsical.", "it": "Crea diagrammi di flusso, mappe mentali e wireframe in Whimsical."},
    "Make and edit images, video and audio with Picsart's AI tools.": {"uk": "Створюй і редагуй зображення, відео й аудіо за допомогою ШІ-інструментів Picsart.", "it": "Crea e modifica immagini, video e audio con gli strumenti IA di Picsart."},
    "Make videos with AI presenters in HeyGen.": {"uk": "Створюй відео з ШІ-ведучими в HeyGen.", "it": "Crea video con presentatori IA in HeyGen."},
    "Make and edit presentations from a short brief.": {"uk": "Створюй і редагуй презентації за коротким описом.", "it": "Crea e modifica presentazioni da una breve descrizione."},
    "Deploy and manage apps, servers and databases on DigitalOcean.": {"uk": "Розгортай і керуй застосунками, серверами й базами даних у DigitalOcean.", "it": "Pubblica e gestisci app, server e database su DigitalOcean."},
    "Deploy and manage Railway projects and services.": {"uk": "Розгортай і керуй проєктами та сервісами в Railway.", "it": "Pubblica e gestisci progetti e servizi su Railway."},
    "Manage Heroku apps, add-ons and logs.": {"uk": "Керуй застосунками, доповненнями й логами в Heroku.", "it": "Gestisci app, componenti aggiuntivi e log di Heroku."},
    "Build and change Lovable apps.": {"uk": "Створюй і змінюй застосунки в Lovable.", "it": "Crea e modifica app Lovable."},
    "Work with Postman collections, APIs and environments.": {"uk": "Працюй із колекціями, API та середовищами в Postman.", "it": "Lavora con raccolte, API e ambienti di Postman."},
    "Check builds and pipelines in Buildkite.": {"uk": "Перевіряй збірки й конвеєри в Buildkite.", "it": "Controlla build e pipeline in Buildkite."},
    "Manage PlanetScale databases and branches.": {"uk": "Керуй базами даних і гілками в PlanetScale.", "it": "Gestisci database e branch di PlanetScale."},
    "Manage organizations, users and sign-in in WorkOS.": {"uk": "Керуй організаціями, користувачами й входом у WorkOS.", "it": "Gestisci organizzazioni, utenti e accesso in WorkOS."},
    "Read and edit content in your Sanity projects.": {"uk": "Читай і редагуй вміст у своїх проєктах Sanity.", "it": "Leggi e modifica i contenuti dei tuoi progetti Sanity."},
    "Upload and manage videos and live streams in Mux.": {"uk": "Завантажуй і керуй відео та трансляціями в Mux.", "it": "Carica e gestisci video e dirette in Mux."},
    "Open web pages and take screenshots with Cloudflare's browser.": {"uk": "Відкривай вебсторінки й роби знімки екрана браузером Cloudflare.", "it": "Apri pagine web e fai screenshot con il browser di Cloudflare."},
    "See the builds of your Cloudflare Workers.": {"uk": "Дивись збірки своїх Cloudflare Workers.", "it": "Guarda le build dei tuoi Cloudflare Workers."},
    "Run AI models on Replicate.": {"uk": "Запускай ШІ-моделі на Replicate.", "it": "Esegui modelli IA su Replicate."},
    "Make images, video and audio with the models on fal.": {"uk": "Створюй зображення, відео й аудіо моделями на fal.", "it": "Crea immagini, video e audio con i modelli su fal."},
    "Up-to-date documentation for coding tools and libraries.": {"uk": "Свіжа документація інструментів і бібліотек для програмування.", "it": "Documentazione aggiornata di strumenti e librerie per programmare."},
    "Ask questions about any public GitHub repository.": {"uk": "Став запитання про будь-який відкритий репозиторій на GitHub.", "it": "Fai domande su qualsiasi repository pubblico di GitHub."},
    "Read the docs and code of public GitHub projects.": {"uk": "Читай документацію й код відкритих проєктів на GitHub.", "it": "Leggi documentazione e codice dei progetti pubblici su GitHub."},
    "Search Kaggle datasets, competitions and notebooks.": {"uk": "Шукай набори даних, змагання й ноутбуки на Kaggle.", "it": "Cerca dataset, competizioni e notebook su Kaggle."},
    "Look at markets and your portfolio at Interactive Brokers.": {"uk": "Дивись ринки й свій портфель в Interactive Brokers.", "it": "Guarda i mercati e il tuo portafoglio su Interactive Brokers."},
    "Look at subscriptions, payments and revenue in Paddle.": {"uk": "Дивись підписки, платежі й дохід у Paddle.", "it": "Guarda abbonamenti, pagamenti e ricavi in Paddle."},
    "Stock, currency and crypto market data.": {"uk": "Дані ринків акцій, валют і криптовалют.", "it": "Dati di mercato su azioni, valute e cripto."},
    "Crypto prices and market data.": {"uk": "Ціни й ринкові дані криптовалют.", "it": "Prezzi e dati di mercato delle cripto."},
    "Live crypto prices and trades on the Crypto.com Exchange.": {"uk": "Поточні ціни й угоди на біржі Crypto.com.", "it": "Prezzi e scambi in tempo reale su Crypto.com Exchange."},
    "Search scientific papers and see how they were cited.": {"uk": "Шукай наукові статті й дивись, як їх цитували.", "it": "Cerca articoli scientifici e guarda come sono stati citati."},
    "Find answers in scientific research papers.": {"uk": "Знаходь відповіді в наукових дослідженнях.", "it": "Trova risposte negli articoli di ricerca scientifica."},
    "Web search made for AI assistants.": {"uk": "Пошук в інтернеті, зроблений для ШІ-помічників.", "it": "Ricerca web fatta per gli assistenti IA."},
    "Read web pages as clean text and search papers.": {"uk": "Читай вебсторінки як чистий текст і шукай наукові статті.", "it": "Leggi le pagine web come testo pulito e cerca articoli."},
    "Internet traffic, attacks and trends from Cloudflare Radar.": {"uk": "Інтернет-трафік, атаки й тенденції з Cloudflare Radar.", "it": "Traffico internet, attacchi e tendenze da Cloudflare Radar."},
    "Maps, places, directions and travel times from Mapbox.": {"uk": "Мапи, місця, маршрути й час у дорозі з Mapbox.", "it": "Mappe, luoghi, percorsi e tempi di viaggio da Mapbox."},
    "Manage newsletters, posts and subscribers in beehiiv.": {"uk": "Керуй розсилками, дописами й підписниками в beehiiv.", "it": "Gestisci newsletter, post e iscritti in beehiiv."},
    "Make short links and QR codes and see their clicks.": {"uk": "Створюй короткі посилання й QR-коди та дивись, скільки по них клікають.", "it": "Crea link brevi e codici QR e guarda i clic."},
    "Manage your domains and DNS at Porkbun.": {"uk": "Керуй своїми доменами й DNS у Porkbun.", "it": "Gestisci i tuoi domini e DNS su Porkbun."},
    "Check if a domain name is free and get name ideas.": {"uk": "Перевір, чи вільний домен, і отримай ідеї для назви.", "it": "Controlla se un dominio è libero e ricevi idee per il nome."},
    "Xero lets only apps it approved use its connector.": {"uk": "Xero пускає до свого конектора лише схвалені ним програми.", "it": "Xero consente il suo connettore solo alle app che ha approvato."},
    "Zendesk lets only apps it approved use its connector.": {"uk": "Zendesk пускає до свого конектора лише схвалені ним програми.", "it": "Zendesk consente il suo connettore solo alle app che ha approvato."},
    "ElevenLabs lets only apps it approved use its connector.": {"uk": "ElevenLabs пускає до свого конектора лише схвалені ним програми.", "it": "ElevenLabs consente il suo connettore solo alle app che ha approvato."},
    "Render lets only apps it approved use its connector.": {"uk": "Render пускає до свого конектора лише схвалені ним програми.", "it": "Render consente il suo connettore solo alle app che ha approvato."},
    "Indeed didn't accept Lanterna's sign-in.": {"uk": "Indeed не прийняв вхід через Lanterna.", "it": "Indeed non ha accettato l'accesso di Lanterna."},
    "ZoomInfo didn't accept Lanterna's sign-in.": {"uk": "ZoomInfo не прийняв вхід через Lanterna.", "it": "ZoomInfo non ha accettato l'accesso di Lanterna."},
    "Lanterna didn't run anything in this reply: nothing was installed, opened or changed.": {"uk": "У цій відповіді Lanterna нічого не запускала: нічого не встановлено, не відкрито й не змінено.", "it": "In questa risposta Lanterna non ha eseguito nulla: niente è stato installato, aperto o cambiato."},
    "Name new chats automatically": {"uk": "Давати назви новим чатам", "it": "Dai un nome alle nuove chat"},
    "After the first answer, a fast online model (or the local one in Local mode) gives the chat a short name. One small extra request.": {"uk": "Після першої відповіді швидка онлайн-модель (або локальна в локальному режимі) дає чату коротку назву. Один маленький додатковий запит.", "it": "Dopo la prima risposta, un modello online veloce (o quello locale in modalità Locale) dà alla chat un nome breve. Una piccola richiesta in più."},
})

# Local models (stage 5) — same wording as the window app
_T.update({
    "Auto": {"uk": "Авто", "it": "Auto"},
    "Automatic": {"uk": "Автоматично", "it": "Automatico"},
    "Chat model": {"uk": "Модель для розмов", "it": "Modello per la chat"},
    "Check again": {"uk": "Перевірити знову", "it": "Controlla di nuovo"},
    "Cloud": {"uk": "Хмара", "it": "Cloud"},
    "Continue": {"uk": "Далі", "it": "Avanti"},
    "Download ({s})": {"uk": "Завантажити ({s})", "it": "Scarica ({s})"},
    "Download Ollama": {"uk": "Завантажити Ollama", "it": "Scarica Ollama"},
    "Download at least one model to continue.": {"uk": "Щоб продовжити, завантаж хоча б одну модель.", "it": "Scarica almeno un modello per continuare."},
    "Download failed: {e}": {"uk": "Не вдалося завантажити: {e}", "it": "Download non riuscito: {e}"},
    "Downloads start only when you press the button. Models are stored by Ollama on this computer.": {"uk": "Завантаження почнеться лише після натискання кнопки. Моделі зберігає Ollama на цьому комп'ютері.", "it": "Il download parte solo quando premi il pulsante. I modelli restano su questo computer, gestiti da Ollama."},
    "For chatting": {"uk": "Для розмов", "it": "Per chiacchierare"},
    "For harder questions": {"uk": "Для складніших питань", "it": "Per domande difficili"},
    "For photos": {"uk": "Для фото", "it": "Per le foto"},
    "Free models online. Works on any laptop.": {"uk": "Безкоштовні моделі онлайн. Працює на будь-якому ноутбуці.", "it": "Modelli gratuiti online. Funziona su qualsiasi portatile."},
    "Good for local models of about 8B. Auto mode fits best.": {"uk": "Добре тягне локальні моделі розміру ~8B. Найкраще підходить режим «Авто».", "it": "Va bene per modelli locali da circa 8B. La modalità Auto è la più adatta."},
    "How should Lanterna think?": {"uk": "Як Lanterna думатиме?", "it": "Come deve pensare Lanterna?"},
    "Installed": {"uk": "Встановлено", "it": "Installato"},
    "Local": {"uk": "Локально", "it": "Locale"},
    "Local first, cloud when needed.": {"uk": "Спершу локально, хмара — коли треба.", "it": "Prima locale, cloud quando serve."},
    "Local models": {"uk": "Локальні моделі", "it": "Modelli locali"},
    "Local models need Ollama, a free app. Install it, start it, then press Check again.": {"uk": "Для локальних моделей потрібна Ollama — безкоштовна програма. Встанови її, запусти й натисни «Перевірити знову».", "it": "I modelli locali richiedono Ollama, un'app gratuita. Installala, avviala e premi Controlla di nuovo."},
    "Long questions, proofs, code and analysis go to a bigger online model. Private chats: turn it off.": {"uk": "Довгі питання, доведення, код і аналіз отримає більша онлайн-модель. Для приватних розмов — вимкни.", "it": "Domande lunghe, dimostrazioni, codice e analisi vanno a un modello online più grande. Per chat private: disattivalo."},
    "Mode": {"uk": "Режим", "it": "Modalità"},
    "Models run on your graphics card. Fully private.": {"uk": "Моделі працюють на твоїй відеокарті. Повна приватність.", "it": "I modelli girano sulla tua scheda video. Totalmente privato."},
    "No graphics card found": {"uk": "Відеокарту не знайдено", "it": "Nessuna scheda video trovata"},
    "No local model yet. Download one in Settings → Local models.": {"uk": "Локальної моделі ще немає. Завантаж її в Налаштуваннях → Локальні моделі.", "it": "Nessun modello locale. Scaricane uno in Impostazioni → Modelli locali."},
    "Not enough disk space": {"uk": "Мало місця на диску", "it": "Spazio su disco insufficiente"},
    "Ollama isn't running. Start it, or switch to Cloud in Settings.": {"uk": "Ollama не запущена. Запусти її або перемкнися на «Хмару» в Налаштуваннях.", "it": "Ollama non è attivo. Avvialo o passa al Cloud nelle Impostazioni."},
    "Photo model": {"uk": "Модель для фото", "it": "Modello per le foto"},
    "Recommended for this computer": {"uk": "Рекомендовано для цього комп'ютера", "it": "Consigliati per questo computer"},
    "Send hard questions to the cloud": {"uk": "Складні питання віддавати хмарі", "it": "Manda le domande difficili al cloud"},
    "Small local models will work. Hard questions are better in the cloud.": {"uk": "Малі локальні моделі працюватимуть. Складні питання краще віддавати хмарі.", "it": "I modelli locali piccoli funzionano. Le domande difficili vanno meglio nel cloud."},
    "Strong card: bigger local models fit.": {"uk": "Потужна карта: влізуть більші локальні моделі.", "it": "Scheda potente: ci stanno modelli locali più grandi."},
    "This computer is better with cloud models. Small local models will be slow.": {"uk": "Цьому комп'ютеру краще підходять хмарні моделі. Малі локальні працюватимуть повільно.", "it": "Questo computer va meglio con i modelli cloud. Quelli locali piccoli saranno lenti."},
    "To understand photos, download a photo model in Settings → Local models.": {"uk": "Щоб розуміти фото, завантаж модель для фото в Налаштуваннях → Локальні моделі.", "it": "Per capire le foto, scarica un modello per le foto in Impostazioni → Modelli locali."},
    "Use the cloud instead": {"uk": "Краще хмара", "it": "Usa il cloud"},
    "Very strong card: the biggest open models fit.": {"uk": "Дуже потужна карта: влізуть найбільші відкриті моделі.", "it": "Scheda molto potente: ci stanno i modelli aperti più grandi."},
})


# Local models (stage 5) — same wording as the window app
_T.update({
    "Free disk": {"uk": "Вільно на диску", "it": "Disco libero"},
    "GB": {"uk": "ГБ", "it": "GB"},
    "Graphics card": {"uk": "Відеокарта", "it": "Scheda video"},
    "Ollama {v} is running": {"uk": "Ollama {v} працює", "it": "Ollama {v} è attivo"},
    "RAM": {"uk": "Оперативна пам'ять", "it": "RAM"},
    "Checking for updates…": {"uk": "Перевіряю оновлення…", "it": "Controllo gli aggiornamenti…"},
    "Version {v} is available": {"uk": "Доступна версія {v}", "it": "È disponibile la versione {v}"},
    "You have the latest version": {"uk": "У тебе найновіша версія", "it": "Hai l'ultima versione"},
    "Model name?": {"uk": "Яка назва моделі?", "it": "Nome del modello?"},
    "Ollama is not running. Install it from {url}": {"uk": "Ollama не запущена. Встанови її звідси: {url}",
                                                     "it": "Ollama non è attivo. Installalo da {url}"},
    "This command is for Linux. On Windows use the installer.": {
        "uk": "Ця команда для Linux. На Windows скористайся інсталятором.",
        "it": "Questo comando è per Linux. Su Windows usa il programma di installazione."},
    "Removed from the app menu.": {"uk": "Прибрано з меню програм.", "it": "Rimosso dal menu delle app."},
    "Lanterna is in your app menu now. Press Super and type Lanterna.": {
        "uk": "Lanterna тепер у меню програм. Натисни Super і введи Lanterna.",
        "it": "Lanterna ora è nel menu delle app. Premi Super e scrivi Lanterna."},
})


# Update notice (0.1.1)
_T.update({
    "Download": {"uk": "Завантажити", "it": "Scarica"},
    "Lanterna {v} is out": {"uk": "Вийшла Lanterna {v}", "it": "È uscita Lanterna {v}"},
    "You have {v}.": {"uk": "У тебе {v}.", "it": "Hai la {v}."},
    "What's new": {"uk": "Що нового", "it": "Novità"},
    "How to update": {"uk": "Як оновити", "it": "Come aggiornare"},
    "Later": {"uk": "Пізніше", "it": "Più tardi"},
    "Copy": {"uk": "Копіювати", "it": "Copia"},
    "Copied": {"uk": "Скопійовано", "it": "Copiato"},
    "Release page": {"uk": "Сторінка релізу", "it": "Pagina della release"},
    "Updates": {"uk": "Оновлення", "it": "Aggiornamenti"},
    "Check for a new version when Lanterna starts": {"uk": "Перевіряти нову версію під час запуску", "it": "Controlla se c'è una nuova versione all'avvio"},
    "A plain request to the project's release page, nothing about you.": {"uk": "Простий запит до сторінки релізів проєкту, нічого про тебе.", "it": "Una semplice richiesta alla pagina delle release del progetto, niente su di te."},
    "Press Download and save {file}.": {"uk": "Натисни «Завантажити» і збережи {file}.", "it": "Premi «Scarica» e salva {file}."},
    "Close Lanterna, then run the file you downloaded.": {"uk": "Закрий Lanterna і запусти завантажений файл.", "it": "Chiudi Lanterna e avvia il file scaricato."},
    "If Windows says “Windows protected your PC”, choose More info → Run anyway.": {"uk": "Якщо Windows напише «Windows захистила ваш ПК», вибери «Докладніше» → «Однаково запустити».", "it": "Se Windows dice «Windows ha protetto il PC», scegli «Ulteriori informazioni» → «Esegui comunque»."},
    "Your chats, settings and keys stay as they are.": {"uk": "Чати, налаштування й ключі залишаться як є.", "it": "Chat, impostazioni e chiavi restano come sono."},
    "Close Lanterna, unzip the new folder and use it instead of the old one.": {"uk": "Закрий Lanterna, розпакуй нову папку й користуйся нею замість старої.", "it": "Chiudi Lanterna, estrai la nuova cartella e usala al posto della vecchia."},
    "Close Lanterna.": {"uk": "Закрий Lanterna.", "it": "Chiudi Lanterna."},
    "In the project folder run:": {"uk": "У папці проєкту виконай:", "it": "Nella cartella del progetto esegui:"},
    "Start Lanterna again.": {"uk": "Запусти Lanterna знову.", "it": "Riapri Lanterna."},
    "Open a terminal and run:": {"uk": "Відкрий термінал і виконай:", "it": "Apri un terminale ed esegui:"},
    "Start Lanterna again. Your chats, settings and keys stay as they are.": {"uk": "Запусти Lanterna знову. Чати, налаштування й ключі залишаться як є.", "it": "Riapri Lanterna. Chat, impostazioni e chiavi restano come sono."},
    "Couldn't check for updates. Are you online?": {"uk": "Не вдалося перевірити оновлення. Є інтернет?", "it": "Impossibile controllare gli aggiornamenti. Sei online?"},
})


# Bug reports (0.1.2)
_T.update({
    "Report a bug": {"uk": "Повідомити про помилку", "it": "Segnala un bug"},
    "Found a bug?": {"uk": "Є помилка?", "it": "Hai trovato un bug?"},
    "Tell what went wrong. You see the whole text first, and you send it yourself.": {"uk": "Розкажи, що пішло не так. Спершу ти бачиш увесь текст і надсилаєш його сам.", "it": "Racconta cosa non va. Prima vedi tutto il testo, e lo invii tu."},
    "What did you do, what happened, and what did you expect?": {"uk": "Що ти робив, що сталося і чого ти очікував?", "it": "Cosa hai fatto, cosa è successo e cosa ti aspettavi?"},
    "Add app and system info": {"uk": "Додати дані про програму й систему", "it": "Aggiungi info su app e sistema"},
    "Version, system, mode and the last errors. Never chats, keys or your name.": {"uk": "Версія, система, режим і останні помилки. Ніколи — чати, ключі чи твоє ім'я.", "it": "Versione, sistema, modalità e ultimi errori. Mai chat, chiavi o il tuo nome."},
    "This is exactly what will be sent:": {"uk": "Ось що саме буде надіслано:", "it": "Ecco esattamente cosa verrà inviato:"},
    "Write e-mail": {"uk": "Написати листа", "it": "Scrivi e-mail"},
    "Open on GitHub": {"uk": "Відкрити на GitHub", "it": "Apri su GitHub"},
    "Copy text": {"uk": "Скопіювати текст", "it": "Copia il testo"},
    "Write a few words first.": {"uk": "Спершу напиши кілька слів.", "it": "Scrivi prima qualche parola."},
    "Your mail app opens with the letter ready. Check it and press Send.": {"uk": "Відкриється твоя поштова програма з готовим листом. Перевір і натисни «Надіслати».", "it": "Si apre la tua app di posta con la lettera pronta. Controlla e premi Invia."},
    "No mail app? Copy the text and send it to {email} from any mail.": {"uk": "Немає поштової програми? Скопіюй текст і надішли на {email} з будь-якої пошти.", "it": "Niente app di posta? Copia il testo e invialo a {email} da qualsiasi posta."},
    "The text is long, so the letter is shortened. The full text is copied: paste it into the letter.": {"uk": "Текст довгий, тому лист скорочено. Повний текст скопійовано — встав його в лист.", "it": "Il testo è lungo, quindi la lettera è accorciata. Il testo completo è copiato: incollalo nella lettera."},
    "Reports by e-mail are coming soon. For now open it on GitHub (free account) or copy the text.": {"uk": "Звіти поштою скоро будуть. Поки що відкрий звіт на GitHub (безкоштовний акаунт) або скопіюй текст.", "it": "Le segnalazioni via e-mail arrivano presto. Per ora aprila su GitHub (account gratuito) o copia il testo."},
})


# Google sign-in and sync (0.2.0)
_T.update({
    "Account and sync": {"uk": "Акаунт і синхронізація", "it": "Account e sincronizzazione"},
    "Sign in with Google to see your chats on all your devices.": {"uk": "Увійди через Google, щоб бачити свої чати на всіх пристроях.", "it": "Accedi con Google per vedere le tue chat su tutti i dispositivi."},
    "Lanterna uses only a hidden folder of its own in your Google Drive. Your chats, settings and API keys there are encrypted with a password only you know.": {"uk": "Lanterna використовує тільки свою приховану папку у твоєму Google Drive. Чати, налаштування й API-ключі там зашифровані паролем, який знаєш лише ти.", "it": "Lanterna usa solo una sua cartella nascosta nel tuo Google Drive. Lì chat, impostazioni e chiavi API sono cifrate con una password che conosci solo tu."},
    "Your chats, settings and API keys on all your devices. The same sign-in also connects Google Drive.": {"uk": "Твої чати, налаштування й API-ключі на всіх пристроях. Цей самий вхід підключає і Google Drive.", "it": "Chat, impostazioni e chiavi API su tutti i tuoi dispositivi. Lo stesso accesso collega anche Google Drive."},
    "Already use Lanterna on another device? Sign in and everything comes over by itself.": {"uk": "Вже користуєшся Lanterna на іншому пристрої? Увійди, і все підтягнеться саме.", "it": "Usi già Lanterna su un altro dispositivo? Accedi e tutto arriva da solo."},
    "Continue without an account": {"uk": "Продовжити без акаунта", "it": "Continua senza account"},
    "You can sign in later in Settings → Account and sync.": {"uk": "Увійти можна й пізніше: Налаштування → Акаунт і синхронізація.", "it": "Puoi accedere più tardi in Impostazioni → Account e sincronizzazione."},
    "Google didn't give Lanterna the permission it needs. Sign in again and leave the box for Lanterna's own folder ticked.": {"uk": "Google не дав Lanterna потрібного дозволу. Увійди знову й залиш позначку біля власної папки Lanterna.", "it": "Google non ha dato a Lanterna il permesso necessario. Accedi di nuovo e lascia spuntata la casella per la cartella di Lanterna."},
    "Sign in with Google": {"uk": "Увійти через Google", "it": "Accedi con Google"},
    "Opened in the wrong browser? Copy the link and open it in the browser you use for Google.": {"uk": "Відкрилось не в тому браузері? Скопіюй посилання й відкрий його в браузері, де ти заходиш у Google.", "it": "Si è aperto nel browser sbagliato? Copia il link e aprilo nel browser che usi per Google."},
    "Copy link": {"uk": "Скопіювати посилання", "it": "Copia il link"},
    "Finish signing in in your browser…": {"uk": "Заверши вхід у браузері…", "it": "Completa l'accesso nel browser…"},
    "Choose a sync password (at least 8 characters). You will need it on your other devices.": {"uk": "Придумай пароль синхронізації (щонайменше 8 символів). Він знадобиться на інших пристроях.", "it": "Scegli una password di sincronizzazione (almeno 8 caratteri). Ti servirà sugli altri dispositivi."},
    "If you forget it, the chats on your devices stay, but the copy in Google Drive can't be opened.": {"uk": "Якщо забудеш його, чати на пристроях залишаться, але копію в Google Drive відкрити не вийде.", "it": "Se la dimentichi, le chat sui dispositivi restano, ma la copia su Google Drive non si potrà aprire."},
    "Enter the sync password you chose on your other device.": {"uk": "Введи пароль синхронізації, який ти придумав на іншому пристрої.", "it": "Inserisci la password di sincronizzazione scelta sull'altro dispositivo."},
    "Sync password": {"uk": "Пароль синхронізації", "it": "Password di sincronizzazione"},
    "Wrong password.": {"uk": "Неправильний пароль.", "it": "Password sbagliata."},
    "At least 8 characters.": {"uk": "Щонайменше 8 символів.", "it": "Almeno 8 caratteri."},
    "The sync password was changed on another device. Enter the new one.": {"uk": "Пароль синхронізації змінили на іншому пристрої. Введи новий.", "it": "La password di sincronizzazione è stata cambiata su un altro dispositivo. Inserisci quella nuova."},
    "You were signed out. Sign in again to keep syncing.": {"uk": "Тебе вивело з акаунта. Увійди знову, щоб синхронізація працювала далі.", "it": "Sei uscito dall'account. Accedi di nuovo per continuare a sincronizzare."},
    "Signed in as {account}": {"uk": "Ти увійшов як {account}", "it": "Accesso come {account}"},
    "Signed in with Google": {"uk": "Вхід через Google виконано", "it": "Accesso con Google effettuato"},
    "Last synced at {time}": {"uk": "Остання синхронізація о {time}", "it": "Ultima sincronizzazione alle {time}"},
    "Syncing…": {"uk": "Синхронізую…", "it": "Sincronizzo…"},
    "Sync now": {"uk": "Синхронізувати", "it": "Sincronizza ora"},
    "Sign out": {"uk": "Вийти", "it": "Esci"},
    "Sign out and delete the copy in Google Drive": {"uk": "Вийти й видалити копію з Google Drive", "it": "Esci ed elimina la copia su Google Drive"},
    "Delete the encrypted copy of your chats from Google Drive? Chats on this device stay.": {"uk": "Видалити зашифровану копію чатів з Google Drive? Чати на цьому пристрої залишаться.", "it": "Eliminare la copia cifrata delle chat da Google Drive? Le chat su questo dispositivo restano."},
    "Couldn't sync: {error}": {"uk": "Не вдалося синхронізувати: {error}", "it": "Sincronizzazione non riuscita: {error}"},
})


# Updates, limits, working folder, Google Drive (0.3.0)
_T.update({
    "Update now": {"uk": "Оновити зараз", "it": "Aggiorna ora"},
    "Update by hand": {"uk": "Оновити вручну", "it": "Aggiorna a mano"},
    "Lanterna downloads the update, checks it, installs it over this version and opens again. Your chats, settings and keys stay as they are.": {"uk": "Lanterna завантажить оновлення, перевірить його, встановить поверх цієї версії й відкриється знову. Чати, налаштування й ключі залишаться як є.", "it": "Lanterna scarica l'aggiornamento, lo controlla, lo installa sopra questa versione e si riapre. Chat, impostazioni e chiavi restano come sono."},
    "Downloading the update… {done} of {total} MB": {"uk": "Завантажую оновлення… {done} з {total} МБ", "it": "Scarico l'aggiornamento… {done} di {total} MB"},
    "Installing… Lanterna will close and open again in a moment.": {"uk": "Встановлюю… Lanterna зараз закриється й відкриється знову.", "it": "Installo… Lanterna si chiuderà e si riaprirà tra un attimo."},
    "The update didn't work: {error}": {"uk": "Оновлення не вдалося: {error}", "it": "L'aggiornamento non è riuscito: {error}"},
    "This version keeps working. You can update by hand.": {"uk": "Ця версія працює далі. Можна оновити вручну.", "it": "Questa versione continua a funzionare. Puoi aggiornare a mano."},
    "Limits": {"uk": "Ліміти", "it": "Limiti"},
    "How much of the free limits is left. Counted on this computer from what the services answer; nothing is sent.": {"uk": "Скільки залишилось безкоштовних лімітів. Рахується на цьому комп'ютері з того, що відповідають сервіси; нічого нікуди не надсилається.", "it": "Quanto resta dei limiti gratuiti. Calcolato su questo computer da ciò che rispondono i servizi; non viene inviato nulla."},
    "No requests to online models yet today.": {"uk": "Сьогодні ще не було запитів до онлайн-моделей.", "it": "Oggi ancora nessuna richiesta ai modelli online."},
    "{n} requests today": {"uk": ["{n} запит сьогодні", "{n} запити сьогодні", "{n} запитів сьогодні"], "it": ["{n} richiesta oggi", "{n} richieste oggi"]},
    "{n} refused": {"uk": "{n} відхилено", "it": "{n} rifiutate"},
    "{left} of {limit} left today": {"uk": "сьогодні залишилось {left} з {limit}", "it": "oggi ne restano {left} su {limit}"},
    "full again in {t}": {"uk": "оновиться через {t}", "it": "si ricarica tra {t}"},
    "resting, back in {t}": {"uk": "відпочиває, повернеться через {t}", "it": "in pausa, torna tra {t}"},
    "The service doesn't say how much is left; it is shown when the limit is reached.": {"uk": "Сервіс не каже, скільки залишилось; це буде видно, коли ліміт закінчиться.", "it": "Il servizio non dice quanto resta; si vedrà quando il limite sarà raggiunto."},
    "Requests left today": {"uk": "Залишилось запитів на сьогодні", "it": "Richieste rimaste oggi"},
    "Requests left this minute": {"uk": "Залишилось запитів на цю хвилину", "it": "Richieste rimaste in questo minuto"},
    "Requests left this hour": {"uk": "Залишилось запитів на цю годину", "it": "Richieste rimaste in quest'ora"},
    "Requests left this month": {"uk": "Залишилось запитів на цей місяць", "it": "Richieste rimaste questo mese"},
    "Requests left": {"uk": "Залишилось запитів", "it": "Richieste rimaste"},
    "Tokens left today": {"uk": "Залишилось токенів на сьогодні", "it": "Token rimasti oggi"},
    "Tokens left this minute": {"uk": "Залишилось токенів на цю хвилину", "it": "Token rimasti in questo minuto"},
    "Tokens left this hour": {"uk": "Залишилось токенів на цю годину", "it": "Token rimasti in quest'ora"},
    "Tokens left this month": {"uk": "Залишилось токенів на цей місяць", "it": "Token rimasti questo mese"},
    "Tokens left": {"uk": "Залишилось токенів", "it": "Token rimasti"},
    "{n} s": {"uk": "{n} с", "it": "{n} s"},
    "{n} min": {"uk": "{n} хв", "it": "{n} min"},
    "{n} h": {"uk": "{n} год", "it": "{n} h"},
    "Working folder": {"uk": "Робоча папка", "it": "Cartella di lavoro"},
    "Lanterna can look at the files in one folder you choose, and create or change files there (with a card first or at once, as the mode in Settings → Computer says). It never deletes anything and sees nothing outside this folder.": {
        "uk": "Lanterna може переглядати файли в одній папці, яку ти вибереш, і створювати чи змінювати там файли (спершу з карткою або одразу — як каже режим у Налаштування → Комп'ютер). Вона нічого не видаляє й не бачить нічого поза цією папкою.",
        "it": "Lanterna può guardare i file in una cartella che scegli tu, e creare o modificare file lì (prima con una scheda o subito, come dice la modalità in Impostazioni → Computer). Non elimina mai nulla e non vede nulla fuori da questa cartella."},
    "The files it opens are sent to the model in use (to the online service in Cloud mode).": {"uk": "Файли, які вона відкриває, надсилаються моделі, що зараз працює (у хмарному режимі — онлайн-сервісу).", "it": "I file che apre vengono inviati al modello in uso (al servizio online in modalità Cloud)."},
    "Choose a folder": {"uk": "Вибрати папку", "it": "Scegli una cartella"},
    "Stop using it": {"uk": "Більше не використовувати", "it": "Non usarla più"},
    "Folder path": {"uk": "Шлях до папки", "it": "Percorso della cartella"},
    "No folder chosen.": {"uk": "Папку не вибрано.", "it": "Nessuna cartella scelta."},
    "not found": {"uk": "не знайдено", "it": "non trovata"},
    "There is no such folder.": {"uk": "Такої папки немає.", "it": "Questa cartella non esiste."},
    "Choose a smaller folder: not a whole disk, your whole home folder or a system folder.": {"uk": "Вибери меншу папку: не цілий диск, не всю домашню папку й не системну.", "it": "Scegli una cartella più piccola: non un intero disco, non tutta la cartella home né una cartella di sistema."},
    "Create {path}": {"uk": "Створити {path}", "it": "Creare {path}"},
    "Rewrite {path}": {"uk": "Переписати {path}", "it": "Riscrivere {path}"},
    "Add to {path}": {"uk": "Дописати в {path}", "it": "Aggiungere a {path}"},
    "Create the folder {path}": {"uk": "Створити папку {path}", "it": "Creare la cartella {path}"},
    "Move {path} → {to}": {"uk": "Перемістити {path} → {to}", "it": "Spostare {path} → {to}"},
    "Create the folder {name} in Google Drive": {"uk": "Створити папку {name} у Google Drive", "it": "Creare la cartella {name} su Google Drive"},
    "Upload {path} to Google Drive": {"uk": "Завантажити {path} у Google Drive", "it": "Caricare {path} su Google Drive"},
    "Save {name} to Google Drive": {"uk": "Зберегти {name} у Google Drive", "it": "Salvare {name} su Google Drive"},
    "Cancelled: {what}": {"uk": "Скасовано: {what}", "it": "Annullato: {what}"},
    "Cancelled": {"uk": "Скасовано", "it": "Annullato"},
    "Couldn't do it: {error}": {"uk": "Не вдалося: {error}", "it": "Non è riuscito: {error}"},
    "Lanterna will do this only after you confirm.": {"uk": "Lanterna зробить це тільки після твого підтвердження.", "it": "Lanterna lo farà solo dopo la tua conferma."},
    "Confirm": {"uk": "Підтвердити", "it": "Conferma"},
    "Done": {"uk": "Готово", "it": "Fatto"},
    "Working…": {"uk": "Виконую…", "it": "Eseguo…"},
    "This card has expired. Ask again.": {"uk": "Ця картка застаріла. Попроси ще раз.", "it": "Questa scheda è scaduta. Chiedi di nuovo."},
    "{n} characters": {"uk": ["{n} символ", "{n} символи", "{n} символів"], "it": ["{n} carattere", "{n} caratteri"]},
    "Folder in Google Drive: {f}": {"uk": "Папка в Google Drive: {f}", "it": "Cartella su Google Drive: {f}"},
    "Folder in Google Drive: My Drive": {"uk": "Папка в Google Drive: Мій диск", "it": "Cartella su Google Drive: Il mio Drive"},
    "as a Google Doc": {"uk": "як Google Документ", "it": "come documento Google"},
    "as a text file": {"uk": "як текстовий файл", "it": "come file di testo"},
    "Open in Google Drive": {"uk": "Відкрити в Google Drive", "it": "Apri su Google Drive"},
    "Connectors": {"uk": "Конектори", "it": "Connettori"},
    "Connect": {"uk": "Підключити", "it": "Collega"},
    "Disconnect": {"uk": "Відключити", "it": "Scollega"},
    "Connected": {"uk": "Підключено", "it": "Collegato"},
    "Connected as {account}": {"uk": "Підключено як {account}", "it": "Collegato come {account}"},
    "Lets the assistant create folders and save files in your Google Drive, after you confirm each one. It sees only what it created itself.": {"uk": "Помічник зможе створювати папки й зберігати файли у твоєму Google Drive після того, як ти підтвердиш кожну дію. Він бачить тільки те, що створив сам.", "it": "L'assistente potrà creare cartelle e salvare file nel tuo Google Drive, dopo che confermi ogni azione. Vede solo ciò che ha creato lui."},
    "Google Drive was disconnected. Connect it again.": {"uk": "Google Drive відключено. Підключи його знову.", "it": "Google Drive è stato scollegato. Collegalo di nuovo."},
    "(tried {n} models)": {"uk": ["(спробувано {n} модель)", "(спробувано {n} моделі)", "(спробувано {n} моделей)"], "it": "(provati {n} modelli)"},
    "Created {path}": {"uk": "Створено {path}", "it": "Creato {path}"},
    "Rewrote {path}": {"uk": "Переписано {path}", "it": "Riscritto {path}"},
    "Added to {path}": {"uk": "Дописано в {path}", "it": "Aggiunto a {path}"},
    "Created the folder {path}": {"uk": "Створено папку {path}", "it": "Creata la cartella {path}"},
    "Moved {path} → {to}": {"uk": "Переміщено {path} → {to}", "it": "Spostato {path} → {to}"},
    "Created the folder {name} in Google Drive": {"uk": "Створено папку {name} у Google Drive", "it": "Creata la cartella {name} su Google Drive"},
    "Uploaded {path} to Google Drive": {"uk": "Завантажено {path} у Google Drive", "it": "Caricato {path} su Google Drive"},
    "Saved {name} to Google Drive": {"uk": "Збережено {name} у Google Drive", "it": "Salvato {name} su Google Drive"},
    "Requests today: {n}": {"uk": "Запитів сьогодні: {n}", "it": "Richieste oggi: {n}"},
    "Refused: {n}": {"uk": "Відхилено: {n}", "it": "Rifiutate: {n}"},
})

# What Lanterna is doing while it answers (0.3.1)
_T.update({
    "Thinking · steps: {n}": {"uk": "Хід думок · кроків: {n}", "it": "Ragionamento · passi: {n}"},
    "Calculating: {x}": {"uk": "Рахую: {x}", "it": "Calcolo: {x}"},
    "Counting dates": {"uk": "Рахую дати", "it": "Calcolo le date"},
    "Checking the weather: {x}": {"uk": "Дивлюсь погоду: {x}", "it": "Guardo il meteo: {x}"},
    "Checking the weather": {"uk": "Дивлюсь погоду", "it": "Guardo il meteo"},
    "Searching the web: {x}": {"uk": "Шукаю в інтернеті: {x}", "it": "Cerco sul web: {x}"},
    "Searching the web": {"uk": "Шукаю в інтернеті", "it": "Cerco sul web"},
    "Reading {x}": {"uk": "Читаю {x}", "it": "Leggo {x}"},
    "Reading": {"uk": "Читаю", "it": "Leggo"},
    "Remembering: {x}": {"uk": "Запам'ятовую: {x}", "it": "Memorizzo: {x}"},
    "Forgetting: {x}": {"uk": "Забуваю: {x}", "it": "Dimentico: {x}"},
    "Setting a reminder: {x}": {"uk": "Ставлю нагадування: {x}", "it": "Imposto un promemoria: {x}"},
    "Setting a reminder": {"uk": "Ставлю нагадування", "it": "Imposto un promemoria"},
    "Looking at the reminders": {"uk": "Дивлюсь нагадування", "it": "Guardo i promemoria"},
    "Cancelling a reminder": {"uk": "Скасовую нагадування", "it": "Annullo un promemoria"},
    "Looking at the files in the folder": {"uk": "Дивлюсь файли в папці", "it": "Guardo i file nella cartella"},
    "Searching the folder: {x}": {"uk": "Шукаю в папці: {x}", "it": "Cerco nella cartella: {x}"},
    "Preparing the file {x}": {"uk": "Готую файл {x}", "it": "Preparo il file {x}"},
    "Preparing the folder {x}": {"uk": "Готую папку {x}", "it": "Preparo la cartella {x}"},
    "Preparing to move {x}": {"uk": "Готую переміщення {x}", "it": "Preparo lo spostamento di {x}"},
    "Looking in Google Drive": {"uk": "Дивлюсь у Google Drive", "it": "Guardo in Google Drive"},
    "Preparing the folder {x} in Google Drive": {"uk": "Готую папку {x} у Google Drive", "it": "Preparo la cartella {x} su Google Drive"},
    "Preparing {x} for Google Drive": {"uk": "Готую {x} для Google Drive", "it": "Preparo {x} per Google Drive"},
    "Using {x}": {"uk": "Використовую {x}", "it": "Uso {x}"},
    "Looking at your GitHub repositories": {"uk": "Дивлюсь твої репозиторії на GitHub", "it": "Guardo i tuoi repository su GitHub"},
    "Looking in {x} on GitHub": {"uk": "Дивлюсь у {x} на GitHub", "it": "Guardo in {x} su GitHub"},
    "Reading {x} on GitHub": {"uk": "Читаю {x} на GitHub", "it": "Leggo {x} su GitHub"},
    "Preparing a push to {x}": {"uk": "Готую пуш у {x}", "it": "Preparo un push su {x}"},
    "Preparing a new repository {x}": {"uk": "Готую новий репозиторій {x}", "it": "Preparo un nuovo repository {x}"},
    "Push {count} files to {repo}": {"uk": ["Запушити {count} файл у {repo}", "Запушити {count} файли в {repo}", "Запушити {count} файлів у {repo}"], "it": "Fare push di {count} file su {repo}"},
    "Pushed {count} files to {repo}": {"uk": ["Запушено {count} файл у {repo}", "Запушено {count} файли в {repo}", "Запушено {count} файлів у {repo}"], "it": "Push di {count} file su {repo} fatto"},
    "Create the repository {name} on GitHub": {"uk": "Створити репозиторій {name} на GitHub", "it": "Creare il repository {name} su GitHub"},
    "Opened GitHub to create {name}": {"uk": "Відкрито GitHub, щоб створити {name}", "it": "Aperto GitHub per creare {name}"},
})

# GitHub connector (0.3.1)
_T.update({
    "Connected as @{account}": {"uk": "Підключено як @{account}", "it": "Connesso come @{account}"},
    "Choose repositories": {"uk": "Вибрати репозиторії", "it": "Scegli i repository"},
    "Type this code on GitHub:": {"uk": "Введи цей код на GitHub:", "it": "Inserisci questo codice su GitHub:"},
    "The GitHub connector isn't set up in this version yet.": {"uk": "Конектор GitHub у цій версії ще не налаштований.", "it": "Il connettore GitHub non è ancora configurato in questa versione."},
    "Lets the assistant push files from the chat's folder to the repositories you choose, after you confirm each push. It can't delete repositories or change their settings.": {"uk": "Асистент зможе пушити файли з папки чату в репозиторії, які ти вибереш, — кожен пуш після твого підтвердження. Видаляти репозиторії чи змінювати їхні налаштування він не може.", "it": "L'assistente può fare push dei file dalla cartella della chat ai repository che scegli, dopo la tua conferma per ogni push. Non può eliminare repository né cambiarne le impostazioni."},
    "GitHub was disconnected. Connect it again.": {"uk": "GitHub відключився. Підключи його знову.", "it": "GitHub si è disconnesso. Collegalo di nuovo."},
    "The code expired. Press Connect again.": {"uk": "Код застарів. Натисни «Підключити» ще раз.", "it": "Il codice è scaduto. Premi di nuovo Connetti."},
})

# This computer: folders, programs, settings
_T.update({
    "Downloads": {"uk": "Завантаження", "it": "Download"},
    "Desktop": {"uk": "Робочий стіл", "it": "Scrivania"},
    "Documents": {"uk": "Документи", "it": "Documenti"},
    "Pictures": {"uk": "Зображення", "it": "Immagini"},
    "Videos": {"uk": "Відео", "it": "Video"},
    "Music": {"uk": "Музика", "it": "Musica"},
    "Images": {"uk": "Картинки", "it": "Immagini"},
    "Archives": {"uk": "Архіви", "it": "Archivi"},
    "Installers": {"uk": "Інсталятори", "it": "Installer"},
    "Code": {"uk": "Код", "it": "Codice"},
    "Torrents": {"uk": "Торенти", "it": "Torrent"},
    "Fonts": {"uk": "Шрифти", "it": "Font"},
    "Other": {"uk": "Інше", "it": "Altro"},
    "Sort {count} files in {place}": {"uk": ["Розкласти {count} файл у папці {place}", "Розкласти {count} файли в папці {place}", "Розкласти {count} файлів у папці {place}"], "it": "Ordinare {count} file in {place}"},
    "Sorted {count} files in {place}": {"uk": ["Розкладено {count} файл у папці {place}", "Розкладено {count} файли в папці {place}", "Розкладено {count} файлів у папці {place}"], "it": ["Ordinato {count} file in {place}", "Ordinati {count} file in {place}"]},
    "Move {count} items to {to}": {"uk": ["Перемістити {count} елемент у {to}", "Перемістити {count} елементи в {to}", "Перемістити {count} елементів у {to}"], "it": ["Spostare {count} elemento in {to}", "Spostare {count} elementi in {to}"]},
    "Moved {count} items to {to}": {"uk": ["Переміщено {count} елемент у {to}", "Переміщено {count} елементи в {to}", "Переміщено {count} елементів у {to}"], "it": ["Spostato {count} elemento in {to}", "Spostati {count} elementi in {to}"]},
    "Rename {path} → {to}": {"uk": "Перейменувати {path} → {to}", "it": "Rinominare {path} → {to}"},
    "Renamed {path} → {to}": {"uk": "Перейменовано {path} → {to}", "it": "Rinominato {path} → {to}"},
    "Move {count} items to the Recycle Bin": {"uk": ["Перемістити {count} елемент у Кошик", "Перемістити {count} елементи в Кошик", "Перемістити {count} елементів у Кошик"], "it": ["Spostare {count} elemento nel Cestino", "Spostare {count} elementi nel Cestino"]},
    "Moved {count} items to the Recycle Bin": {"uk": ["Переміщено {count} елемент у Кошик", "Переміщено {count} елементи в Кошик", "Переміщено {count} елементів у Кошик"], "it": ["Spostato {count} elemento nel Cestino", "Spostati {count} elementi nel Cestino"]},
    "Install {name}": {"uk": "Встановити {name}", "it": "Installare {name}"},
    "Installed {name}": {"uk": "Встановлено {name}", "it": "Installato {name}"},
    "Update {name}": {"uk": "Оновити {name}", "it": "Aggiornare {name}"},
    "Updated {name}": {"uk": "Оновлено {name}", "it": "Aggiornato {name}"},
    "Remove {name}": {"uk": "Видалити {name}", "it": "Rimuovere {name}"},
    "Removed {name}": {"uk": "Видалено {name}", "it": "Rimosso {name}"},
    "Switch to the dark theme": {"uk": "Увімкнути темну тему", "it": "Passare al tema scuro"},
    "Switched to the dark theme": {"uk": "Увімкнено темну тему", "it": "Tema scuro attivato"},
    "Switch to the light theme": {"uk": "Увімкнути світлу тему", "it": "Passare al tema chiaro"},
    "Switched to the light theme": {"uk": "Увімкнено світлу тему", "it": "Tema chiaro attivato"},
    "Switch the power plan to {name}": {"uk": "Перемкнути план живлення на «{name}»", "it": "Passare al piano energia «{name}»"},
    "Power plan: {name}": {"uk": "План живлення: {name}", "it": "Piano energia: {name}"},
    "Start {name} with the computer": {"uk": "Запускати {name} разом із комп'ютером", "it": "Avviare {name} con il computer"},
    "{name} starts with the computer": {"uk": "{name} запускається разом із комп'ютером", "it": "{name} si avvia con il computer"},
    "Don't start {name} with the computer": {"uk": "Не запускати {name} разом із комп'ютером", "it": "Non avviare {name} con il computer"},
    "{name} no longer starts with the computer": {"uk": "{name} більше не запускається разом із комп'ютером", "it": "{name} non si avvia più con il computer"},
    "Files": {"uk": "Файли", "it": "File"},
    "{n} files still downloading are left alone.": {"uk": ["{n} файл, який ще завантажується, не чіпаю.", "{n} файли, які ще завантажуються, не чіпаю.", "{n} файлів, які ще завантажуються, не чіпаю."], "it": ["{n} file ancora in download resta dov'è.", "{n} file ancora in download restano dove sono."]},
    "You can undo the sort afterwards.": {"uk": "Розкладання можна буде скасувати.", "it": "Potrai annullare l'ordinamento."},
    "Undo": {"uk": "Повернути як було", "it": "Ripristina"},
    "They go to the Recycle Bin: you can restore them from there.": {"uk": "Вони підуть у Кошик: звідти їх можна відновити.", "it": "Vanno nel Cestino: puoi recuperarli da lì."},
    "Reason: {r}": {"uk": "Причина: {r}", "it": "Motivo: {r}"},
    "Publisher: {p}": {"uk": "Видавець: {p}", "it": "Editore: {p}"},
    "Version {v}": {"uk": "Версія {v}", "it": "Versione {v}"},
    "from {s}": {"uk": "з {s}", "it": "da {s}"},
    "Command": {"uk": "Команда", "it": "Comando"},
    "Windows may ask for administrator rights.": {"uk": "Windows може попросити права адміністратора.", "it": "Windows potrebbe chiedere i diritti di amministratore."},
    "The system will ask for your password.": {"uk": "Система попросить твій пароль.", "it": "Il sistema chiederà la tua password."},
    "Installing… this can take a few minutes.": {"uk": "Встановлюю… це може зайняти кілька хвилин.", "it": "Installo… può richiedere qualche minuto."},
    "Now: {x}": {"uk": "Зараз: {x}", "it": "Ora: {x}"},
    "dark": {"uk": "темна", "it": "scura"},
    "light": {"uk": "світла", "it": "chiara"},
    "It can be turned back on the same way.": {"uk": "Так само можна буде увімкнути назад.", "it": "Si può riattivare allo stesso modo."},
    "Computer": {"uk": "Комп'ютер", "it": "Computer"},
    "Let Lanterna help with this computer": {"uk": "Дозволити Lanterna допомагати з цим комп'ютером", "it": "Lascia che Lanterna aiuti con questo computer"},
    "Your folders (Downloads, Desktop, Documents, Pictures, Videos, Music), programs and a few safe settings. Lanterna looks on its own; whether it asks before a change (moving, the Recycle Bin, installing, a setting) depends on the mode below. File names and the files it opens go to the model in use.": {
        "uk": "Твої папки (Завантаження, Робочий стіл, Документи, Зображення, Відео, Музика), програми й кілька безпечних налаштувань. Дивитися Lanterna може сама; чи питати перед зміною (переміщення, Кошик, встановлення, налаштування), каже режим нижче. Назви файлів і файли, які вона відкриває, отримує модель, що зараз працює.",
        "it": "Le tue cartelle (Download, Scrivania, Documenti, Immagini, Video, Musica), i programmi e alcune impostazioni sicure. Lanterna guarda da sola; se chiedere prima di una modifica (spostare, il Cestino, installare, un'impostazione) lo decide la modalità qui sotto. I nomi dei file e i file che apre vanno al modello in uso."},
    "This sort can't be undone any more (Lanterna was restarted or it was undone already).": {"uk": "Це розкладання вже не можна скасувати (Lanterna перезапускали або його вже скасовано).", "it": "Questo ordinamento non si può più annullare (Lanterna è stata riavviata o è già stato annullato)."},
    "{n} files are back where they were.": {"uk": ["{n} файл повернуто на місце.", "{n} файли повернуто на місце.", "{n} файлів повернуто на місце."], "it": ["{n} file è tornato al suo posto.", "{n} file sono tornati al loro posto."]},
    "{n} had been moved or changed since and stayed.": {"uk": ["Ще {n} файл відтоді перемістили чи змінили — його не чіпала.", "Ще {n} файли відтоді перемістили чи змінили — їх не чіпала.", "Ще {n} файлів відтоді перемістили чи змінили — їх не чіпала."], "it": ["{n} altro file era stato spostato o cambiato ed è rimasto lì.", "Altri {n} erano stati spostati o cambiati e sono rimasti lì."]},
})


# Check Lanterna, self-update with pipx, What Lanterna did, weekly tidy-up, disk space, what went to the model,
# ready examples, local model as a fallback
_T.update({
    "Check Lanterna": {"uk": "Перевірити Lanterna", "it": "Controlla Lanterna"},
    "Checking Lanterna…": {"uk": "Перевіряю Lanterna…", "it": "Controllo Lanterna…"},
    "Everything works.": {"uk": "Усе працює.", "it": "Funziona tutto."},
    "Something needs attention (see the lines above).": {"uk": "Дещо потребує уваги (див. рядки вище).",
                                                         "it": "Qualcosa richiede attenzione (vedi le righe sopra)."},
    "Version": {"uk": "Версія", "it": "Versione"},
    "Updates": {"uk": "Оновлення", "it": "Aggiornamenti"},
    "API keys": {"uk": "Ключі API", "it": "Chiavi API"},
    "Mode": {"uk": "Режим", "it": "Modalità"},
    "Key vault": {"uk": "Сховище ключів", "it": "Archivio chiavi"},
    "Sync": {"uk": "Синхронізація", "it": "Sincronizzazione"},
    "Your folders": {"uk": "Твої папки", "it": "Le tue cartelle"},
    "Programs": {"uk": "Програми", "it": "Programmi"},
    "Ollama (local models)": {"uk": "Ollama (локальні моделі)", "it": "Ollama (modelli locali)"},
    "Data folder": {"uk": "Папка даних", "it": "Cartella dei dati"},
    "Terminal": {"uk": "Термінал", "it": "Terminale"},
    "Limits": {"uk": "Ліміти", "it": "Limiti"},
    "Help with this computer": {"uk": "Допомога з комп'ютером", "it": "Aiuto con questo computer"},
    "Couldn't reach the release page. Are you online?": {"uk": "Не вдалося відкрити сторінку випусків. Інтернет є?",
                                                         "it": "Impossibile raggiungere la pagina delle versioni. Sei online?"},
    "Version {v} is out. Update to get the latest fixes.": {"uk": "Вийшла версія {v}. Онови, щоб отримати свіжі виправлення.",
                                                            "it": "È uscita la versione {v}. Aggiorna per avere le ultime correzioni."},
    "This is the latest version.": {"uk": "Це найновіша версія.", "it": "Questa è l'ultima versione."},
    "Local models only: nothing leaves this computer.": {"uk": "Лише локальні моделі: ніщо не виходить за межі комп'ютера.",
                                                         "it": "Solo modelli locali: nulla esce da questo computer."},
    "No key for any online service. Add one in Settings → Services.": {
        "uk": "Немає ключа жодного онлайн-сервісу. Додай його в Налаштуваннях → Сервіси.",
        "it": "Nessuna chiave per i servizi online. Aggiungine una in Impostazioni → Servizi."},
    "Key works, {n} models.": {"uk": ["Ключ працює, {n} модель.", "Ключ працює, {n} моделі.", "Ключ працює, {n} моделей."], "it": ["La chiave funziona, {n} modello.", "La chiave funziona, {n} modelli."]},
    "The key was refused. Paste a new one in Settings.": {"uk": "Ключ не прийнято. Встав новий у Налаштуваннях.",
                                                          "it": "La chiave è stata rifiutata. Incollane una nuova nelle Impostazioni."},
    "Can't reach the service. Check the internet connection.": {"uk": "Сервіс недоступний. Перевір інтернет.",
                                                               "it": "Il servizio non risponde. Controlla la connessione."},
    "The service didn't answer in time. Check the internet connection.": {
        "uk": "Сервіс не відповів вчасно. Перевір інтернет.", "it": "Il servizio non ha risposto in tempo. Controlla la connessione."},
    "The free limit is reached for now; it resets by itself.": {"uk": "Безкоштовний ліміт поки вичерпано; він оновиться сам.",
                                                               "it": "Il limite gratuito è esaurito per ora; si ripristina da solo."},
    "Error: {error}": {"uk": "Помилка: {error}", "it": "Errore: {error}"},
    "No answer in 20 seconds.": {"uk": "Немає відповіді 20 секунд.", "it": "Nessuna risposta in 20 secondi."},
    "A key is saved.": {"uk": "Ключ збережено.", "it": "Chiave salvata."},
    "{n} models are resting after a limit; Lanterna uses the others meanwhile.": {"uk": ["{n} модель на паузі після ліміту; поки що Lanterna використовує інші.", "{n} моделі на паузі після ліміту; поки що Lanterna використовує інші.", "{n} моделей на паузі після ліміту; поки що Lanterna використовує інші."], "it": ["{n} modello è in pausa dopo un limite; intanto Lanterna usa gli altri.", "{n} modelli sono in pausa dopo un limite; intanto Lanterna usa gli altri."]},
    "No system vault: keys and sign-ins can't be saved. On Linux install gnome-keyring or KWallet.": {
        "uk": "Немає системного сховища: ключі й входи не зберігаються. На Linux встанови gnome-keyring або KWallet.",
        "it": "Nessun archivio di sistema: chiavi e accessi non si possono salvare. Su Linux installa gnome-keyring o KWallet."},
    "Not signed in with Google: chats stay on this device.": {"uk": "Вхід через Google не виконано: чати лишаються на цьому пристрої.",
                                                              "it": "Accesso con Google non fatto: le chat restano su questo dispositivo."},
    "Sync error: {error}": {"uk": "Помилка синхронізації: {error}", "it": "Errore di sincronizzazione: {error}"},
    "Signed in; chats sync between your devices.": {"uk": "Вхід виконано; чати синхронізуються між пристроями.",
                                                    "it": "Accesso fatto; le chat si sincronizzano tra i dispositivi."},
    "Signed in, but the sync password is not entered yet.": {"uk": "Вхід виконано, але пароль синхронізації ще не введено.",
                                                             "it": "Accesso fatto, ma la password di sincronizzazione non è ancora inserita."},
    "Connected.": {"uk": "Підключено.", "it": "Collegato."},
    "Problem: {error}": {"uk": "Проблема: {error}", "it": "Problema: {error}"},
    "Turned off in Settings → Computer.": {"uk": "Вимкнено в Налаштуваннях → Комп'ютер.", "it": "Disattivato in Impostazioni → Computer."},
    "{n} of 6 standard folders found.": {"uk": "Знайдено стандартних папок: {n} із 6.", "it": "Trovate {n} cartelle standard su 6."},
    "Installs with {tools}.": {"uk": "Встановлює через {tools}.", "it": "Installa con {tools}."},
    "No winget, dnf, apt or Flatpak found: Lanterna can't install programs.": {
        "uk": "Не знайдено winget, dnf, apt чи Flatpak: Lanterna не може встановлювати програми.",
        "it": "Nessun winget, dnf, apt o Flatpak: Lanterna non può installare programmi."},
    "Ollama {v}, {n} models.": {"uk": ["Ollama {v}, {n} модель.", "Ollama {v}, {n} моделі.", "Ollama {v}, {n} моделей."], "it": ["Ollama {v}, {n} modello.", "Ollama {v}, {n} modelli."]},
    "Ollama {v} runs, but no model is downloaded yet.": {"uk": "Ollama {v} працює, але жодної моделі ще не завантажено.",
                                                         "it": "Ollama {v} è attivo, ma non c'è ancora nessun modello scaricato."},
    "Not installed or not running. Optional: for chatting without internet.": {
        "uk": "Не встановлено або не запущено. Необов'язково: для розмов без інтернету.",
        "it": "Non installato o non avviato. Facoltativo: per chattare senza internet."},
    "{gb} GB free.": {"uk": "Вільно {gb} ГБ.", "it": "{gb} GB liberi."},
    "Only {gb} GB free on this disk; chats may stop saving.": {"uk": "На диску лише {gb} ГБ; чати можуть перестати зберігатися.",
                                                               "it": "Solo {gb} GB liberi su questo disco; le chat potrebbero non salvarsi."},
    "Can't write: {error}": {"uk": "Не вдається записати: {error}", "it": "Impossibile scrivere: {error}"},
    "{term}: the full-screen app may look wrong. Use a terminal app like GNOME Terminal or Konsole.": {
        "uk": "{term}: повноекранна програма може виглядати неправильно. Скористайся GNOME Terminal чи Konsole.",
        "it": "{term}: l'app a schermo intero potrebbe vedersi male. Usa un terminale come GNOME Terminal o Konsole."},
    # self-update (pipx)
    "Or let Lanterna do it:": {"uk": "Або нехай Lanterna зробить це сама:", "it": "Oppure lascia fare a Lanterna:"},
    "Or press Update now: Lanterna runs it for you and you only start it again.": {
        "uk": "Або натисни «Оновити зараз»: Lanterna виконає це сама, тобі лишиться тільки запустити її знову.",
        "it": "Oppure premi «Aggiorna ora»: Lanterna lo fa per te, tu devi solo riavviarla."},
    "Update now": {"uk": "Оновити зараз", "it": "Aggiorna ora"},
    "Restart now": {"uk": "Перезапустити", "it": "Riavvia ora"},
    "Updating with pipx… this can take a minute or two.": {"uk": "Оновлюю через pipx… це може зайняти хвилину-дві.",
                                                           "it": "Aggiorno con pipx… può richiedere un paio di minuti."},
    "Lanterna {v} is installed. Start it again to use it.": {"uk": "Lanterna {v} встановлено. Запусти її знову, щоб користуватися.",
                                                             "it": "Lanterna {v} è installata. Riavviala per usarla."},
    "The update didn't work: {error}": {"uk": "Оновлення не вдалося: {error}", "it": "L'aggiornamento non è riuscito: {error}"},
    "This version keeps working. You can update by hand.": {"uk": "Ця версія працює далі. Можна оновити вручну.",
                                                            "it": "Questa versione continua a funzionare. Puoi aggiornare a mano."},
    # what Lanterna did
    "What Lanterna did": {"uk": "Що зробила Lanterna", "it": "Cosa ha fatto Lanterna"},
    "Changes you confirmed on this computer, newest first. Undo puts files back, takes them out of the Recycle Bin or switches a setting back.": {
        "uk": "Зміни, які ти підтвердив на цьому комп'ютері, найновіші зверху. «Повернути як було» повертає файли на місце, дістає їх із Кошика або повертає налаштування.",
        "it": "Le modifiche che hai confermato su questo computer, dalle più recenti. «Ripristina» rimette i file al loro posto, li recupera dal Cestino o riporta un'impostazione com'era."},
    "Nothing yet. When you confirm a change on a card, it shows up here.": {
        "uk": "Поки нічого. Коли ти підтвердиш зміну на картці, вона з'явиться тут.",
        "it": "Ancora niente. Quando confermi una modifica su una scheda, compare qui."},
    "Clear the list": {"uk": "Очистити список", "it": "Svuota l'elenco"},
    "Undone": {"uk": "Скасовано", "it": "Annullato"},
    "This change can't be undone.": {"uk": "Цю зміну не можна скасувати.", "it": "Questa modifica non si può annullare."},
    "Changed back.": {"uk": "Повернуто як було.", "it": "Ripristinato."},
    "{n} files are back from the Recycle Bin.": {"uk": ["{n} файл повернуто з Кошика.", "{n} файли повернуто з Кошика.", "{n} файлів повернуто з Кошика."], "it": ["{n} file è tornato dal Cestino.", "{n} file sono tornati dal Cestino."]},
    "{n} weren't in the Recycle Bin any more (or something with that name is there again).": {"uk": "Не знайдено в Кошику: {n} (або на тому місці вже є файл із такою назвою).", "it": ["{n} non era più nel Cestino (o lì c'è di nuovo qualcosa con quel nome).", "{n} non erano più nel Cestino (o lì c'è di nuovo qualcosa con quel nome)."]},
    "The folder was removed.": {"uk": "Папку прибрано.", "it": "La cartella è stata rimossa."},
    "The folder isn't empty any more, so it stayed.": {"uk": "Папка вже не порожня, тож вона залишилась.",
                                                       "it": "La cartella non è più vuota, quindi è rimasta."},
    "The old version is back.": {"uk": "Стару версію повернуто.", "it": "La versione precedente è tornata."},
    "The saved old version is gone.": {"uk": "Збереженої старої версії вже немає.", "it": "La vecchia versione salvata non c'è più."},
    # weekly tidy-up and disk space
    "Weekly tidy-up": {"uk": "Щотижневе прибирання", "it": "Riordino settimanale"},
    "Weekly tidy-up of Downloads": {"uk": "Щотижневе прибирання Завантажень", "it": "Riordino settimanale dei Download"},
    "Once a week, if new files are lying loose in Downloads, Lanterna makes a chat with a card to sort them into folders. Nothing moves until you confirm.": {
        "uk": "Раз на тиждень, якщо в Завантаженнях лежать нові файли, Lanterna створює чат із карткою, щоб розкласти їх по папках. Нічого не переміститься, поки ти не підтвердиш.",
        "it": "Una volta a settimana, se in Download ci sono nuovi file sparsi, Lanterna apre una chat con una scheda per metterli in cartelle. Nulla si sposta finché non confermi."},
    "A week has passed: {n} new files are lying loose in Downloads. Shall I sort them into folders? Check the card below. (Turn this off in Settings → Computer.)": {"uk": ["Минув тиждень: у Завантаженнях лежить {n} новий файл. Перенести його в папку? Глянь картку нижче. (Вимкнути можна в Налаштуваннях → Комп'ютер.)", "Минув тиждень: у Завантаженнях лежать {n} нові файли. Розкласти їх по папках? Глянь картку нижче. (Вимкнути можна в Налаштуваннях → Комп'ютер.)", "Минув тиждень: у Завантаженнях лежить {n} нових файлів. Розкласти їх по папках? Глянь картку нижче. (Вимкнути можна в Налаштуваннях → Комп'ютер.)"], "it": ["È passata una settimana: in Download c'è {n} nuovo file sparso. Lo metto in una cartella? Guarda la scheda qui sotto. (Si disattiva in Impostazioni → Computer.)", "È passata una settimana: in Download ci sono {n} nuovi file sparsi. Li metto in cartelle? Guarda la scheda qui sotto. (Si disattiva in Impostazioni → Computer.)"]},
    "{n} new files in Downloads: sort them?": {"uk": ["{n} новий файл у Завантаженнях. Розкласти?", "{n} нові файли в Завантаженнях. Розкласти?", "{n} нових файлів у Завантаженнях. Розкласти?"], "it": ["{n} nuovo file in Download: lo riordino?", "{n} nuovi file in Download: li riordino?"]},
    "Help free up disk space": {"uk": "Допомога зі звільненням місця", "it": "Aiuto a liberare spazio"},
    "Lanterna can show what takes up space (big and old files, old installers, the Recycle Bin) and warns you when the disk is almost full. Removing goes only to the Recycle Bin.": {
        "uk": "Lanterna покаже, що займає місце (великі й старі файли, старі інсталятори, Кошик), і попередить, коли диск майже заповнений. Видалення — тільки в Кошик.",
        "it": "Lanterna mostra cosa occupa spazio (file grandi e vecchi, vecchi installer, il Cestino) e ti avvisa quando il disco è quasi pieno. Si rimuove solo nel Cestino."},
    "Disk space": {"uk": "Місце на диску", "it": "Spazio su disco"},
    "The disk is almost full: {gb} GB left. Ask me “what takes up space?” and I'll show what can go.": {
        "uk": "Диск майже заповнений: лишилося {gb} ГБ. Запитай мене «що займає місце?», і я покажу, що можна прибрати.",
        "it": "Il disco è quasi pieno: restano {gb} GB. Chiedimi «cosa occupa spazio?» e ti mostro cosa si può togliere."},
    # what went to the model
    "Retry": {"uk": "Ще раз", "it": "Riprova"},
    "What went to the model": {"uk": "Що пішло в модель", "it": "Cosa è andato al modello"},
    "The model sent no answer. Press Retry or ask in other words.":
        {"uk": "Модель не надіслала відповіді. Натисни «Ще раз» або спитай іншими словами.",
         "it": "Il modello non ha mandato una risposta. Premi Riprova o chiedi con altre parole."},
    "Sent to {model}": {"uk": "Надіслано в {model}", "it": "Inviato a {model}"},
    "Stayed on this computer ({model})": {"uk": "Залишилось на цьому комп'ютері ({model})", "it": "Rimasto su questo computer ({model})"},
    "Your message": {"uk": "Твоє повідомлення", "it": "Il tuo messaggio"},
    "Your message and {n} earlier messages of this chat": {"uk": ["Твоє повідомлення і {n} попереднє повідомлення цього чату", "Твоє повідомлення і {n} попередні повідомлення цього чату", "Твоє повідомлення і {n} попередніх повідомлень цього чату"], "it": ["Il tuo messaggio e {n} messaggio precedente di questa chat", "Il tuo messaggio e {n} messaggi precedenti di questa chat"]},
    "Your name": {"uk": "Твоє ім'я", "it": "Il tuo nome"},
    "What Lanterna remembers about you ({n} facts)": {"uk": ["Що Lanterna пам'ятає про тебе ({n} факт)", "Що Lanterna пам'ятає про тебе ({n} факти)", "Що Lanterna пам'ятає про тебе ({n} фактів)"], "it": ["Cosa ricorda Lanterna di te ({n} fatto)", "Cosa ricorda Lanterna di te ({n} fatti)"]},
    "Attached files: {names}": {"uk": "Прикріплені файли: {names}", "it": "File allegati: {names}"},
    "Photos: {n}": {"uk": "Фото: {n}", "it": "Foto: {n}"},
    "Names and sizes of files in your folders": {"uk": "Назви й розміри файлів у твоїх папках", "it": "Nomi e dimensioni dei file nelle tue cartelle"},
    "The text of the file {path}": {"uk": "Текст файлу {path}", "it": "Il testo del file {path}"},
    "Information about this computer (system, memory, disks, running programs)": {
        "uk": "Відомості про цей комп'ютер (система, пам'ять, диски, запущені програми)",
        "it": "Informazioni su questo computer (sistema, memoria, dischi, programmi in esecuzione)"},
    "The list of your installed programs": {"uk": "Список встановлених програм", "it": "L'elenco dei programmi installati"},
    "Search words to DuckDuckGo: {q}": {"uk": "Пошукові слова в DuckDuckGo: {q}", "it": "Parole di ricerca a DuckDuckGo: {q}"},
    "A web page was opened: {site}": {"uk": "Відкрито вебсторінку: {site}", "it": "È stata aperta una pagina web: {site}"},
    "A city name to Open-Meteo (weather): {city}": {"uk": "Назва міста в Open-Meteo (погода): {city}",
                                                    "it": "Nome della città a Open-Meteo (meteo): {city}"},
    # ready examples
    "Try one:": {"uk": "Спробуй:", "it": "Prova:"},
    "Sort my Downloads": {"uk": "Розклади мої Завантаження", "it": "Riordina i miei Download"},
    "Why is my computer slow?": {"uk": "Чому мій комп'ютер гальмує?", "it": "Perché il mio computer è lento?"},
    "What's the weather tomorrow?": {"uk": "Яка погода завтра?", "it": "Che tempo fa domani?"},
    "Remind me in 20 minutes to take a break": {"uk": "Нагадай через 20 хвилин зробити перерву",
                                                "it": "Ricordami tra 20 minuti di fare una pausa"},
    "Explain something simply": {"uk": "Поясни щось простими словами", "it": "Spiegami qualcosa in modo semplice"},
    "Help me plan my week": {"uk": "Допоможи спланувати тиждень", "it": "Aiutami a pianificare la settimana"},
    "Write a short message for me": {"uk": "Напиши за мене коротке повідомлення", "it": "Scrivi un breve messaggio per me"},
    "Give me an idea for today": {"uk": "Дай ідею на сьогодні", "it": "Dammi un'idea per oggi"},
    # local model as a fallback
    "Use a local model when the online limits run out": {"uk": "Локальна модель, коли закінчились онлайн-ліміти",
                                                         "it": "Usa un modello locale quando finiscono i limiti online"},
    "In Cloud mode, when every free online model is out of its limit or there is no internet, a model downloaded here answers instead. It stays on this computer.": {
        "uk": "У режимі Хмара, коли всі безкоштовні онлайн-моделі вичерпали ліміт або немає інтернету, відповідає завантажена тут модель. Усе лишається на цьому комп'ютері.",
        "it": "In modalità Cloud, quando tutti i modelli online gratuiti hanno finito il limite o manca internet, risponde un modello scaricato qui. Resta su questo computer."},
    "Tip: a local model (Settings → Local models) answers when the limits run out.": {
        "uk": "Порада: локальна модель (Налаштування → Локальні моделі) відповідає, коли закінчуються ліміти.",
        "it": "Suggerimento: un modello locale (Impostazioni → Modelli locali) risponde quando finiscono i limiti."},
    "Install": {"uk": "Встановити", "it": "Installa"},
    "Install Ollama": {"uk": "Встановити Ollama", "it": "Installa Ollama"},
    "Install Ollama with winget? Windows may ask for administrator rights.": {
        "uk": "Встановити Ollama через winget? Windows може попросити права адміністратора.",
        "it": "Installare Ollama con winget? Windows potrebbe chiedere i permessi di amministratore."},
    "Install it from the Ollama website.": {"uk": "Встанови її з сайту Ollama.", "it": "Installalo dal sito di Ollama."},
    "Ollama is installed. Now download a model below.": {"uk": "Ollama встановлено. Тепер завантаж модель нижче.",
                                                         "it": "Ollama è installato. Ora scarica un modello qui sotto."},
    "Installing… this can take a few minutes.": {"uk": "Встановлюю… це може зайняти кілька хвилин.",
                                                 "it": "Installo… può richiedere qualche minuto."},
})

# Programs on Linux, honest replies, tool lines (1.1.6b5)
_T.update({
    "In this reply Lanterna only looked things up: nothing was installed, opened or changed.": {"uk": "У цій відповіді Lanterna лише шукала й дивилася: нічого не встановлено, не відкрито й не змінено.", "it": "In questa risposta Lanterna ha solo cercato informazioni: niente è stato installato, aperto o cambiato."},
    "Looking for the program: {x}": {"uk": "Шукаю програму: {x}", "it": "Cerco il programma: {x}"},
    "Reading about the program {x}": {"uk": "Читаю про програму {x}", "it": "Leggo le informazioni su {x}"},
    "Looking at the installed programs": {"uk": "Дивлюсь встановлені програми", "it": "Guardo i programmi installati"},
    "Checking for program updates": {"uk": "Шукаю оновлення програм", "it": "Cerco aggiornamenti dei programmi"},
    "Preparing to install {x}": {"uk": "Готую встановлення {x}", "it": "Preparo l'installazione di {x}"},
    "Preparing to update {x}": {"uk": "Готую оновлення {x}", "it": "Preparo l'aggiornamento di {x}"},
    "Preparing to remove {x}": {"uk": "Готую видалення {x}", "it": "Preparo la rimozione di {x}"},
    "Looking at the computer": {"uk": "Дивлюсь характеристики комп'ютера", "it": "Guardo le caratteristiche del computer"},
    "Looking at the look settings": {"uk": "Дивлюсь налаштування вигляду", "it": "Guardo le impostazioni dell'aspetto"},
    "Preparing changes to the look": {"uk": "Готую зміни вигляду", "it": "Preparo le modifiche all'aspetto"},
    "Preparing the theme": {"uk": "Готую тему", "it": "Preparo il tema"},
})


# Rename and pin chats (1.1.8)
_T.update({
    "Rename chat": {"uk": "Перейменувати розмову", "it": "Rinomina la chat"},
    "Pin chat": {"uk": "Закріпити розмову", "it": "Fissa la chat"},
    "Unpin chat": {"uk": "Відкріпити розмову", "it": "Non fissare più la chat"},
    "Chat name": {"uk": "Назва розмови", "it": "Nome della chat"},
    "Unpinned.": {"uk": "Відкріплено.", "it": "Non è più fissata."},
    "Pinned to the top of the list.": {"uk": "Закріплено вгорі списку.", "it": "Fissata in cima all'elenco."},
    "the old version is saved in {path}": {"uk": "стару версію збережено в {path}",
                                           "it": "la versione precedente è salvata in {path}"},
    "Stop the answer": {"uk": "Зупинити відповідь", "it": "Ferma la risposta"},
    "Stopped.": {"uk": "Зупинено.", "it": "Fermata."},
})

# Private data before it goes online (1.1.8): for the window too (its t() falls back to these)
_T.update({
    "Card number": {"uk": "Номер картки", "it": "Numero della carta"},
    "IBAN": {"uk": "IBAN", "it": "IBAN"},
    "Key or token": {"uk": "Ключ або токен", "it": "Chiave o token"},
    "PIN or CVV code": {"uk": "PIN або CVV-код", "it": "PIN o codice CVV"},
    "Password": {"uk": "Пароль", "it": "Password"},
    "Send this to an online model?": {"uk": "Надіслати це онлайн-моделі?", "it": "Inviarlo a un modello online?"},
    "This message seems to have private data, and it goes to {service}, outside this computer:": {
        "uk": "Схоже, у повідомленні є приватні дані, а воно піде до {service}, за межі цього комп'ютера:",
        "it": "Questo messaggio sembra contenere dati privati e va a {service}, fuori da questo computer:"},
    "This message seems to have private data, and it may go to {service}, outside this computer:": {
        "uk": "Схоже, у повідомленні є приватні дані, а воно може піти до {service}, за межі цього комп'ютера:",
        "it": "Questo messaggio sembra contenere dati privati e può andare a {service}, fuori da questo computer:"},
    "Lanterna can send •••• in their place: the model can still help without them.": {
        "uk": "Lanterna може надіслати •••• замість них: модель допоможе й без цього.",
        "it": "Lanterna può mandare •••• al loro posto: il modello può aiutarti lo stesso."},
    "Hide and send": {"uk": "Сховати й надіслати", "it": "Nascondi e invia"},
    # «Is this a scam?» (1.1.8)
    "Checking for signs of a scam": {"uk": "Шукаю ознаки шахрайства", "it": "Cerco segni di truffa"},
    "Is this a scam? Check a message or a link": {"uk": "Чи це не шахраї? Перевір повідомлення чи посилання",
                                                   "it": "È una truffa? Controlla un messaggio o un link"},
    "Is this a scam? ": {"uk": "Чи це не шахраї? ", "it": "È una truffa? "},
    "Paste the message or the link after the question and send it. Lanterna doesn't open the link.": {
        "uk": "Встав повідомлення чи посилання після питання й надішли. Lanterna не відкриває посилання.",
        "it": "Incolla il messaggio o il link dopo la domanda e invia. Lanterna non apre il link."},
    "Send as it is": {"uk": "Надіслати як є", "it": "Invia così com'è"},
    "Warn before private data goes online": {"uk": "Попереджати, перш ніж приватні дані підуть онлайн",
                                             "it": "Avvisa prima che i dati privati vadano online"},
    "A card number, IBAN, password, PIN or key in your message: Lanterna asks first and can hide it. The check runs on this computer.": {
        "uk": "Номер картки, IBAN, пароль, PIN чи ключ у повідомленні: Lanterna спершу спитає і може їх сховати. Перевірка йде на цьому комп'ютері.",
        "it": "Un numero di carta, un IBAN, una password, un PIN o una chiave nel messaggio: Lanterna chiede prima e può nasconderli. Il controllo avviene su questo computer."},
})

# «Sources» under a reply: only the pages its tools really opened (1.1.8)
_T.update({
    "Sources:": {"uk": "Джерела:", "it": "Fonti:"},
    "Search results: {n}": {"uk": "Результати пошуку: {n}", "it": "Risultati della ricerca: {n}"},
    "Only pages Lanterna really opened for this answer, not links the model wrote itself": {
        "uk": "Лише сторінки, які Lanterna справді відкрила для цієї відповіді, а не посилання, які модель написала сама",
        "it": "Solo le pagine che Lanterna ha davvero aperto per questa risposta, non i link scritti dal modello"},
})

# the light theme (1.1.8)
_T.update({
    "Theme": {"uk": "Тема", "it": "Tema"},
    "Dark": {"uk": "Темна", "it": "Scuro"},
    "Light": {"uk": "Світла", "it": "Chiaro"},
    "Like the system": {"uk": "Як у системі", "it": "Come il sistema"},
    "Light theme": {"uk": "Світла тема", "it": "Tema chiaro"},
    "Dark theme": {"uk": "Темна тема", "it": "Tema scuro"},
})

# new Word and LibreOffice documents (1.1.8): the card says what the Markdown in its preview becomes
_T.update({
    "a Word document (headings, lists and bold become real formatting)": {
        "uk": "документ Word (заголовки, списки й жирний стануть справжнім форматуванням)",
        "it": "un documento Word (titoli, elenchi e grassetto diventano vera formattazione)"},
    "a LibreOffice document (headings, lists and bold become real formatting)": {
        "uk": "документ LibreOffice (заголовки, списки й жирний стануть справжнім форматуванням)",
        "it": "un documento LibreOffice (titoli, elenchi e grassetto diventano vera formattazione)"},
})

# reminders while Lanterna is closed (1.1.8, wake.py)
_T.update({
    "Remind me when Lanterna is closed too": {"uk": "Нагадувати, навіть коли Lanterna закрита",
                                              "it": "Ricordamelo anche quando Lanterna è chiusa"},
    "At a reminder's time Windows starts Lanterna for a moment (Task Scheduler) to show it; if the computer was off, "
    "right after you sign in. Nothing runs in between.": {
        "uk": "У час нагадування Windows на мить запускає Lanterna (Планувальник завдань), щоб його показати; якщо "
              "комп'ютер був вимкнений, то одразу після входу. Між нагадуваннями нічого не працює.",
        "it": "All'ora del promemoria Windows avvia Lanterna per un attimo (Utilità di pianificazione) per mostrarlo; "
              "se il computer era spento, subito dopo l'accesso. Nel frattempo non gira nulla."},
    "At a reminder's time the system starts Lanterna for a moment (a systemd timer) to show it; if the computer was "
    "off, right after it starts. Nothing runs in between.": {
        "uk": "У час нагадування система на мить запускає Lanterna (таймер systemd), щоб його показати; якщо "
              "комп'ютер був вимкнений, то одразу після запуску. Між нагадуваннями нічого не працює.",
        "it": "All'ora del promemoria il sistema avvia Lanterna per un attimo (un timer di systemd) per mostrarlo; "
              "se il computer era spento, subito dopo l'avvio. Nel frattempo non gira nulla."},
})

# Lanterna's own window on Linux (1.1.8, desktop.py, `lanterna desktop`, gui.py)
_T.update({
    "Lanterna is in your app menu now, in its own window. Press Super and type Lanterna.": {
        "uk": "Lanterna тепер у меню програм, у власному вікні. Натисни Super і введи Lanterna.",
        "it": "Lanterna ora è nel menu delle app, nella sua finestra. Premi Super e scrivi Lanterna."},
    "Lanterna opens in the terminal. For its own window:": {
        "uk": "Lanterna відкривається в терміналі. Для власного вікна:",
        "it": "Lanterna si apre nel terminale. Per avere la sua finestra:"},
    "Install PyGObject and WebKitGTK 4.1 with your system's package manager, then:": {
        "uk": "Встанови PyGObject і WebKitGTK 4.1 менеджером пакетів своєї системи, потім:",
        "it": "Installa PyGObject e WebKitGTK 4.1 con il gestore di pacchetti del tuo sistema, poi:"},
    "Lanterna's own window needs a few parts of the system. Until then, type lanterna in a terminal; lanterna "
    "desktop says what to install.": {
        "uk": "Для власного вікна Lanterna потрібно кілька частин системи. Поки що введи lanterna в терміналі; "
              "lanterna desktop підкаже, що встановити.",
        "it": "La finestra di Lanterna ha bisogno di alcune parti del sistema. Per ora scrivi lanterna in un "
              "terminale; lanterna desktop dice cosa installare."},
})

# The task plan of a big job and Lanterna's own project folder (1.1.10)
_T.update({
    "Plan: {done} of {total} done": {"uk": "План: виконано {done} з {total}", "it": "Piano: {done} su {total} fatti"},
    "Plan done: {n} of {n}": {"uk": "План виконано: {n} з {n}", "it": "Piano completato: {n} su {n}"},
    "Task plan": {"uk": "План задач", "it": "Piano delle attività"},
    "Open the project folder": {"uk": "Відкрити папку проєкту", "it": "Apri la cartella del progetto"},
    "Hide the plan": {"uk": "Сховати план", "it": "Nascondi il piano"},
    "Now: {step}": {"uk": "Зараз: {step}", "it": "Ora: {step}"},
    "Making a plan": {"uk": "Складаю план", "it": "Preparo un piano"},
    "Writing {x}": {"uk": "Пишу {x}", "it": "Scrivo {x}"},
    "Fixing {x}": {"uk": "Виправляю {x}", "it": "Correggo {x}"},
    "Looking at the projects": {"uk": "Дивлюсь проєкти", "it": "Guardo i progetti"},
    "Checking the project for mistakes": {"uk": "Перевіряю проєкт на помилки", "it": "Controllo se il progetto ha errori"},
    "Opening the project": {"uk": "Відкриваю проєкт", "it": "Apro il progetto"},
    "Making the starting files of {x}": {"uk": "Створюю перші файли проєкту {x}", "it": "Creo i primi file di {x}"},
})

# Honest answers about changes, and moving files in groups (1.1.10)
_T.update({
    "The answer said «{said}», but nothing was done: Lanterna asked the model again": {
        "uk": "Відповідь казала «{said}», але нічого не було зроблено: Lanterna попросила модель ще раз",
        "it": "La risposta diceva «{said}», ma non era stato fatto nulla: Lanterna ha chiesto di nuovo al modello"},
    "This reply says more than Lanterna did: only what the cards show will happen.": {
        "uk": "Ця відповідь каже більше, ніж зробила Lanterna: станеться лише те, що показують картки.",
        "it": "Questa risposta dice più di quanto Lanterna abbia fatto: succederà solo ciò che mostrano le schede."},
    "Which files: {r}": {
        "uk": "Які файли: {r}",
        "it": "Quali file: {r}"},
    "Already on another card: {n}": {
        "uk": "Уже на іншій картці: {n}",
        "it": "Già su un'altra scheda: {n}"},
    "older than {n} days": {"uk": "старші за {n} дн.", "it": "più vecchi di {n} gg"},
    "name has «{x}»": {
        "uk": "у назві «{x}»",
        "it": "nel nome «{x}»"},
})

# Installing programs, programming tools, the disk and weaker models (1.1.10)
_T.update({
    "Desktop development with C++": {
        "uk": "Розробка на C++ (Desktop development with C++)",
        "it": "Sviluppo di applicazioni desktop con C++"},
    ".NET desktop development": {
        "uk": "Програми для комп'ютера на .NET (.NET desktop development)",
        "it": "Sviluppo di applicazioni desktop .NET"},
    "ASP.NET and web development": {
        "uk": "Сайти на ASP.NET (ASP.NET and web development)",
        "it": "Sviluppo ASP.NET e Web"},
    "checked: it is installed": {
        "uk": "перевірено: програма встановлена",
        "it": "controllato: è installato"},
    "checked: the C++ compiler is there": {
        "uk": "перевірено: компілятор C++ є",
        "it": "controllato: il compilatore C++ c'è"},
    "but the C++ compiler isn't there": {
        "uk": "але компілятора C++ немає",
        "it": "ma il compilatore C++ non c'è"},
    "but it isn't in the list of installed programs yet: restart the computer and check again": {
        "uk": "але її ще немає в списку встановлених програм: перезапусти комп'ютер і перевір ще раз",
        "it": "ma non è ancora nell'elenco dei programmi installati: riavvia il computer e controlla di nuovo"},
    "restart the computer to finish": {
        "uk": "перезапусти комп'ютер, щоб завершити",
        "it": "riavvia il computer per finire"},
    "The program is open right now: close it and try again.": {
        "uk": "Програма зараз відкрита: закрий її і спробуй ще раз.",
        "it": "Il programma è aperto adesso: chiudilo e riprova."},
    "Something this program needs is missing on this computer.": {
        "uk": "На цьому комп'ютері бракує чогось, що потрібно цій програмі.",
        "it": "Su questo computer manca qualcosa che serve a questo programma."},
    "The installation was cancelled (maybe the window asking for administrator rights was closed).": {
        "uk": "Встановлення скасовано (можливо, закрили вікно, яке питало права адміністратора).",
        "it": "L'installazione è stata annullata (forse è stata chiusa la finestra che chiedeva i diritti di amministratore)."},
    "It needs administrator rights: say yes in the Windows window that asks for them.": {
        "uk": "Потрібні права адміністратора: натисни «Так» у вікні Windows, яке про них питає.",
        "it": "Servono i diritti di amministratore: rispondi sì nella finestra di Windows che li chiede."},
    "Another installation is running right now: wait until it finishes, then try again.": {
        "uk": "Зараз уже йде інше встановлення: зачекай, поки воно закінчиться, і спробуй ще раз.",
        "it": "Un'altra installazione è in corso: aspetta che finisca, poi riprova."},
    "There is no internet connection.": {
        "uk": "Немає з'єднання з інтернетом.",
        "it": "Non c'è connessione a Internet."},
    "The installer couldn't be downloaded: check the internet connection and try again.": {
        "uk": "Не вдалося завантажити інсталятор: перевір з'єднання з інтернетом і спробуй ще раз.",
        "it": "Non è stato possibile scaricare il programma di installazione: controlla la connessione a Internet e riprova."},
    "This program has no installer for this computer (its Windows version or processor).": {
        "uk": "У цієї програми немає інсталятора для цього комп'ютера (його версії Windows або процесора).",
        "it": "Questo programma non ha un'installazione per questo computer (la sua versione di Windows o il processore)."},
    "The downloaded installer didn't pass the safety check, so it wasn't started. Try again later.": {
        "uk": "Завантажений інсталятор не пройшов перевірку безпеки, тож його не запустили. Спробуй пізніше.",
        "it": "Il programma di installazione scaricato non ha superato il controllo di sicurezza, quindi non è stato avviato. Riprova più tardi."},
    "The catalog has no such program.": {
        "uk": "У каталозі немає такої програми.",
        "it": "Il catalogo non ha questo programma."},
    "There is no newer version to update to.": {
        "uk": "Новішої версії немає, оновлювати нема до чого.",
        "it": "Non c'è una versione più recente a cui aggiornare."},
    "There isn't enough free space on the disk.": {
        "uk": "На диску замало вільного місця.",
        "it": "Non c'è abbastanza spazio libero sul disco."},
    "There isn't enough free memory: close other programs and try again.": {
        "uk": "Замало вільної пам'яті: закрий інші програми і спробуй ще раз.",
        "it": "Non c'è abbastanza memoria libera: chiudi altri programmi e riprova."},
    "Restart the computer, then try again.": {
        "uk": "Перезапусти комп'ютер і спробуй ще раз.",
        "it": "Riavvia il computer, poi riprova."},
    "Another version of this program is already installed.": {
        "uk": "Інша версія цієї програми вже встановлена.",
        "it": "Un'altra versione di questo programma è già installata."},
    "A newer version of this program is already installed.": {
        "uk": "Новіша версія цієї програми вже встановлена.",
        "it": "Una versione più recente di questo programma è già installata."},
    "This computer's rules don't allow installing it.": {
        "uk": "Правила цього комп'ютера не дозволяють її встановити.",
        "it": "Le regole di questo computer non permettono di installarlo."},
    "This program doesn't work on this system.": {
        "uk": "Ця програма не працює на цій системі.",
        "it": "Questo programma non funziona su questo sistema."},
    "Visual Studio is open: close it, then try again.": {
        "uk": "Visual Studio відкрита: закрий її і спробуй ще раз.",
        "it": "Visual Studio è aperto: chiudilo, poi riprova."},
    "The Visual Studio Installer is already open: close it (or let it finish), then try again.": {
        "uk": "Visual Studio Installer уже відкритий: закрий його (або дай йому закінчити) і спробуй ще раз.",
        "it": "Il Visual Studio Installer è già aperto: chiudilo (o lascialo finire), poi riprova."},
    "This computer doesn't meet Visual Studio's requirements.": {
        "uk": "Цей комп'ютер не відповідає вимогам Visual Studio.",
        "it": "Questo computer non soddisfa i requisiti di Visual Studio."},
    "The Visual Studio Installer was closed before it finished.": {
        "uk": "Visual Studio Installer закрили до того, як він закінчив.",
        "it": "Il Visual Studio Installer è stato chiuso prima di finire."},
    "The Visual Studio installer stopped with an error (code {n}). This often happens while another Visual Studio installation is still running or has just finished: wait a few minutes or restart the computer, then try again.": {
        "uk": "Інсталятор Visual Studio зупинився з помилкою (код {n}). Так часто буває, коли інше встановлення Visual Studio ще йде або щойно закінчилося: зачекай кілька хвилин або перезапусти комп'ютер, а тоді спробуй ще раз.",
        "it": "Il programma di installazione di Visual Studio si è fermato con un errore (codice {n}). Succede spesso mentre un'altra installazione di Visual Studio è ancora in corso o è appena finita: aspetta qualche minuto o riavvia il computer, poi riprova."},
    "The program's own installer stopped with an error (code {n}). Restarting the computer and trying again often helps.": {
        "uk": "Власний інсталятор програми зупинився з помилкою (код {n}). Часто допомагає перезапустити комп'ютер і спробувати ще раз.",
        "it": "Il programma di installazione del programma si è fermato con un errore (codice {n}). Spesso aiuta riavviare il computer e riprovare."},
    "It took too long, so Lanterna stopped waiting (the installer may still be working: check again later).": {
        "uk": "Це тривало задовго, тож Lanterna перестала чекати (інсталятор, можливо, ще працює: перевір пізніше).",
        "it": "Ci voleva troppo, quindi Lanterna ha smesso di aspettare (il programma di installazione forse sta ancora lavorando: controlla più tardi)."},
    "The password window was closed or the password wasn't accepted, so nothing was installed.": {
        "uk": "Вікно пароля закрили або пароль не підійшов, тож нічого не встановлено.",
        "it": "La finestra della password è stata chiusa o la password non è stata accettata, quindi non è stato installato nulla."},
    "{m} stopped with an error (code {n}).": {
        "uk": "{m} зупинився з помилкою (код {n}).",
        "it": "{m} si è fermato con un errore (codice {n})."},
    "Close Visual Studio before you confirm.": {
        "uk": "Закрий Visual Studio, перш ніж підтвердити.",
        "it": "Chiudi Visual Studio prima di confermare."},
    "It takes a while: Visual Studio shows its progress.": {
        "uk": "Це займе час: Visual Studio показує, скільки вже зроблено.",
        "it": "Ci vuole un po': Visual Studio mostra l'avanzamento."},
    "Parts: {p}": {
        "uk": "Частини: {p}",
        "it": "Componenti: {p}"},
    "Add {to} to {name}": {
        "uk": "Додати до {name}: {to}",
        "it": "Aggiungi {to} a {name}"},
    "Added {to} to {name}": {
        "uk": "Додано до {name}: {to}",
        "it": "Aggiunto {to} a {name}"},
    "Remove the model {name} from Ollama": {
        "uk": "Прибрати модель {name} з Ollama",
        "it": "Rimuovi il modello {name} da Ollama"},
    "Removed the model {name} from Ollama": {
        "uk": "Модель {name} прибрано з Ollama",
        "it": "Rimosso il modello {name} da Ollama"},
    "Turn on Help free up disk space": {
        "uk": "Увімкнути «Допомогу зі звільненням місця»",
        "it": "Attiva «Aiuto a liberare spazio»"},
    "Help free up disk space is on": {
        "uk": "«Допомога зі звільненням місця» увімкнена",
        "it": "«Aiuto a liberare spazio» è attivo"},
    "Frees {s}. It can be downloaded again later in Settings → Local models.": {
        "uk": "Звільнить {s}. Пізніше її можна знову завантажити в Налаштуваннях → Локальні моделі.",
        "it": "Libera {s}. Si può riscaricare più tardi in Impostazioni → Modelli locali."},
    "Checking the programming tools": {
        "uk": "Перевіряю інструменти для програмування",
        "it": "Controllo gli strumenti di programmazione"},
    "Looking at what takes up the disk": {
        "uk": "Дивлюсь, що займає диск",
        "it": "Guardo cosa occupa il disco"},
    "Preparing to remove the model {x}": {
        "uk": "Готую прибирання моделі {x}",
        "it": "Preparo la rimozione del modello {x}"},
    "Preparing to turn on Help free up disk space": {
        "uk": "Готую ввімкнення «Допомоги зі звільненням місця»",
        "it": "Preparo l'attivazione di «Aiuto a liberare spazio»"},
    "Waiting {n} s for {m}: its free limit for this minute is used up": {
        "uk": "Чекаю {n} с на {m}: її безкоштовний ліміт на цю хвилину вичерпано",
        "it": "Aspetto {n} s per {m}: il suo limite gratuito per questo minuto è finito"},
    "{m} is a weaker model: it makes more mistakes with changes on the computer. Check each card before you confirm it.": {
        "uk": "{m} — слабша модель: у змінах на комп'ютері вона помиляється частіше. Перевіряй кожну картку, перш ніж підтвердити.",
        "it": "{m} è un modello più debole: con le modifiche al computer sbaglia più spesso. Controlla ogni scheda prima di confermarla."},
    "Lanterna's tool calls in this reply failed: nothing was installed, opened or changed.": {
        "uk": "У цій відповіді дії Lanterna не вдалися: нічого не встановлено, не відкрито й не змінено.",
        "it": "In questa risposta le azioni di Lanterna non sono riuscite: niente è stato installato, aperto o cambiato."},
    "Remove the game {name} (Steam)": {
        "uk": "Прибрати гру {name} (Steam)",
        "it": "Rimuovi il gioco {name} (Steam)"},
    "Opened Steam to remove {name}": {
        "uk": "Відкрито Steam, щоб прибрати {name}",
        "it": "Aperto Steam per rimuovere {name}"},
    "Steam asks once more, then removes it: about {s} is freed. Steam can download it again later.": {
        "uk": "Steam перепитає ще раз і сам прибере гру: звільниться близько {s}. Пізніше Steam може завантажити її знову.",
        "it": "Steam chiede ancora una volta, poi lo rimuove: si liberano circa {s}. Steam può riscaricarlo più tardi."},
    "Preparing to remove the game {x}": {
        "uk": "Готую прибирання гри {x}",
        "it": "Preparo la rimozione del gioco {x}"},
    "counted so far: {s}, files: {n}": {
        "uk": "пораховано: {s}, файлів: {n}",
        "it": "contati finora: {s}, file: {n}"},
})

# A restored backup lists each count in its form (1.1.10b10)
_T.update({
    "Restored: {list}.": {"uk": "Відновлено: {list}.", "it": "Ripristinato: {list}."},
    "{n} chats": {"uk": ["{n} чат", "{n} чати", "{n} чатів"], "it": "{n} chat"},
    "{n} messages": {"uk": ["{n} повідомлення", "{n} повідомлення", "{n} повідомлень"], "it": ["{n} messaggio", "{n} messaggi"]},
    "{n} memory facts": {"uk": ["{n} факт пам'яті", "{n} факти пам'яті", "{n} фактів пам'яті"], "it": ["{n} fatto in memoria", "{n} fatti in memoria"]},
    "{n} reminders": {"uk": ["{n} нагадування", "{n} нагадування", "{n} нагадувань"], "it": "{n} promemoria"},
    "{n} regular tasks": {"uk": ["{n} регулярне завдання", "{n} регулярні завдання", "{n} регулярних завдань"], "it": ["{n} attività regolare", "{n} attività regolari"]},
    "{n} helpers": {"uk": ["{n} помічник", "{n} помічники", "{n} помічників"], "it": ["{n} assistente", "{n} assistenti"]},
})


# Find and fix what doesn't work (1.1.11b1)
_T.update({
    "Rename {path} → {to} in {name}": {
        "uk": "Перейменувати {path} → {to} у {name}",
        "it": "Rinominare {path} → {to} in {name}"},
    "Renamed {path} → {to} in {name}": {
        "uk": "Перейменовано {path} → {to} у {name}",
        "it": "Rinominato {path} → {to} in {name}"},
    "Change {key} in {name}": {
        "uk": "Змінити {key} у {name}",
        "it": "Cambiare {key} in {name}"},
    "Changed {key} in {name}": {
        "uk": "Змінено {key} у {name}",
        "it": "Cambiato {key} in {name}"},
    "Turn off mods of {name} ({count})": {
        "uk": "Вимкнути моди {name} ({count})",
        "it": "Disattivare le mod di {name} ({count})"},
    "Turned off mods of {name} ({count})": {
        "uk": "Вимкнено моди {name} ({count})",
        "it": "Disattivate le mod di {name} ({count})"},
    "Clear the shader cache": {
        "uk": "Очистити кеш шейдерів",
        "it": "Svuotare la cache degli shader"},
    "Cleared the shader cache": {
        "uk": "Кеш шейдерів очищено",
        "it": "Cache degli shader svuotata"},
    "Clear the cache of {name}": {
        "uk": "Очистити кеш {name}",
        "it": "Svuotare la cache di {name}"},
    "Cleared the cache of {name}": {
        "uk": "Кеш {name} очищено",
        "it": "Cache di {name} svuotata"},
    "Check the files of {name} in Steam": {
        "uk": "Перевірити файли {name} у Steam",
        "it": "Verificare i file di {name} in Steam"},
    "Opened Steam's check of {name}": {
        "uk": "Відкрито перевірку файлів {name} у Steam",
        "it": "Avviata in Steam la verifica di {name}"},
    "Clear the DNS cache": {
        "uk": "Очистити кеш DNS",
        "it": "Svuotare la cache DNS"},
    "Cleared the DNS cache": {
        "uk": "Кеш DNS очищено",
        "it": "Cache DNS svuotata"},
    "Turn off the proxy": {
        "uk": "Вимкнути проксі",
        "it": "Disattivare il proxy"},
    "Turned off the proxy": {
        "uk": "Проксі вимкнено",
        "it": "Proxy disattivato"},
    "Make {name} the default printer": {
        "uk": "Зробити {name} принтером за замовчуванням",
        "it": "Impostare {name} come stampante predefinita"},
    "{name} is the default printer": {
        "uk": "{name} тепер принтер за замовчуванням",
        "it": "{name} è la stampante predefinita"},
    "Clear the print queue of {name}": {
        "uk": "Очистити чергу друку {name}",
        "it": "Svuotare la coda di stampa di {name}"},
    "Cleared the print queue of {name}": {
        "uk": "Чергу друку {name} очищено",
        "it": "Coda di stampa di {name} svuotata"},
    "The old name is back.": {
        "uk": "Стару назву повернуто.",
        "it": "Il vecchio nome è tornato."},
    "Windows didn't accept the old default printer.": {
        "uk": "Windows не прийняла старий принтер за замовчуванням.",
        "it": "Windows non ha accettato la vecchia stampante predefinita."},
    "The program's folder": {
        "uk": "Папка програми",
        "it": "La cartella del programma"},
    "Its folder in AppData\\Local": {
        "uk": "Її папка в AppData\\Local",
        "it": "La sua cartella in AppData\\Local"},
    "Its folder in AppData\\Roaming": {
        "uk": "Її папка в AppData\\Roaming",
        "it": "La sua cartella in AppData\\Roaming"},
    "Its folder in AppData\\LocalLow": {
        "uk": "Її папка в AppData\\LocalLow",
        "it": "La sua cartella in AppData\\LocalLow"},
    "Its folder in Documents\\My Games": {
        "uk": "Її папка в Документах\\My Games",
        "it": "La sua cartella in Documenti\\My Games"},
    "Its folder in Documents": {
        "uk": "Її папка в Документах",
        "it": "La sua cartella in Documenti"},
    "Steam's shader cache": {
        "uk": "Кеш шейдерів Steam",
        "it": "La cache degli shader di Steam"},
    "The NVIDIA driver's shader cache": {
        "uk": "Кеш шейдерів драйвера NVIDIA",
        "it": "La cache degli shader del driver NVIDIA"},
    "The AMD driver's shader cache": {
        "uk": "Кеш шейдерів драйвера AMD",
        "it": "La cache degli shader del driver AMD"},
    "The DirectX shader cache": {
        "uk": "Кеш шейдерів DirectX",
        "it": "La cache degli shader di DirectX"},
    "The Intel driver's shader cache": {
        "uk": "Кеш шейдерів драйвера Intel",
        "it": "La cache degli shader del driver Intel"},
    "Undo puts the old name back.": {
        "uk": "Кнопка «Повернути як було» поверне стару назву.",
        "it": "Ripristina rimette il vecchio nome."},
    "The old file is kept: Undo puts it back.": {
        "uk": "Старий файл збережено: кнопка «Повернути як було» поверне його.",
        "it": "Il vecchio file è conservato: Ripristina lo rimette."},
    "They go to the folder {to} next to them: Undo puts them back.": {
        "uk": "Вони перейдуть у папку {to} поруч: кнопка «Повернути як було» поверне їх.",
        "it": "Vanno nella cartella {to} lì accanto: Ripristina li rimette."},
    "It goes to the Recycle Bin, and a new one is made (the first start may take a little longer).": {
        "uk": "Він піде в Кошик, а новий створиться сам (перший запуск може тривати трохи довше).",
        "it": "Va nel Cestino e ne viene creata una nuova (il primo avvio può durare un po' di più)."},
    "Steam checks the game's files and downloads again what is missing or changed. Mods that replaced the game's files may be undone.": {
        "uk": "Steam перевірить файли гри й знову завантажить те, чого бракує або що змінено. Моди, які замінили файли гри, можуть зникнути.",
        "it": "Steam verifica i file del gioco e riscarica ciò che manca o è cambiato. Le mod che hanno sostituito file del gioco potrebbero essere annullate."},
    "Windows forgets the addresses of sites it remembered and asks for them again. Nothing else changes.": {
        "uk": "Windows забуде запам'ятовані адреси сайтів і запитає їх знову. Більше нічого не зміниться.",
        "it": "Windows dimentica gli indirizzi dei siti che ricordava e li chiede di nuovo. Nient'altro cambia."},
    "Programs will connect to the internet directly. Undo turns the proxy back on.": {
        "uk": "Програми під'єднуватимуться до інтернету напряму. Кнопка «Повернути як було» знову ввімкне проксі.",
        "it": "I programmi si collegheranno a internet direttamente. Ripristina riattiva il proxy."},
    "Windows stops choosing the default printer by itself. Undo puts the old one back.": {
        "uk": "Windows більше не вибиратиме принтер за замовчуванням сама. Кнопка «Повернути як було» поверне старий.",
        "it": "Windows smette di scegliere da sé la stampante predefinita. Ripristina rimette quella di prima."},
    "The stuck print jobs are removed: print what you need again. This can't be undone.": {
        "uk": "Завислі завдання друку буде прибрано: надрукуй потрібне ще раз. Цього не можна скасувати.",
        "it": "I lavori di stampa bloccati vengono tolti: stampa di nuovo ciò che ti serve. Non si può annullare."},
    "Looking for what is wrong: {x}": {
        "uk": "Шукаю, що не так: {x}",
        "it": "Cerco cosa non va: {x}"},
    "Looking for what is wrong": {
        "uk": "Шукаю, що не так",
        "it": "Cerco cosa non va"},
    "Looking in the program's folder: {x}": {
        "uk": "Дивлюсь у папці програми: {x}",
        "it": "Guardo nella cartella del programma: {x}"},
    "Looking in the program's folder": {
        "uk": "Дивлюсь у папці програми",
        "it": "Guardo nella cartella del programma"},
    "Preparing to rename {x}": {
        "uk": "Готую перейменування {x}",
        "it": "Preparo la rinomina di {x}"},
    "Preparing to rename": {
        "uk": "Готую перейменування",
        "it": "Preparo la rinomina"},
    "Preparing to change {x}": {
        "uk": "Готую зміну {x}",
        "it": "Preparo la modifica di {x}"},
    "Preparing to change": {
        "uk": "Готую зміну",
        "it": "Preparo la modifica"},
    "Preparing to turn off mods: {x}": {
        "uk": "Готую вимкнення модів: {x}",
        "it": "Preparo la disattivazione delle mod: {x}"},
    "Preparing to turn off mods": {
        "uk": "Готую вимкнення модів",
        "it": "Preparo la disattivazione delle mod"},
    "Preparing to clear a cache": {
        "uk": "Готую очищення кешу",
        "it": "Preparo lo svuotamento di una cache"},
    "Preparing Steam's file check: {x}": {
        "uk": "Готую перевірку файлів у Steam: {x}",
        "it": "Preparo la verifica dei file in Steam: {x}"},
    "Preparing Steam's file check": {
        "uk": "Готую перевірку файлів у Steam",
        "it": "Preparo la verifica dei file in Steam"},
    "Preparing a fix in Windows": {
        "uk": "Готую виправлення у Windows",
        "it": "Preparo una correzione in Windows"},
    "Names of files in the folders of {what}, lines from its logs, what Windows noted about it": {
        "uk": "Назви файлів у папках {what}, рядки з журналів програми й записи Windows про неї",
        "it": "Nomi dei file nelle cartelle di {what}, righe dai suoi log, cosa ne ha annotato Windows"},
    "A check of Windows ({what}): its devices, settings and recent records": {
        "uk": "Перевірка Windows ({what}): її пристрої, налаштування й останні записи",
        "it": "Un controllo di Windows ({what}): i suoi dispositivi, le impostazioni e le registrazioni recenti"},
    "Turn on the microphone {name}": {
        "uk": "Увімкнути мікрофон {name}",
        "it": "Attivare il microfono {name}"},
    "Turned on the microphone {name}": {
        "uk": "Мікрофон {name} увімкнено",
        "it": "Microfono {name} attivato"},
    "Its settings folder": {
        "uk": "Її папка з налаштуваннями",
        "it": "La sua cartella delle impostazioni"},
    "Its data folder": {
        "uk": "Її папка з даними",
        "it": "La sua cartella dei dati"},
    "Its cache folder": {
        "uk": "Її папка з кешем",
        "it": "La sua cartella della cache"},
    "The Mesa driver's shader cache": {
        "uk": "Кеш шейдерів драйвера Mesa",
        "it": "La cache degli shader del driver Mesa"},
    "It goes to the Trash, and a new one is made (the first start may take a little longer).": {
        "uk": "Він піде в Смітник, а новий створиться сам (перший запуск може тривати трохи довше).",
        "it": "Va nel Cestino e ne viene creata una nuova (il primo avvio può durare un po' di più)."},
    "It becomes your default printer. Undo puts the old one back.": {
        "uk": "Він стане твоїм принтером за замовчуванням. Кнопка «Повернути як було» поверне старий.",
        "it": "Diventa la tua stampante predefinita. Ripristina rimette quella di prima."},
    "Programs play their sound there from now on. Undo puts the old output back.": {
        "uk": "Відтепер звук програм іде туди. Кнопка «Повернути як було» поверне попередній вихід звуку.",
        "it": "D'ora in poi i programmi mandano lì il loro audio. Ripristina rimette l'uscita di prima."},
    "Undo puts the volume back as it was.": {
        "uk": "Кнопка «Повернути як було» поверне гучність, як була.",
        "it": "Ripristina rimette il volume com'era."},
    "The sound service starts again: the sound stops for a moment, and a program that was playing may need to start again. Nothing else changes.": {
        "uk": "Служба звуку запуститься знову: звук на мить зникне, а програму, що саме грала, можливо, доведеться запустити ще раз. Більше нічого не зміниться.",
        "it": "Il servizio audio riparte: il suono si ferma per un attimo e un programma che stava suonando potrebbe dover ripartire. Nient'altro cambia."},
    "Send the sound to {name}": {
        "uk": "Перемкнути звук на {name}",
        "it": "Mandare l'audio a {name}"},
    "The sound goes to {name}": {
        "uk": "Звук тепер іде на {name}",
        "it": "L'audio va a {name}"},
    "Turn on the sound of {name}": {
        "uk": "Увімкнути звук {name}",
        "it": "Attivare l'audio di {name}"},
    "Turned on the sound of {name}": {
        "uk": "Звук {name} увімкнено",
        "it": "Audio di {name} attivato"},
    "Restart the sound service": {
        "uk": "Перезапустити службу звуку",
        "it": "Riavviare il servizio audio"},
    "Restarted the sound service": {
        "uk": "Службу звуку перезапущено",
        "it": "Servizio audio riavviato"},
    "The system didn't take the old proxy back.": {
        "uk": "Система не повернула старий проксі.",
        "it": "Il sistema non ha ripreso il vecchio proxy."},
    "The system didn't accept the old default printer.": {
        "uk": "Система не прийняла старий принтер за замовчуванням.",
        "it": "Il sistema non ha accettato la vecchia stampante predefinita."},
    "The old sound device isn't there any more.": {
        "uk": "Старого звукового пристрою вже немає.",
        "it": "Il vecchio dispositivo audio non c'è più."},
    "Preparing a fix in the system": {
        "uk": "Готую виправлення в системі",
        "it": "Preparo una correzione nel sistema"},
    "Names of files in the folders of {what}, lines from its logs, what the system noted about it": {
        "uk": "Назви файлів у папках {what}, рядки з журналів програми й записи системи про неї",
        "it": "Nomi dei file nelle cartelle di {what}, righe dai suoi log, cosa ne ha annotato il sistema"},
    "A check of the system ({what}): its devices, settings and recent records": {
        "uk": "Перевірка системи ({what}): її пристрої, налаштування й останні записи",
        "it": "Un controllo del sistema ({what}): i suoi dispositivi, le impostazioni e le registrazioni recenti"},
})


# Videos from a link (1.1.11b3, video.py)
_T.update({
    "This link leads to this computer or the home network: Lanterna doesn't download from there.": {
        "uk": "Це посилання веде на цей комп'ютер або в домашню мережу: звідти Lanterna не завантажує.",
        "it": "Questo link porta a questo computer o alla rete di casa: da lì Lanterna non scarica."},
    "To download videos Lanterna needs the free program yt-dlp, and there is no winget, dnf or apt here to install it with. It is at https://github.com/yt-dlp/yt-dlp": {
        "uk": "Щоб завантажувати відео, Lanterna потрібна безкоштовна програма yt-dlp, а тут немає winget, dnf чи apt, щоб її встановити. Вона тут: https://github.com/yt-dlp/yt-dlp",
        "it": "Per scaricare i video Lanterna ha bisogno del programma gratuito yt-dlp, e qui non c'è winget, dnf o apt per installarlo. Si trova su https://github.com/yt-dlp/yt-dlp"},
    "Without yt-dlp Lanterna can't download videos. When you want it, send the link again and confirm the card.": {
        "uk": "Без yt-dlp Lanterna не може завантажувати відео. Коли захочеш, надішли посилання ще раз і підтверди картку.",
        "it": "Senza yt-dlp Lanterna non può scaricare video. Quando vuoi, manda di nuovo il link e conferma la scheda."},
    "yt-dlp is installed, but Lanterna doesn't see it yet: restart Lanterna and send the link again.": {
        "uk": "yt-dlp встановлено, але Lanterna його ще не бачить: перезапусти Lanterna і надішли посилання ще раз.",
        "it": "yt-dlp è installato, ma Lanterna non lo vede ancora: riavvia Lanterna e manda di nuovo il link."},
    "The card to install yt-dlp is already there, under an earlier reply: confirm it and, when it is installed, send the link again.": {
        "uk": "Картка для встановлення yt-dlp уже є, під однією з попередніх відповідей: підтверди її, а коли програма встановиться, надішли посилання ще раз.",
        "it": "La scheda per installare yt-dlp c'è già, sotto una risposta precedente: confermala e, quando è installato, manda di nuovo il link."},
    "Stopped. The unfinished parts were removed.": {
        "uk": "Зупинено. Незавершені частини видалено.",
        "it": "Fermato. Le parti non finite sono state eliminate."},
    "Stopped. Nothing was downloaded.": {
        "uk": "Зупинено. Нічого не завантажено.",
        "it": "Fermato. Non è stato scaricato niente."},
    "Nothing was downloaded: the card with the playlist wasn't confirmed.": {
        "uk": "Нічого не завантажено: картку з плейлистом не підтверджено.",
        "it": "Non è stato scaricato niente: la scheda con la playlist non è stata confermata."},
    "This site gives the video only to people who signed in. Lanterna doesn't use your passwords or the browser's cookies, so it can't download it.": {
        "uk": "Цей сайт віддає відео лише тим, хто увійшов в акаунт. Lanterna не користується твоїми паролями чи cookie браузера, тому не може його завантажити.",
        "it": "Questo sito dà il video solo a chi ha fatto l'accesso. Lanterna non usa le tue password né i cookie del browser, quindi non può scaricarlo."},
    "The site doesn't show this video in this country.": {
        "uk": "Сайт не показує це відео в цій країні.",
        "it": "Il sito non mostra questo video in questo paese."},
    "The video isn't there: it was removed or it is private.": {
        "uk": "Відео немає: його видалили або воно приватне.",
        "it": "Il video non c'è: è stato rimosso o è privato."},
    "The site says there is no such video (error 404): it may have been removed, or the site doesn't give it to yt-dlp.": {
        "uk": "Сайт каже, що такого відео немає (помилка 404): можливо, його видалили, або сайт не віддає його yt-dlp.",
        "it": "Il sito dice che questo video non c'è (errore 404): forse è stato rimosso, oppure il sito non lo dà a yt-dlp."},
    "The video is protected against copying (DRM): it can only be watched on the site.": {
        "uk": "Відео захищене від копіювання (DRM): його можна дивитися лише на сайті.",
        "it": "Il video è protetto dalla copia (DRM): si può guardare solo sul sito."},
    "It is a live stream: it can be downloaded only after it ends.": {
        "uk": "Це пряма трансляція: її можна завантажити лише після завершення.",
        "it": "È una diretta: si può scaricare solo dopo che è finita."},
    "Couldn't reach the site. Check the internet and try again.": {
        "uk": "Не вдалося зв'язатися із сайтом. Перевір інтернет і спробуй ще раз.",
        "it": "Impossibile raggiungere il sito. Controlla la connessione e riprova."},
    "There isn't enough free space on the disk for this video.": {
        "uk": "На диску замало вільного місця для цього відео.",
        "it": "Sul disco non c'è abbastanza spazio libero per questo video."},
    "The picture and the sound couldn't be put together: FFmpeg is missing or didn't work.": {
        "uk": "Не вдалося з'єднати зображення і звук: FFmpeg немає або він не спрацював.",
        "it": "Non è stato possibile unire immagine e audio: FFmpeg manca o non ha funzionato."},
    "There is no video at this link that yt-dlp could take.": {
        "uk": "За цим посиланням немає відео, яке yt-dlp міг би взяти.",
        "it": "A questo link non c'è un video che yt-dlp possa prendere."},
    "YouTube now needs one more free program, Deno (https://deno.com), and it isn't on this computer.": {
        "uk": "YouTube тепер потребує ще однієї безкоштовної програми, Deno (https://deno.com), а її на цьому комп'ютері немає.",
        "it": "Ora YouTube richiede un altro programma gratuito, Deno (https://deno.com), e su questo computer non c'è."},
    "yt-dlp couldn't download it: {error}": {
        "uk": "yt-dlp не зміг це завантажити: {error}",
        "it": "yt-dlp non è riuscito a scaricarlo: {error}"},
    "Looking for the video: {site}": {
        "uk": "Шукаю відео: {site}",
        "it": "Cerco il video: {site}"},
    "Saved {n} files from the playlist «{title}» into a folder of their own in Downloads.": {
        "uk": ["Збережено {n} файл із плейлиста «{title}» в окрему папку в Завантаженнях.", "Збережено {n} файли з плейлиста «{title}» в окрему папку в Завантаженнях.", "Збережено {n} файлів із плейлиста «{title}» в окрему папку в Завантаженнях."],
        "it": ["Salvato {n} file della playlist «{title}» in una cartella a parte in Download.", "Salvati {n} file della playlist «{title}» in una cartella a parte in Download."]},
    "Not all of them came: {error}": {
        "uk": "Не все завантажилося: {error}",
        "it": "Non sono arrivati tutti: {error}"},
    "Saved «{title}» in Downloads ({what}).": {
        "uk": "Збережено «{title}» у Завантаженнях ({what}).",
        "it": "Salvato «{title}» in Download ({what})."},
    "Saved «{title}» in Downloads.": {
        "uk": "Збережено «{title}» у Завантаженнях.",
        "it": "Salvato «{title}» in Download."},
    "The link is a playlist of {n} videos: I saved only this one. To get them all, write “download the whole playlist” and the link.": {
        "uk": "Це посилання на плейлист із {n} відео: збережено лише це. Щоб отримати всі, напиши «завантаж увесь плейлист» і посилання.",
        "it": "Il link è una playlist di {n} video: ho salvato solo questo. Per averli tutti, scrivi «scarica tutta la playlist» e il link."},
    "A card to install it is below: confirm it, then send the link again.": {
        "uk": "Картка, щоб її встановити, нижче: підтверди її, а тоді надішли посилання ще раз.",
        "it": "Qui sotto c'è una scheda per installarlo: confermala, poi manda di nuovo il link."},
    "The yt-dlp on this computer lacks a part that this site needs (curl_cffi), so it couldn't download the video.": {
        "uk": "У yt-dlp на цьому комп'ютері бракує частини, яка потрібна цьому сайту (curl_cffi), тому відео не завантажилось.",
        "it": "Su questo computer yt-dlp non ha una parte che serve a questo sito (curl_cffi), quindi il video non è stato scaricato."},
    "A card to install the full yt-dlp is below: confirm it, then send the link again.": {
        "uk": "Картка, щоб встановити повний yt-dlp, нижче: підтверди її, а тоді надішли посилання ще раз.",
        "it": "Qui sotto c'è una scheda per installare yt-dlp completo: confermala, poi manda di nuovo il link."},
    "yt-dlp here is old ({version}), and sites change often: updating it may help.": {
        "uk": "yt-dlp тут старий ({version}), а сайти часто змінюються: оновлення може допомогти.",
        "it": "Qui yt-dlp è vecchio ({version}) e i siti cambiano spesso: aggiornarlo può aiutare."},
    "A card to update it is below.": {
        "uk": "Картка для оновлення нижче.",
        "it": "Qui sotto c'è una scheda per aggiornarlo."},
    "Videos need the free program yt-dlp: a card to install it": {
        "uk": "Для відео потрібна безкоштовна програма yt-dlp: картка, щоб її встановити",
        "it": "Per i video serve il programma gratuito yt-dlp: una scheda per installarlo"},
    "yt-dlp is installed": {
        "uk": "yt-dlp встановлено",
        "it": "yt-dlp è installato"},
    "Turning «{title}» into MP3": {
        "uk": "Перетворюю «{title}» на MP3",
        "it": "Converto «{title}» in MP3"},
    "Putting the picture and the sound of «{title}» together": {
        "uk": "З'єдную зображення і звук «{title}»",
        "it": "Unisco immagine e audio di «{title}»"},
    "Downloading the sound of «{title}»: {x}": {
        "uk": "Завантажую звук «{title}»: {x}",
        "it": "Scarico l'audio di «{title}»: {x}"},
    "Downloading «{title}»: {x}": {
        "uk": "Завантажую «{title}»: {x}",
        "it": "Scarico «{title}»: {x}"},
    "{i} of {n}": {
        "uk": "{i} з {n}",
        "it": "{i} di {n}"},
    "Download {count} videos from «{name}»": {
        "uk": "Завантажити {count} відео з «{name}»",
        "it": "Scaricare {count} video da «{name}»"},
    "Downloading {count} videos from «{name}»": {
        "uk": "Завантажую {count} відео з «{name}»",
        "it": "Scarico {count} video da «{name}»"},
    "Only the first {count} of {total}.": {
        "uk": "Лише перші {count} із {total}.",
        "it": "Solo i primi {count} su {total}."},
    "Into a folder of its own in Downloads, up to 1080p (MP4).": {
        "uk": "В окрему папку в Завантаженнях, до 1080p (MP4).",
        "it": "In una cartella a parte in Download, fino a 1080p (MP4)."},
    "Into a folder of its own in Downloads, only the sound (MP3).": {
        "uk": "В окрему папку в Завантаженнях, лише звук (MP3).",
        "it": "In una cartella a parte in Download, solo l'audio (MP3)."},
    "Files: {n}": {
        "uk": "Файлів: {n}",
        "it": "File: {n}"},
    "B": {"uk": "Б", "it": "B"},
    "KB": {"uk": "КБ", "it": "KB"},
    "MB": {"uk": "МБ", "it": "MB"},
    "TB": {"uk": "ТБ", "it": "TB"},
    "Saved:": {
        "uk": "Збережено:",
        "it": "Salvato:"},
    "Reading what the video says: {x}": {"uk": "Читаю, що каже відео: {x}", "it": "Leggo cosa dice il video: {x}"},
    "Downloading from {x}": {
        "uk": "Завантажую з {x}",
        "it": "Scarico da {x}"},
    "the sound": {
        "uk": "звук",
        "it": "l'audio"},
    "the internet": {
        "uk": "інтернет",
        "it": "internet"},
    "the printer": {
        "uk": "принтер",
        "it": "la stampante"},
    "the updates": {
        "uk": "оновлення",
        "it": "gli aggiornamenti"},
})

# Chrome: Lanterna's extension, its cards and the modes (1.1.11b6, browser.py)
_T.update({
    "Lanterna is working in this tab": {"uk": "Lanterna працює в цій вкладці", "it": "Lanterna sta lavorando in questa scheda"},
    "Lanterna is recording your steps": {"uk": "Lanterna записує твої кроки", "it": "Lanterna sta registrando i tuoi passi"},
    "Stop recording": {"uk": "Зупинити запис", "it": "Ferma la registrazione"},
    "Open {url} in Chrome": {"uk": "Відкрити {url} у Chrome", "it": "Apri {url} in Chrome"},
    "Opened {url} in Chrome": {"uk": "Відкрито {url} у Chrome", "it": "Aperto {url} in Chrome"},
    "Go to {url} in Chrome": {"uk": "Перейти на {url} у Chrome", "it": "Vai su {url} in Chrome"},
    "Went to {url} in Chrome": {"uk": "Перейдено на {url} у Chrome", "it": "Andato su {url} in Chrome"},
    "Look at {site} in Chrome": {"uk": "Переглянути {site} у Chrome", "it": "Guarda {site} in Chrome"},
    "Looked at {site} in Chrome": {"uk": "Переглянуто {site} у Chrome", "it": "Guardato {site} in Chrome"},
    "Click «{target}» on {site}": {"uk": "Натиснути «{target}» на {site}", "it": "Clicca «{target}» su {site}"},
    "Clicked «{target}» on {site}": {"uk": "Натиснуто «{target}» на {site}", "it": "Cliccato «{target}» su {site}"},
    "Point at «{target}» on {site}": {"uk": "Навести на «{target}» на {site}", "it": "Passa sopra «{target}» su {site}"},
    "Pointed at «{target}» on {site}": {"uk": "Наведено на «{target}» на {site}", "it": "Passato sopra «{target}» su {site}"},
    "Type on {site}": {"uk": "Ввести текст на {site}", "it": "Scrivi su {site}"},
    "Typed on {site}": {"uk": "Введено текст на {site}", "it": "Scritto su {site}"},
    "Press {keys} on {site}": {"uk": "Натиснути {keys} на {site}", "it": "Premi {keys} su {site}"},
    "Pressed {keys} on {site}": {"uk": "Натиснуто {keys} на {site}", "it": "Premuto {keys} su {site}"},
    "Scroll the page on {site}": {"uk": "Прокрутити сторінку на {site}", "it": "Scorri la pagina su {site}"},
    "Scrolled the page on {site}": {"uk": "Прокручено сторінку на {site}", "it": "Pagina scorsa su {site}"},
    "Drag on the page on {site}": {"uk": "Перетягнути на сторінці {site}", "it": "Trascina nella pagina su {site}"},
    "Dragged on the page on {site}": {"uk": "Перетягнуто на сторінці {site}", "it": "Trascinato nella pagina su {site}"},
    "Fill in fields on {site} ({count})": {"uk": "Заповнити поля на {site} ({count})", "it": "Compila i campi su {site} ({count})"},
    "Filled in fields on {site} ({count})": {"uk": "Заповнено поля на {site} ({count})", "it": "Campi compilati su {site} ({count})"},
    "Run a script on {site}": {"uk": "Запустити скрипт на {site}", "it": "Esegui uno script su {site}"},
    "Ran a script on {site}": {"uk": "Запущено скрипт на {site}", "it": "Eseguito uno script su {site}"},
    "Close the tab «{target}»": {"uk": "Закрити вкладку «{target}»", "it": "Chiudi la scheda «{target}»"},
    "Closed the tab «{target}»": {"uk": "Закрито вкладку «{target}»", "it": "Chiusa la scheda «{target}»"},
    "Give {file} to {site}": {"uk": "Передати {file} на {site}", "it": "Dai {file} a {site}"},
    "Gave {file} to {site}": {"uk": "Передано {file} на {site}", "it": "Dato {file} a {site}"},
    "Download {file}": {"uk": "Завантажити {file}", "it": "Scarica {file}"},
    "Downloaded {file}": {"uk": "Завантажено {file}", "it": "Scaricato {file}"},
    "Click on {site}": {"uk": "Натиснути на {site}", "it": "Clicca su {site}"},
    "Clicked on {site}": {"uk": "Натиснуто на {site}", "it": "Cliccato su {site}"},
    "Close a tab": {"uk": "Закрити вкладку", "it": "Chiudi una scheda"},
    "Closed a tab": {"uk": "Закрито вкладку", "it": "Chiusa una scheda"},
    "Do this in Chrome": {"uk": "Зробити це в Chrome", "it": "Fai questo in Chrome"},
    "Done in Chrome": {"uk": "Зроблено в Chrome", "it": "Fatto in Chrome"},
    "Looking at the tabs in Chrome": {"uk": "Дивлюся вкладки в Chrome", "it": "Guardo le schede in Chrome"},
    "Opening {x} in Chrome": {"uk": "Відкриваю {x} у Chrome", "it": "Apro {x} in Chrome"},
    "Going to {x} in Chrome": {"uk": "Переходжу на {x} у Chrome", "it": "Apro {x} in Chrome"},
    "the page before": {"uk": "попередню сторінку", "it": "la pagina precedente"},
    "the next page": {"uk": "наступну сторінку", "it": "la pagina successiva"},
    "the same page again": {"uk": "ту саму сторінку знову", "it": "di nuovo la stessa pagina"},
    "Looking at the page in Chrome": {"uk": "Дивлюся сторінку в Chrome", "it": "Guardo la pagina in Chrome"},
    "Reading the page in Chrome": {"uk": "Читаю сторінку в Chrome", "it": "Leggo la pagina in Chrome"},
    "Looking on the page for: {x}": {"uk": "Шукаю на сторінці: {x}", "it": "Cerco nella pagina: {x}"},
    "Filling in the form in Chrome": {"uk": "Заповнюю форму в Chrome", "it": "Compilo il modulo in Chrome"},
    "Taking a screenshot of the page": {"uk": "Роблю знімок сторінки", "it": "Faccio uno screenshot della pagina"},
    "Running a script on the page": {"uk": "Запускаю скрипт на сторінці", "it": "Eseguo uno script nella pagina"},
    "Closing a tab in Chrome": {"uk": "Закриваю вкладку в Chrome", "it": "Chiudo una scheda in Chrome"},
    "Reading the page's console": {"uk": "Читаю консоль сторінки", "it": "Leggo la console della pagina"},
    "Looking at the page's requests": {"uk": "Дивлюся запити сторінки", "it": "Guardo le richieste della pagina"},
    "Preparing a file for the page: {x}": {"uk": "Готую файл для сторінки: {x}", "it": "Preparo un file per la pagina: {x}"},
    "Changing the size of Chrome's window": {"uk": "Змінюю розмір вікна Chrome", "it": "Cambio la dimensione della finestra di Chrome"},
    "Clicking in Chrome": {"uk": "Натискаю в Chrome", "it": "Clicco in Chrome"},
    "Pointing at something on the page": {"uk": "Наводжу на щось на сторінці", "it": "Passo sopra qualcosa nella pagina"},
    "Typing on the page": {"uk": "Пишу на сторінці", "it": "Scrivo nella pagina"},
    "Pressing keys in Chrome": {"uk": "Натискаю клавіші в Chrome", "it": "Premo dei tasti in Chrome"},
    "Scrolling the page": {"uk": "Прокручую сторінку", "it": "Scorro la pagina"},
    "Dragging on the page": {"uk": "Перетягую на сторінці", "it": "Trascino nella pagina"},
    "Waiting for the page": {"uk": "Чекаю на сторінку", "it": "Aspetto la pagina"},
    "Working in Chrome": {"uk": "Працюю в Chrome", "it": "Lavoro in Chrome"},
    "Ask first": {"uk": "Питати спершу", "it": "Chiedi prima"},
    "Semi-automatic": {"uk": "Напівавтоматично", "it": "Semiautomatico"},
    "How much Lanterna asks first": {"uk": "Як часто Lanterna питає перед дією", "it": "Quanto chiede Lanterna prima di agire"},
    "A card before every change: nothing happens until you confirm it.": {"uk": "Картка перед кожною зміною: нічого не станеться, поки ти не підтвердиш.", "it": "Una scheda prima di ogni modifica: non succede nulla finché non confermi."},
    "Changes that can be undone (files and folders, the look and settings, installing from the catalog) happen at once. Mail, GitHub, Google Drive, removing programs and other services still ask.": {"uk": "Зміни, які можна скасувати (файли й папки, вигляд і налаштування, встановлення з каталогу), відбуваються одразу. Пошта, GitHub, Google Drive, видалення програм та інші сервіси все одно питають.", "it": "Le modifiche che si possono annullare (file e cartelle, aspetto e impostazioni, installare dal catalogo) avvengono subito. Posta, GitHub, Google Drive, rimuovere programmi e altri servizi chiedono comunque."},
    "No cards: Lanterna does the changes at once. Every change is in What Lanterna did.": {"uk": "Без карток: Lanterna робить зміни одразу. Кожна зміна є в «Що зробила Lanterna».", "it": "Nessuna scheda: Lanterna fa le modifiche subito. Ogni modifica è in Cosa ha fatto Lanterna."},
    "Never, in any mode: passwords, card details, payments, new accounts.": {"uk": "Ніколи, в жодному режимі: паролі, дані карток, оплати, нові акаунти.", "it": "Mai, in nessuna modalità: password, dati delle carte, pagamenti, nuovi account."},
})

# The window's names that Lanterna's own help quotes (1.1.11b8, selfhelp.py): word for word as in ui/app.js
_T.update({
    "Services": {"uk": "Сервіси", "it": "Servizi"},
    "Shortcuts": {"uk": "Швидкі команди", "it": "Scorciatoie"},
    "Let Lanterna work in Chrome": {"uk": "Дозволити Lanterna працювати в Chrome", "it": "Lascia che Lanterna lavori in Chrome"},
    "Looking in Lanterna's own help": {"uk": "Дивлюся довідку Lanterna", "it": "Guardo la guida di Lanterna"},
    "Open the extension's folder": {"uk": "Відкрити папку розширення", "it": "Apri la cartella dell'estensione"},
    "Connect Chrome": {"uk": "Підключити Chrome", "it": "Collega Chrome"},
    "How much Lanterna asks first in Chrome": {"uk": "Як часто Lanterna питає перед дією в Chrome", "it": "Quanto chiede Lanterna prima di agire in Chrome"},
    "Open chrome://extensions in Chrome and turn on Developer mode (top right).": {"uk": "Відкрий chrome://extensions у Chrome і ввімкни «Режим розробника» (угорі праворуч).", "it": "Apri chrome://extensions in Chrome e attiva Modalità sviluppatore (in alto a destra)."},
    "Press «Load unpacked» and choose the folder the button below opens.": {"uk": "Натисни «Завантажити розпаковане розширення» й вибери папку, яку відкриває кнопка нижче.", "it": "Premi «Carica estensione non pacchettizzata» e scegli la cartella che apre il pulsante qui sotto."},
    "Pin Lanterna on Chrome's toolbar: its button (or Alt+L) opens Lanterna next to the page.": {"uk": "Закріпи Lanterna на панелі Chrome: її кнопка (або Alt+L) відкриває Lanterna поруч зі сторінкою.", "it": "Fissa Lanterna nella barra di Chrome: il suo pulsante (o Alt+L) apre Lanterna accanto alla pagina."},
    "Leave Developer mode on: without it Chrome turns off extensions loaded from a folder, Lanterna's too.": {"uk": "Не вимикай «Режим розробника»: без нього Chrome вимикає розширення, завантажені з папки, і Lanterna теж.", "it": "Lascia attiva Modalità sviluppatore: senza, Chrome disattiva le estensioni caricate da una cartella, anche quella di Lanterna."},
})

# Local models from Hugging Face (1.1.11b11): the help quotes the window's name, the terminal lists them
_T.update({
    "More models from Hugging Face": {"uk": "Більше моделей з Hugging Face", "it": "Altri modelli da Hugging Face"},
    "fast": {"uk": "швидко", "it": "veloce"},
    "slower": {"uk": "повільніше", "it": "più lento"},
    "too big": {"uk": "завелика", "it": "troppo grande"},
    "Couldn't reach Hugging Face. Check the internet and try again.": {"uk": "Не вдалося зв'язатися з Hugging Face. Перевір інтернет і спробуй ще раз.", "it": "Impossibile raggiungere Hugging Face. Controlla internet e riprova."},
    "On Hugging Face now": {"uk": "Зараз на Hugging Face", "it": "Ora su Hugging Face"},
})

# How long the model thinks in one chat (1.1.11b11): the «Thinking» button, F5 in the terminal
_T.update({
    "Thinking": {"uk": "Роздуми", "it": "Ragionamento"},
    "How long to think": {"uk": "Скільки думати", "it": "Quanto pensare"},
    "How long to think in this chat": {"uk": "Скільки думати в цьому чаті", "it": "Quanto pensare in questa chat"},
    "Quick": {"uk": "Бліц", "it": "Lampo"},
    "Medium": {"uk": "Середнє", "it": "Medio"},
    "Long thinking": {"uk": "Довгі роздуми", "it": "Ragionamento lungo"},
    "Answers at once and briefly, without long thinking. For simple questions.": {"uk": "Відповідає одразу й коротко, без довгих роздумів. Для простих питань.", "it": "Risponde subito e in breve, senza pensare a lungo. Per le domande semplici."},
    "As usual: the model thinks as much as it needs.": {"uk": "Як зазвичай: модель думає стільки, скільки їй треба.", "it": "Come sempre: il modello pensa quanto gli serve."},
    "Thinks for a long time and checks itself. For hard tasks: math, code, plans. Slower.": {"uk": "Довго думає й перевіряє себе. Для складних задач: математика, код, плани. Повільніше.", "it": "Pensa a lungo e si controlla. Per i compiti difficili: matematica, codice, piani. Più lento."},
    "F5 changes how long Lanterna thinks in the open chat: Quick, Medium or Long thinking.": {"uk": "F5 змінює, скільки Lanterna думає у відкритому чаті: Бліц, Середнє чи Довгі роздуми.", "it": "F5 cambia quanto pensa Lanterna nella chat aperta: Lampo, Medio o Ragionamento lungo."},
})

# The Hugging Face rows in words (1.1.11b11, after the design review)
_T.update({
    "{n}B parameters": {"uk": "{n} млрд параметрів", "it": "{n} mld di parametri"},
    "updated {date}": {"uk": "оновлено {date}", "it": "aggiornato il {date}"},
    "recommended": {"uk": "рекомендовано", "it": "consigliato"},
})

# A smart home through Home Assistant (1.1.11b13)
_T.update({
    "Smart home": {"uk": "Розумний дім", "it": "Casa intelligente"},
    "Turn lights, switches, blinds and heating on and off and see their state in your own Home Assistant. Lanterna asks before every change.": {"uk": "Вмикай і вимикай світло, розетки, штори й опалення та дивись їхній стан у своєму Home Assistant. Lanterna питає перед кожною зміною.", "it": "Accendi e spegni luci, prese, tapparelle e riscaldamento e vedi il loro stato nel tuo Home Assistant. Lanterna chiede prima di ogni modifica."},
    "Google doesn't let other apps control Google Home devices. Use Home Assistant: it is free, works with most smart devices, and Lanterna connects to it.": {"uk": "Google не дає іншим застосункам керувати пристроями Google Home. Скористайся Home Assistant: він безкоштовний, працює з більшістю розумних пристроїв, і Lanterna до нього підключається.", "it": "Google non permette ad altre app di controllare i dispositivi Google Home. Usa Home Assistant: è gratuito, funziona con la maggior parte dei dispositivi smart e Lanterna si collega a lui."},
    "Tools that change something in your home always ask first. Only the ones that just look can run without asking.": {"uk": "Інструменти, що змінюють щось у твоєму домі, завжди спершу питають. Без питання можуть працювати лише ті, що тільки дивляться.", "it": "Gli strumenti che cambiano qualcosa in casa tua chiedono sempre prima. Solo quelli che guardano soltanto possono andare senza chiedere."},
    "This changes something in your home.": {"uk": "Це змінює щось у твоєму домі.", "it": "Questo cambia qualcosa in casa tua."},
    "Paste the long-lived access token you made in Home Assistant (step 3).": {"uk": "Встав довгостроковий токен доступу з Home Assistant (крок 3).", "it": "Incolla il token di accesso di lunga durata creato in Home Assistant (passo 3)."},
    "Use {name} instead.": {"uk": "Натомість скористайся {name}.", "it": "Usa invece {name}."},
    "Connect Home Assistant": {"uk": "Підключити Home Assistant", "it": "Collega Home Assistant"},
    "In Home Assistant: Settings → Devices & services → Add integration → «Model Context Protocol Server».": {"uk": "У Home Assistant: Налаштування → Пристрої та служби → Додати інтеграцію → «Model Context Protocol Server».", "it": "In Home Assistant: Impostazioni → Dispositivi e servizi → Aggiungi integrazione → «Model Context Protocol Server»."},
    "Settings → Voice assistants → Expose: tick the devices Lanterna may see and control.": {"uk": "Налаштування → Голосові асистенти → вкладка «Expose»: познач пристрої, які Lanterna може бачити й вмикати.", "it": "Impostazioni → Assistenti vocali → Esponi: spunta i dispositivi che Lanterna può vedere e controllare."},
    "Your profile → Security → Long-lived access tokens → Create token. Copy it here.": {"uk": "Твій профіль → Безпека → Довгострокові токени доступу → Створити токен. Скопіюй його сюди.", "it": "Il tuo profilo → Sicurezza → Token di accesso di lunga durata → Crea token. Copialo qui."},
    "Address of Home Assistant": {"uk": "Адреса Home Assistant", "it": "Indirizzo di Home Assistant"},
    "Token": {"uk": "Токен", "it": "Token"},
    "The token is kept in the system's secure store. Lanterna asks before every change in your home.": {"uk": "Токен зберігається в захищеному сховищі системи. Lanterna питає перед кожною зміною у твоєму домі.", "it": "Il token è conservato nell'archivio sicuro del sistema. Lanterna chiede prima di ogni modifica in casa tua."},
    "Type the address of your Home Assistant, like http://homeassistant.local:8123 or http://192.168.1.20:8123. Plain http works only inside your home network.": {"uk": "Введи адресу свого Home Assistant, наприклад http://homeassistant.local:8123 або http://192.168.1.20:8123. Звичайний http працює лише у твоїй домашній мережі.", "it": "Scrivi l'indirizzo del tuo Home Assistant, come http://homeassistant.local:8123 o http://192.168.1.20:8123. Il semplice http funziona solo nella rete di casa."},
    "Home Assistant didn't accept the token. Make a new long-lived access token and paste all of it.": {"uk": "Home Assistant не прийняв токен. Створи новий довгостроковий токен доступу й встав його повністю.", "it": "Home Assistant non ha accettato il token. Crea un nuovo token di accesso di lunga durata e incollalo tutto."},
    "Home Assistant answers, but its MCP server is off. Add the «Model Context Protocol Server» integration (step 1) and try again.": {"uk": "Home Assistant відповідає, але його MCP-сервер вимкнено. Додай інтеграцію «Model Context Protocol Server» (крок 1) і спробуй ще раз.", "it": "Home Assistant risponde, ma il suo server MCP è spento. Aggiungi l'integrazione «Model Context Protocol Server» (passo 1) e riprova."},
    "Home Assistant didn't answer at this address. Check that this computer is on the same network and the address is right.": {"uk": "Home Assistant не відповів за цією адресою. Перевір, що цей комп'ютер у тій самій мережі і що адреса правильна.", "it": "Home Assistant non ha risposto a questo indirizzo. Controlla che questo computer sia nella stessa rete e che l'indirizzo sia giusto."},
    "It changes something in your home: Lanterna asks every time.": {"uk": "Це змінює щось у твоєму домі: Lanterna питає щоразу.", "it": "Cambia qualcosa in casa tua: Lanterna chiede ogni volta."},
})

# Folders for chats in the list on the left (1.1.11b11)
_T.update({
    "Folders": {"uk": "Папки", "it": "Cartelle"},
    "New folder": {"uk": "Нова папка", "it": "Nuova cartella"},
    "Folder options": {"uk": "Дії з папкою", "it": "Opzioni della cartella"},
    "Move to folder": {"uk": "Перемістити в папку", "it": "Sposta in una cartella"},
    "Not in a folder": {"uk": "Не в папці", "it": "Fuori dalle cartelle"},
    "Create and move": {"uk": "Створити й перемістити", "it": "Crea e sposta"},
    "Rename folder": {"uk": "Перейменувати папку", "it": "Rinomina cartella"},
    "Folder name": {"uk": "Назва папки", "it": "Nome della cartella"},
    "For example: School": {"uk": "Наприклад: Навчання", "it": "Per esempio: Scuola"},
    "Create": {"uk": "Створити", "it": "Crea"},
    "Delete folder": {"uk": "Видалити папку", "it": "Elimina cartella"},
    "Delete the folder «{name}»? Its chats stay in the list.": {"uk": "Видалити папку «{name}»? Її чати залишаться в списку.", "it": "Eliminare la cartella «{name}»? Le sue chat restano nell'elenco."},
    "Drag a chat here to move it into this folder.": {"uk": "Перетягни сюди чат, щоб перемістити його в цю папку.", "it": "Trascina qui una chat per spostarla in questa cartella."},
    "Leave it empty to take the chat out of its folder.": {"uk": "Залиш порожнім, щоб забрати чат із папки.", "it": "Lascialo vuoto per togliere la chat dalla sua cartella."},
})

# English forms of the strings with a count: [one, other], the key is the other (i18n.t picks one)
_EN: dict[str, list[str]] = {
    "Sort {count} files in {place}": ["Sort {count} file in {place}", "Sort {count} files in {place}"],
    "Sorted {count} files in {place}": ["Sorted {count} file in {place}", "Sorted {count} files in {place}"],
    "Move {count} items to {to}": ["Move {count} item to {to}", "Move {count} items to {to}"],
    "Moved {count} items to {to}": ["Moved {count} item to {to}", "Moved {count} items to {to}"],
    "Move {count} items to the Recycle Bin": ["Move {count} item to the Recycle Bin", "Move {count} items to the Recycle Bin"],
    "Moved {count} items to the Recycle Bin": ["Moved {count} item to the Recycle Bin", "Moved {count} items to the Recycle Bin"],
    "Sort {count} emails into folders": ["Sort {count} email into folders", "Sort {count} emails into folders"],
    "Sorted {count} emails into folders": ["Sorted {count} email into folders", "Sorted {count} emails into folders"],
    "Push {count} files to {repo}": ["Push {count} file to {repo}", "Push {count} files to {repo}"],
    "Pushed {count} files to {repo}": ["Pushed {count} file to {repo}", "Pushed {count} files to {repo}"],
    "{n} files still downloading are left alone.": ["{n} file still downloading is left alone.", "{n} files still downloading are left alone."],
    "{n} characters": ["{n} character", "{n} characters"],
    "{n} files are back where they were.": ["{n} file is back where it was.", "{n} files are back where they were."],
    "{n} files are back from the Recycle Bin.": ["{n} file is back from the Recycle Bin.", "{n} files are back from the Recycle Bin."],
    "{n} weren't in the Recycle Bin any more (or something with that name is there again).": ["{n} wasn't in the Recycle Bin any more (or something with that name is there again).", "{n} weren't in the Recycle Bin any more (or something with that name is there again)."],
    "A week has passed: {n} new files are lying loose in Downloads. Shall I sort them into folders? Check the card below. (Turn this off in Settings → Computer.)": ["A week has passed: {n} new file is lying loose in Downloads. Shall I put it into a folder? Check the card below. (Turn this off in Settings → Computer.)", "A week has passed: {n} new files are lying loose in Downloads. Shall I sort them into folders? Check the card below. (Turn this off in Settings → Computer.)"],
    "{n} new files in Downloads: sort them?": ["{n} new file in Downloads: sort it?", "{n} new files in Downloads: sort them?"],
    "Key works, {n} models.": ["Key works, {n} model.", "Key works, {n} models."],
    "{n} models are resting after a limit; Lanterna uses the others meanwhile.": ["{n} model is resting after a limit; Lanterna uses the others meanwhile.", "{n} models are resting after a limit; Lanterna uses the others meanwhile."],
    "Ollama {v}, {n} models.": ["Ollama {v}, {n} model.", "Ollama {v}, {n} models."],
    "Your message and {n} earlier messages of this chat": ["Your message and {n} earlier message of this chat", "Your message and {n} earlier messages of this chat"],
    "What Lanterna remembers about you ({n} facts)": ["What Lanterna remembers about you ({n} fact)", "What Lanterna remembers about you ({n} facts)"],
    "{n} tools": ["{n} tool", "{n} tools"],
    "Ready · {n} tools": ["Ready · {n} tool", "Ready · {n} tools"],
    "{n} requests today": ["{n} request today", "{n} requests today"],
    "{m}: {n} requests today; the service doesn't say its limit.": ["{m}: {n} request today; the service doesn't say its limit.", "{m}: {n} requests today; the service doesn't say its limit."],
    "older than {n} days": ["older than {n} day", "older than {n} days"],
    "{n} chats": ["{n} chat", "{n} chats"],
    "{n} messages": ["{n} message", "{n} messages"],
    "{n} memory facts": ["{n} memory fact", "{n} memory facts"],
    "{n} reminders": ["{n} reminder", "{n} reminders"],
    "{n} regular tasks": ["{n} regular task", "{n} regular tasks"],
    "{n} helpers": ["{n} helper", "{n} helpers"],
    "You already have {n} helpers. Delete one first.": ["You already have {n} helper. Delete one first.", "You already have {n} helpers. Delete one first."],
    "Saved {n} files from the playlist «{title}» into a folder of their own in Downloads.": ["Saved {n} file from the playlist «{title}» into a folder of its own in Downloads.", "Saved {n} files from the playlist «{title}» into a folder of their own in Downloads."],
}

_T.update({                                   # Lanterna writes first (agent.py), 1.1.12b2
    "From Lanterna": {"uk": "Від Lanterna", "it": "Da Lanterna"},
    "While it was quiet, I kept these for you:": {"uk": "Поки були тихі години, я відклала для тебе:", "it": "Nelle ore di silenzio ho messo da parte per te:"},
    "I couldn't do what you asked for later (“{task}”): {error}": {"uk": "Не вдалося зробити заплановане на потім («{task}»): {error}", "it": "Non sono riuscita a fare ciò che avevi chiesto per dopo («{task}»): {error}"},
    "I finished the answer in «{chat}».": {"uk": "Я дописала відповідь у «{chat}».", "it": "Ho finito la risposta in «{chat}»."},
    "Once, {date} at {time}": {"uk": "Один раз, {date} о {time}", "it": "Una volta, il {date} alle {time}"},
    "Plans and deadlines": {"uk": "Плани й терміни", "it": "Piani e scadenze"},
    "Studies": {"uk": "Навчання", "it": "Studio"},
    "The computer": {"uk": "Комп'ютер", "it": "Il computer"},
    "News on what you asked about": {"uk": "Новини про те, що тебе цікавило", "it": "Novità su ciò che hai chiesto"},
    "Open": {"uk": "Відкрити", "it": "Apri"},
    "Lanterna wrote first": {"uk": "Lanterna написала сама", "it": "Lanterna ha scritto da sola"},
    "As you asked earlier": {"uk": "Як домовлялися", "it": "Come d'accordo"},
    "Lanterna will write less about this": {"uk": "Lanterna писатиме про це менше", "it": "Lanterna ne scriverà meno"},
    "Less of this": {"uk": "Менше такого", "it": "Meno di questo"},
    "Got it: no more on this topic.": {"uk": "Зрозуміла: про це більше не писатиму.", "it": "Capito: su questo non scriverò più."},
    "Got it: only important ones on this topic.": {"uk": "Зрозуміла: про це лише важливе.", "it": "Capito: su questo solo le cose importanti."},
    "I'll try again by myself at {time} and write here.": {"uk": "Я сама спробую ще раз о {time} і напишу сюди.", "it": "Riproverò da sola alle {time} e scriverò qui."},
    "Lanterna writes first": {"uk": "Lanterna пише сама", "it": "Lanterna scrive da sola"},
    "Lanterna may write to you first": {"uk": "Lanterna може писати тобі сама", "it": "Lanterna può scriverti per prima"},
    "What you asked for later, an answer it finishes after the limits come back, and once or twice a day a word if your plans, chats or mail need it. Most days it says nothing.": {"uk": "Те, що ти просиш зробити пізніше, відповідь, яку вона допише, коли повернуться ліміти, і раз чи двічі на день слово, якщо цього потребують твої плани, чати або пошта. Здебільшого вона мовчить.", "it": "Ciò che chiedi per dopo, una risposta che finisce quando tornano i limiti e, una o due volte al giorno, una parola se i tuoi piani, le chat o la posta lo richiedono. Quasi sempre tace."},
    "Look for something worth saying": {"uk": "Шукати, що варто сказати", "it": "Cercare qualcosa da dire"},
    "Twice a day (10:00 and 18:30)": {"uk": "Двічі на день (10:00 і 18:30)", "it": "Due volte al giorno (10:00 e 18:30)"},
    "Once a day (10:00)": {"uk": "Раз на день (10:00)", "it": "Una volta al giorno (10:00)"},
    "Never: only what I ask for": {"uk": "Ніколи: лише те, що я попрошу", "it": "Mai: solo ciò che chiedo"},
    "Where its messages go": {"uk": "Куди писати", "it": "Dove vanno i suoi messaggi"},
    "Into the chat they are about": {"uk": "У чат, якого це стосується", "it": "Nella chat a cui si riferiscono"},
    "All into one chat «From Lanterna»": {"uk": "Усе в один чат «Від Lanterna»", "it": "Tutti in una chat «Da Lanterna»"},
    "At most a day": {"uk": "Не більше на день", "it": "Al massimo al giorno"},
    "Quiet hours": {"uk": "Тихі години", "it": "Ore di silenzio"},
    "From": {"uk": "Від", "it": "Dalle"},
    "To": {"uk": "До", "it": "Alle"},
    "Notifications": {"uk": "Сповіщення", "it": "Notifiche"},
    "A notification for each of its own messages. Off: they wait quietly in the chat. What you asked for always comes with one.": {"uk": "Сповіщення про кожне її повідомлення. Вимкнено: вони тихо чекають у чаті. Нагадування й те, що ти доручаєш на потім, завжди приходять зі сповіщенням.", "it": "Una notifica per ogni suo messaggio. Spente: aspettano in silenzio nella chat. Ciò che hai chiesto arriva sempre con una notifica."},
    "Check now": {"uk": "Перевірити зараз", "it": "Controlla ora"},
    "One request to a model": {"uk": "Один запит до моделі", "it": "Una richiesta a un modello"},
    "Lanterna wrote to you: {text}": {"uk": "Lanterna написала: {text}", "it": "Lanterna ti ha scritto: {text}"},
    "Nothing worth saying right now.": {"uk": "Зараз нічого вартого уваги.", "it": "Per ora niente che valga la pena dire."},
    "Less of:": {"uk": "Менше про:", "it": "Meno su:"},
    "never": {"uk": "ніколи", "it": "mai"},
    "only important": {"uk": "лише важливе", "it": "solo l'importante"},
    "Bring back every topic": {"uk": "Повернути всі теми", "it": "Riporta tutti gli argomenti"},
    "added by you": {"uk": "додано вручну", "it": "aggiunto da te"},
    "from the chat": {"uk": "з розмови", "it": "dalla chat"},
    "from a chat": {"uk": "з розмови", "it": "da una chat"},
    "noticed in the chat": {"uk": "помічено в розмові", "it": "notato nella chat"},
    "noticed in a chat": {"uk": "помічено в розмові", "it": "notato in una chat"},
})

_T.update({                                   # Calendar by its private iCal link, 1.1.12b4
    "Calendar (Google, iCloud, Outlook…)": {"uk": "Календар (Google, iCloud, Outlook…)", "it": "Calendario (Google, iCloud, Outlook…)"},
    "See your events through the calendar's private iCal link. Read only: nothing is changed in the calendar.": {"uk": "Бачить твої події через приватне посилання iCal календаря. Лише читання: у календарі нічого не змінюється.", "it": "Vede i tuoi eventi tramite il link iCal privato del calendario. Solo lettura: nel calendario non cambia nulla."},
    "Calendar": {"uk": "Календар", "it": "Calendario"},
    "From your calendar": {"uk": "З твого календаря", "it": "Dal tuo calendario"},
    "All day": {"uk": "Весь день", "it": "Tutto il giorno"},
    "all day": {"uk": "весь день", "it": "tutto il giorno"},
    "Read only · {host}": {"uk": "Лише читання · {host}", "it": "Solo lettura · {host}"},
    "Disconnect the calendar? Its link is removed from this computer.": {"uk": "Відключити календар? Його посилання буде видалено з цього комп'ютера.", "it": "Scollegare il calendario? Il suo link viene tolto da questo computer."},
    "Connect calendar": {"uk": "Підключити календар", "it": "Collega il calendario"},
    "Lanterna sees your events through the calendar's private iCal link: today's ones on the morning card, and the rest when you ask. Read only: nothing in the calendar is changed. The link is kept only in the system's secure store.": {"uk": "Lanterna бачить твої події через приватне посилання iCal календаря: сьогоднішні — на ранковій картці, решту — коли спитаєш. Лише читання: у календарі нічого не змінюється. Посилання зберігається тільки в захищеному сховищі системи.", "it": "Lanterna vede i tuoi eventi tramite il link iCal privato del calendario: quelli di oggi nella scheda del mattino, gli altri quando chiedi. Solo lettura: nel calendario non cambia nulla. Il link è conservato solo nell'archivio sicuro del sistema."},
    "Calendar link (iCal)": {"uk": "Посилання на календар (iCal)", "it": "Link del calendario (iCal)"},
    "Treat this link like a password: anyone who has it can see the calendar. If it gets out, make a new one in the calendar's settings (Google: «Reset»).": {"uk": "Бережи це посилання як пароль: хто його має, той бачить календар. Якщо воно потрапило комусь, зроби нове в налаштуваннях календаря (Google: «Скинути»).", "it": "Tratta questo link come una password: chi lo ha vede il calendario. Se finisce in giro, creane uno nuovo nelle impostazioni del calendario (Google: «Reimposta»)."},
    "This doesn't look like a working calendar link. Copy the whole secret (private) iCal address: it starts with https:// or webcal://.": {"uk": "Це не схоже на робоче посилання на календар. Скопіюй усю секретну (приватну) адресу iCal: вона починається з https:// або webcal://.", "it": "Non sembra un link di calendario funzionante. Copia tutto l'indirizzo iCal segreto (privato): inizia con https:// o webcal://."},
    "Couldn't reach the calendar. Check your internet and try again.": {"uk": "Не вдалося дістатися до календаря. Перевір інтернет і спробуй ще раз.", "it": "Impossibile raggiungere il calendario. Controlla internet e riprova."},
    "This link doesn't give a calendar file. Copy the iCal (ICS) address, not the page address.": {"uk": "За цим посиланням немає файлу календаря. Скопіюй адресу iCal (ICS), а не адресу сторінки.", "it": "Questo link non dà un file di calendario. Copia l'indirizzo iCal (ICS), non quello della pagina."},
    "Calendar connected: {n} events.": {"uk": "Календар підключено: подій — {n}.", "it": "Calendario collegato: {n} eventi."},
    "Google Calendar on a computer: Settings (the gear) → on the left, under «Settings for my calendars», pick the calendar → «Integrate calendar» → copy «Secret address in iCal format».": {"uk": "Google Календар на комп'ютері: Налаштування (шестерня) → ліворуч у «Налаштуваннях моїх календарів» вибери календар → «Інтегрувати календар» → скопіюй «Секретна адреса у форматі iCal».", "it": "Google Calendar sul computer: Impostazioni (l'ingranaggio) → a sinistra, in «Impostazioni dei miei calendari», scegli il calendario → «Integra calendario» → copia «Indirizzo segreto in formato iCal»."},
    "iCloud Calendar: next to the calendar press the share icon → turn on «Public Calendar» → copy the link. Note: anyone with this link can see that calendar.": {"uk": "Календар iCloud: біля календаря натисни значок «Поширити» → увімкни «Загальнодоступний календар» → скопіюй посилання. Увага: хто має це посилання, бачить цей календар.", "it": "Calendario di iCloud: accanto al calendario premi l'icona di condivisione → attiva «Calendario pubblico» → copia il link. Nota: chiunque abbia il link vede quel calendario."},
    "Outlook on the web: Settings → Calendar → Shared calendars → «Publish a calendar» → pick the calendar and «Can view all details» → Publish → copy the ICS link.": {"uk": "Outlook у браузері: Налаштування → Календар → Спільні календарі → «Опублікувати календар» → вибери календар і «Може переглядати всі відомості» → Опублікувати → скопіюй посилання ICS.", "it": "Outlook sul web: Impostazioni → Calendario → Calendari condivisi → «Pubblica un calendario» → scegli il calendario e «Può visualizzare tutti i dettagli» → Pubblica → copia il link ICS."},
    "In your calendar's settings, look for «iCal», «ICS» or «subscribe» and copy that link. It starts with https:// or webcal://.": {"uk": "У налаштуваннях свого календаря знайди «iCal», «ICS» або «підписатися» і скопіюй те посилання. Воно починається з https:// або webcal://.", "it": "Nelle impostazioni del tuo calendario cerca «iCal», «ICS» o «iscriviti» e copia quel link. Inizia con https:// o webcal://."},
})

_T.update({                                   # code mode (coder.py), 1.1.12b5
    "Code mode": {"uk": "Режим «Код»", "it": "Modalità Codice"},
    "Code mode is off.": {"uk": "Режим «Код» вимкнено.", "it": "La modalità Codice è spenta."},
    "Undo the last code changes": {"uk": "Відкотити останні зміни коду", "it": "Annulla le ultime modifiche al codice"},
    "Code mode is on: Lanterna works as a coder in this chat's folder. Press to turn it off.": {"uk": "Режим «Код» увімкнено: Lanterna працює як програміст у папці цього чату. Натисни, щоб вимкнути.", "it": "La modalità Codice è attiva: Lanterna lavora come programmatore nella cartella di questa chat. Premi per spegnerla."},
    "Code mode: Lanterna reads, changes and runs the code in a project folder you pick, and checks its work.": {"uk": "Режим «Код»: Lanterna читає, змінює й запускає код у вибраній тобою папці проєкту і перевіряє свою роботу.", "it": "Modalità Codice: Lanterna legge, modifica ed esegue il codice nella cartella di progetto che scegli, e controlla il suo lavoro."},
    "Code mode doesn't work in a private chat.": {"uk": "Режим «Код» не працює в приватному чаті.", "it": "La modalità Codice non funziona in una chat privata."},
    "Code mode is on. Lanterna works only inside the chosen folder; pushing, publishing, deleting and anything outside it always ask.": {"uk": "Режим «Код» увімкнено. Lanterna працює лише у вибраній папці; push, публікація, видалення і все поза папкою — завжди з підтвердженням.", "it": "Modalità Codice attiva. Lanterna lavora solo nella cartella scelta; push, pubblicazione, eliminazione e tutto ciò che è fuori chiedono sempre."},
    "It sends code out of this computer (push, publishing, deploying).": {"uk": "Команда відправляє код з цього комп'ютера (push, публікація, деплой).", "it": "Manda il codice fuori da questo computer (push, pubblicazione, deploy)."},
    "It deletes files.": {"uk": "Команда видаляє файли.", "it": "Elimina dei file."},
    "It reaches outside the project's folder.": {"uk": "Команда виходить за межі папки проєкту.", "it": "Va fuori dalla cartella del progetto."},
    "It keeps running in the background (a server or a watcher).": {"uk": "Команда працюватиме у фоні (сервер чи спостерігач за файлами).", "it": "Resta in esecuzione in background (un server o un watcher)."},
    "After your OK, commands like «{p}» go on in this chat without asking.": {"uk": "Після твого «так» команди на кшталт «{p}» у цьому чаті йтимуть без питань.", "it": "Dopo il tuo OK, i comandi come «{p}» in questa chat vanno senza chiedere."},
    "What a command changes can't be undone by Lanterna.": {"uk": "Те, що змінить команда, Lanterna відкотити не зможе.", "it": "Quello che cambia un comando, Lanterna non può annullarlo."},
    "The old text is kept: «Undo changes» under the answer puts it back.": {"uk": "Старий текст збережено: «Відкотити зміни» під відповіддю поверне його.", "it": "Il vecchio testo è conservato: «Annulla le modifiche» sotto la risposta lo rimette."},
    "Created": {"uk": "Створено", "it": "Creato"},
    "Rewrote": {"uk": "Переписано", "it": "Riscritto"},
    "Changed": {"uk": "Змінено", "it": "Modificato"},
    "in the background": {"uk": "у фоні", "it": "in background"},
    "stopped": {"uk": "зупинено", "it": "fermato"},
    "exit code {n}": {"uk": "код виходу {n}", "it": "codice di uscita {n}"},
    "Stopped: {c}": {"uk": "Зупинено: {c}", "it": "Fermato: {c}"},
    "Undo changes": {"uk": "Відкотити зміни", "it": "Annulla le modifiche"},
    "{n} files changed in this answer": {"uk": "файлів змінено в цій відповіді: {n}", "it": "file modificati in questa risposta: {n}"},
    "Nothing to undo here: these changes were already undone.": {"uk": "Тут нічого відкочувати: ці зміни вже відкочено.", "it": "Niente da annullare qui: queste modifiche sono già state annullate."},
    "Put these files back as they were before this answer?\n{files}\nWhat its commands changed stays.": {"uk": "Повернути ці файли такими, як були до цієї відповіді?\n{files}\nТе, що змінили її команди, залишиться.", "it": "Rimettere questi file com'erano prima di questa risposta?\n{files}\nCiò che hanno cambiato i suoi comandi resta."},
    "Undone: {n} files are back as they were.": {"uk": "Відкочено: файлів повернуто — {n}.", "it": "Annullato: {n} file sono tornati com'erano."},
    "Undone: {n} files are back as they were ({files}).": {"uk": "Відкочено: файлів повернуто — {n} ({files}).", "it": "Annullato: {n} file sono tornati com'erano ({files})."},
    "Run the command «{name}»": {"uk": "Виконати команду «{name}»", "it": "Eseguire il comando «{name}»"},
    "Ran the command «{name}»": {"uk": "Виконано команду «{name}»", "it": "Eseguito il comando «{name}»"},
    "Change {path}": {"uk": "Змінити {path}", "it": "Modificare {path}"},
    "Changed {path}": {"uk": "Змінено {path}", "it": "Modificato {path}"},
    "The «Code» button under the message box turns a chat into a coder: Lanterna reads, changes and runs the code of a project in the chat's folder, then checks its work with the tests or the build.": {"uk": "Кнопка «Код» під полем повідомлення перетворює чат на програміста: Lanterna читає, змінює й запускає код проєкту в папці чату, а потім перевіряє свою роботу тестами чи збиранням.", "it": "Il pulsante «Codice» sotto la casella dei messaggi trasforma una chat in un programmatore: Lanterna legge, modifica ed esegue il codice di un progetto nella cartella della chat, poi controlla il lavoro con i test o la build."},
    "How much the coder asks first": {"uk": "Наскільки програміст питає спершу", "it": "Quanto chiede prima il programmatore"},
    "A card before every command and every change of a file.": {"uk": "Картка перед кожною командою і кожною зміною файлу.", "it": "Una scheda prima di ogni comando e di ogni modifica a un file."},
    "Files change at once (Undo puts them back). A command asks once; after your OK the same kind of command goes on by itself in that chat.": {"uk": "Файли змінюються одразу («Відкотити» поверне їх). Команда питає один раз; після твого «так» такі самі команди в цьому чаті йдуть самі.", "it": "I file cambiano subito (Annulla li rimette). Un comando chiede una volta; dopo il tuo OK lo stesso tipo di comando va da solo in quella chat."},
    "Commands and changes go on by themselves; only what always asks shows a card.": {"uk": "Команди й зміни йдуть самі; картка — лише для того, що питає завжди.", "it": "Comandi e modifiche vanno da soli; solo ciò che chiede sempre mostra una scheda."},
    "Always ask, in any mode: pushing, publishing or deploying code, deleting files, anything outside the project's folder.": {"uk": "Завжди питають, у будь-якому режимі: push, публікація чи деплой коду, видалення файлів, усе поза папкою проєкту.", "it": "Chiedono sempre, in ogni modalità: push, pubblicazione o deploy del codice, eliminazione di file, tutto ciò che è fuori dalla cartella del progetto."},
})

_T.update({                                   # updates: test versions on request, 1.1.12b9
    "Get test versions": {"uk": "Отримувати тестові версії", "it": "Ricevi le versioni di prova"},
    "Test versions come before a release, to try new things early. They can have bugs. Your chats, settings and keys stay as they are.": {"uk": "Тестові версії виходять перед релізом, щоб раніше спробувати нове. У них можуть бути помилки. Чати, налаштування й ключі лишаються як є.", "it": "Le versioni di prova escono prima di una release, per provare prima le novità. Possono avere dei bug. Chat, impostazioni e chiavi restano come sono."},
})

_T.update({                                   # the phone: Lanterna through your own Telegram bot, 1.1.12b11
    "Lanterna on your computer is connected. Write here as in the app: the answers come back here, and a card comes with Confirm and Cancel buttons. It works while the computer is on and Lanterna is running. /new starts a new chat.": {"uk": "Lanterna на твоєму комп'ютері підключена. Пиши сюди, як у застосунку: відповіді приходять сюди, а картка приходить із кнопками «Підтвердити» і «Скасувати». Працює, поки комп'ютер увімкнений і Lanterna запущена. /new починає новий чат.", "it": "Lanterna sul tuo computer è collegata. Scrivi qui come nell'app: le risposte arrivano qui, e una scheda arriva con i pulsanti Conferma e Annulla. Funziona finché il computer è acceso e Lanterna è aperta. /new inizia una nuova chat."},
    "Lanterna was off when you wrote this ({time}). Send it again if it still matters.": {"uk": "Lanterna була вимкнена, коли ти це написав ({time}). Надішли ще раз, якщо це ще актуально.", "it": "Lanterna era spenta quando l'hai scritto ({time}). Mandalo di nuovo se serve ancora."},
    "A new chat. Write what you need.": {"uk": "Новий чат. Напиши, що потрібно.", "it": "Una nuova chat. Scrivi cosa ti serve."},
    "Lanterna takes only text from the phone for now.": {"uk": "Поки що Lanterna приймає з телефона лише текст.", "it": "Per ora Lanterna accetta dal telefono solo testo."},
    "Lanterna couldn't take it: {error}": {"uk": "Lanterna не змогла це прийняти: {error}", "it": "Lanterna non ha potuto accettarlo: {error}"},
    "Lanterna couldn't answer: {error}": {"uk": "Lanterna не змогла відповісти: {error}", "it": "Lanterna non è riuscita a rispondere: {error}"},
    "Working on it": {"uk": "Виконується", "it": "Ci sto lavorando"},
    "This card is no longer waiting.": {"uk": "Ця картка вже не чекає.", "it": "Questa scheda non è più in attesa."},
    "It didn't work: {why}": {"uk": "Не вийшло: {why}", "it": "Non ha funzionato: {why}"},
    "Send the code that Lanterna shows on your computer (Connectors → Telegram).": {"uk": "Надішли код, який Lanterna показує на твоєму комп'ютері (Конектори → Telegram).", "it": "Manda il codice che Lanterna mostra sul tuo computer (Connettori → Telegram)."},
    "Your phone · {who}": {"uk": "Твій телефон · {who}", "it": "Il tuo telefono · {who}"},
    "Waiting for your phone": {"uk": "Чекає на твій телефон", "it": "In attesa del tuo telefono"},
    "Lanterna on your phone": {"uk": "Lanterna на телефоні", "it": "Lanterna sul telefono"},
    "Bot connected": {"uk": "Бота підключено", "it": "Bot collegato"},
    "Phone paired": {"uk": "Телефон під'єднано", "it": "Telefono associato"},
    "Phone disconnected": {"uk": "Телефон від'єднано", "it": "Telefono scollegato"},
    "Bot removed": {"uk": "Бота прибрано", "it": "Bot rimosso"},
    "From the phone": {"uk": "З телефона", "it": "Dal telefono"},
    "Card sent to the phone": {"uk": "Картку надіслано на телефон", "it": "Scheda inviata al telefono"},
    "Confirmed on the phone": {"uk": "Підтверджено з телефона", "it": "Confermato dal telefono"},
    "Cancelled on the phone": {"uk": "Скасовано з телефона", "it": "Annullato dal telefono"},
    "The Automatic mode is on (Settings → Computer or Code): it shows no cards, so whoever writes from your Telegram can do anything Lanterna can on this computer.": {"uk": "Увімкнено режим «Автоматично» (Налаштування → Комп'ютер або Код): він не показує карток, тож хто пише з твого Telegram, може робити на цьому комп'ютері все, що може Lanterna.", "it": "È attiva la modalità Automatica (Impostazioni → Computer o Codice): non mostra schede, quindi chi scrive dal tuo Telegram può fare su questo computer tutto ciò che può Lanterna."},
    "Write to Lanterna from your phone through your own Telegram bot: the answers come back there, and cards come as Confirm and Cancel buttons. It works while this computer is on and Lanterna is running. The text goes through Telegram's servers.": {"uk": "Пиши Lanterna з телефона через власного Telegram-бота: відповіді приходять туди, а картки — кнопками «Підтвердити» і «Скасувати». Працює, поки цей комп'ютер увімкнений і Lanterna запущена. Текст іде через сервери Telegram.", "it": "Scrivi a Lanterna dal telefono tramite il tuo bot Telegram: le risposte arrivano lì, e le schede come pulsanti Conferma e Annulla. Funziona finché questo computer è acceso e Lanterna è aperta. Il testo passa dai server di Telegram."},
    "In Telegram, open @BotFather and send /newbot. Give it any name; it answers with a token.": {"uk": "У Telegram відкрий @BotFather і надішли /newbot. Дай боту будь-яке ім'я; у відповідь прийде токен.", "it": "In Telegram apri @BotFather e manda /newbot. Dagli un nome qualsiasi; risponde con un token."},
    "Paste the token here. It is kept only in the system's secure store.": {"uk": "Встав токен сюди. Він зберігається лише в захищеному сховищі системи.", "it": "Incolla qui il token. Resta solo nell'archivio sicuro del sistema."},
    "Bot token": {"uk": "Токен бота", "it": "Token del bot"},
    "Telegram doesn't know this token. Copy the whole token from @BotFather.": {"uk": "Telegram не знає цього токена. Скопіюй весь токен від @BotFather.", "it": "Telegram non conosce questo token. Copia tutto il token da @BotFather."},
    "Telegram can't be reached now. Check the internet and try again.": {"uk": "Telegram зараз недоступний. Перевір інтернет і спробуй ще раз.", "it": "Telegram ora non è raggiungibile. Controlla internet e riprova."},
    "Another program is using this bot. Make a new bot for Lanterna.": {"uk": "Цього бота вже використовує інша програма. Зроби для Lanterna нового бота.", "it": "Un altro programma usa questo bot. Crea un nuovo bot per Lanterna."},
    "On your phone, open @{bot} in Telegram, press Start and send this code. It works for 15 minutes.": {"uk": "На телефоні відкрий @{bot} у Telegram, натисни «Start» і надішли цей код. Він діє 15 хвилин.", "it": "Sul telefono apri @{bot} in Telegram, premi Avvia e manda questo codice. Vale 15 minuti."},
    "Or open this link on the phone:": {"uk": "Або відкрий це посилання на телефоні:", "it": "Oppure apri questo link sul telefono:"},
    "Connected: {who}": {"uk": "Підключено: {who}", "it": "Collegato: {who}"},
    "since {when}": {"uk": "з {when}", "it": "dal {when}"},
    "Telegram doesn't know this token any more. Remove the bot and connect a new one.": {"uk": "Telegram більше не знає цього токена. Прибери бота й підключи нового.", "it": "Telegram non conosce più questo token. Rimuovi il bot e collegane uno nuovo."},
    "Telegram can't be reached now. Lanterna keeps trying.": {"uk": "Telegram зараз недоступний. Lanterna пробує далі.", "it": "Telegram ora non è raggiungibile. Lanterna continua a provare."},
    "Reminders and Lanterna's own messages to the phone too": {"uk": "Нагадування і власні повідомлення Lanterna — теж на телефон", "it": "Promemoria e messaggi di Lanterna anche sul telefono"},
    "What came from the phone": {"uk": "Що прийшло з телефона", "it": "Cosa è arrivato dal telefono"},
    "Disconnect the phone": {"uk": "Від'єднати телефон", "it": "Scollega il telefono"},
    "Remove the bot": {"uk": "Прибрати бота", "it": "Rimuovi il bot"},
    "Remove the bot? Its token is removed from this computer and the phone is no longer heard.": {"uk": "Прибрати бота? Його токен зникне з цього комп'ютера, і телефон більше не буде чути.", "it": "Rimuovere il bot? Il suo token viene tolto da questo computer e il telefono non viene più ascoltato."},
})

# Round 177 (1.1.12b12): notices on the phone through ntfy.
_T.update({
    "Notices on the phone (ntfy)": {"uk": "Сповіщення на телефон (ntfy)", "it": "Notifiche sul telefono (ntfy)"},
    "On · {server}": {"uk": "Увімкнено · {server}", "it": "Attivo · {server}"},
    "Reminders, the morning card and Lanterna's own messages as notices on your phone, through ntfy, a free app for notices. Only notices: you can't answer them (for a chat, use Telegram). The text goes through the ntfy server.": {"uk": "Нагадування, ранкова картка і власні повідомлення Lanterna як сповіщення на телефоні, через ntfy, безкоштовний застосунок для сповіщень. Лише сповіщення: відповісти на них не можна (для чату є Telegram). Текст іде через сервер ntfy.", "it": "Promemoria, la scheda del mattino e i messaggi di Lanterna come notifiche sul telefono, tramite ntfy, un'app gratuita per le notifiche. Solo notifiche: non puoi rispondere (per una chat usa Telegram). Il testo passa dal server ntfy."},
    "Install ntfy on the phone:": {"uk": "Встанови ntfy на телефон:", "it": "Installa ntfy sul telefono:"},
    "Press Turn on here: Lanterna makes a secret topic only you know.": {"uk": "Натисни тут «Увімкнути»: Lanterna створить секретну тему, яку знаєш лише ти.", "it": "Premi Attiva qui: Lanterna crea un argomento segreto che conosci solo tu."},
    "In ntfy, press + and subscribe to that topic.": {"uk": "У ntfy натисни + і підпишися на цю тему.", "it": "In ntfy premi + e iscriviti a quell'argomento."},
    "Your own ntfy server": {"uk": "Свій сервер ntfy", "it": "Il tuo server ntfy"},
    "Server": {"uk": "Сервер", "it": "Server"},
    "In ntfy on the phone, press +, paste this topic and press Subscribe. Server: {server}.": {"uk": "У ntfy на телефоні натисни +, встав цю тему й натисни Subscribe. Сервер: {server}.", "it": "In ntfy sul telefono premi +, incolla questo argomento e premi Subscribe. Server: {server}."},
    "Keep the topic like a password: whoever knows it can read the notices.": {"uk": "Бережи тему як пароль: хто її знає, той може читати сповіщення.", "it": "Custodisci l'argomento come una password: chi lo conosce può leggere le notifiche."},
    "Show the text in the notice": {"uk": "Показувати текст у сповіщенні", "it": "Mostra il testo nella notifica"},
    "Off: the notice only says that something came; the text stays on the computer.": {"uk": "Вимкнено: сповіщення лише каже, що щось прийшло; текст лишається на комп'ютері.", "it": "Disattivo: la notifica dice solo che è arrivato qualcosa; il testo resta sul computer."},
    "Turn off notices": {"uk": "Вимкнути сповіщення", "it": "Disattiva le notifiche"},
    "Send a test": {"uk": "Надіслати пробне", "it": "Invia una prova"},
    "Sent. It should be on the phone in a moment.": {"uk": "Надіслано. За мить має з'явитися на телефоні.", "it": "Inviata. Tra un momento dovrebbe arrivare sul telefono."},
    "Turn off notices through ntfy? The topic is removed from this computer.": {"uk": "Вимкнути сповіщення через ntfy? Тему буде прибрано з цього комп'ютера.", "it": "Disattivare le notifiche tramite ntfy? L'argomento viene tolto da questo computer."},
    "Notices from Lanterna will come here.": {"uk": "Сюди приходитимуть сповіщення від Lanterna.", "it": "Qui arriveranno le notifiche di Lanterna."},
    "Lanterna has something for you. Open it on the computer.": {"uk": "Lanterna має щось для тебе. Відкрий на комп'ютері.", "it": "Lanterna ha qualcosa per te. Aprila sul computer."},
    "The server address must start with https:// and have no spaces.": {"uk": "Адреса сервера має починатися з https:// і не мати пробілів.", "it": "L'indirizzo del server deve iniziare con https:// e non avere spazi."},
    "The ntfy server can't be reached now. Check the internet and try again.": {"uk": "Сервер ntfy зараз недоступний. Перевір інтернет і спробуй ще раз.", "it": "Il server ntfy ora non risponde. Controlla internet e riprova."},
    "The ntfy server says too many notices for now. Later ones will go through.": {"uk": "Сервер ntfy каже, що поки забагато сповіщень. Наступні пройдуть.", "it": "Il server ntfy dice che per ora ci sono troppe notifiche. Le prossime passeranno."},
    "ntfy notices on": {"uk": "Сповіщення ntfy увімкнено", "it": "Notifiche ntfy attive"},
    "ntfy notices off": {"uk": "Сповіщення ntfy вимкнено", "it": "Notifiche ntfy disattivate"},
})

# Round 178 (1.1.12b13): the Lanterna app on the phone, through a Cloudflare tunnel.
_T.update({
    "Lanterna app on the phone": {"uk": "Застосунок Lanterna на телефоні", "it": "App Lanterna sul telefono"},
    "On · phones: {n}": {"uk": "Увімкнено · телефонів: {n}", "it": "Attiva · telefoni: {n}"},
    "Chat with Lanterna from an app on your phone's home screen (iPhone or Android), with cards as on the computer. The phone reaches this computer through a free Cloudflare tunnel: cloudflared, a small program from Cloudflare, no account needed. The text goes through Cloudflare. It works while this computer is on and Lanterna is running.": {"uk": "Пиши Lanterna із застосунку на головному екрані телефона (iPhone чи Android), з картками, як на комп'ютері. Телефон дістається до цього комп'ютера через безкоштовний тунель Cloudflare: cloudflared, невелика програма від Cloudflare, без облікового запису. Текст іде через Cloudflare. Працює, поки комп'ютер увімкнений і Lanterna запущена.", "it": "Scrivi a Lanterna da un'app nella schermata Home del telefono (iPhone o Android), con le schede come sul computer. Il telefono raggiunge questo computer tramite un tunnel Cloudflare gratuito: cloudflared, un piccolo programma di Cloudflare, senza account. Il testo passa da Cloudflare. Funziona finché il computer è acceso e Lanterna è in esecuzione."},
    "First install cloudflared.": {"uk": "Спершу встанови cloudflared.", "it": "Prima installa cloudflared."},
    "Cloudflare's page": {"uk": "Сторінка Cloudflare", "it": "Pagina di Cloudflare"},
    "Install cloudflared": {"uk": "Встановити cloudflared", "it": "Installa cloudflared"},
    "Install cloudflared from Cloudflare's page first.": {"uk": "Спершу встанови cloudflared зі сторінки Cloudflare.", "it": "Prima installa cloudflared dalla pagina di Cloudflare."},
    "The Automatic mode is on (Settings → Computer or Code): it shows no cards, so whoever has a paired phone can do anything Lanterna can on this computer.": {"uk": "Увімкнено автоматичний режим (Налаштування → Комп'ютер або Код): карток немає, тож хто має під'єднаний телефон, може робити на цьому комп'ютері все, що вміє Lanterna.", "it": "È attiva la modalità automatica (Impostazioni → Computer o Codice): non mostra schede, quindi chi ha un telefono abbinato può fare su questo computer tutto ciò che può Lanterna."},
    "On the phone, open this address in Safari or Chrome:": {"uk": "На телефоні відкрий цю адресу в Safari чи Chrome:", "it": "Sul telefono apri questo indirizzo in Safari o Chrome:"},
    "Send it to my phone": {"uk": "Надіслати на телефон", "it": "Invialo al telefono"},
    "Type this code there. It works for 15 minutes.": {"uk": "Введи там цей код. Він діє 15 хвилин.", "it": "Digita lì questo codice. Vale 15 minuti."},
    "To pair another phone, make a new code.": {"uk": "Щоб під'єднати ще один телефон, створи новий код.", "it": "Per abbinare un altro telefono, crea un nuovo codice."},
    "The address changes each time Lanterna starts; a paired phone finds the new one by itself.": {"uk": "Адреса змінюється щоразу, як Lanterna запускається; під'єднаний телефон сам знаходить нову.", "it": "L'indirizzo cambia a ogni avvio di Lanterna; un telefono abbinato trova da solo quello nuovo."},
    "The tunnel didn't start: {error}": {"uk": "Тунель не запустився: {error}", "it": "Il tunnel non è partito: {error}"},
    "Starting the tunnel…": {"uk": "Запускаю тунель…", "it": "Avvio del tunnel…"},
    "Paired phones": {"uk": "Під'єднані телефони", "it": "Telefoni abbinati"},
    "Turn off the app": {"uk": "Вимкнути застосунок", "it": "Disattiva l'app"},
    "New code": {"uk": "Новий код", "it": "Nuovo codice"},
    "Turn off the phone app? The tunnel closes and the phones can't reach Lanterna until you turn it on again.": {"uk": "Вимкнути застосунок на телефоні? Тунель закриється, і телефони не дістануться до Lanterna, доки не ввімкнеш знову.", "it": "Disattivare l'app sul telefono? Il tunnel si chiude e i telefoni non raggiungono Lanterna finché non la riattivi."},
    "Remove this phone? It can't reach Lanterna any more until it pairs again.": {"uk": "Прибрати цей телефон? Він більше не дістанеться до Lanterna, доки не під'єднається знову.", "it": "Rimuovere questo telefono? Non raggiungerà più Lanterna finché non viene abbinato di nuovo."},
    "Phone app on": {"uk": "Застосунок на телефоні ввімкнено", "it": "App sul telefono attivata"},
    "Phone app off": {"uk": "Застосунок на телефоні вимкнено", "it": "App sul telefono disattivata"},
    "Phone app paired": {"uk": "Телефон під'єднано до застосунку", "it": "Telefono abbinato all'app"},
    "Phone removed from the app": {"uk": "Телефон прибрано із застосунку", "it": "Telefono rimosso dall'app"},
    "Type the code from your computer": {"uk": "Введи код зі свого комп'ютера", "it": "Digita il codice dal tuo computer"},
    "Lanterna on the computer: Connectors → Lanterna app on the phone → Turn on.": {"uk": "Lanterna на комп'ютері: Конектори → Застосунок Lanterna на телефоні → Увімкнути.", "it": "Lanterna sul computer: Connettori → App Lanterna sul telefono → Attiva."},
    "Pair": {"uk": "Під'єднати", "it": "Abbina"},
    "Wrong code. Check it on the computer and try again.": {"uk": "Неправильний код. Перевір його на комп'ютері й спробуй ще раз.", "it": "Codice sbagliato. Controllalo sul computer e riprova."},
    "The code has expired. Make a new one on the computer.": {"uk": "Код уже не діє. Створи новий на комп'ютері.", "it": "Il codice è scaduto. Creane uno nuovo sul computer."},
    "Looking for your computer…": {"uk": "Шукаю твій комп'ютер…", "it": "Cerco il tuo computer…"},
    "Can't find your computer. Is it on, with Lanterna running and the phone app turned on?": {"uk": "Не можу знайти твій комп'ютер. Він увімкнений, Lanterna запущена, а застосунок на телефоні ввімкнено?", "it": "Non trovo il tuo computer. È acceso, con Lanterna in esecuzione e l'app sul telefono attiva?"},
    "Try again": {"uk": "Спробувати ще раз", "it": "Riprova"},
    "Message Lanterna": {"uk": "Напиши Lanterna", "it": "Scrivi a Lanterna"},
    "Send": {"uk": "Надіслати", "it": "Invia"},
    "Lanterna is thinking…": {"uk": "Lanterna думає…", "it": "Lanterna sta pensando…"},
    "No chats yet.": {"uk": "Розмов ще немає.", "it": "Ancora nessuna chat."},
    "This phone was removed on the computer. Pair it again with a new code.": {"uk": "Цей телефон прибрали на комп'ютері. Під'єднай його знову з новим кодом.", "it": "Questo telefono è stato rimosso sul computer. Abbinalo di nuovo con un nuovo codice."},
    "Unpair this phone": {"uk": "Від'єднати цей телефон", "it": "Scollega questo telefono"},
    "Add it to the home screen: in Safari, Share → Add to Home Screen; in Chrome, ⋮ → Add to Home screen.": {"uk": "Додай на головний екран: у Safari — Поділитися → На початковий екран; у Chrome — ⋮ → Додати на головний екран.", "it": "Aggiungila alla schermata Home: in Safari, Condividi → Aggiungi alla schermata Home; in Chrome, ⋮ → Aggiungi a schermata Home."},
    "The phone app works while the computer is on and Lanterna is running.": {"uk": "Застосунок працює, поки комп'ютер увімкнений і Lanterna запущена.", "it": "L'app funziona finché il computer è acceso e Lanterna è in esecuzione."},
    "Too many wrong codes. Make a new one on the computer.": {"uk": "Забагато неправильних кодів. Створи новий на комп'ютері.", "it": "Troppi codici sbagliati. Creane uno nuovo sul computer."},
})

# Round 179 (1.1.12b14): the phone app's files on a fixed page.
_T.update({
    "If that page doesn't open, use this computer's own address (it changes each time Lanterna starts):": {"uk": "Якщо ця сторінка не відкривається, відкрий власну адресу цього комп'ютера (вона змінюється з кожним запуском Lanterna):", "it": "Se quella pagina non si apre, usa l'indirizzo di questo computer (cambia a ogni avvio di Lanterna):"},
})

# Round 180 (1.1.12b15): a QR code to pair the phone.
_T.update({
    "Scan this code with the phone's camera: the phone pairs by itself. Or do it by hand:": {"uk": "Відскануй цей код камерою телефона: телефон під'єднається сам. Або вручну:", "it": "Inquadra questo codice con la fotocamera del telefono: il telefono si abbina da solo. Oppure a mano:"},
})

# Round 182 (1.1.12b18): the chat's memory (notes and files the model keeps), the new phone app.
_T.update({
    "Chat memory": {"uk": "Пам'ять розмови", "it": "Memoria della chat"},
    "Notes": {"uk": "Нотатки", "it": "Note"},
    "New file": {"uk": "Новий файл", "it": "Nuovo file"},
    "File name": {"uk": "Назва файлу", "it": "Nome del file"},
    "No files yet.": {"uk": "Файлів ще немає.", "it": "Ancora nessun file."},
    "Add from the phone": {"uk": "Додати з телефона", "it": "Aggiungi dal telefono"},
    "Add a file": {"uk": "Додати файл", "it": "Aggiungi un file"},
    "Answer again": {"uk": "Відповісти ще раз", "it": "Rispondi di nuovo"},
    "Attach a file": {"uk": "Прикріпити файл", "it": "Allega un file"},
    "A file with this name is already here.": {"uk": "Файл із такою назвою вже є.", "it": "C'è già un file con questo nome."},
    "Couldn't save. Try again.": {"uk": "Не вдалося зберегти. Спробуй ще раз.", "it": "Non sono riuscita a salvare. Riprova."},
    "Delete this file?": {"uk": "Видалити цей файл?", "it": "Eliminare questo file?"},
    "It will be deleted on the computer too.": {"uk": "Вона видалиться і на комп'ютері.", "it": "Verrà eliminata anche sul computer."},
    "It's too long: up to {n} characters.": {"uk": "Задовго: щонайбільше {n} символів.", "it": "È troppo lungo: al massimo {n} caratteri."},
    "There can be up to {n} files here.": {"uk": "Тут може бути щонайбільше {n} файлів.", "it": "Qui possono esserci al massimo {n} file."},
    "Only text files, documents and PDFs can be kept here.": {"uk": "Тут можна тримати лише текстові файли, документи й PDF.", "it": "Qui si possono tenere solo file di testo, documenti e PDF."},
    "The file is too big (up to 8 MB).": {"uk": "Файл завеликий (до 8 МБ).", "it": "Il file è troppo grande (fino a 8 MB)."},
    "This chat is gone.": {"uk": "Цієї розмови вже немає.", "it": "Questa chat non c'è più."},
    "Write the first message first.": {"uk": "Спершу напиши перше повідомлення.", "it": "Prima scrivi il primo messaggio."},
    "Yesterday": {"uk": "Вчора", "it": "Ieri"},
    "Lanterna keeps here what this chat must not forget: where you are, goals, decisions. It sees this with every message, and you can change it.": {"uk": "Тут Lanterna тримає те, що ця розмова не має забути: де ти зараз, цілі, рішення. Вона бачить це з кожним повідомленням, а ти можеш це змінити.", "it": "Qui Lanterna tiene ciò che questa chat non deve dimenticare: a che punto sei, obiettivi, decisioni. Lo vede a ogni messaggio, e tu puoi cambiarlo."},
    "Records Lanterna sees with every message, like a training diary or a plan.": {"uk": "Записи, які Lanterna бачить з кожним повідомленням: наприклад, щоденник тренувань чи план.", "it": "Testi che Lanterna vede a ogni messaggio, come un diario di allenamento o un piano."},
    "Rename": {"uk": "Перейменувати"},
    "Lanterna writes here by itself as you talk; you can change it too.": {"uk": "Lanterna сама пише сюди, поки ви розмовляєте; ти теж можеш це змінювати.", "it": "Lanterna scrive qui da sola mentre parlate; puoi cambiarlo anche tu."},
})


# Round 183 (1.1.12b19): reliability: the phone's connection and its errors in the user's words.
_T.update({
    "No connection. Check your internet.": {"uk": "Немає з'єднання. Перевір інтернет.", "it": "Nessuna connessione. Controlla internet."},
    "Something went wrong: {e}": {"uk": "Щось пішло не так: {e}", "it": "Qualcosa è andato storto: {e}"},
    "Add a key in Settings to start.": {"uk": "Додай ключ у Налаштуваннях, щоб почати.", "it": "Aggiungi una chiave nelle Impostazioni per iniziare."},
    "The model stopped answering. Retry uses another one.": {"uk": "Модель перестала відповідати. «Ще раз» спробує іншу.", "it": "Il modello ha smesso di rispondere. «Riprova» ne usa un altro."},
    "Reconnecting…": {"uk": "Знову зʼєднуюсь…", "it": "Mi riconnetto…"},
    "Connection lost. The answer goes on on the computer: open the chat again in a moment.": {"uk": "Зʼєднання зникло. Відповідь далі пишеться на компʼютері: відкрий чат ще раз за хвилинку.", "it": "Connessione persa. La risposta continua sul computer: riapri la chat tra un momento."},
    "Lanterna is still answering in this chat.": {"uk": "Lanterna ще відповідає в цьому чаті.", "it": "Lanterna sta ancora rispondendo in questa chat."},
    "The chat changed on the computer. Here it is as it is now.": {"uk": "Чат змінився на компʼютері. Ось який він зараз.", "it": "La chat è cambiata sul computer. Eccola com'è ora."},
    "Something went wrong on the computer. Try again.": {"uk": "Щось пішло не так на компʼютері. Спробуй ще раз.", "it": "Qualcosa è andato storto sul computer. Riprova."},
    "The answer stopped here.": {"uk": "Відповідь обірвалась тут.", "it": "La risposta si è interrotta qui."},
})


# Round 184 (1.1.12b20): model calls: errors in plain words in the window, the terminal and the phone.
_T.update({
    "The service didn't take this request (the chat may be too long). Press Retry, or start a new chat.": {"uk": "Сервіс не прийняв цей запит (можливо, чат задовгий). Натисни «Ще раз» або почни новий чат.", "it": "Il servizio non ha accettato questa richiesta (forse la chat è troppo lunga). Premi «Riprova» o inizia una nuova chat."},
    "Something went wrong. Press Retry; if it happens again, send a bug report.": {"uk": "Щось пішло не так. Натисни «Ще раз»; якщо повториться, надішли звіт про помилку.", "it": "Qualcosa è andato storto. Premi «Riprova»; se succede ancora, invia una segnalazione."},
})


# Round 185 (1.1.12b21): data safety: a full or busy Google Drive keeps the account.
_T.update({
    "Your Google Drive is full, so Lanterna can't save its copy there. Free some space in Drive: Lanterna tries again by itself.": {"uk": "Твій Google Drive заповнений, тож Lanterna не може зберегти там свою копію. Звільни трохи місця на Drive: Lanterna спробує знову сама.", "it": "Il tuo Google Drive è pieno, quindi Lanterna non può salvarci la sua copia. Libera un po' di spazio su Drive: Lanterna riprova da sola."},
    "Google Drive asked to wait a little. Lanterna tries again by itself in a few minutes.": {"uk": "Google Drive попросив трохи зачекати. Lanterna спробує знову сама за кілька хвилин.", "it": "Google Drive ha chiesto di aspettare un po'. Lanterna riprova da sola tra qualche minuto."},
    "Lanterna's chats file was damaged, so it started a new one. The old file is kept as {name} in its data folder. To get your chats back, restore a backup (Settings → Chats → Backups).": {"uk": "Файл чатів Lanterna був пошкоджений, тому вона почала новий. Старий файл збережено як {name} у її папці даних. Щоб повернути чати, віднови резервну копію (Налаштування → Розмови → Резервні копії).", "it": "Il file delle chat di Lanterna era danneggiato, quindi ne ha iniziato uno nuovo. Il vecchio file è conservato come {name} nella sua cartella dati. Per riavere le chat, ripristina un backup (Impostazioni → Chat → Backup)."},
})

# 1.1.12b23 (round 187): monthly backups, files going out from the phone
_T.update({
    "Also kept: one backup a month for the last {m} months.": {"uk": "Також зберігається по одній копії за кожен з останніх {m} місяців.", "it": "Si tiene anche un backup al mese per gli ultimi {m} mesi."},
    "Sending files… {p}%": {"uk": "Надсилаю файли… {p}%", "it": "Invio dei file… {p}%"},
    "Not sent.": {"uk": "Не надіслано.", "it": "Non inviato."},
})

# 1.1.12b25 (round 189): an answer cut off half-way is written again by another model
_T.update({
    "The model stopped in the middle of the answer (its service was busy): another model writes it again": {"uk": "Модель зупинилась посеред відповіді (її сервіс був перевантажений): інша модель пише відповідь заново", "it": "Il modello si è fermato a metà risposta (il suo servizio era sovraccarico): un altro modello la riscrive"},
})

# 1.1.12b27 (round 190): a look at a file before it is sent (the phone app's words; the window has its own)
_T.update({
    "Look at it before sending": {"uk": "Переглянути перед надсиланням", "it": "Guardalo prima di inviare"},
    "changed": {"uk": "змінено", "it": "modificato"},
    "There is no preview for this kind of file.": {"uk": "Для такого файлу перегляду немає.", "it": "Per questo tipo di file non c'è anteprima."},
})

# 1.1.12b27 (round 190): the chats file and backups in Check Lanterna
_T.update({
    "Chats file": {"uk": "Файл розмов", "it": "File delle chat"},
    "Whole.": {"uk": "Цілий.", "it": "Integro."},
    "Damaged ({error}). Make a backup now, then report a bug.": {"uk": "Пошкоджений ({error}). Зроби резервну копію зараз, а тоді повідом про помилку.", "it": "Danneggiato ({error}). Fai subito un backup, poi segnala il problema."},
    "Can't be read: {error}": {"uk": "Не читається: {error}", "it": "Non si legge: {error}"},
    "Weekly backups are off (Settings → Chats → Backups).": {"uk": "Щотижневі резервні копії вимкнені (Налаштування → Розмови → Резервні копії).", "it": "I backup settimanali sono spenti (Impostazioni → Chat → Backup)."},
    "The last backup is {n} days old.": {"uk": "Останню копію зроблено {n} дн. тому.", "it": "L'ultimo backup ha {n} giorni."},
    "No backup for more than 10 days: check the backups folder in Settings → Chats → Backups.": {"uk": "Понад 10 днів без резервної копії: перевір папку копій у Налаштування → Розмови → Резервні копії.", "it": "Nessun backup da più di 10 giorni: controlla la cartella dei backup in Impostazioni → Chat → Backup."},
})

# 1.1.12b30 (round 192): phone card facts
_T.update({
    "And {n} more.": {"uk": "І ще {n}.", "it": "E altri {n}."},
})

# 1.1.12b31: why a command asks, on the phone and in Telegram
_T.update({
    "It runs code written right in the command, which can do anything.": {"uk": "Вона виконує код, написаний прямо в команді, а він може зробити що завгодно.", "it": "Esegue codice scritto direttamente nel comando, che può fare qualsiasi cosa."},
})

# 1.1.12b32: a command Lanterna doesn't know asks every time
_T.update({
    "Lanterna doesn't know this command well, so it asks every time.": {"uk": "Lanterna не знає цієї команди достатньо добре, тому питає щоразу.", "it": "Lanterna non conosce abbastanza bene questo comando, quindi chiede ogni volta."},
})

# 1.1.12b33: a file Lanterna just wrote asks before it runs
_T.update({
    "It runs a file Lanterna has just written, which you haven't seen yet.": {"uk": "Вона запускає щойно написаний Lanterna файл, який ще ніхто не переглядав.", "it": "Esegue un file che Lanterna ha appena scritto e che non hai ancora visto."},
})

# 1.1.12b45: promises, self-check, DeepSeek
_T.update({
    "The answer only promised the work («{said}»): Lanterna asked the model to do it now": {"uk": "Відповідь лише обіцяла роботу («{said}»): Lanterna попросила модель зробити її зараз", "it": "La risposta prometteva solo il lavoro («{said}»): Lanterna ha chiesto al modello di farlo ora"},
    "Lanterna checks the work once more before the answer": {"uk": "Lanterna ще раз перевіряє роботу перед відповіддю", "it": "Lanterna ricontrolla il lavoro prima della risposta"},
    "Paid: it uses the balance you top up on its site, at the prices shown there. Strong at code and long thinking.": {"uk": "Платний: витрачає баланс, який ти поповнюєш на його сайті, за цінами, вказаними там. Сильний у коді й довгому обдумуванні.", "it": "A pagamento: usa il credito che ricarichi sul suo sito, ai prezzi indicati lì. Forte con il codice e il ragionamento lungo."},
})

# 1.1.12b45: cards that ask once
_T.update({
    "Lanterna doesn't know this command well, so it asks once in this chat.": {"uk": "Lanterna не надто добре знає цю команду, тому питає один раз у цьому чаті.", "it": "Lanterna non conosce bene questo comando, quindi lo chiede una volta in questa chat."},
    "It overwrites what is already on the server (a forced push), so it asks every time.": {"uk": "Вона перезаписує те, що вже є на сервері (примусовий push), тому питає щоразу.", "it": "Sovrascrive quello che c'è già sul server (un push forzato), quindi chiede ogni volta."},
})

# 1.1.12b46: coder step labels
_T.update({
    "Looking at the project's files": {"uk": "Дивлюся файли проєкту", "it": "Guardo i file del progetto"},
    "Finding files: {x}": {"uk": "Шукаю файли: {x}", "it": "Cerco i file: {x}"},
    "Searching the code: {x}": {"uk": "Шукаю в коді: {x}", "it": "Cerco nel codice: {x}"},
    "Mapping {x}": {"uk": "Складаю зміст {x}", "it": "Faccio la mappa di {x}"},
    "Changing {x}": {"uk": "Змінюю {x}", "it": "Modifico {x}"},
    "Running: {x}": {"uk": "Запускаю: {x}", "it": "Eseguo: {x}"},
    "Checking that it compiles: {x}": {"uk": "Перевіряю, чи компілюється: {x}", "it": "Controllo che compili: {x}"},
    "Taking a screenshot of the page": {"uk": "Роблю знімок сторінки", "it": "Faccio uno screenshot della pagina"},
    "Making a public link to the site": {"uk": "Роблю публічне посилання на сайт", "it": "Creo un link pubblico al sito"},
    "Reading a command's output": {"uk": "Читаю вивід команди", "it": "Leggo l'output di un comando"},
    "Stopping a command": {"uk": "Зупиняю команду", "it": "Fermo un comando"},
    "Showing {x} in the chat": {"uk": "Показую {x} у чаті", "it": "Mostro {x} nella chat"},
    "Making a QR code": {"uk": "Роблю QR-код", "it": "Creo un codice QR"},
})

# 1.1.12b46: coder step labels without a value
_T.update({
    "Checking that it compiles": {"uk": "Перевіряю, чи компілюється", "it": "Controllo che compili"},
    "Searching the code": {"uk": "Шукаю в коді", "it": "Cerco nel codice"},
    "Finding files": {"uk": "Шукаю файли", "it": "Cerco i file"},
    "Running": {"uk": "Запускаю", "it": "Eseguo"},
})

# 1.1.12b46: shown files on the phone
_T.update({
    "This file is too big for the phone.": {"uk": "Цей файл завеликий для телефона.", "it": "Questo file è troppo grande per il telefono."},
    "This file is no longer on the computer.": {"uk": "Цього файлу вже немає на комп'ютері.", "it": "Questo file non è più sul computer."},
})

# 1.1.12b46: a check pass that broke off
_T.update({
    "(Lanterna's last check of this work broke off: {why}. Ask again to check it.)": {"uk": "(Остання перевірка цієї роботи обірвалася: {why}. Попроси ще раз, щоб перевірити.)", "it": "(L'ultimo controllo di questo lavoro si è interrotto: {why}. Chiedi di nuovo per controllarlo.)"},
})

# 1.1.12b46: why a check broke off
_T.update({
    "the models' free limits ran out": {"uk": "закінчилися безплатні ліміти моделей", "it": "i limiti gratuiti dei modelli sono finiti"},
    "no connection to the model": {"uk": "немає зв'язку з моделлю", "it": "nessuna connessione al modello"},
    "the model's service didn't answer": {"uk": "сервіс моделі не відповів", "it": "il servizio del modello non ha risposto"},
})

# 1.1.12b46: broken-off code work is kept
_T.update({
    "The work broke off before the end: {why}. The files changed so far are below; «Undo changes» puts them back.": {"uk": "Робота обірвалася до кінця: {why}. Змінені досі файли нижче; «Відкотити зміни» поверне їх як були.", "it": "Il lavoro si è interrotto prima della fine: {why}. I file cambiati finora sono qui sotto; «Annulla le modifiche» li rimette com'erano."},
    "Write «go on» to finish it.": {"uk": "Напиши «продовжуй», щоб закінчити.", "it": "Scrivi «continua» per finirlo."},
})

# 1.1.12b48: WebView2 missing (Windows 10 LTSC)
_T.update({
    "Lanterna's window needs Microsoft Edge WebView2, a free part of Windows from Microsoft. This computer doesn't have it (Windows 10 LTSC and some older versions come without it), so the window would stay empty.\n\nInstall it now? Lanterna downloads Microsoft's own installer from microsoft.com, checks that Microsoft signed it and starts it. It takes a few minutes (about 150 MB).": {"uk": "Вікну Lanterna потрібен Microsoft Edge WebView2, безплатна частина Windows від Microsoft. На цьому комп'ютері його немає (Windows 10 LTSC і деякі старші версії йдуть без нього), тож вікно лишилося б порожнім.\n\nВстановити його зараз? Lanterna завантажить офіційний інсталятор Microsoft з microsoft.com, перевірить, що його підписала Microsoft, і запустить. Це займе кілька хвилин (близько 150 МБ).", "it": "La finestra di Lanterna ha bisogno di Microsoft Edge WebView2, una parte gratuita di Windows di Microsoft. Questo computer non ce l'ha (Windows 10 LTSC e alcune versioni più vecchie ne sono prive), quindi la finestra resterebbe vuota.\n\nInstallarlo ora? Lanterna scarica l'installer ufficiale di Microsoft da microsoft.com, controlla che sia firmato da Microsoft e lo avvia. Ci vogliono alcuni minuti (circa 150 MB)."},
    "WebView2 wasn't installed: {why}. Lanterna opens Microsoft's page about it: download the «Evergreen Bootstrapper» there, run it, then start Lanterna again.": {"uk": "WebView2 не встановився: {why}. Lanterna відкриє сторінку Microsoft про нього: завантаж там «Evergreen Bootstrapper», запусти його, а потім знову запусти Lanterna.", "it": "WebView2 non è stato installato: {why}. Lanterna apre la pagina di Microsoft: scarica lì l'«Evergreen Bootstrapper», avvialo, poi riapri Lanterna."},
    "the download was far bigger than Microsoft's installer": {"uk": "завантажений файл набагато більший за інсталятор Microsoft", "it": "il file scaricato è molto più grande dell'installer di Microsoft"},
    "it couldn't be downloaded (no internet?)": {"uk": "його не вдалося завантажити (немає інтернету?)", "it": "non è stato possibile scaricarlo (niente internet?)"},
    "the downloaded file isn't signed by Microsoft": {"uk": "завантажений файл не підписаний Microsoft", "it": "il file scaricato non è firmato da Microsoft"},
    "Microsoft's installer didn't finish": {"uk": "інсталятор Microsoft не завершився", "it": "l'installer di Microsoft non è terminato"},
    "Microsoft's installer ended without installing it": {"uk": "інсталятор Microsoft завершився, але не встановив його", "it": "l'installer di Microsoft è finito senza installarlo"},
})

# round 210: the coder's extra passes
_T.update({
    "The answer stopped to ask for a go-ahead you had already given: Lanterna asked the model to make the change now": {"uk": "Відповідь зупинилася, щоб спитати дозволу, який ти вже дав: Лантерна попросила модель внести зміну зараз", "it": "La risposta si è fermata a chiedere un permesso che avevi già dato: Lanterna ha chiesto al modello di fare la modifica ora"},
    "The answer only added log lines, not a fix: Lanterna asked the model for a real fix": {"uk": "Відповідь лише додала рядки логів, а не виправлення: Лантерна попросила модель справді виправити", "it": "La risposta ha solo aggiunto righe di log, non una correzione: Lanterna ha chiesto al modello una vera correzione"},
    "The answer said «{said}», but the model had read only part of the code: Lanterna asked it to look properly": {"uk": "Відповідь казала «{said}», але модель прочитала лише частину коду: Лантерна попросила її подивитися як слід", "it": "La risposta diceva «{said}», ma il modello aveva letto solo una parte del codice: Lanterna gli ha chiesto di guardare bene"},
})
