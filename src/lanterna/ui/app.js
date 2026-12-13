"use strict";
// Lanterna window UI. Talks to the Python backend through pywebview (window) or HTTP (dev mode, ?token=…).

const TOKEN = new URLSearchParams(location.search).get("token");
const PANEL = location.hash === "#panel";      // Chrome's side panel: Lanterna's extension shows this page there
const QUICK = location.hash === "#quick";      // the small quick-question window (Windows, hotkey / tray)
const api = new Proxy({}, {
  get: (_, name) => (...args) => window.pywebview && window.pywebview.api
    ? window.pywebview.api[name](...args)
    : fetch("api/" + name, { method: "POST", headers: { "X-Token": TOKEN || "", "Content-Type": "application/json" }, body: JSON.stringify(args) })
        .then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }),
});

// ---------------------------------------------------------------- strings (key = English)
const STR = {
  "Choose your language": { uk: "Вибери мову", it: "Scegli la lingua" },
  "You can change it later in Settings.": { uk: "Її можна змінити пізніше в Налаштуваннях.", it: "Puoi cambiarla più tardi nelle Impostazioni." },
  "Made by": { uk: "Створив", it: "Creato da" },
  "A friendly assistant that runs on free cloud models — or on your own PC.": { uk: "Дружній асистент на безкоштовних хмарних моделях — або на твоєму ПК.", it: "Un assistente amichevole che usa modelli cloud gratuiti — o il tuo PC." },
  "What should I call you?": { uk: "Як до тебе звертатися?", it: "Come ti chiami?" },
  "Your name": { uk: "Твоє ім'я", it: "Il tuo nome" },
  "Continue": { uk: "Далі", it: "Avanti" },
  "Back": { uk: "Назад", it: "Indietro" },
  "How should Lanterna think?": { uk: "Як Lanterna думатиме?", it: "Come deve pensare Lanterna?" },
  "Pick what fits your computer.": { uk: "Вибери, що підходить твоєму комп'ютеру.", it: "Scegli ciò che si adatta al tuo computer." },
  "Cloud": { uk: "Хмара", it: "Cloud" },
  "Free models online. Works on any laptop.": { uk: "Безкоштовні моделі онлайн. Працює на будь-якому ноутбуці.", it: "Modelli gratuiti online. Funziona su qualsiasi portatile." },
  "Local": { uk: "Локально", it: "Locale" },
  "Models run on your graphics card. Fully private.": { uk: "Моделі працюють на твоїй відеокарті. Повна приватність.", it: "I modelli girano sulla tua scheda video. Totalmente privato." },
  "Auto": { uk: "Авто", it: "Auto" },
  "Local first, cloud when needed.": { uk: "Спершу локально, хмара — коли треба.", it: "Prima locale, cloud quando serve." },
  "Recommended": { uk: "Рекомендовано", it: "Consigliato" },
  "Soon": { uk: "Скоро", it: "Presto" },
  "Pick your first free service": { uk: "Вибери перший безкоштовний сервіс", it: "Scegli il primo servizio gratuito" },
  "You'll need a free account there. Other services can be added later as backups.": { uk: "Там потрібен безкоштовний акаунт. Інші сервіси можна додати пізніше як запасні.", it: "Serve un account gratuito. Altri servizi si possono aggiungere dopo come riserva." },
  "Fastest": { uk: "Найшвидший", it: "Il più veloce" },
  "Smartest & most generous": { uk: "Найрозумніший і найщедріший", it: "Il più intelligente e generoso" },
  "Replies almost instantly": { uk: "Відповідає майже миттєво", it: "Risponde quasi all'istante" },
  "Strong open models (GPT-OSS, Qwen)": { uk: "Сильні відкриті моделі (GPT-OSS, Qwen)", it: "Modelli aperti potenti (GPT-OSS, Qwen)" },
  "Quick sign-up with Google or GitHub": { uk: "Швидка реєстрація через Google або GitHub", it: "Registrazione veloce con Google o GitHub" },
  "Smaller daily limit": { uk: "Менший денний ліміт", it: "Limite giornaliero più basso" },
  "Big free limits": { uk: "Великі безкоштовні ліміти", it: "Limiti gratuiti ampi" },
  "Understands photos and documents": { uk: "Розуміє фото й документи", it: "Capisce foto e documenti" },
  "Very long conversation memory": { uk: "Дуже довга пам'ять розмови", it: "Memoria di conversazione molto lunga" },
  "Needs a Google account": { uk: "Потрібен Google-акаунт", it: "Serve un account Google" },
  "Get your free {p} key": { uk: "Отримай безкоштовний ключ {p}", it: "Ottieni la chiave gratuita di {p}" },
  "It takes about a minute.": { uk: "Це займе приблизно хвилину.", it: "Ci vuole circa un minuto." },
  "Open the {p} key page": { uk: "Відкрий сторінку ключів {p}", it: "Apri la pagina delle chiavi di {p}" },
  "Open": { uk: "Відкрити", it: "Apri" },
  "Sign in or create a free account": { uk: "Увійди або створи безкоштовний акаунт", it: "Accedi o crea un account gratuito" },
  "Press <b>Create API key</b> and copy it": { uk: "Натисни <b>Create API key</b> і скопіюй його", it: "Premi <b>Create API key</b> e copiala" },
  "Paste it here": { uk: "Встав його сюди", it: "Incollala qui" },
  "Paste your key": { uk: "Встав свій ключ", it: "Incolla la tua chiave" },
  "Check": { uk: "Перевірити", it: "Verifica" },
  "Checking…": { uk: "Перевіряю…", it: "Controllo…" },
  "The key works!": { uk: "Ключ працює!", it: "La chiave funziona!" },
  "This key doesn't work. Check that you copied all of it.": { uk: "Цей ключ не працює. Перевір, чи скопіював його повністю.", it: "Questa chiave non funziona. Controlla di averla copiata tutta." },
  "No internet connection to {p}.": { uk: "Немає з'єднання з {p}.", it: "Nessuna connessione a {p}." },
  "Your Google Drive is full, so Lanterna can't save its copy there. Free some space in Drive: Lanterna tries again by itself.": { uk: "Твій Google Drive заповнений, тож Lanterna не може зберегти там свою копію. Звільни трохи місця на Drive: Lanterna спробує знову сама.", it: "Il tuo Google Drive è pieno, quindi Lanterna non può salvarci la sua copia. Libera un po' di spazio su Drive: Lanterna riprova da sola." },
  "Google Drive asked to wait a little. Lanterna tries again by itself in a few minutes.": { uk: "Google Drive попросив трохи зачекати. Lanterna спробує знову сама за кілька хвилин.", it: "Google Drive ha chiesto di aspettare un po'. Lanterna riprova da sola tra qualche minuto." },
  "Something went wrong: {e}": { uk: "Щось пішло не так: {e}", it: "Qualcosa è andato storto: {e}" },
  "The model stopped answering. Retry uses another one.": { uk: "Модель перестала відповідати. «Ще раз» спробує іншу.", it: "Il modello ha smesso di rispondere. «Riprova» ne usa un altro." },
  "The service didn't take this request (the chat may be too long). Press Retry, or start a new chat.": { uk: "Сервіс не прийняв цей запит (можливо, чат задовгий). Натисни «Ще раз» або почни новий чат.", it: "Il servizio non ha accettato questa richiesta (forse la chat è troppo lunga). Premi «Riprova» o inizia una nuova chat." },
  "Something went wrong. Press Retry; if it happens again, send a bug report.": { uk: "Щось пішло не так. Натисни «Ще раз»; якщо повториться, надішли звіт про помилку.", it: "Qualcosa è andato storto. Premi «Riprova»; se succede ancora, invia una segnalazione." },
  "Your key is kept in your system's secure vault and is only ever sent to {p}.": { uk: "Ключ зберігається в захищеному сховищі системи й надсилається лише до {p}.", it: "La chiave resta nel portachiavi sicuro del sistema e viene inviata solo a {p}." },
  "Start chatting": { uk: "Почати розмову", it: "Inizia a chattare" },
  "New chat": { uk: "Нова розмова", it: "Nuova chat" },
  "Chats": { uk: "Розмови", it: "Chat" },
  "Settings": { uk: "Налаштування", it: "Impostazioni" },
  "About": { uk: "Про програму", it: "Info" },
  "Hi, {n}.": { uk: "Привіт, {n}.", it: "Ciao, {n}." },
  "Hi.": { uk: "Привіт.", it: "Ciao." },
  "What's on your mind?": { uk: "Про що поговоримо?", it: "Di cosa parliamo?" },
  "Message Lanterna…": { uk: "Напиши Lanterna…", it: "Scrivi a Lanterna…" },
  "Lanterna can make mistakes. Check important facts.": { uk: "Lanterna може помилятися. Перевіряй важливі факти.", it: "Lanterna può sbagliare. Verifica i fatti importanti." },
  "switched to {m}": { uk: "Тепер відповідає {m}", it: "ora risponde {m}" },
  "All free models are busy or out of limits. Try again in a minute.": { uk: "Усі безкоштовні моделі зайняті або вичерпали ліміт. Спробуй за хвилину.", it: "Tutti i modelli gratuiti sono occupati o al limite. Riprova tra un minuto." },
  "No connection. Check your internet.": { uk: "Немає з'єднання. Перевір інтернет.", it: "Nessuna connessione. Controlla internet." },
  "Add a key in Settings to start.": { uk: "Додай ключ у Налаштуваннях, щоб почати.", it: "Aggiungi una chiave nelle Impostazioni per iniziare." },
  "Retry": { uk: "Ще раз", it: "Riprova" },
  "Delete this chat?": { uk: "Видалити цю розмову?", it: "Eliminare questa chat?" },
  "Language": { uk: "Мова", it: "Lingua" },
  "Name": { uk: "Ім'я", it: "Nome" },
  "Services": { uk: "Сервіси", it: "Servizi" },
  "Add keys for more services: when one runs out of free limit, Lanterna switches to the next.": { uk: "Додай ключі інших сервісів: коли в одного закінчиться безкоштовний ліміт, Lanterna перейде на наступний.", it: "Aggiungi chiavi di altri servizi: quando uno finisce il limite gratuito, Lanterna passa al successivo." },
  "No key": { uk: "Немає ключа", it: "Nessuna chiave" },
  "Add": { uk: "Додати", it: "Aggiungi" },
  "Change": { uk: "Змінити", it: "Cambia" },
  "Remove": { uk: "Прибрати", it: "Rimuovi" },
  "Cancel": { uk: "Скасувати", it: "Annulla" },
  "Close": { uk: "Закрити", it: "Chiudi" },
  "Remove the key for {p}?": { uk: "Прибрати ключ для {p}?", it: "Rimuovere la chiave di {p}?" },
  "Free models right now": { uk: "Безкоштовні моделі зараз", it: "Modelli gratuiti adesso" },
  "Search again": { uk: "Шукати знову", it: "Cerca di nuovo" },
  "Searching for free models…": { uk: "Шукаю безкоштовні моделі…", it: "Cerco modelli gratuiti…" },
  "ok": { uk: "працює", it: "funziona" },
  "limited": { uk: "ліміт", it: "limite" },
  "untested": { uk: "не перевірено", it: "non testato" },
  "Save": { uk: "Зберегти", it: "Salva" },
  "Saved": { uk: "Збережено", it: "Salvato" },
  "Version {v}": { uk: "Версія {v}", it: "Versione {v}" },
  "Free and open source (MIT). No ads, no tracking — your chats stay on your computer.": { uk: "Безкоштовно й з відкритим кодом (MIT). Без реклами й стеження — розмови лишаються на твоєму комп'ютері.", it: "Gratis e open source (MIT). Niente pubblicità né tracciamento — le chat restano sul tuo computer." },
  "Star on GitHub": { uk: "Зірочка на GitHub", it: "Stella su GitHub" },
  "Project page": { uk: "Сторінка проєкту", it: "Pagina del progetto" },
  "just now": { uk: "щойно", it: "adesso" },
  "Today": { uk: "Сьогодні", it: "Oggi" },
  "Earlier": { uk: "Раніше", it: "Prima" },
  "Help me plan my week": { uk: "Допоможи спланувати тиждень", it: "Aiutami a pianificare la settimana" },
  "Write a short message for me": { uk: "Напиши за мене коротке повідомлення", it: "Scrivi un breve messaggio per me" },
  "Give me an idea for today": { uk: "Дай ідею на сьогодні", it: "Dammi un'idea per oggi" },
  "Attach a file or photo": { uk: "Додати файл або фото", it: "Allega un file o una foto" },
  "is bigger than 20 MB": { uk: "більший за 20 МБ", it: "è più grande di 20 MB" },
  "Checking the weather": { uk: "Дивлюся погоду", it: "Controllo il meteo" },
  "Searching the web": { uk: "Шукаю в інтернеті", it: "Cerco sul web" },
  "Reading a page": { uk: "Читаю сторінку", it: "Leggo una pagina" },
  "Calculating": { uk: "Рахую", it: "Calcolo" },
  "Counting dates": { uk: "Рахую дати", it: "Calcolo le date" },
  "Saving to memory": { uk: "Запам'ятовую", it: "Salvo in memoria" },
  "Updating memory": { uk: "Оновлюю пам'ять", it: "Aggiorno la memoria" },
  "Setting a reminder": { uk: "Ставлю нагадування", it: "Imposto un promemoria" },
  "Checking reminders": { uk: "Дивлюся нагадування", it: "Controllo i promemoria" },
  "Cancelling a reminder": { uk: "Скасовую нагадування", it: "Annullo un promemoria" },
  "To understand photos, add a free Gemini key in Settings.": { uk: "Щоб розуміти фото, додай безкоштовний ключ Gemini в Налаштуваннях.", it: "Per capire le foto, aggiungi una chiave Gemini gratuita nelle Impostazioni." },
  "Memory": { uk: "Пам'ять", it: "Memoria" },
  "Facts Lanterna remembers about you. They stay on this computer and are sent to the model with each message.": { uk: "Факти, які Lanterna пам'ятає про тебе. Вони лежать на цьому комп'ютері й надсилаються моделі разом із кожним повідомленням.", it: "Fatti che Lanterna ricorda di te. Restano su questo computer e vengono inviati al modello con ogni messaggio." },
  "Nothing yet. Say “remember that…” in a chat.": { uk: "Поки порожньо. Скажи в чаті «запам'ятай, що…».", it: "Ancora niente. Scrivi «ricorda che…» in chat." },
  "Add a fact": { uk: "Додати факт", it: "Aggiungi un fatto" },
  "Reminders": { uk: "Нагадування", it: "Promemoria" },
  "No reminders. Say “remind me in 20 minutes…” in a chat.": { uk: "Нагадувань немає. Скажи в чаті «нагадай через 20 хвилин…».", it: "Nessun promemoria. Scrivi «ricordami tra 20 minuti…» in chat." },
  "Reminders pop up while Lanterna is open.": { uk: "Нагадування спливають, поки Lanterna відкрита.", it: "I promemoria appaiono mentre Lanterna è aperta." },
  "Reminder": { uk: "Нагадування", it: "Promemoria" },
  // local models
  "GB": { uk: "ГБ", it: "GB" },
  "Checking this computer…": { uk: "Перевіряю цей комп'ютер…", it: "Controllo questo computer…" },
  "Graphics card": { uk: "Відеокарта", it: "Scheda video" },
  "RAM": { uk: "Оперативна пам'ять", it: "RAM" },
  "Free disk": { uk: "Вільно на диску", it: "Disco libero" },
  "No graphics card found": { uk: "Відеокарту не знайдено", it: "Nessuna scheda video trovata" },
  "This computer is better with cloud models. Small local models will be slow.": { uk: "Цьому комп'ютеру краще підходять хмарні моделі. Малі локальні працюватимуть повільно.", it: "Questo computer va meglio con i modelli cloud. Quelli locali piccoli saranno lenti." },
  "Small local models will work. Hard questions are better in the cloud.": { uk: "Малі локальні моделі працюватимуть. Складні питання краще віддавати хмарі.", it: "I modelli locali piccoli funzionano. Le domande difficili vanno meglio nel cloud." },
  "Good for local models of about 8B. Auto mode fits best.": { uk: "Добре тягне локальні моделі розміру ~8B. Найкраще підходить режим «Авто».", it: "Va bene per modelli locali da circa 8B. La modalità Auto è la più adatta." },
  "Strong card: bigger local models fit.": { uk: "Потужна карта: влізуть більші локальні моделі.", it: "Scheda potente: ci stanno modelli locali più grandi." },
  "Very strong card: the biggest open models fit.": { uk: "Дуже потужна карта: влізуть найбільші відкриті моделі.", it: "Scheda molto potente: ci stanno i modelli aperti più grandi." },
  "Ollama {v} is running": { uk: "Ollama {v} працює", it: "Ollama {v} è attivo" },
  "Local models need Ollama, a free app. Install it, start it, then press Check again.": { uk: "Для локальних моделей потрібна Ollama — безкоштовна програма. Встанови її, запусти й натисни «Перевірити знову».", it: "I modelli locali richiedono Ollama, un'app gratuita. Installala, avviala e premi Controlla di nuovo." },
  "Download Ollama": { uk: "Завантажити Ollama", it: "Scarica Ollama" },
  "Check again": { uk: "Перевірити знову", it: "Controlla di nuovo" },
  "Recommended for this computer": { uk: "Рекомендовано для цього комп'ютера", it: "Consigliati per questo computer" },
  "For chatting": { uk: "Для розмов", it: "Per chiacchierare" },
  "For harder questions": { uk: "Для складніших питань", it: "Per domande difficili" },
  "For photos": { uk: "Для фото", it: "Per le foto" },
  "Installed": { uk: "Встановлено", it: "Installato" },
  "Download ({s})": { uk: "Завантажити ({s})", it: "Scarica ({s})" },
  "Not enough disk space": { uk: "Мало місця на диску", it: "Spazio su disco insufficiente" },
  "Download failed: {e}": { uk: "Не вдалося завантажити: {e}", it: "Download non riuscito: {e}" },
  "Checking files…": { uk: "Перевіряю файли…", it: "Controllo i file…" },
  "Starting…": { uk: "Починаю…", it: "Avvio…" },
  "Downloads start only when you press the button. Models are stored by Ollama on this computer.": { uk: "Завантаження почнеться лише після натискання кнопки. Моделі зберігає Ollama на цьому комп'ютері.", it: "Il download parte solo quando premi il pulsante. I modelli restano su questo computer, gestiti da Ollama." },
  "Set up local models": { uk: "Налаштуй локальні моделі", it: "Configura i modelli locali" },
  "Lanterna checked what this computer can run.": { uk: "Lanterna перевірила, що потягне цей комп'ютер.", it: "Lanterna ha controllato cosa può far girare questo computer." },
  "Use the cloud instead": { uk: "Краще хмара", it: "Usa il cloud" },
  "Download at least one model to continue.": { uk: "Щоб продовжити, завантаж хоча б одну модель.", it: "Scarica almeno un modello per continuare." },
  "Mode": { uk: "Режим", it: "Modalità" },
  "Cloud": { uk: "Хмара", it: "Cloud" },
  "Local": { uk: "Локально", it: "Locale" },
  "Auto": { uk: "Авто", it: "Auto" },
  "Send hard questions to the cloud": { uk: "Складні питання віддавати хмарі", it: "Manda le domande difficili al cloud" },
  "Long questions, proofs, code and analysis go to a bigger online model. Private chats: turn it off.": { uk: "Довгі питання, доведення, код і аналіз отримає більша онлайн-модель. Для приватних розмов — вимкни.", it: "Domande lunghe, dimostrazioni, codice e analisi vanno a un modello online più grande. Per chat private: disattivalo." },
  "Local models": { uk: "Локальні моделі", it: "Modelli locali" },
  "Chat model": { uk: "Модель для розмов", it: "Modello per la chat" },
  "Photo model": { uk: "Модель для фото", it: "Modello per le foto" },
  "Automatic": { uk: "Автоматично", it: "Automatico" },
  "None": { uk: "Немає", it: "Nessuno" },
  "Ollama isn't running. Start it, or switch to Cloud in Settings.": { uk: "Ollama не запущена. Запусти її або перемкнися на «Хмару» в Налаштуваннях.", it: "Ollama non è attivo. Avvialo o passa al Cloud nelle Impostazioni." },
  "No local model yet. Download one in Settings → Local models.": { uk: "Локальної моделі ще немає. Завантаж її в Налаштуваннях → Локальні моделі.", it: "Nessun modello locale. Scaricane uno in Impostazioni → Modelli locali." },
  "Checking for updates…": { uk: "Перевіряю оновлення…", it: "Controllo gli aggiornamenti…" },
  "Version {v} is available": { uk: "Доступна версія {v}", it: "È disponibile la versione {v}" },
  "Download": { uk: "Завантажити", it: "Scarica" },
  "Lanterna {v} is out": { uk: "Вийшла Lanterna {v}", it: "È uscita Lanterna {v}" },
  "You have {v}.": { uk: "У тебе {v}.", it: "Hai la {v}." },
  "What's new": { uk: "Що нового", it: "Novità" },
  "How to update": { uk: "Як оновити", it: "Come aggiornare" },
  "Later": { uk: "Пізніше", it: "Più tardi" },
  "Copy": { uk: "Копіювати", it: "Copia" },
  "Copied": { uk: "Скопійовано", it: "Copiato" },
  "Release page": { uk: "Сторінка релізу", it: "Pagina della release" },
  "Updates": { uk: "Оновлення", it: "Aggiornamenti" },
  "Check for a new version when Lanterna starts": { uk: "Перевіряти нову версію під час запуску", it: "Controlla se c'è una nuova versione all'avvio" },
  "A plain request to the project's release page, nothing about you.": { uk: "Простий запит до сторінки релізів проєкту, нічого про тебе.", it: "Una semplice richiesta alla pagina delle release del progetto, niente su di te." },
  "You have the latest version": { uk: "У тебе найновіша версія", it: "Hai l'ultima versione" },
  "Your system has no secure key storage. Set the key as an environment variable instead, e.g. GROQ_API_KEY.": { uk: "У системі немає захищеного сховища ключів. Задай ключ як змінну середовища, напр. GROQ_API_KEY.", it: "Il sistema non ha un archivio sicuro per le chiavi. Imposta la chiave come variabile d'ambiente, es. GROQ_API_KEY." },
  "To understand photos, download a photo model in Settings → Local models.": { uk: "Щоб розуміти фото, завантаж модель для фото в Налаштуваннях → Локальні моделі.", it: "Per capire le foto, scarica un modello per le foto in Impostazioni → Modelli locali." },
  "Report a bug": { uk: "Повідомити про помилку", it: "Segnala un bug" },
  "Found a bug?": { uk: "Є помилка?", it: "Hai trovato un bug?" },
  "Lanterna is still answering in this chat (maybe from your phone). Wait a moment and send it again.": { uk: "Lanterna ще відповідає в цьому чаті (можливо, з телефона). Зачекай трохи й надішли ще раз.", it: "Lanterna sta ancora rispondendo in questa chat (forse dal telefono). Aspetta un momento e invialo di nuovo." },
  "Lanterna's log": { uk: "Журнал Lanterna", it: "Registro di Lanterna" },
  "What went wrong and where, kept only on this computer. No chats, keys or your name. Add it to a report when asked.": { uk: "Що і де пішло не так. Лежить лише на цьому компʼютері: без чатів, ключів і твого імені. Додай його до звіту, якщо попросять.", it: "Cosa è andato storto e dove, solo su questo computer. Niente chat, chiavi o il tuo nome. Aggiungilo a una segnalazione se te lo chiedono." },
  "Copy the log": { uk: "Скопіювати журнал", it: "Copia il registro" },
  "Open its folder": { uk: "Відкрити папку", it: "Apri la cartella" },
  "No errors in the last day.": { uk: "За останню добу помилок не було.", it: "Nessun errore nell'ultimo giorno." },
  "Errors in the last day: {n}": { uk: "Помилок за останню добу: {n}", it: "Errori nell'ultimo giorno: {n}" },
  "Tell what went wrong. You see the whole text first, and you send it yourself.": { uk: "Розкажи, що пішло не так. Спершу ти бачиш увесь текст і надсилаєш його сам.", it: "Racconta cosa non va. Prima vedi tutto il testo, e lo invii tu." },
  "What did you do, what happened, and what did you expect?": { uk: "Що ти робив, що сталося і чого ти очікував?", it: "Cosa hai fatto, cosa è successo e cosa ti aspettavi?" },
  "Add app and system info": { uk: "Додати дані про програму й систему", it: "Aggiungi info su app e sistema" },
  "Version, system, mode and the last errors. Never chats, keys or your name.": { uk: "Версія, система, режим і останні помилки. Ніколи — чати, ключі чи твоє ім'я.", it: "Versione, sistema, modalità e ultimi errori. Mai chat, chiavi o il tuo nome." },
  "This is exactly what will be sent:": { uk: "Ось що саме буде надіслано:", it: "Ecco esattamente cosa verrà inviato:" },
  "Write e-mail": { uk: "Написати листа", it: "Scrivi e-mail" },
  "Open on GitHub": { uk: "Відкрити на GitHub", it: "Apri su GitHub" },
  "Copy text": { uk: "Скопіювати текст", it: "Copia il testo" },
  "Write a few words first.": { uk: "Спершу напиши кілька слів.", it: "Scrivi prima qualche parola." },
  "Your mail app opens with the letter ready. Check it and press Send.": { uk: "Відкриється твоя поштова програма з готовим листом. Перевір і натисни «Надіслати».", it: "Si apre la tua app di posta con la lettera pronta. Controlla e premi Invia." },
  "No mail app? Copy the text and send it to {email} from any mail.": { uk: "Немає поштової програми? Скопіюй текст і надішли на {email} з будь-якої пошти.", it: "Niente app di posta? Copia il testo e invialo a {email} da qualsiasi posta." },
  "The text is long, so the letter is shortened. The full text is copied: paste it into the letter.": { uk: "Текст довгий, тому лист скорочено. Повний текст скопійовано — встав його в лист.", it: "Il testo è lungo, quindi la lettera è accorciata. Il testo completo è copiato: incollalo nella lettera." },
  "Reports by e-mail are coming soon. For now open it on GitHub (free account) or copy the text.": { uk: "Звіти поштою скоро будуть. Поки що відкрий звіт на GitHub (безкоштовний акаунт) або скопіюй текст.", it: "Le segnalazioni via e-mail arrivano presto. Per ora aprila su GitHub (account gratuito) o copia il testo." },
  "Account and sync": { uk: "Акаунт і синхронізація", it: "Account e sincronizzazione" },
  "Sign in with Google to see your chats on all your devices.": { uk: "Увійди через Google, щоб бачити свої чати на всіх пристроях.", it: "Accedi con Google per vedere le tue chat su tutti i dispositivi." },
  "Sign in with Google": { uk: "Увійти через Google", it: "Accedi con Google" },
  "Lanterna uses only a hidden folder of its own in your Google Drive. Your chats, settings and API keys there are encrypted with a password only you know.": { uk: "Lanterna використовує тільки свою приховану папку у твоєму Google Drive. Чати, налаштування й API-ключі там зашифровані паролем, який знаєш лише ти.", it: "Lanterna usa solo una sua cartella nascosta nel tuo Google Drive. Lì chat, impostazioni e chiavi API sono cifrate con una password che conosci solo tu." },
  "Your chats, settings and API keys on all your devices. The same sign-in also connects Google Drive.": { uk: "Твої чати, налаштування й API-ключі на всіх пристроях. Цей самий вхід підключає і Google Drive.", it: "Chat, impostazioni e chiavi API su tutti i tuoi dispositivi. Lo stesso accesso collega anche Google Drive." },
  "Already use Lanterna on another device? Sign in and everything comes over by itself.": { uk: "Вже користуєшся Lanterna на іншому пристрої? Увійди, і все підтягнеться саме.", it: "Usi già Lanterna su un altro dispositivo? Accedi e tutto arriva da solo." },
  "Continue without an account": { uk: "Продовжити без акаунта", it: "Continua senza account" },
  "You can sign in later in Settings → Account and sync.": { uk: "Увійти можна й пізніше: Налаштування → Акаунт і синхронізація.", it: "Puoi accedere più tardi in Impostazioni → Account e sincronizzazione." },
  "Google didn't give Lanterna the permission it needs. Sign in again and leave the box for Lanterna's own folder ticked.": { uk: "Google не дав Lanterna потрібного дозволу. Увійди знову й залиш позначку біля власної папки Lanterna.", it: "Google non ha dato a Lanterna il permesso necessario. Accedi di nuovo e lascia spuntata la casella per la cartella di Lanterna." },
  "Finish signing in in your browser…": { uk: "Заверши вхід у браузері…", it: "Completa l'accesso nel browser…" },
  "Opened in the wrong browser? Copy the link and open it in the browser you use for Google.": { uk: "Відкрилось не в тому браузері? Скопіюй посилання й відкрий його в браузері, де ти заходиш у Google.", it: "Si è aperto nel browser sbagliato? Copia il link e aprilo nel browser che usi per Google." },
  "Copy link": { uk: "Скопіювати посилання", it: "Copia il link" },
  "Choose a sync password (at least 8 characters). You will need it on your other devices.": { uk: "Придумай пароль синхронізації (щонайменше 8 символів). Він знадобиться на інших пристроях.", it: "Scegli una password di sincronizzazione (almeno 8 caratteri). Ti servirà sugli altri dispositivi." },
  "If you forget it, the chats on your devices stay, but the copy in Google Drive can't be opened.": { uk: "Якщо забудеш його, чати на пристроях залишаться, але копію в Google Drive відкрити не вийде.", it: "Se la dimentichi, le chat sui dispositivi restano, ma la copia su Google Drive non si potrà aprire." },
  "Enter the sync password you chose on your other device.": { uk: "Введи пароль синхронізації, який ти придумав на іншому пристрої.", it: "Inserisci la password di sincronizzazione scelta sull'altro dispositivo." },
  "Sync password": { uk: "Пароль синхронізації", it: "Password di sincronizzazione" },
  "Wrong password.": { uk: "Неправильний пароль.", it: "Password sbagliata." },
  "At least 8 characters.": { uk: "Щонайменше 8 символів.", it: "Almeno 8 caratteri." },
  "The sync password was changed on another device. Enter the new one.": { uk: "Пароль синхронізації змінили на іншому пристрої. Введи новий.", it: "La password di sincronizzazione è stata cambiata su un altro dispositivo. Inserisci quella nuova." },
  "You were signed out. Sign in again to keep syncing.": { uk: "Тебе вивело з акаунта. Увійди знову, щоб синхронізація працювала далі.", it: "Sei uscito dall'account. Accedi di nuovo per continuare a sincronizzare." },
  "Signed in as {account}": { uk: "Ти увійшов як {account}", it: "Accesso come {account}" },
  "Signed in with Google": { uk: "Вхід через Google виконано", it: "Accesso con Google effettuato" },
  "Last synced at {time}": { uk: "Остання синхронізація о {time}", it: "Ultima sincronizzazione alle {time}" },
  "Syncing…": { uk: "Синхронізую…", it: "Sincronizzo…" },
  "Sync now": { uk: "Синхронізувати", it: "Sincronizza ora" },
  "Sign out": { uk: "Вийти", it: "Esci" },
  "Sign out and delete the copy in Google Drive": { uk: "Вийти й видалити копію з Google Drive", it: "Esci ed elimina la copia su Google Drive" },
  "Delete the encrypted copy of your chats from Google Drive? Chats on this device stay.": { uk: "Видалити зашифровану копію чатів з Google Drive? Чати на цьому пристрої залишаться.", it: "Eliminare la copia cifrata delle chat da Google Drive? Le chat su questo dispositivo restano." },
  "Couldn't sync: {error}": { uk: "Не вдалося синхронізувати: {error}", it: "Sincronizzazione non riuscita: {error}" },
  "(tried {n} models)": { uk: ["(спробувано {n} модель)", "(спробувано {n} моделі)", "(спробувано {n} моделей)"], it: "(provati {n} modelli)" },
  "Requests today: {n}": { uk: "Запитів сьогодні: {n}", it: "Richieste oggi: {n}" },
  "Refused: {n}": { uk: "Відхилено: {n}", it: "Rifiutate: {n}" },
  "Update now": { uk: "Оновити зараз", it: "Aggiorna ora" },
  "Update by hand": { uk: "Оновити вручну", it: "Aggiorna a mano" },
  "Lanterna downloads the update, checks it, installs it over this version and opens again. Your chats, settings and keys stay as they are.": { uk: "Lanterna завантажить оновлення, перевірить його, встановить поверх цієї версії й відкриється знову. Чати, налаштування й ключі залишаться як є.", it: "Lanterna scarica l'aggiornamento, lo controlla, lo installa sopra questa versione e si riapre. Chat, impostazioni e chiavi restano come sono." },
  "Downloading the update… {done} of {total} MB": { uk: "Завантажую оновлення… {done} з {total} МБ", it: "Scarico l'aggiornamento… {done} di {total} MB" },
  "Installing… Lanterna will close and open again in a moment.": { uk: "Встановлюю… Lanterna зараз закриється й відкриється знову.", it: "Installo… Lanterna si chiuderà e si riaprirà tra un attimo." },
  "The update didn't work: {error}": { uk: "Оновлення не вдалося: {error}", it: "L'aggiornamento non è riuscito: {error}" },
  "This version keeps working. You can update by hand.": { uk: "Ця версія працює далі. Можна оновити вручну.", it: "Questa versione continua a funzionare. Puoi aggiornare a mano." },
  "Limits": { uk: "Ліміти", it: "Limiti" },
  "How much of the free limits is left. Counted on this computer from what the services answer; nothing is sent.": { uk: "Скільки залишилось безкоштовних лімітів. Рахується на цьому комп'ютері з того, що відповідають сервіси; нічого нікуди не надсилається.", it: "Quanto resta dei limiti gratuiti. Calcolato su questo computer da ciò che rispondono i servizi; non viene inviato nulla." },
  "No requests to online models yet today.": { uk: "Сьогодні ще не було запитів до онлайн-моделей.", it: "Oggi ancora nessuna richiesta ai modelli online." },
  "{n} refused": { uk: "{n} відхилено", it: "{n} rifiutate" },
  "{left} of {limit} left today": { uk: "сьогодні залишилось {left} з {limit}", it: "oggi ne restano {left} su {limit}" },
  "full again in {t}": { uk: "оновиться через {t}", it: "si ricarica tra {t}" },
  "resting, back in {t}": { uk: "відпочиває, повернеться через {t}", it: "in pausa, torna tra {t}" },
  "The service doesn't say how much is left; it is shown when the limit is reached.": { uk: "Сервіс не каже, скільки залишилось; це буде видно, коли ліміт закінчиться.", it: "Il servizio non dice quanto resta; si vedrà quando il limite sarà raggiunto." },
  "Requests left today": { uk: "Залишилось запитів на сьогодні", it: "Richieste rimaste oggi" },
  "Requests left this minute": { uk: "Залишилось запитів на цю хвилину", it: "Richieste rimaste in questo minuto" },
  "Requests left this hour": { uk: "Залишилось запитів на цю годину", it: "Richieste rimaste in quest'ora" },
  "Requests left this month": { uk: "Залишилось запитів на цей місяць", it: "Richieste rimaste questo mese" },
  "Requests left": { uk: "Залишилось запитів", it: "Richieste rimaste" },
  "Tokens left today": { uk: "Залишилось токенів на сьогодні", it: "Token rimasti oggi" },
  "Tokens left this minute": { uk: "Залишилось токенів на цю хвилину", it: "Token rimasti in questo minuto" },
  "Tokens left this hour": { uk: "Залишилось токенів на цю годину", it: "Token rimasti in quest'ora" },
  "Tokens left this month": { uk: "Залишилось токенів на цей місяць", it: "Token rimasti questo mese" },
  "Tokens left": { uk: "Залишилось токенів", it: "Token rimasti" },
  "{n} s": { uk: "{n} с", it: "{n} s" },
  "{n} min": { uk: "{n} хв", it: "{n} min" },
  "{n} h": { uk: "{n} год", it: "{n} h" },
  "Working folder": { uk: "Робоча папка", it: "Cartella di lavoro" },
  "Lanterna can look at the files in one folder you choose, and create or change files there (with a card first or at once, as the mode in Settings → Computer says). It never deletes anything and sees nothing outside this folder.": { uk: "Lanterna може переглядати файли в одній папці, яку ти вибереш, і створювати чи змінювати там файли (спершу з карткою або одразу — як каже режим у Налаштування → Комп'ютер). Вона нічого не видаляє й не бачить нічого поза цією папкою.", it: "Lanterna può guardare i file in una cartella che scegli tu, e creare o modificare file lì (prima con una scheda o subito, come dice la modalità in Impostazioni → Computer). Non elimina mai nulla e non vede nulla fuori da questa cartella." },
  "The files it opens are sent to the model in use (to the online service in Cloud mode).": { uk: "Файли, які вона відкриває, надсилаються моделі, що зараз працює (у хмарному режимі — онлайн-сервісу).", it: "I file che apre vengono inviati al modello in uso (al servizio online in modalità Cloud)." },
  "Choose a folder": { uk: "Вибрати папку", it: "Scegli una cartella" },
  "Stop using it": { uk: "Більше не використовувати", it: "Non usarla più" },
  "Folder path": { uk: "Шлях до папки", it: "Percorso della cartella" },
  "No folder chosen.": { uk: "Папку не вибрано.", it: "Nessuna cartella scelta." },
  "not found": { uk: "не знайдено", it: "non trovata" },
  "There is no such folder.": { uk: "Такої папки немає.", it: "Questa cartella non esiste." },
  "Choose a smaller folder: not a whole disk, your whole home folder or a system folder.": { uk: "Вибери меншу папку: не цілий диск, не всю домашню папку й не системну.", it: "Scegli una cartella più piccola: non un intero disco, non tutta la cartella home né una cartella di sistema." },
  "Create {path}": { uk: "Створити {path}", it: "Creare {path}" },
  "Rewrite {path}": { uk: "Переписати {path}", it: "Riscrivere {path}" },
  "Add to {path}": { uk: "Дописати в {path}", it: "Aggiungere a {path}" },
  "Create the folder {path}": { uk: "Створити папку {path}", it: "Creare la cartella {path}" },
  "Move {path} → {to}": { uk: "Перемістити {path} → {to}", it: "Spostare {path} → {to}" },
  "Create the folder {name} in Google Drive": { uk: "Створити папку {name} у Google Drive", it: "Creare la cartella {name} su Google Drive" },
  "Upload {path} to Google Drive": { uk: "Завантажити {path} у Google Drive", it: "Caricare {path} su Google Drive" },
  "Save {name} to Google Drive": { uk: "Зберегти {name} у Google Drive", it: "Salvare {name} su Google Drive" },
  "Cancelled: {what}": { uk: "Скасовано: {what}", it: "Annullato: {what}" },
  "Cancelled": { uk: "Скасовано", it: "Annullato" },
  "Couldn't do it: {error}": { uk: "Не вдалося: {error}", it: "Non è riuscito: {error}" },
  "Lanterna will do this only after you confirm.": { uk: "Lanterna зробить це тільки після твого підтвердження.", it: "Lanterna lo farà solo dopo la tua conferma." },
  "Confirm": { uk: "Підтвердити", it: "Conferma" },
  "Done": { uk: "Готово", it: "Fatto" },
  "Working…": { uk: "Виконую…", it: "Eseguo…" },
  "Downloads": { uk: "Завантаження", it: "Download" },
  "Desktop": { uk: "Робочий стіл", it: "Scrivania" },
  "Documents": { uk: "Документи", it: "Documenti" },
  "Pictures": { uk: "Зображення", it: "Immagini" },
  "Videos": { uk: "Відео", it: "Video" },
  "Music": { uk: "Музика", it: "Musica" },
  "Images": { uk: "Картинки", it: "Immagini" },
  "Archives": { uk: "Архіви", it: "Archivi" },
  "Installers": { uk: "Інсталятори", it: "Installer" },
  "Code": { uk: "Код", it: "Codice" },
  "Torrents": { uk: "Торенти", it: "Torrent" },
  "Fonts": { uk: "Шрифти", it: "Font" },
  "Other": { uk: "Інше", it: "Altro" },
  "Sort {count} files in {place}": { uk: ["Розкласти {count} файл у папці {place}", "Розкласти {count} файли в папці {place}", "Розкласти {count} файлів у папці {place}"], it: "Ordinare {count} file in {place}" },
  "Sorted {count} files in {place}": { uk: ["Розкладено {count} файл у папці {place}", "Розкладено {count} файли в папці {place}", "Розкладено {count} файлів у папці {place}"], it: ["Ordinato {count} file in {place}", "Ordinati {count} file in {place}"] },
  "Move {count} items to {to}": { uk: ["Перемістити {count} елемент у {to}", "Перемістити {count} елементи в {to}", "Перемістити {count} елементів у {to}"], it: ["Spostare {count} elemento in {to}", "Spostare {count} elementi in {to}"] },
  "Moved {count} items to {to}": { uk: ["Переміщено {count} елемент у {to}", "Переміщено {count} елементи в {to}", "Переміщено {count} елементів у {to}"], it: ["Spostato {count} elemento in {to}", "Spostati {count} elementi in {to}"] },
  "Rename {path} → {to}": { uk: "Перейменувати {path} → {to}", it: "Rinominare {path} → {to}" },
  "Renamed {path} → {to}": { uk: "Перейменовано {path} → {to}", it: "Rinominato {path} → {to}" },
  "Move {count} items to the Recycle Bin": { uk: ["Перемістити {count} елемент у Кошик", "Перемістити {count} елементи в Кошик", "Перемістити {count} елементів у Кошик"], it: ["Spostare {count} elemento nel Cestino", "Spostare {count} elementi nel Cestino"] },
  "Moved {count} items to the Recycle Bin": { uk: ["Переміщено {count} елемент у Кошик", "Переміщено {count} елементи в Кошик", "Переміщено {count} елементів у Кошик"], it: ["Spostato {count} elemento nel Cestino", "Spostati {count} elementi nel Cestino"] },
  "Install {name}": { uk: "Встановити {name}", it: "Installare {name}" },
  "Installed {name}": { uk: "Встановлено {name}", it: "Installato {name}" },
  "Update {name}": { uk: "Оновити {name}", it: "Aggiornare {name}" },
  "Updated {name}": { uk: "Оновлено {name}", it: "Aggiornato {name}" },
  "Remove {name}": { uk: "Видалити {name}", it: "Rimuovere {name}" },
  "Removed {name}": { uk: "Видалено {name}", it: "Rimosso {name}" },
  "Switch to the dark theme": { uk: "Увімкнути темну тему", it: "Passare al tema scuro" },
  "Switched to the dark theme": { uk: "Увімкнено темну тему", it: "Tema scuro attivato" },
  "Switch to the light theme": { uk: "Увімкнути світлу тему", it: "Passare al tema chiaro" },
  "Switched to the light theme": { uk: "Увімкнено світлу тему", it: "Tema chiaro attivato" },
  "Switch the power plan to {name}": { uk: "Перемкнути план живлення на «{name}»", it: "Passare al piano energia «{name}»" },
  "Power plan: {name}": { uk: "План живлення: {name}", it: "Piano energia: {name}" },
  "Start {name} with the computer": { uk: "Запускати {name} разом із комп'ютером", it: "Avviare {name} con il computer" },
  "{name} starts with the computer": { uk: "{name} запускається разом із комп'ютером", it: "{name} si avvia con il computer" },
  "Don't start {name} with the computer": { uk: "Не запускати {name} разом із комп'ютером", it: "Non avviare {name} con il computer" },
  "{name} no longer starts with the computer": { uk: "{name} більше не запускається разом із комп'ютером", it: "{name} non si avvia più con il computer" },
  "{n} files still downloading are left alone.": { uk: ["{n} файл, який ще завантажується, не чіпаю.", "{n} файли, які ще завантажуються, не чіпаю.", "{n} файлів, які ще завантажуються, не чіпаю."], it: ["{n} file ancora in download resta dov'è.", "{n} file ancora in download restano dove sono."] },
  "You can undo the sort afterwards.": { uk: "Розкладання можна буде скасувати.", it: "Potrai annullare l'ordinamento." },
  "Undo": { uk: "Повернути як було", it: "Ripristina" },
  "They go to the Recycle Bin: you can restore them from there.": { uk: "Вони підуть у Кошик: звідти їх можна відновити.", it: "Vanno nel Cestino: puoi recuperarli da lì." },
  "Reason: {r}": { uk: "Причина: {r}", it: "Motivo: {r}" },
  "Publisher: {p}": { uk: "Видавець: {p}", it: "Editore: {p}" },
  "from {s}": { uk: "з {s}", it: "da {s}" },
  "Command": { uk: "Команда", it: "Comando" },
  "Windows may ask for administrator rights.": { uk: "Windows може попросити права адміністратора.", it: "Windows potrebbe chiedere i diritti di amministratore." },
  "The system will ask for your password.": { uk: "Система попросить твій пароль.", it: "Il sistema chiederà la tua password." },
  "Installing… this can take a few minutes.": { uk: "Встановлюю… це може зайняти кілька хвилин.", it: "Installo… può richiedere qualche minuto." },
  "Now: {x}": { uk: "Зараз: {x}", it: "Ora: {x}" },
  "dark": { uk: "темна", it: "scura" },
  "light": { uk: "світла", it: "chiara" },
  "It can be turned back on the same way.": { uk: "Так само можна буде увімкнути назад.", it: "Si può riattivare allo stesso modo." },
  "Computer": { uk: "Комп'ютер", it: "Computer" },
  "Let Lanterna help with this computer": { uk: "Дозволити Lanterna допомагати з цим комп'ютером", it: "Lascia che Lanterna aiuti con questo computer" },
  "Your folders (Downloads, Desktop, Documents, Pictures, Videos, Music), programs and a few safe settings. Lanterna looks on its own; whether it asks before a change (moving, the Recycle Bin, installing, a setting) depends on the mode below. File names and the files it opens go to the model in use.": { uk: "Твої папки (Завантаження, Робочий стіл, Документи, Зображення, Відео, Музика), програми й кілька безпечних налаштувань. Дивитися Lanterna може сама; чи питати перед зміною (переміщення, Кошик, встановлення, налаштування), каже режим нижче. Назви файлів і файли, які вона відкриває, отримує модель, що зараз працює.", it: "Le tue cartelle (Download, Scrivania, Documenti, Immagini, Video, Musica), i programmi e alcune impostazioni sicure. Lanterna guarda da sola; se chiedere prima di una modifica (spostare, il Cestino, installare, un'impostazione) lo decide la modalità qui sotto. I nomi dei file e i file che apre vanno al modello in uso." },
  "Thinking…": { uk: "Думаю…", it: "Sto pensando…" },
  "Writing the answer…": { uk: "Пишу відповідь…", it: "Sto scrivendo la risposta…" },
  "No folder": { uk: "Без папки", it: "Nessuna cartella" },
  "Push {count} files to {repo}": { uk: ["Запушити {count} файл у {repo}", "Запушити {count} файли в {repo}", "Запушити {count} файлів у {repo}"], it: "Fare push di {count} file su {repo}" },
  "Create the repository {name} on GitHub": { uk: "Створити репозиторій {name} на GitHub", it: "Creare il repository {name} su GitHub" },
  "branch {b}": { uk: "гілка {b}", it: "branch {b}" },
  "main branch": { uk: "основна гілка", it: "branch principale" },
  "Commit message": { uk: "Опис коміту", it: "Messaggio del commit" },
  "Files": { uk: "Файли", it: "File" },
  "Left out (look like passwords or keys, or too big):": { uk: "Не увійдуть (схожі на паролі чи ключі, або завеликі):", it: "Esclusi (sembrano password o chiavi, o troppo grandi):" },
  "Co-author: Lanterna Assistant": { uk: "Співавтор: Lanterna Assistant", it: "Coautore: Lanterna Assistant" },
  "private": { uk: "приватний", it: "privato" },
  "public": { uk: "публічний", it: "pubblico" },
  "Confirm opens GitHub with the form filled in: press “Create repository” there, then add it to Lanterna.": { uk: "«Підтвердити» відкриє GitHub із заповненою формою: натисни там «Create repository», а потім додай його в Lanterna.", it: "Conferma apre GitHub con il modulo compilato: premi “Create repository”, poi aggiungilo a Lanterna." },
  "Open on GitHub": { uk: "Відкрити на GitHub", it: "Apri su GitHub" },
  "Add it to Lanterna": { uk: "Додати в Lanterna", it: "Aggiungilo a Lanterna" },
  "Lets the assistant push files from the chat's folder to the repositories you choose, after you confirm each push. It can't delete repositories or change their settings.": { uk: "Асистент зможе пушити файли з папки чату в репозиторії, які ти вибереш, — кожен пуш після твого підтвердження. Видаляти репозиторії чи змінювати їхні налаштування він не може.", it: "L'assistente può fare push dei file dalla cartella della chat ai repository che scegli, dopo la tua conferma per ogni push. Non può eliminare repository né cambiarne le impostazioni." },
  "Type this code on GitHub:": { uk: "Введи цей код на GitHub:", it: "Inserisci questo codice su GitHub:" },
  "Open GitHub": { uk: "Відкрити GitHub", it: "Apri GitHub" },
  "Copy code": { uk: "Копіювати код", it: "Copia il codice" },
  "Drop files to attach them": { uk: "Відпусти файли, щоб додати їх", it: "Rilascia i file per allegarli" },
  "To the latest message": { uk: "До останнього повідомлення", it: "All'ultimo messaggio" },
  "Waiting for GitHub…": { uk: "Чекаю на GitHub…", it: "In attesa di GitHub…" },
  "Choose repositories": { uk: "Вибрати репозиторії", it: "Scegli i repository" },
  "Connected as @{account}": { uk: "Підключено як @{account}", it: "Connesso come @{account}" },
  "Every commit shows Lanterna Assistant next to you as a co-author. That is only a name on the commit, not access.": { uk: "У кожному коміті GitHub покаже Lanterna Assistant поруч із тобою як співавтора. Це лише ім'я в коміті, а не доступ.", it: "Ogni commit mostra Lanterna Assistant accanto a te come coautore. È solo un nome nel commit, non un accesso." },
  "The GitHub connector isn't set up in this version yet.": { uk: "Конектор GitHub у цій версії ще не налаштований.", it: "Il connettore GitHub non è ancora configurato in questa versione." },
  "The code expired. Press Connect again.": { uk: "Код застарів. Натисни «Підключити» ще раз.", it: "Il codice è scaduto. Premi di nuovo Connetti." },
  "GitHub was disconnected. Connect it again.": { uk: "GitHub відключився. Підключи його знову.", it: "GitHub si è disconnesso. Collegalo di nuovo." },
  "Disconnect forgets the sign-in on this computer. To remove the access on GitHub too: GitHub → Settings → Applications.": { uk: "«Відключити» забуває вхід на цьому комп'ютері. Щоб забрати доступ і на GitHub: GitHub → Settings → Applications.", it: "Disconnetti dimentica l'accesso su questo computer. Per rimuoverlo anche su GitHub: GitHub → Settings → Applications." },
  "New chats start with this folder; each chat can change it under the message box.": { uk: "З цією папкою починають нові чати; кожен чат може змінити її під полем вводу.", it: "Le nuove chat iniziano con questa cartella; ogni chat può cambiarla sotto il campo del messaggio." },
  "Lanterna can read and change files only in this folder.": { uk: "Lanterna читає і змінює файли тільки в цій папці.", it: "Lanterna legge e modifica file solo in questa cartella." },
  "Choose another folder…": { uk: "Вибрати іншу папку…", it: "Scegli un'altra cartella…" },
  "No folder for this chat": { uk: "Без папки для цього чату", it: "Nessuna cartella per questa chat" },
  "Same as in Settings: {name}": { uk: "Як у налаштуваннях: {name}", it: "Come nelle impostazioni: {name}" },
  "Same as in Settings (none)": { uk: "Як у налаштуваннях (без папки)", it: "Come nelle impostazioni (nessuna)" },
  "Folder path": { uk: "Шлях до папки", it: "Percorso della cartella" },
  "{left} of {limit} left": { uk: "лишилось {left} з {limit}", it: "ne restano {left} su {limit}" },
  "{n} requests today": { uk: ["{n} запит сьогодні", "{n} запити сьогодні", "{n} запитів сьогодні"], it: ["{n} richiesta oggi", "{n} richieste oggi"] },
  "Local model · no limits": { uk: "Локальна модель · без лімітів", it: "Modello locale · nessun limite" },
  "{m}: {left} of {limit} requests left ({period}). Resets in {t}.": { uk: "{m}: залишилось {left} з {limit} запитів ({period}). Скидається через {t}.", it: "{m}: restano {left} di {limit} richieste ({period}). Si azzera tra {t}." },
  "{m}: {n} requests today; the service doesn't say its limit.": { uk: ["{m}: {n} запит сьогодні; сервіс не каже свій ліміт.", "{m}: {n} запити сьогодні; сервіс не каже свій ліміт.", "{m}: {n} запитів сьогодні; сервіс не каже свій ліміт."], it: ["{m}: {n} richiesta oggi; il servizio non dice il suo limite.", "{m}: {n} richieste oggi; il servizio non dice il suo limite."] },
  "about — Google tells the exact number only when it is reached": { uk: "приблизно — точне число Google каже, тільки коли ліміт вичерпано", it: "circa — Google dice il numero esatto solo quando si raggiunge" },
  "per day": { uk: "на день", it: "al giorno" },
  "per minute": { uk: "на хвилину", it: "al minuto" },
  "per hour": { uk: "на годину", it: "all'ora" },
  "Click for all limits": { uk: "Натисни, щоб побачити всі ліміти", it: "Clicca per tutti i limiti" },
  "Steps ({n})": { uk: "Кроки ({n})", it: "Passaggi ({n})" },
  "This card has expired. Ask again.": { uk: "Ця картка застаріла. Попроси ще раз.", it: "Questa scheda è scaduta. Chiedi di nuovo." },
  "{n} characters": { uk: ["{n} символ", "{n} символи", "{n} символів"], it: ["{n} carattere", "{n} caratteri"] },
  "Folder in Google Drive: {f}": { uk: "Папка в Google Drive: {f}", it: "Cartella su Google Drive: {f}" },
  "Folder in Google Drive: My Drive": { uk: "Папка в Google Drive: Мій диск", it: "Cartella su Google Drive: Il mio Drive" },
  "as a Google Doc": { uk: "як Google Документ", it: "come documento Google" },
  "as a text file": { uk: "як текстовий файл", it: "come file di testo" },
  "Open in Google Drive": { uk: "Відкрити в Google Drive", it: "Apri su Google Drive" },
  "Connectors": { uk: "Конектори", it: "Connettori" },
  "Connect": { uk: "Підключити", it: "Collega" },
  "Disconnect": { uk: "Відключити", it: "Scollega" },
  "Connected": { uk: "Підключено", it: "Collegato" },
  "Connected as {account}": { uk: "Підключено як {account}", it: "Collegato come {account}" },
  "Lets the assistant create folders and save files in your Google Drive, after you confirm each one. It sees only what it created itself.": { uk: "Помічник зможе створювати папки й зберігати файли у твоєму Google Drive після того, як ти підтвердиш кожну дію. Він бачить тільки те, що створив сам.", it: "L'assistente potrà creare cartelle e salvare file nel tuo Google Drive, dopo che confermi ogni azione. Vede solo ciò che ha creato lui." },
  "Google Drive was disconnected. Connect it again.": { uk: "Google Drive відключено. Підключи його знову.", it: "Google Drive è stato scollegato. Collegalo di nuovo." },
  // the chat list: a "⋯" menu on every chat (pin, rename, delete)
  "Pinned": { uk: "Закріплені", it: "Fissate" },
  "Chat options": { uk: "Дії з розмовою", it: "Opzioni della chat" },
  "Pin to top": { uk: "Закріпити вгорі", it: "Fissa in alto" },
  "Unpin": { uk: "Відкріпити", it: "Non fissare più" },
  "Rename": { uk: "Перейменувати", it: "Rinomina" },
  "Rename chat": { uk: "Перейменувати розмову", it: "Rinomina la chat" },
  // the chat's memory (1.1.12b18): notes and files the model sees with every message
  "Chat memory": { uk: "Пам'ять розмови", it: "Memoria della chat" },
  "Notes": { uk: "Нотатки", it: "Note" },
  "New file": { uk: "Новий файл", it: "Nuovo file" },
  "File name": { uk: "Назва файлу", it: "Nome del file" },
  "No files yet.": { uk: "Файлів ще немає.", it: "Ancora nessun file." },
  "Add a file": { uk: "Додати файл", it: "Aggiungi un file" },
  "Delete this file?": { uk: "Видалити цей файл?", it: "Eliminare questo file?" },
  "Couldn't save. Try again.": { uk: "Не вдалося зберегти. Спробуй ще раз.", it: "Non sono riuscita a salvare. Riprova." },
  "It's too long: up to {n} characters.": { uk: "Задовго: щонайбільше {n} символів.", it: "È troppo lungo: al massimo {n} caratteri." },
  "A file with this name is already here.": { uk: "Файл із такою назвою вже є.", it: "C'è già un file con questo nome." },
  "Only text files, documents and PDFs can be kept here.": { uk: "Тут можна тримати лише текстові файли, документи й PDF.", it: "Qui si possono tenere solo file di testo, documenti e PDF." },
  "There can be up to {n} files here.": { uk: "Тут може бути щонайбільше {n} файлів.", it: "Qui possono esserci al massimo {n} file." },
  "Lanterna keeps here what this chat must not forget: where you are, goals, decisions. It sees this with every message, and you can change it.": { uk: "Тут Lanterna тримає те, що ця розмова не має забути: де ти зараз, цілі, рішення. Вона бачить це з кожним повідомленням, а ти можеш це змінити.", it: "Qui Lanterna tiene ciò che questa chat non deve dimenticare: a che punto sei, obiettivi, decisioni. Lo vede a ogni messaggio, e tu puoi cambiarlo." },
  "Records Lanterna sees with every message, like a training diary or a plan.": { uk: "Записи, які Lanterna бачить з кожним повідомленням: наприклад, щоденник тренувань чи план.", it: "Testi che Lanterna vede a ogni messaggio, come un diario di allenamento o un piano." },
  "Chat name": { uk: "Назва розмови", it: "Nome della chat" },
  // for screen readers (NVDA, Narrator, Orca): buttons with a name, and what happens is said aloud
  "Send": { uk: "Надіслати", it: "Invia" },
  "Lanterna answered:": { uk: "Відповідь Lanterna:", it: "Risposta di Lanterna:" },
  "A change is waiting for your Confirm.": { uk: "Зміна чекає, поки ти натиснеш «Підтвердити».", it: "Una modifica aspetta la tua conferma." },
  "Stop (Esc)": { uk: "Зупинити (Esc)", it: "Ferma (Esc)" },
  "Stopped.": { uk: "Зупинено.", it: "Fermata." },
  "Text size": { uk: "Розмір тексту", it: "Dimensione del testo" },
  "Text size: {n}%": { uk: "Розмір тексту: {n}%", it: "Dimensione del testo: {n}%" },
  "Ctrl+= and Ctrl+− change it too.": { uk: "Ще можна натиснути Ctrl+= або Ctrl+−.", it: "Funzionano anche Ctrl+= e Ctrl+−." },
  // the empty chat: five numbered things to try (a name, then the example a click sends)
  "Disk": { uk: "Диск", it: "Disco" },
  "Explain": { uk: "Пояснити", it: "Spiega" },
  "Weather": { uk: "Погода", it: "Meteo" },
  "Plan": { uk: "Спланувати", it: "Pianifica" },
  "What takes up space on my disk?": { uk: "Що займає місце на диску?", it: "Cosa occupa spazio sul mio disco?" },
  // the disk above an answer (pc_disk), sizes on the cards
  "KB": { uk: "КБ", it: "KB" },
  "MB": { uk: "МБ", it: "MB" },
  "Disk {d}": { uk: "Диск {d}", it: "Disco {d}" },
  "{free} free of {total}": { uk: "Вільно {free} з {total}", it: "{free} liberi su {total}" },
  "almost full": { uk: "майже повний", it: "quasi pieno" },
  "Files right on the disk": { uk: "Файли просто на диску", it: "File direttamente sul disco" },
  "Explanations": { uk: "Пояснення", it: "Spiegazioni" },
  "Safety": { uk: "Безпека", it: "Sicurezza" },
  "Fixes": { uk: "Виправлення", it: "Riparazioni" },
  "A game or a program doesn't work? Find the cause": { uk: "Гра чи програма не працює? Знайти причину", it: "Un gioco o un programma non funziona? Trova la causa" },
  "Doesn't work:": { uk: "Не працює:", it: "Non funziona:" },
  "Name the game or program and say what goes wrong. Lanterna looks for the cause first, then offers a fix on a card.": { uk: "Напиши назву гри чи програми і що з нею не так. Lanterna спершу шукає причину, а потім пропонує виправлення на картці.", it: "Scrivi il nome del gioco o del programma e cosa non va. Lanterna cerca prima la causa, poi propone una correzione su una scheda." },
  "Explain simply why the sky is blue": { uk: "Поясни простими словами, чому небо блакитне", it: "Spiegami in modo semplice perché il cielo è azzurro" },
  "Used": { uk: "Зайнято", it: "Occupato" },
  "Not counted": { uk: "Не пораховано", it: "Non contato" },
  "Still counting: the sizes are at least these.": { uk: "Ще рахую: розміри щонайменше такі.", it: "Sto ancora contando: le dimensioni sono almeno queste." },
  "{p}% of the disk": { uk: "{p}% диска", it: "{p}% del disco" },
  "of {total}": { uk: "з {total}", it: "su {total}" },
  "No tab": { uk: "Немає вкладки", it: "Nessuna scheda" },
  "Record my steps": { uk: "Записати мої кроки", it: "Registra i miei passi" },
  "No steps were recorded.": { uk: "Жодного кроку не записано.", it: "Non è stato registrato nessun passo." },
  "Do the steps in the tab, then press Stop recording.": { uk: "Зроби кроки у вкладці, потім натисни «Зупинити запис».", it: "Fai i passi nella scheda, poi premi Ferma la registrazione." },
  "About this text from «{title}»:": { uk: "Про цей текст зі сторінки «{title}»:", it: "Su questo testo da «{title}»:" },
  "About this link: {url}": { uk: "Про це посилання: {url}", it: "Su questo link: {url}" },
  "About the page «{title}»:": { uk: "Про сторінку «{title}»:", it: "Sulla pagina «{title}»:" },
  "Shortcuts": { uk: "Швидкі команди", it: "Scorciatoie" },
  "New shortcut": { uk: "Нова швидка команда", it: "Nuova scorciatoia" },
  "No shortcuts yet: make one": { uk: "Швидких команд ще немає: створи першу", it: "Ancora nessuna scorciatoia: creane una" },
  "Edit the shortcut": { uk: "Змінити швидку команду", it: "Modifica la scorciatoia" },
  "Lanterna wrote down your steps. Give them a name: typing / and the name does them again.": { uk: "Lanterna записала твої кроки. Дай їм назву: тоді / з цією назвою повторить їх.", it: "Lanterna ha annotato i tuoi passi. Dagli un nome: scrivendo / e il nome li rifà." },
  "Name (you type it after /)": { uk: "Назва (її пишеш після /)", it: "Nome (lo scrivi dopo /)" },
  "for example: homework": { uk: "наприклад: домашка", it: "per esempio: compiti" },
  "What Lanterna should do": { uk: "Що має зробити Lanterna", it: "Cosa deve fare Lanterna" },
  "Give the shortcut a name and what it should do.": { uk: "Дай швидкій команді назву й напиши, що вона має робити.", it: "Dai alla scorciatoia un nome e scrivi cosa deve fare." },
  "Saved: type /{name} in the message box.": { uk: "Збережено: напиши /{name} у полі повідомлення.", it: "Salvato: scrivi /{name} nella casella del messaggio." },
  "No shortcuts yet.": { uk: "Швидких команд ще немає.", it: "Ancora nessuna scorciatoia." },
  "Chrome": { uk: "Chrome", it: "Chrome" },
  "A shortcut is a message you save once and call with / and its name in the message box. Lanterna can also write one from the steps you do in Chrome (the record button in its side panel).": { uk: "Швидка команда — це повідомлення, яке ти зберігаєш один раз і викликаєш у полі повідомлення через / і її назву. Lanterna може й сама написати таку команду з кроків, які ти робиш у Chrome (кнопка запису в її бічній панелі).", it: "Una scorciatoia è un messaggio che salvi una volta e richiami con / e il suo nome nella casella del messaggio. Lanterna può anche scriverne una dai passi che fai in Chrome (il pulsante di registrazione nel suo pannello laterale)." },
  "From {site}": { uk: "З {site}", it: "Da {site}" },
  "Text": { uk: "Текст", it: "Testo" },
  "Fields": { uk: "Поля", it: "Campi" },
  "Script": { uk: "Скрипт", it: "Script" },
  "File: {f}": { uk: "Файл: {f}", it: "File: {f}" },
  "Mode: {m} · Settings → Chrome": { uk: "Режим: {m} · Налаштування → Chrome", it: "Modalità: {m} · Impostazioni → Chrome" },
  "Lanterna waits for your answer.": { uk: "Lanterna чекає на твою відповідь.", it: "Lanterna aspetta la tua risposta." },
  "Don't allow": { uk: "Не дозволяти", it: "Non consentire" },
  "Allow on this site": { uk: "Дозволити на цьому сайті", it: "Consenti su questo sito" },
  "Allow": { uk: "Дозволити", it: "Consenti" },
  "Allowed on {site}": { uk: "Дозволено на {site}", it: "Consentito su {site}" },
  "Allowed": { uk: "Дозволено", it: "Consentito" },
  "Not allowed": { uk: "Не дозволено", it: "Non consentito" },
  "It sends, publishes or confirms something.": { uk: "Це щось надсилає, публікує або підтверджує.", it: "Invia, pubblica o conferma qualcosa." },
  "It deletes or removes something.": { uk: "Це щось видаляє або прибирає.", it: "Elimina o rimuove qualcosa." },
  "It downloads a file to this computer.": { uk: "Це завантажує файл на цей комп'ютер.", it: "Scarica un file su questo computer." },
  "It sends a form.": { uk: "Це надсилає форму.", it: "Invia un modulo." },
  "It gives a site access to your account or data.": { uk: "Це дає сайту доступ до твого акаунта або даних.", it: "Dà a un sito l'accesso al tuo account o ai tuoi dati." },
  "It installs something.": { uk: "Це щось встановлює.", it: "Installa qualcosa." },
  "It signs in to a site.": { uk: "Це вхід на сайт.", it: "Accede a un sito." },
  "It opens a page of this computer or of the home network.": { uk: "Це відкриває сторінку цього комп'ютера або домашньої мережі.", it: "Apre una pagina di questo computer o della rete di casa." },
  "It gives a file from this computer to the site.": { uk: "Це передає сайту файл із цього комп'ютера.", it: "Dà al sito un file di questo computer." },
  "The script can change the page or send data.": { uk: "Скрипт може змінити сторінку або надіслати дані.", it: "Lo script può cambiare la pagina o inviare dati." },
  "A key that can do something on this site (send, delete…).": { uk: "Клавіша, яка може щось зробити на цьому сайті (надіслати, видалити…).", it: "Un tasto che può fare qualcosa su questo sito (inviare, eliminare…)." },
  "It closes a tab Lanterna didn't open.": { uk: "Це закриває вкладку, яку Lanterna не відкривала.", it: "Chiude una scheda che Lanterna non ha aperto." },
  "A bank, payment, crypto or government site.": { uk: "Сайт банку, оплати, криптовалюти або держустанови.", it: "Un sito di banca, pagamenti, cripto o pubblica amministrazione." },
  "A card before every action in Chrome. «Allow on this site» lets ordinary actions there go on without asking.": { uk: "Картка перед кожною дією в Chrome. «Дозволити на цьому сайті» пускає звичайні дії там без запитань.", it: "Una scheda prima di ogni azione in Chrome. «Consenti su questo sito» lascia andare lì le azioni normali senza chiedere." },
  "Reading, clicking, typing and scrolling go on at once. Sending, publishing, deleting, downloads and giving access ask first.": { uk: "Читання, натискання, введення тексту й прокручування відбуваються одразу. Надсилання, публікація, видалення, завантаження й надання доступу спершу питають.", it: "Leggere, cliccare, scrivere e scorrere avvengono subito. Inviare, pubblicare, eliminare, scaricare e dare accesso chiedono prima." },
  "No cards in Chrome. Lanterna still never types passwords or card details, never buys or pays, never makes accounts or solves CAPTCHAs.": { uk: "Без карток у Chrome. Lanterna все одно ніколи не вводить паролі чи дані карток, нічого не купує й не оплачує, не створює акаунтів і не розв'язує капчі.", it: "Nessuna scheda in Chrome. Lanterna comunque non scrive mai password o dati delle carte, non compra né paga, non crea account e non risolve CAPTCHA." },
  "Open chrome://extensions in Chrome and turn on Developer mode (top right).": { uk: "Відкрий chrome://extensions у Chrome і ввімкни «Режим розробника» (угорі праворуч).", it: "Apri chrome://extensions in Chrome e attiva Modalità sviluppatore (in alto a destra)." },
  "Press «Load unpacked» and choose the folder the button below opens.": { uk: "Натисни «Завантажити розпаковане розширення» й вибери папку, яку відкриває кнопка нижче.", it: "Premi «Carica estensione non pacchettizzata» e scegli la cartella che apre il pulsante qui sotto." },
  "Leave Developer mode on: without it Chrome turns off extensions loaded from a folder, Lanterna's too.": { uk: "Не вимикай «Режим розробника»: без нього Chrome вимикає розширення, завантажені з папки, і Lanterna теж.", it: "Lascia attiva Modalità sviluppatore: senza, Chrome disattiva le estensioni caricate da una cartella, anche quella di Lanterna." },
  "Pin Lanterna on Chrome's toolbar: its button (or Alt+L) opens Lanterna next to the page.": { uk: "Закріпи Lanterna на панелі Chrome: її кнопка (або Alt+L) відкриває Lanterna поруч зі сторінкою.", it: "Fissa Lanterna nella barra di Chrome: il suo pulsante (o Alt+L) apre Lanterna accanto alla pagina." },
  "Connected: {b}": { uk: "Підключено: {b}", it: "Collegato: {b}" },
  "Not connected yet": { uk: "Ще не підключено", it: "Non ancora collegato" },
  "None yet.": { uk: "Поки жодного.", it: "Ancora nessuno." },
  "None.": { uk: "Жодного.", it: "Nessuno." },
  "Let Lanterna work in Chrome": { uk: "Дозволити Lanterna працювати в Chrome", it: "Lascia che Lanterna lavori in Chrome" },
  "With Lanterna's extension it can read pages, click, type and fill forms in your Chrome, in the tabs you see. Lanterna must be running (in the tray is enough).": { uk: "З розширенням Lanterna вона може читати сторінки, натискати, писати й заповнювати форми у твоєму Chrome, у вкладках, які ти бачиш. Lanterna має бути запущена (досить, щоб була в треї).", it: "Con l'estensione di Lanterna può leggere pagine, cliccare, scrivere e compilare moduli nel tuo Chrome, nelle schede che vedi. Lanterna deve essere in esecuzione (basta che sia nell'area di notifica)." },
  "Tab in front: {t}": { uk: "Вкладка спереду: {t}", it: "Scheda in primo piano: {t}" },
  "Open the extension's folder": { uk: "Відкрити папку розширення", it: "Apri la cartella dell'estensione" },
  "How much Lanterna asks first in Chrome": { uk: "Як часто Lanterna питає перед дією в Chrome", it: "Quanto chiede Lanterna prima di agire in Chrome" },
  "The same as on the computer": { uk: "Так само, як на комп'ютері", it: "Come sul computer" },
  "One mode for changes on this computer and for Chrome.": { uk: "Один режим для змін на цьому комп'ютері й для Chrome.", it: "Una sola modalità per le modifiche su questo computer e per Chrome." },
  "Sites allowed without asking (Ask first mode)": { uk: "Сайти, де можна без запитань (режим «Питати спершу»)", it: "Siti consentiti senza chiedere (modalità Chiedi prima)" },
  "Sites Lanterna never touches": { uk: "Сайти, яких Lanterna ніколи не торкається", it: "Siti che Lanterna non tocca mai" },
  "for example: mybank.com": { uk: "наприклад: mybank.com", it: "per esempio: mybank.com" },
  "This isn't a site's address.": { uk: "Це не адреса сайту.", it: "Questo non è l'indirizzo di un sito." },
  "Connect Chrome": { uk: "Підключити Chrome", it: "Collega Chrome" },
  "Lanterna lets a new Chrome connect for the next 2 minutes: open Lanterna's panel in Chrome.": { uk: "Наступні 2 хвилини Lanterna прийме новий Chrome: відкрий панель Lanterna в Chrome.", it: "Per i prossimi 2 minuti Lanterna accetta un nuovo Chrome: apri il pannello di Lanterna in Chrome." },
  // Settings → Local models → Hugging Face (1.1.11b11)
  "More models from Hugging Face": { uk: "Більше моделей з Hugging Face", it: "Altri modelli da Hugging Face" },
  "The models people use now, as on huggingface.co: a search, the size of each file and whether it runs on this computer. Ollama downloads the one you pick.": { uk: "Моделі, якими люди користуються зараз, як на huggingface.co: пошук, розмір кожного файлу і чи піде він на цьому комп'ютері. Вибраний файл завантажує Ollama.", it: "I modelli che si usano adesso, come su huggingface.co: una ricerca, la dimensione di ogni file e se gira su questo computer. Il file scelto lo scarica Ollama." },
  "Search models, e.g. qwen, gemma, llama": { uk: "Пошук моделей, напр. qwen, gemma, llama", it: "Cerca modelli, ad es. qwen, gemma, llama" },
  "Sort": { uk: "Сортування", it: "Ordina" },
  "Trending": { uk: "У тренді", it: "Di tendenza" },
  "Most downloaded": { uk: "Найбільше завантажень", it: "Più scaricati" },
  "Most liked": { uk: "Найбільше вподобань", it: "Più apprezzati" },
  "Recently updated": { uk: "Нещодавно оновлені", it: "Aggiornati di recente" },
  "Only the ones that run on this computer": { uk: "Лише ті, що підуть на цьому комп'ютері", it: "Solo quelli che girano su questo computer" },
  "Choose a size": { uk: "Вибрати розмір", it: "Scegli la dimensione" },
  "Size": { uk: "Розмір", it: "Dimensione" },
  "Fast: fits the graphics card": { uk: "Швидко: вміщається у відеокарту", it: "Veloce: entra nella scheda video" },
  "Runs, but slower: uses the computer's memory": { uk: "Піде, але повільніше: через пам'ять комп'ютера", it: "Gira, ma più lentamente: usa la memoria del computer" },
  "Too big for this computer": { uk: "Завелика для цього комп'ютера", it: "Troppo grande per questo computer" },
  "fast": { uk: "швидко", it: "veloce" },
  "slower": { uk: "повільніше", it: "più lento" },
  "too big": { uk: "завелика", it: "troppo grande" },
  "Photos too": { uk: "Розуміє й фото", it: "Capisce anche le foto" },
  "Open on Hugging Face": { uk: "Відкрити на Hugging Face", it: "Apri su Hugging Face" },
  "Likes": { uk: "Вподобання", it: "Mi piace" },
  "Updated": { uk: "Оновлено", it: "Aggiornato" },
  "Loading…": { uk: "Завантажую…", it: "Carico…" },
  "Couldn't reach Hugging Face. Check the internet and try again.": { uk: "Не вдалося зв'язатися з Hugging Face. Перевір інтернет і спробуй ще раз.", it: "Impossibile raggiungere Hugging Face. Controlla internet e riprova." },
  "Hugging Face asks to wait a little. Try again in a minute.": { uk: "Hugging Face просить трохи зачекати. Спробуй за хвилину.", it: "Hugging Face chiede di aspettare un po'. Riprova tra un minuto." },
  "This model needs a Hugging Face account, so Lanterna can't download it.": { uk: "Ця модель потребує облікового запису Hugging Face, тож Lanterna не може її завантажити.", it: "Questo modello richiede un account Hugging Face, quindi Lanterna non può scaricarlo." },
  "This model is no longer on Hugging Face.": { uk: "Цієї моделі вже немає на Hugging Face.", it: "Questo modello non è più su Hugging Face." },
  "Couldn't load the list: {error}": { uk: "Не вдалося завантажити список: {error}", it: "Impossibile caricare l'elenco: {error}" },
  "Some models are hidden because they don't fit this computer. Untick the box to see them.": { uk: "Деякі моделі приховано, бо вони не підуть на цьому комп'ютері. Зніми позначку, щоб їх побачити.", it: "Alcuni modelli sono nascosti perché non girano su questo computer. Togli la spunta per vederli." },
  "No file of this model can be downloaded through Ollama.": { uk: "Жоден файл цієї моделі не можна завантажити через Ollama.", it: "Nessun file di questo modello si può scaricare con Ollama." },
  "Start Ollama to download models.": { uk: "Щоб завантажувати моделі, запусти Ollama.", it: "Per scaricare i modelli, avvia Ollama." },
  // your own helpers: only the window says these
  "A helper is a role you write yourself: for example a chef, an English teacher or a fitness coach. Sync takes it to your other computers too.": { uk: "Помічник — це роль, яку ти описуєш власноруч: наприклад, кухар, учитель англійської чи фітнес-тренер. Синхронізація перенесе її й на інші твої комп'ютери.", it: "Un assistente è un ruolo che scrivi tu: per esempio un cuoco, un insegnante di inglese o un personal trainer. La sincronizzazione lo porta anche sugli altri tuoi computer." },
  "Change this helper": { uk: "Змінити цього помічника", it: "Modifica questo assistente" },
  "No helpers yet.": { uk: "Помічників поки немає.", it: "Nessun assistente per ora." },
  "Question {n}": { uk: "Запитання {n}", it: "Domanda {n}" },
  "Your own helper.": { uk: "Твій власний помічник.", it: "Un tuo assistente." },
  "«{name}» answers in this chat.": { uk: "У цьому чаті відповідає «{name}».", it: "In questa chat risponde «{name}»." },
  "Pick a question or write your own.": { uk: "Вибери запитання або напиши своє.", it: "Scegli una domanda o scrivi la tua." },
  "Lanterna downloads only the files that changed, checks each one, puts them in place and opens again by itself. Your chats, settings and keys stay as they are.": { uk: "Lanterna завантажить тільки змінені файли, перевірить кожен, поставить їх на місце й сама відкриється знову. Чати, налаштування й ключі залишаться як є.", it: "Lanterna scarica solo i file cambiati, controlla ognuno, li mette al loro posto e si riapre da sola. Chat, impostazioni e chiavi restano come sono." },
  "Lanterna downloads the update, checks it and installs it over this version. Lanterna is installed for all users here, so Windows asks for permission: choose Yes. Then Lanterna opens again. Your chats, settings and keys stay as they are.": { uk: "Lanterna завантажить оновлення, перевірить його й встановить поверх цієї версії. Тут Lanterna встановлена для всіх користувачів, тож Windows попросить дозволу: вибери «Так». Потім Lanterna відкриється знову. Чати, налаштування й ключі залишаться як є.", it: "Lanterna scarica l'aggiornamento, lo controlla e lo installa sopra questa versione. Qui Lanterna è installata per tutti gli utenti, quindi Windows chiede il permesso: scegli Sì. Poi Lanterna si riapre. Chat, impostazioni e chiavi restano come sono." },
  "Checking which files changed…": { uk: "Перевіряю, які файли змінилися…", it: "Controllo quali file sono cambiati…" },
  "Done. Lanterna opens again…": { uk: "Готово. Lanterna відкривається знову…", it: "Fatto. Lanterna si riapre…" },
  "Windows asks for permission to install: choose Yes. Lanterna will close and open again.": { uk: "Windows просить дозволу на встановлення: вибери «Так». Lanterna закриється й відкриється знову.", it: "Windows chiede il permesso di installare: scegli Sì. Lanterna si chiuderà e si riaprirà." },
  "Downloading the changed files… {done} of {total} MB": { uk: "Завантажую змінені файли… {done} з {total} МБ", it: "Scarico i file cambiati… {done} di {total} MB" },
  "Saved as your helper «{name}» and picked for this chat.": { uk: "Збережено як твого помічника «{name}» і вибрано для цього чату.", it: "Salvato come tuo assistente «{name}» e scelto per questa chat." },
  "Your helper «{name}» is changed and picked for this chat.": { uk: "Твого помічника «{name}» змінено, і він вибраний для цього чату.", it: "Il tuo assistente «{name}» è cambiato ed è scelto per questa chat." },
  "Look at it before sending": { uk: "Переглянути перед надсиланням", it: "Guardalo prima di inviare" },
  "changed": { uk: "змінено", it: "modificato" },
  "A photo goes to the model made smaller, 1024 pixels on its long side.": { uk: "Фото йде до моделі зменшеним: 1024 пікселі по довшій стороні.", it: "La foto va al modello rimpicciolita: 1024 pixel sul lato lungo." },
  "Lanterna turns the sound into text first, and the model reads that text.": { uk: "Спершу Lanterna перетворює звук на текст, і модель читає цей текст.", it: "Lanterna trasforma prima il suono in testo, e il modello legge quel testo." },
  "Back to the original": { uk: "Повернути як було", it: "Torna all'originale" },
  "This is the text the model reads from this file.": { uk: "Це текст, який модель прочитає з цього файлу.", it: "Questo è il testo che il modello legge da questo file." },
  "Reading…": { uk: "Читаю…", it: "Leggo…" },
  "There is no preview for this kind of file.": { uk: "Для такого файлу перегляду немає.", it: "Per questo tipo di file non c'è anteprima." },
  "Remove from the message": { uk: "Прибрати з повідомлення", it: "Togli dal messaggio" },
  "Too long to change here: the start is shown.": { uk: "Задовгий, щоб змінювати тут: показано початок.", it: "Troppo lungo per modificarlo qui: ne vedi l'inizio." },
  "Lines: {n}": { uk: "Рядків: {n}", it: "Righe: {n}" },
  "Characters: {n}": { uk: "Символів: {n}", it: "Caratteri: {n}" },
  "This file can't be read.": { uk: "Цей файл не вдається прочитати.", it: "Questo file non si riesce a leggere." },
  "This PDF has no text (it is a scan): its first pages go to the model as pictures.": { uk: "У цьому PDF немає тексту (це скан): його перші сторінки підуть до моделі як картинки.", it: "Questo PDF non ha testo (è una scansione): le prime pagine vanno al modello come immagini." },
  "the whole file goes": { uk: "піде весь файл", it: "va tutto il file" },
  "only the parts that fit your question go": { uk: "підуть лише частини, що стосуються питання", it: "vanno solo le parti che servono alla domanda" },
  "This backup also has your settings: language, models, voice, how much Lanterna asks first and the rest.": { uk: "У цій копії є й твої налаштування: мова, моделі, голос, як часто Lanterna питає дозволу та інше.", it: "Questo backup ha anche le tue impostazioni: lingua, modelli, voce, quanto Lanterna chiede prima e il resto." },
  "Bring back the settings": { uk: "Повернути налаштування", it: "Ripristina le impostazioni" },
  "And {n} more.": { uk: "І ще {n}.", it: "E altri {n}." },
  "Open the chat": { uk: "Відкрити чат", it: "Apri la chat" },
  "It didn't answer in time lately, so Lanterna asks the others for {t}. Its limit isn't used up.": { uk: "Останнім часом вона не відповідала вчасно, тож {t} Lanterna питає інші. Її ліміт не вичерпано.", it: "Di recente non ha risposto in tempo, quindi per {t} Lanterna chiede agli altri. Il suo limite non è esaurito." },
  "It runs code written right in the command, which can do anything.": { uk: "Вона виконує код, написаний прямо в команді, а він може зробити що завгодно.", it: "Esegue codice scritto direttamente nel comando, che può fare qualsiasi cosa." },
  "Lanterna doesn't know this command well, so it asks every time.": { uk: "Lanterna не знає цієї команди достатньо добре, тому питає щоразу.", it: "Lanterna non conosce abbastanza bene questo comando, quindi chiede ogni volta." },
  "It runs a file Lanterna has just written, which you haven't seen yet.": { uk: "Вона запускає щойно написаний Lanterna файл, який ще ніхто не переглядав.", it: "Esegue un file che Lanterna ha appena scritto e che non hai ancora visto." },
  "Lanterna doesn't know this command well, so it asks once in this chat.": { uk: "Lanterna не надто добре знає цю команду, тому питає один раз у цьому чаті.", it: "Lanterna non conosce bene questo comando, quindi lo chiede una volta in questa chat." },
  "It overwrites what is already on the server (a forced push), so it asks every time.": { uk: "Вона перезаписує те, що вже є на сервері (примусовий push), тому питає щоразу.", it: "Sovrascrive quello che c'è già sul server (un push forzato), quindi chiede ogni volta." },
};
let LANG = "en";
let S = null;          // backend state (declared before t(), which reads its strings)
// which form a whole number takes, as CLDR counts (the same as i18n.plural): 0 = one; uk and pl: 1 = few
// (2-4, but not 12-14), 2 = many; the other languages: 1 = everything but one (French: 0 is one too)
const plural = c => {
  const n = Math.abs(Math.trunc(typeof c === "number" ? c : +String(c ?? "").replace(/\D/g, "") || 0)), d = n % 10, h = n % 100;
  if (LANG === "uk" || LANG === "pl") return (LANG === "pl" ? n === 1 : d === 1 && h !== 11) ? 0 : d >= 2 && d <= 4 && (h < 12 || h > 14) ? 1 : 2;
  return n === 1 || (n === 0 && LANG === "fr") ? 0 : 1;
};
// a string with a count has a list of forms ("1 file", "2 files"; "1 файл", "3 файли", "5 файлів"): the n
// (or count) picks one and is written as the language writes numbers; English forms come in S.strings too
const t = (s, vars = {}) => {
  let out = (LANG !== "en" && STR[s] && STR[s][LANG]) || (S && S.strings && S.strings[s]) || s;
  if (Array.isArray(out)) {
    const k = "n" in vars ? "n" : "count", c = vars[k];
    out = out[Math.min(plural(c), out.length - 1)];
    vars = { ...vars, [k]: typeof c === "number" ? c.toLocaleString(LANG) : c };
  }
  for (const [k, v] of Object.entries(vars)) out = out.split("{" + k + "}").join(v);
  return out;
};
// words that stand as a line of their own start with a capital ("відпочиває, …" → "Відпочиває, …")
const capital = s => String(s).charAt(0).toLocaleUpperCase(LANG) + String(s).slice(1);

// ---------------------------------------------------------------- tiny helpers
const $ = (sel, root = document) => root.querySelector(sel);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const icon = (id, cls = "i") => `<svg class="${cls}"><use href="#i-${id}"/></svg>`;
const h = html => { const d = document.createElement("div"); d.innerHTML = html.trim(); return d.firstElementChild; };

// motion: short and light (only what the graphics card moves by itself); none when the system asks for less motion
const CALM = window.matchMedia ? matchMedia("(prefers-reduced-motion: reduce)") : { matches: false };
const EASE = "cubic-bezier(.2, .7, .2, 1)";   // the same as --ease in style.css
const motion = (el, frames, ms = 320) => { if (el && el.animate && !CALM.matches) el.animate(frames, { duration: ms, easing: EASE }); };
// the lantern, drawn flat in the page: a line frame, the glass and the flame in the lantern's light (the same as the boot screen)
const lamp = () => `<svg class="lamp-svg" viewBox="0 0 24 24" aria-hidden="true">
  <rect class="lp-glass" x="8" y="8" width="8" height="10" rx="2.5"/><path class="lp-frame" d="M9.5 5.5v-1a2.5 2.5 0 0 1 5 0v1"/>
  <rect class="lp-frame" x="7" y="5.5" width="10" height="2.5" rx="1"/><rect class="lp-frame" x="8" y="8" width="8" height="10" rx="2.5"/>
  <path class="lp-flame" d="M12 10.2c1.6 1.8 2.4 3 2.4 4.2a2.4 2.4 0 0 1-4.8 0c0-1.2.8-2.4 2.4-4.2z"/>
  <rect class="lp-frame" x="7" y="18" width="10" height="2.5" rx="1"/></svg>`;
// the big lantern of the first screens and About: it stands still (only the small one in "Thinking…" breathes)
const heroLamp = () => `<div class="hero-logo">${lamp()}</div>`;

// ---------------------------------------------------------------- formulas
// Models write formulas in LaTeX: $…$ or \(…\) inside a sentence, $$…$$ or \[…\] on a line of their own. KaTeX
// (ui/katex.js, works offline) draws them; without it, or when the TeX is broken, a formula stays as written.
const TEX = new Map();                     // drawn formulas: an answer is drawn again with every new piece of it
function tex(src, display) {
  const key = (display ? "D" : "I") + src;
  if (!TEX.has(key)) {
    let out = null;
    try {
      out = katex.renderToString(src, { displayMode: display, throwOnError: true, strict: "ignore", trust: false, maxSize: 20, maxExpand: 300 });
    } catch (e) { /* no KaTeX, or TeX it can't read */ }
    if (TEX.size > 500) TEX.clear();
    TEX.set(key, out);
  }
  return TEX.get(key);
}

// Cuts the formulas out of a piece of an answer: each becomes a mark (n), its drawing goes to found[n],
// so Markdown doesn't touch the _ * \ | inside. "$5 and $10" stay money: no space right inside a $…$ pair, no letter
// or digit right before it, no digit right after it, and no word in one that starts with a digit and has a space
// ("$10, oppure 5$" is money; $3x + 2 = 11$ and $10\text{ metri}$ are formulas). `code` stays as it is. \$ is a $.
// (The terminal finds them the same way: lanterna/mathtext.py.)
const moneyLike = body => /^\d/.test(body) && /\s/.test(body) && /\p{L}{3}/u.test(body.replace(/\\[a-zA-Z]+\s*(\{[^{}]*\})?/g, " "));
function cutMath(s, found) {
  let out = "", i = 0;
  const mark = (src, display, raw) => {
    const html = tex(src.trim(), display);
    found.push(html === null ? { html: esc(raw), block: false } : { html, block: display });
    out += `${found.length - 1}`;
  };
  const twoLines = body => /\n[ \t]*\n/.test(body);      // a blank line inside: not a formula
  while (i < s.length) {
    const c = s[i], d = s[i + 1] || "";
    if (c === "`") {
      const run = /^`+/.exec(s.slice(i))[0], end = s.indexOf(run, i + run.length), nl = s.indexOf("\n", i);
      const stop = end > -1 && (nl < 0 || end < nl) ? end + run.length : i + run.length;
      out += s.slice(i, stop); i = stop; continue;
    }
    if (c === "\\" && d === "$") { out += "$"; i += 2; continue; }
    if (c === "\\" && (d === "[" || d === "(")) {
      const end = s.indexOf(d === "[" ? "\\]" : "\\)", i + 2), body = end > -1 ? s.slice(i + 2, end) : "";
      if (body.trim() && !twoLines(body) && (d === "[" ? !/^[\d\s,;–-]+$/.test(body) : !body.includes("\n"))) {   // \[1\]: a note
        mark(body, d === "[", s.slice(i, end + 2)); i = end + 2; continue;
      }
    }
    if (c === "$" && d === "$") {
      const end = s.indexOf("$$", i + 2), body = end > -1 ? s.slice(i + 2, end) : "";
      if (body.trim() && !twoLines(body)) { mark(body, true, s.slice(i, end + 2)); i = end + 2; continue; }
      out += "$$"; i += 2; continue;
    }
    if (c === "$" && d && !/[\s$]/.test(d) && !/[\w$\\]/.test(s[i - 1] || "")) {
      let j = i + 1;
      while (j < s.length && s[j] !== "$" && s[j] !== "\n") j += s[j] === "\\" ? 2 : 1;
      const body = s.slice(i + 1, j);
      if (s[j] === "$" && !/\s/.test(s[j - 1]) && !/\d/.test(s[j + 1] || "") && !moneyLike(body)) {
        mark(body, false, s.slice(i, j + 1)); i = j + 1; continue;
      }
    }
    out += c; i++;
  }
  return out;
}

// a table: a | row |, then a |---|:--:| line with as many cells, then rows; \| is a | inside a cell
const cellsOf = row => row.trim().replace(/^\|/, "").replace(/\|$/, "").replace(/\\\|/g, "").split("|")
  .map(c => c.trim().replace(//g, "|"));
function tableAlign(head, rule) {
  if (!rule || !head.includes("|") || !rule.includes("|") || !/^[\s|:-]+$/.test(rule)) return null;
  const al = cellsOf(rule);
  if (al.length !== cellsOf(head).length || !al.every(c => /^:?-+:?$/.test(c))) return null;
  return al.map(c => c.endsWith(":") ? (c.startsWith(":") ? "center" : "right") : "");
}

// an answer coming in: a table shows once its |---| line is whole, a row still being written waits, and so does a **
// or ` not closed yet on the last line. Inside code it comes as it is; the whole answer, at the end, is drawn as written
function streamTail(s) {
  s = String(s || "");
  if ((s.match(/^```/gm) || []).length % 2) return s;
  const lines = s.split("\n");
  let i = lines.length;
  while (i > 0 && lines[i - 1].trim().startsWith("|")) i--;
  if (i < lines.length) {
    const block = lines.slice(i);
    if (block.length < 2 || !/\|\s*$/.test(block[1]) || !tableAlign(block[0], block[1])) lines.length = i;
    else if (!/\|\s*$/.test(block[block.length - 1])) lines.pop();
  }
  const k = lines.length - 1, last = k >= 0 ? lines[k] : "";
  if ((last.match(/\*\*/g) || []).length % 2) lines[k] = last.replace(/\*\*(?!.*\*\*)/, "");
  else if ((last.match(/`/g) || []).length % 2) lines[k] = last.replace(/`(?!.*`)/, "");
  return lines.join("\n");
}

function md(text, plain = false) {
  // safe, minimal Markdown: everything is escaped first. plain (your own messages): only lists and line breaks.
  const blocks = plain ? [String(text)] : String(text).split(/```/);
  let lastOl = 0, lastOlItems = 0;          // "1. A … text … 1. B" (each item its own list): keep counting
  return blocks.map((b, i) => {
    if (i % 2) { const code = b.replace(/^[\w+-]*\n/, ""); return `<pre><code>${esc(code.replace(/\n$/, ""))}</code></pre>`; }
    const maths = [];
    // the two private characters mark formulas below: the same ones in the text itself (icon fonts, pasted text) go
    const lines = esc(plain ? b : cutMath(b.replace(/[\uE000\uE001]/g, ""), maths)).split("\n");
    let html = "", list = null, start = 1, num = 0, blank = false;
    const items = [];
    // a link opens in the browser (the click handler), never inside this window: no href, so it gets the role,
    // Tab and the address on hover by hand
    const link = (url, label) => `<a data-href="${url}" title="${url}" role="link" tabindex="0">${label}</a>`;
    const bare = (all, before, url) => {     // a full stop or a quote right after an address is not part of it
      const END = /(&quot;|&#39;|[.,;:!?…»”“’‘])$/;
      let after = "";
      for (let m = END.exec(url); m && !(m[1] === ";" && /&[\w#]+;$/.test(url)); m = END.exec(url)) {
        after = m[1] + after; url = url.slice(0, -m[1].length);
      }
      return /^https?:\/\/[^/?#]/.test(url) ? before + link(url, url) + after : all;
    };
    const inline = plain ? s => s : s => s
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/(^|[^*])\*([^*\n]+)\*/g, "$1<em>$2</em>")
      .replace(/~~([^~\n]+)~~/g, "<del>$1</del>")
      // a picture from the web isn't loaded (it would tell that site who reads the chat): its link, marked 🖼
      .replace(/(!?)\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, (all, pic, label, url) => link(url, (pic ? "🖼 " : "") + label))
      .replace(/(^|[\s(«“„‘]|&quot;|&#39;)(https?:\/\/[^\s<)]+)/g, bare);   // also an address in « » or " " quotes
    const close = () => {
      if (!list) return;
      html += `<${list}${list === "ol" && start !== 1 ? ` start="${start}"` : ""}>${items.map(x => `<li>${x}</li>`).join("")}</${list}>`;
      if (list === "ol") { lastOl = num; lastOlItems = items.length; }
      list = null; items.length = 0;
    };
    const item = (kind, body, n) => {
      if (list !== kind) {
        close(); list = kind;
        // the model wrote "1." before every item and text between them: count on instead of 1, 1, 1
        start = kind === "ol" ? (n === 1 && lastOlItems === 1 && lastOl ? lastOl + 1 : n) : 1;
        num = start - 1;
      }
      if (kind === "ol") num = list === "ol" && items.length ? num + 1 : start;
      items.push(inline(body));
    };
    let para = [];
    const flush = () => { if (para.length) { html += `<p>${inline(para.join("<br>"))}</p>`; para = []; } };
    const quote = /^\s{0,3}&gt;\s?(.*)/;
    for (let k = 0; k < lines.length; k++) {
      const ln = lines[k];
      let m;
      if (!plain && /^\s{0,3}([-*_])(\s*\1){2,}\s*$/.test(ln)) { flush(); close(); html += "<hr>"; }          // --- a line
      else if (!plain && (m = tableAlign(ln, lines[k + 1]))) {
        flush(); close();
        const al = m, row = (r, tag) => { const c = cellsOf(r);
          return `<tr>${al.map((a, j) => `<${tag}${a ? ` style="text-align:${a}"` : ""}>${inline(c[j] || "")}</${tag}>`).join("")}</tr>`; };
        let body = "";
        for (k += 2; k < lines.length && lines[k].includes("|") && lines[k].trim(); k++) body += row(lines[k], "td");
        k--;
        html += `<div class="tbl"><table><thead>${row(ln, "th")}</thead>${body ? `<tbody>${body}</tbody>` : ""}</table></div>`;
      }
      else if (!plain && (m = ln.match(quote))) {                                                          // > a quote
        flush(); close();
        const q = [m[1]];
        while (k + 1 < lines.length && (m = lines[k + 1].match(quote))) { q.push(m[1]); k++; }
        html += `<blockquote>${inline(q.join("<br>"))}</blockquote>`;
      }
      else if ((m = ln.match(/^\s*[-*•]\s+(.*)/))) { flush(); item("ul", m[1]); }
      else if ((m = ln.match(/^\s*(\d{1,4})[.)]\s+(.*)/))) { flush(); item("ol", m[2], +m[1]); }
      else if (!plain && (m = ln.match(/^#{1,6}\s+(.*)/))) { flush(); close(); html += `<h3>${inline(m[1])}</h3>`; }
      else if (!ln.trim()) { flush(); blank = true; continue; }
      // a line under an item belongs to it; in your own messages only an indented one does
      else if (list && (/^\s{2,}\S/.test(ln) || (!blank && !plain))) { items[items.length - 1] += (blank ? "<br><br>" : "<br>") + inline(ln.trim()); }
      else { close(); para.push(ln); }
      blank = false;
    }
    flush(); close();
    // the formulas back in their places; one of its own line is a block, without the line breaks around it
    return maths.length ? html.replace(/(<br>)?(\d+)(<br>)?/g, (all, a, n, z) =>
      !maths[n] ? all : maths[n].block ? maths[n].html : (a || "") + maths[n].html + (z || "")) : html;
  }).join("");
}

// your own message: shown as typed, but lines like "1. …" or "- …" become a real list
const LIST_LINE = /^\s*(?:[-*•]|\d{1,4}[.)])\s+\S/m;


// Shift+Enter in the message box on a "1. …" or "- …" line starts the next item ("2. ", "- ");
// on an empty item it ends the list. Ctrl+Z undoes it like typing.
function listEnter(box) {
  const at = box.selectionStart;
  if (at !== box.selectionEnd) return false;
  const from = box.value.lastIndexOf("\n", at - 1) + 1;
  const line = box.value.slice(from, at);
  const m = line.match(/^(\s*)(?:(\d{1,4})([.)])|([-*•]))(\s+)(.*)$/);
  if (!m) return false;
  box.focus();
  if (!m[6].trim()) {                                    // an empty item: end the list, keep the empty line
    box.setSelectionRange(from, at);
    if (!document.execCommand("delete")) box.setRangeText("", from, at, "end");
    return true;
  }
  const next = "\n" + m[1] + (m[2] ? `${+m[2] + 1}${m[3]}` : m[4]) + " ";
  document.execCommand("insertText", false, next) || box.setRangeText(next, at, at, "end");
  return true;
}

// ---------------------------------------------------------------- tools, files, reminders
const TOOL_TEXT = { weather: "Checking the weather", web_search: "Searching the web", read_page: "Reading a page",
  calculate: "Calculating", date_calc: "Counting dates", remember: "Saving to memory", forget: "Updating memory",
  set_reminder: "Setting a reminder", list_reminders: "Checking reminders", cancel_reminder: "Cancelling a reminder",
  add_task: "Adding a regular task", list_tasks: "Checking regular tasks", delete_task: "Deleting a regular task",
  currency: "Converting currency", convert_units: "Converting units", transcribe_audio: "Turning audio into text",
  search_chats: "Looking through earlier chats", read_chat: "Reading an earlier chat" };
// "🔎 web_search" (older) or "🔎 Searching the web: news" (the step, already in the window's language): the emoji of
// the tool's label (Python) becomes one of the window's line icons; a tool with none gets the wrench
const TOOL_ICON = { "⏰": "bell", "🔁": "auto", "💬": "chat", "🧠": "bookmark", "🌤": "sun", "☀": "sun", "💱": "swap", "📏": "ruler",
  "📄": "file", "📖": "file", "📅": "calendar", "🔎": "search", "🔍": "search", "🛡": "shield", "🧮": "calc", "📦": "package", "⬆": "up",
  "⬇": "save", "💾": "save", "🗑": "trash", "📊": "chart", "📈": "chart", "🗂": "folder", "📁": "folder", "📂": "folder", "✏": "edit",
  "📝": "edit", "⚙": "gear", "🌓": "contrast", "💻": "monitor", "🚀": "ext", "🔋": "battery", "🌐": "globe", "🎨": "palette", "🧪": "check",
  "☁": "cloud", "🐙": "branch", "🌿": "branch", "📬": "mail", "🧩": "puzzle", "🧰": "wrench", "🛠": "wrench", "📋": "list", "🤖": "auto",
  "✋": "info", "❓": "info", "🔌": "plug", "⚠": "warn", "🩺": "search", "🧹": "trash" };
const toolChip = s => { const [emo, ...rest] = String(s).split(" "); const name = rest.join(" ");
  return `<div class="tool">${icon(TOOL_ICON[emo.replace(/\uFE0F/g, "")] || "wrench")}<span>${esc(t(TOOL_TEXT[name] || name))}</span></div>`; };

let pending = [];        // files waiting to be sent: {name, size, data(base64)}
const MAX_FILE = 20 * 1024 * 1024;

function readFile(f) {
  return new Promise((ok, fail) => {
    const r = new FileReader();
    r.onload = () => ok(String(r.result).split(",", 2)[1] || "");
    r.onerror = () => fail(r.error);
    r.readAsDataURL(f);
  });
}

async function addFiles(list) {
  for (const f of Array.from(list || [])) {
    if (f.size > MAX_FILE) { toast(`${f.name} ${t("is bigger than 20 MB")}`); continue; }
    pending.push({ name: f.name, size: f.size, data: await readFile(f) });
  }
  paintFiles();
}

function paintFiles() {
  const box = $("#files");
  if (!box) return;
  box.hidden = !pending.length;
  // a long document sends only the parts that fit the question; "Whole file" sends all of it (up to 100 000 characters)
  const longDoc = f => !/\.(png|jpe?g|webp|gif|bmp|mp3|wav|m4a|ogg|oga|opus|flac|webm|aac)$/i.test(f.name) && (f.size || 0) > 12000;
  // a photo shows itself; any file opens in a look (and a text file in a small editor) by a click on its name
  box.innerHTML = pending.map((f, i) => `<span class="file${IMG_RE.test(f.name) ? " pic" : ""}"><button class="file-open" data-o="${i}" title="${esc(t("Look at it before sending"))}">${IMG_RE.test(f.name)
    ? `<img class="file-thumb" alt="" src="${dataUrl(f)}">` : icon(fileIcon(f.name))}<span>${esc(f.name)}</span><small>${esc(fileSize(f.size))}</small>${f.orig ? `<em>${esc(t("changed"))}</em>` : ""}</button>${longDoc(f)
    ? `<button class="whole${f.whole ? " on" : ""}" data-w="${i}" title="${esc(t("Long files: only the parts that fit your question go to the model. Press to send the whole file."))}">${esc(t("Whole file"))}</button>` : ""}<button data-i="${i}" title="${t("Remove")}">${icon("x")}</button></span>`).join("");
  box.querySelectorAll("[data-i]").forEach(b => b.onclick = () => { pending.splice(+b.dataset.i, 1); paintFiles(); });
  box.querySelectorAll("[data-w]").forEach(b => b.onclick = () => { const f = pending[+b.dataset.w]; f.whole = !f.whole; paintFiles(); });
  box.querySelectorAll("[data-o]").forEach(b => b.onclick = () => previewFile(pending[+b.dataset.o]));
  $("#input").oninput();
}

// ---- a look at a file before it goes: a photo, a sound, a text file to change, or the text the model reads
const IMG_RE = /\.(png|jpe?g|webp|gif|bmp)$/i;
const AUD_RE = /\.(mp3|wav|m4a|ogg|oga|opus|flac|webm|aac|mpga|mpeg)$/i;
const DOC_RE = /\.(pdf|docx|xlsx|xlsm|pptx|odt|ods|odp|epub)$/i;
const TXT_RE = /\.(txt|md|csv|tsv|json|xml|html?|py|js|ts|java|c|cpp|h|cs|go|rs|rb|php|sh|ps1|bat|ya?ml|toml|ini|cfg|log|sql|css|tex|srt)$/i;
const MIME = { png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", webp: "image/webp", gif: "image/gif", bmp: "image/bmp",
  mp3: "audio/mpeg", mpga: "audio/mpeg", mpeg: "audio/mpeg", wav: "audio/wav", m4a: "audio/mp4", aac: "audio/aac", ogg: "audio/ogg",
  oga: "audio/ogg", opus: "audio/ogg", flac: "audio/flac", webm: "audio/webm" };
const EDIT_MAX = 300000;                     // characters a text file may have to be changed here
const extOf = n => ((/\.([^./\\]+)$/.exec(String(n)) || ["", ""])[1]).toLowerCase();
const dataUrl = f => `data:${MIME[extOf(f.name)] || "application/octet-stream"};base64,${f.data}`;
function b64Bytes(b64) { const s = atob(b64 || ""); const u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u; }
function bytesB64(u) { let s = ""; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); }
function looksText(u) {                       // no NUL byte in its start: a text file without a known ending
  for (let i = 0; i < Math.min(u.length, 4096); i++) if (u[i] === 0) return false;
  return true;
}
function bytesText(u) {                       // UTF-8, or the Windows Cyrillic page an older text file may use
  try { return new TextDecoder("utf-8", { fatal: true }).decode(u); }
  catch (e) { return new TextDecoder("windows-1251").decode(u); }
}
function fileKind(f) {
  if (IMG_RE.test(f.name)) return "image";
  if (AUD_RE.test(f.name)) return "audio";
  if (DOC_RE.test(f.name)) return "doc";
  if (TXT_RE.test(f.name)) return "text";
  return f.size <= 4 * 1024 * 1024 && looksText(b64Bytes(f.data)) ? "text" : "none";
}

async function previewFile(f) {
  if (!f) return;
  const kind = fileKind(f), facts = [fileSize(f.size)];
  let body = "";
  if (kind === "image") body = `<div class="pv-img"><img alt="${esc(f.name)}" src="${dataUrl(f)}"></div>
    <p class="muted pv-note" hidden>${esc(t("A photo goes to the model made smaller, 1024 pixels on its long side."))}</p>`;
  else if (kind === "audio") body = `<audio class="pv-audio" controls src="${dataUrl(f)}"></audio>
    <p class="muted pv-note">${esc(t("Lanterna turns the sound into text first, and the model reads that text."))}</p>`;
  else if (kind === "text") body = `<textarea class="field pv-text" id="pv-text" spellcheck="false" aria-label="${esc(f.name)}"></textarea>
    <div class="dlg-btns"><small class="pv-count" id="pv-count" role="status"></small>
      <button class="btn ghost small" id="pv-orig" hidden>${esc(t("Back to the original"))}</button>
      <button class="btn ghost small" id="pv-no">${esc(t("Cancel"))}</button>
      <button class="btn primary small" id="pv-save" disabled>${esc(t("Save"))}</button></div>`;
  else if (kind === "doc") body = `<p class="muted pv-note">${esc(t("This is the text the model reads from this file."))}</p>
    <pre class="pv-doc" id="pv-doc" tabindex="0">${esc(t("Reading…"))}</pre>`;
  else body = `<p class="muted pv-note">${esc(t("There is no preview for this kind of file."))}</p>`;
  const v = dialog(f.name, `<section class="pv pv-${kind}"><p class="pv-facts" id="pv-facts"></p>${body}
    <div class="dlg-btns pv-out"><button class="btn ghost small danger" id="pv-drop">${icon("x")} ${esc(t("Remove from the message"))}</button></div></section>`);
  v.querySelector(".dialog").classList.add("pv-dialog");
  const showFacts = () => { $("#pv-facts", v).textContent = facts.filter(Boolean).join(" · "); };
  showFacts();
  const close = () => v.querySelector("header button").click();
  $("#pv-drop", v).onclick = () => { const i = pending.indexOf(f); if (i >= 0) pending.splice(i, 1); paintFiles(); close(); };
  if (kind === "image") {
    const img = $(".pv-img img", v);
    img.onload = () => {
      facts.push(`${img.naturalWidth} × ${img.naturalHeight}`); showFacts();
      $(".pv-note", v).hidden = Math.max(img.naturalWidth, img.naturalHeight) <= 1024;
    };
  } else if (kind === "text") {
    const box = $("#pv-text", v), save = $("#pv-save", v), orig = $("#pv-orig", v);
    $("#pv-count", v).after($("#pv-drop", v));            // one row of buttons under the editor
    $(".pv-out", v).remove();
    const start = bytesText(b64Bytes(f.data));
    const big = start.length > EDIT_MAX;
    box.value = big ? start.slice(0, EDIT_MAX) : start;
    box.readOnly = big;
    const count = () => {
      const lines = box.value ? box.value.split("\n").length : 0;
      $("#pv-count", v).textContent = big ? t("Too long to change here: the start is shown.")
        : t("Lines: {n}", { n: lines }) + " · " + t("Characters: {n}", { n: box.value.length });
      save.disabled = big || box.value === start;
    };
    box.oninput = count;
    count();
    orig.hidden = !f.orig;
    orig.onclick = () => { f.data = f.orig.data; f.size = f.orig.size; delete f.orig; paintFiles(); close(); };
    const keep = () => {
      if (save.disabled) return;
      const u = new TextEncoder().encode(box.value);
      if (!f.orig) f.orig = { data: f.data, size: f.size };
      f.data = bytesB64(u); f.size = u.length;
      paintFiles(); close(); toast(t("Saved"));
    };
    save.onclick = keep;
    $("#pv-no", v).onclick = close;
    box.onkeydown = e => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); keep(); } };
    box.focus();
    box.setSelectionRange(0, 0);
    box.scrollTop = 0;
  } else if (kind === "doc") {
    let r;
    try { r = await api.file_preview(f.name, f.data); } catch (e) { r = { ok: false }; }
    const pre = $("#pv-doc", v);
    if (!pre) return;
    if (!r || !r.ok) { pre.textContent = t("This file can't be read."); return; }
    if (r.scan) { pre.textContent = t("This PDF has no text (it is a scan): its first pages go to the model as pictures."); return; }
    pre.textContent = r.text + (r.cut ? "\n…" : "");
    facts.push(t("Characters: {n}", { n: r.chars }));
    if (r.chars > 12000) facts.push(f.whole ? t("the whole file goes") : t("only the parts that fit your question go"));
    showFacts();
  }
}

function backIn(s) {                       // "about 3 h 20 min" / "about 15 min"
  const h_ = Math.floor(s / 3600), m = Math.max(1, Math.round((s % 3600) / 60));
  return h_ ? t("{h} h {m} min", { h: h_, m }) : t("{m} min", { m });
}

function toast(text, sticky = false, action = null, ic = "", opt = {}) {
  // short notices fade out; reminders stay until closed. action: {label, run} adds one button (e.g. snooze); ic: an icon before it
  // opt.tid: the notice is about that chat: a click on it opens the chat. opt.fade: a sticky notice that goes by
  // itself once the user has been busy in the window for a while (fadeNotices), or opened its chat
  const el = h(`<div class="toast${sticky ? " sticky" : ""}${opt.tid ? " to-chat" : ""}">${ic ? icon(ic, "i t-ic") : ""}<span></span><button class="x" title="${t("Close")}">${icon("x")}</button></div>`);
  el.querySelector("span").textContent = text;
  const close = () => { el.classList.add("out"); el.dataset.gone = "1"; setTimeout(() => el.remove(), 600); };
  el._close = close;
  el.querySelector("button.x").onclick = e => { e.stopPropagation(); close(); };
  if (opt.tid) {
    el.dataset.tid = opt.tid;
    el.title = t("Open the chat");
    el.tabIndex = 0;
    const go = () => { close(); if (opt.tid !== thread) openThread(opt.tid); else scrollDown(true); };
    el.onclick = e => { if (!e.target.closest("button")) go(); };
    el.onkeydown = e => { if (e.key === "Enter" && e.target === el) go(); };
  }
  if (opt.fade) { el.dataset.fade = "0"; el.onpointermove = () => { el._read = Date.now(); }; fadeNotices(); }
  if (action) {
    const b = h(`<button class="btn ghost small t-act"></button>`);
    b.textContent = action.label;
    b.onclick = async e => { e.stopPropagation(); b.disabled = true; try { await action.run(); } finally { close(); } };
    el.querySelector("span").after(b);
  }
  const stack = $("#toasts") || document.body.appendChild(h(`<div id="toasts" role="status" aria-live="polite"></div>`));
  stack.append(el);
  if (sticky) return;
  // the pointer over the notice holds it until it leaves
  let left = 6000, from = Date.now(), timer = setTimeout(close, left);
  el.onmouseenter = () => { clearTimeout(timer); left -= Date.now() - from; };
  el.onmouseleave = () => { from = Date.now(); timer = setTimeout(close, Math.max(left, 1200)); };
}

// Lanterna's own messages, regular tasks, the morning card: they stay while the user is away, and go once the user
// has spent FADE_AFTER ms busy in the window (keys, clicks, scrolling; the pointer resting on a notice holds it)
const FADE_AFTER = 20000;
let lastAct = 0, fadeTimer = null;
["keydown", "pointerdown", "wheel", "pointermove"].forEach(k => addEventListener(k, e => {
  if (k !== "pointermove" || e.movementX || e.movementY) lastAct = Date.now();
}, { passive: true, capture: true }));
function fadeNotices() {
  if (fadeTimer) return;
  fadeTimer = setInterval(() => {
    const left = [...document.querySelectorAll(".toast[data-fade]:not([data-gone])")];
    if (!left.length) { clearInterval(fadeTimer); fadeTimer = null; return; }
    if (document.hidden || !document.hasFocus() || Date.now() - lastAct > 5000) return;     // away: they wait
    left.forEach(el => {
      // read now: the pointer moving on it, or the keyboard in it (a pointer that only rests where it appeared doesn't hold it)
      if (Date.now() - (el._read || 0) < 3000 || el.matches(":focus-within")) return;
      const n = +el.dataset.fade + 1000;
      el.dataset.fade = n;
      if (n >= FADE_AFTER) el._close();
    });
  }, 1000);
}
function closeNoticesFor(tid) {       // the chat was opened: its notices have done their job
  if (tid) document.querySelectorAll(`.toast[data-tid="${+tid}"]:not([data-gone])`).forEach(el => el._close());
}

async function watchAlerts() {
  try {
    const list = await api.alerts();
    list.forEach(a => a.kind
      ? toast(a.text, true, null, { tidy: "folder", task: "auto", morning: "sun", own: "spark" }[a.kind] || "disk",
          { tid: a.kind !== "broken" && a.tid ? a.tid : 0, fade: a.kind !== "broken" })
      : toast(`${t("Reminder")}: ${a.text}`, true, a.id ? {
          label: t("Snooze 10 min"),
          run: async () => { if (await api.snooze_reminder(a.id, 10)) toast(t("I'll remind you again in 10 minutes."), false, null, "bell"); },
        } : null, "bell"));
    if (list.some(a => a.tid)) refreshThreads();
    if (thread && !busy && list.some(a => a.tid === thread)) openThread(thread, false, true);   // it wrote here: show it
  } catch (e) { /* app closing */ }
  setTimeout(watchAlerts, 10000);
}

// ---------------------------------------------------------------- state
let thread = null;     // current thread id
// what you were writing, per chat: kept when Settings redraw the window or you go to another chat and back
// (a private chat's draft is never written to disk)
let drafts = (() => { try { return JSON.parse(localStorage.getItem("drafts") || "{}") || {}; } catch (e) { return {}; } })();
// a new private chat's draft has a "-" key like a private chat's: never written to disk (sixteenth audit P6)
const draftKey = () => thread ? String(thread) : privateNext ? "-new" : "new";
function saveDraft() {
  const i = $("#input");
  if (!i) return;
  const k = draftKey();
  if (i.value) drafts[k] = i.value; else delete drafts[k];
  const keep = Object.fromEntries(Object.entries(drafts).filter(([k2]) => !k2.startsWith("-")));
  try { localStorage.setItem("drafts", JSON.stringify(keep)); } catch (e) { /* only for this time */ }
}
function putDraft() {
  const i = $("#input");
  if (!i) return;
  i.value = drafts[draftKey()] || "";
  if (i.oninput) i.oninput();
}
let drawn = false;     // the main view was drawn once: a redraw keeps the open chat
let busy = false;
let privateOpen = false;      // the "private data, send it online?" question is on the screen
let live = null;              // the answer being written: {tid, el, sw}, so a redrawn chat can show it again

async function boot() {
  document.body.prepend($("#tpl-icons").content.cloneNode(true));
  S = await api.state();
  if (S.settings.theme && S.settings.theme !== theme) setTheme(S.settings.theme);    // the settings file decides
  LANG = S.settings.lang || "en";
  document.documentElement.lang = LANG;
  if (QUICK) {
    const ready = S.settings.onboarded && (S.providers.some(p => p.has_key) || S.settings.mode === "local");
    if (ready) return renderQuick();
    $("#app").className = "";
    $("#app").innerHTML = `<div class="quick-note">${esc(t("Finish setting up Lanterna in the main window first."))}</div>`;
    return;
  }
  if (PANEL) {
    const ready = S.settings.onboarded && (S.providers.some(p => p.has_key) || S.settings.mode === "local");
    if (ready) return renderPanel();
    $("#app").className = "";
    $("#app").innerHTML = `<div class="quick-note">${esc(t("Finish setting up Lanterna in the main window first."))}</div>`;
    return;
  }
  // dev mode only (browser + token): open one screen directly, used to take the README screenshots
  const view = TOKEN && new URLSearchParams(location.search).get("view");
  if (view === "local") return renderOnboard("L");
  if (view === "settings" || view === "about") { renderMain(); return view === "about" ? openAbout() : openSettings(); }
  if (view === "bug") { renderMain(); return openBugReport(); }
  if (view === "sync") { renderMain(); openSettings(); return setTimeout(() => { const s = $("#sync"); if (s) s.scrollIntoView(); }, 400); }
  if (view === "update") { renderMain(); return api.check_update().then(u => u.newer && showUpdate(u)); }
  if (S.settings.onboarded && (S.providers.some(p => p.has_key) || S.settings.mode === "local")) {
    if (!S.settings.sync_asked && (await api.sync_status()).phase === "off") return renderOnboard("G");
    renderMain(); checkUpdateOnStart(); setTimeout(checkOnStart, 2500);
  }
  else renderOnboard(S.settings.onboarded ? 3 : 0);
}

// the quick checks when Lanterna starts: a word only when something is broken (the chats file, the data folder, the
// key vault, backups that stopped), with «Check Lanterna» to see all of it
async function checkOnStart() {
  let r;
  try { r = await api.startup_check(); } catch (e) { return; }
  const bad = (r && r.problems) || [];
  if (!bad.length) return;
  const first = bad[0], more = bad.length > 1 ? " " + t("And {n} more.", { n: bad.length - 1 }) : "";
  toast(`${first.title}: ${first.detail}${more}`, true, { label: t("Check Lanterna"), run: async () => openDoctor() }, "warn");
}

document.addEventListener("click", e => {
  const a = e.target.closest("a[data-href]");
  if (a) { e.preventDefault(); api.open_url(a.dataset.href); return; }
  const f = e.target.closest("a[data-file]");                 // a file Lanterna saved for a reply (savedBox)
  if (f) { e.preventDefault(); api.open_download(f.dataset.file); return; }
  const s = e.target.closest("button[data-show]");
  if (s) { e.preventDefault(); api.show_download(s.dataset.show); return; }
  const o = e.target.closest("[data-shown]");                 // a file or picture the answer showed (shownBox)
  if (o) { e.preventDefault(); api.open_shown(o.dataset.shown); return; }
  const d = e.target.closest("button[data-shown-dir]");
  if (d) { e.preventDefault(); api.show_shown(d.dataset.shownDir); }
});
// a picture shown under an answer comes from the computer as data (the window can't open file paths itself)
new MutationObserver(() => {
  document.querySelectorAll("img[data-shown]:not([data-asked])").forEach(img => {
    img.dataset.asked = "1";
    api.shown_file(img.dataset.shown).then(r => {
      if (r && r.data) img.src = r.data; else img.closest(".shown-p").classList.add("gone");
    }).catch(() => img.closest(".shown-p").classList.add("gone"));
  });
}).observe(document.documentElement, { childList: true, subtree: true });
document.addEventListener("keydown", e => {                  // Enter on a link reached with Tab
  const a = e.key === "Enter" && !e.isComposing && e.target.closest && e.target.closest("a[data-href]");
  if (a) { e.preventDefault(); api.open_url(a.dataset.href); }
  const f = e.key === "Enter" && !e.isComposing && e.target.closest && e.target.closest("a[data-file]");
  if (f) { e.preventDefault(); api.open_download(f.dataset.file); }      // a file Lanterna saved for a reply
  const o = e.key === "Enter" && !e.isComposing && e.target.closest && e.target.closest("a[data-shown]");
  if (o) { e.preventDefault(); api.open_shown(o.dataset.shown); }
});

// "Copied" for a moment on a copy button (a tick instead of the icon)
function copiedTick(b) {
  b.classList.add("ok"); b.innerHTML = icon("check");
  setTimeout(() => { b.classList.remove("ok"); b.innerHTML = icon("copy"); }, 1600);
}

// a code block in an answer gets a Copy button when the pointer comes over it (answers are redrawn while they come in)
document.addEventListener("mouseover", e => {
  const pre = e.target.closest && e.target.closest(".md pre");
  if (!pre || pre.querySelector(".copy-code")) return;
  const b = h(`<button class="copy-code" title="${esc(t("Copy code"))}" aria-label="${esc(t("Copy code"))}">${icon("copy")}</button>`);
  b.onclick = async () => { const code = pre.querySelector("code"); if (await copyText((code || pre).textContent)) copiedTick(b); };
  pre.append(b);
});

// ---------------------------------------------------------------- onboarding
const PROVIDER_INFO = {
  groq: { icon: "bolt", tag: "Fastest", pros: ["Replies almost instantly", "Strong open models (GPT-OSS, Qwen)", "Quick sign-up with Google or GitHub"], cons: ["Smaller daily limit"] },
  gemini: { icon: "spark", tag: "Smartest & most generous", pros: ["Big free limits", "Understands photos and documents", "Very long conversation memory"], cons: ["Needs a Google account"] },
};
const pname = id => (S.providers.find(p => p.id === id) || {}).name || id;

function renderOnboard(step) {
  const app = $("#app");
  app.className = "";
  const order = [0, "G", 1, 2, 3, 4], at = order.indexOf(step === "L" ? 3 : step);
  const dots = `<div class="dots">${order.map((_, i) => `<span class="${i < at ? "on" : i === at ? "on now" : ""}"></span>`).join("")}</div>`;
  let body = "";
  if (step === "G") {
    body = `<div class="step">
      ${heroLamp()}
      <h1>${t("Sign in with Google")}</h1>
      <p class="lead">${t("Your chats, settings and API keys on all your devices. The same sign-in also connects Google Drive.")}
        ${t("Already use Lanterna on another device? Sign in and everything comes over by itself.")}</p>
      <div class="card sync-card" id="sync-first"></div>
      <button class="back" id="no-acct">${t("Continue without an account")}</button>
      <small class="faint" style="margin-top:6px">${t("You can sign in later in Settings → Account and sync.")}</small>
    </div>`;
  } else if (step === 0) {
    body = `<div class="step">
      ${heroLamp()}
      <h1>${t("Choose your language")}</h1><p class="lead">${t("You can change it later in Settings.")}</p>
      <div class="langs">${Object.entries(S.langs).map(([k, v]) => `<button class="lang" data-lang="${k}">${v}<small>${{ en: "Hello", uk: "Привіт", it: "Ciao", de: "Hallo", es: "Hola", fr: "Salut", pl: "Cześć" }[k]}</small></button>`).join("")}</div>
    </div>`;
  } else if (step === 1) {
    body = `<div class="step">
      ${heroLamp()}
      <div class="wordmark">Lanterna</div>
      <div class="byline">${t("Made by")} <b>${esc(S.author)}</b> · <a class="link" data-href="${S.homepage}">GitHub</a></div>
      <p class="lead">${t("A friendly assistant that runs on free cloud models — or on your own PC.")}</p>
      <form class="stack" id="f-name">
        <label class="muted" for="name" style="text-align:left">${t("What should I call you?")}</label>
        <input class="field" id="name" maxlength="40" autocomplete="given-name" placeholder="${t("Your name")}" value="${esc(S.settings.name || "")}">
        <button class="btn primary" type="submit">${t("Continue")}</button>
      </form>
      <button class="back" data-back="G">← ${t("Back")}</button>
    </div>`;
  } else if (step === 2) {
    const mode = (id, ic, title, desc, extra, dis) => `<button class="card mode-row" data-mode="${id}" ${dis ? "disabled" : ""}>
      <div class="ic">${icon(ic)}</div><div style="flex:1"><h3>${t(title)}</h3><p>${t(desc)}</p></div>${extra}</button>`;
    body = `<div class="step">
      <h1>${t("How should Lanterna think?")}</h1><p class="lead">${t("Pick what fits your computer.")}</p>
      <div class="cards">
        ${mode("cloud", "cloud", "Cloud", "Free models online. Works on any laptop.", `<span class="badge amber">${t("Recommended")}</span>`, false)}
        ${mode("local", "chip", "Local", "Models run on your graphics card. Fully private.", "", false)}
        ${mode("auto", "auto", "Auto", "Local first, cloud when needed.", "", false)}
      </div>
      <button class="back" data-back="1">← ${t("Back")}</button>
    </div>`;
  } else if (step === "L") {
    body = `<div class="step" style="max-width:640px">
      <h1>${t("Set up local models")}</h1><p class="lead">${t("Lanterna checked what this computer can run.")}</p>
      <div class="card local-card" id="local"></div>
      <div class="status err" id="need" hidden>${t("Download at least one model to continue.")}</div>
      <button class="btn primary" id="go-local" style="margin-top:16px;min-width:220px">${t("Continue")}</button>
      <button class="back" id="to-cloud" style="margin-top:10px">${t("Use the cloud instead")}</button>
      <button class="back" data-back="2">← ${t("Back")}</button>
    </div>`;
  } else if (step === 3) {
    body = `<div class="step" style="max-width:760px">
      <h1>${t("Pick your first free service")}</h1><p class="lead">${t("You'll need a free account there. Other services can be added later as backups.")}</p>
      <div class="cards two">${S.first.map(id => {
        const inf = PROVIDER_INFO[id];
        return `<button class="card" data-first="${id}">
          <div class="head"><div class="ic">${icon(inf.icon)}</div><div><h3>${esc(pname(id))}</h3><div class="tag">${t(inf.tag)}</div></div></div>
          <ul>${inf.pros.map(x => `<li>${icon("check")}${t(x)}</li>`).join("")}${inf.cons.map(x => `<li class="minus">${icon("info")}${t(x)}</li>`).join("")}</ul>
        </button>`;
      }).join("")}</div>
      <button class="back" data-back="2">← ${t("Back")}</button>
    </div>`;
  } else {
    const id = S.settings.provider || "groq";
    const p = S.providers.find(x => x.id === id);
    body = `<div class="step">
      <h1>${t("Get your free {p} key", { p: esc(p.name) })}</h1><p class="lead">${t("It takes about a minute.")}</p>
      <div class="keybox">
        <ol class="keysteps">
          <li><div style="flex:1">${t("Open the {p} key page", { p: esc(p.name) })}</div><button class="btn ghost small" data-open="${esc(p.key_url)}">${t("Open")} ${icon("ext")}</button></li>
          <li>${t("Sign in or create a free account")}</li>
          <li><span>${t("Press <b>Create API key</b> and copy it")}</span></li>
          <li>${t("Paste it here")}</li>
        </ol>
        ${keyRow(id)}
        <div class="note">${icon("lock")}<span>${t("Your key is kept in your system's secure vault and is only ever sent to {p}.", { p: esc(p.name) })}</span></div>
      </div>
      <button class="btn primary" id="go" style="margin-top:20px;min-width:220px" ${p.has_key ? "" : "disabled"}>${t("Start chatting")}</button>
      <button class="back" data-back="3">← ${t("Back")}</button>
    </div>`;
  }
  app.innerHTML = `<div class="onboard">${dots}${body}</div>`;

  app.querySelectorAll("[data-lang]").forEach(b => b.onclick = async () => {
    LANG = b.dataset.lang; S = await api.save_settings({ lang: LANG });
    renderOnboard(!S.settings.sync_asked && (await api.sync_status()).phase === "off" ? "G" : 1);
  });
  app.querySelectorAll("[data-back]").forEach(b => b.onclick = () => renderOnboard(isNaN(+b.dataset.back) ? b.dataset.back : +b.dataset.back));
  if (step === "G") {
    const ready = () => !!(S.providers.some(p => p.has_key) || S.settings.mode === "local");
    const next = async () => {                              // signed in (and synced) or skipped
      S = await api.save_settings({ sync_asked: true });
      LANG = S.settings.lang || LANG;
      if (ready()) { S = await api.save_settings({ onboarded: true }); renderMain(); checkUpdateOnStart(); }
      else renderOnboard(S.settings.onboarded ? 3 : 1);
    };
    syncPanel($("#sync-first"), next);
    $("#no-acct").onclick = next;
  }
  app.querySelectorAll("[data-mode]").forEach(b => b.onclick = async () => {
    S = await api.save_settings({ mode: b.dataset.mode }); renderOnboard(b.dataset.mode === "cloud" ? 3 : "L");
  });
  if (step === "L") {
    localPanel($("#local"));
    $("#to-cloud").onclick = async () => { S = await api.save_settings({ mode: "cloud" }); renderOnboard(3); };
    $("#go-local").onclick = async () => {
      if (S.settings.mode === "auto") return renderOnboard(3);
      const st = await api.local_status();
      if (!st.running || !st.models.length) { $("#need").hidden = false; return; }
      S = await api.save_settings({ onboarded: true }); renderMain();
    };
  }
  app.querySelectorAll("[data-first]").forEach(b => b.onclick = async () => { S = await api.save_settings({ provider: b.dataset.first }); renderOnboard(4); });
  app.querySelectorAll("[data-open]").forEach(b => b.onclick = () => api.open_url(b.dataset.open));
  const f = $("#f-name");
  if (f) { $("#name").focus(); f.onsubmit = async e => { e.preventDefault(); S = await api.save_settings({ name: $("#name").value.trim() }); renderOnboard(2); }; }
  if (step === 4) {
    wireKeyRow(app, S.settings.provider || "groq", () => { $("#go").disabled = false; $("#go").focus(); });
    $("#go").onclick = async () => { S = await api.save_settings({ onboarded: true }); renderMain(); };
  }
}

// ---------------------------------------------------------------- local models (Ollama)
const ROLE_TEXT = { chat: "For chatting", think: "For harder questions", vision: "For photos" };
const TIER_TEXT = {
  none: "This computer is better with cloud models. Small local models will be slow.",
  small: "Small local models will work. Hard questions are better in the cloud.",
  medium: "Good for local models of about 8B. Auto mode fits best.",
  large: "Strong card: bigger local models fit.",
  huge: "Very strong card: the biggest open models fit.",
};
const gb = x => `${(Math.round((x || 0) * 10) / 10).toLocaleString(LANG)} ${t("GB")}`;
let pullTimer = null;

// a saved file's size as its reply writes it (pcfiles.size_text: 1024-based, one decimal): 263,2 МБ · 512 Б
function fileSize(n) {
  const units = ["B", "KB", "MB", "GB", "TB"];
  let i = 0;
  for (n = Math.max(0, +n || 0); n >= 1024 && i < units.length - 1; i++) n /= 1024;
  return (i ? n.toLocaleString(LANG, { minimumFractionDigits: 1, maximumFractionDigits: 1, useGrouping: false })
    : String(Math.round(n))) + " " + t(units[i]);
}
// a size in bytes as people read it: 2,3 GB · 48 MB · 12 KB (GB as Lanterna's tools count them: 1024³)
function bytes(n) {
  n = Math.max(0, +n || 0);
  if (n >= 1073741824 / 10) return `${(n / 1073741824).toLocaleString(LANG, { minimumFractionDigits: 1, maximumFractionDigits: 1 })} ${t("GB")}`;
  if (n >= 1048576) return `${Math.round(n / 1048576).toLocaleString(LANG)} ${t("MB")}`;
  return `${(n ? Math.max(1, Math.round(n / 1024)) : 0).toLocaleString(LANG)} ${t("KB")}`;
}
// a size a tool wrote ("68.9 GB"), in the window's language ("68,9 ГБ")
function sizeStr(s) {
  const m = /^(\d+(?:\.\d+)?) (KB|MB|GB)$/.exec(String(s || "").trim());
  return m ? `${(+m[1]).toLocaleString(LANG, { minimumFractionDigits: m[1].includes(".") ? 1 : 0, maximumFractionDigits: 1 })} ${t(m[2])}` : String(s || "");
}
// a thin bar: one share of a whole, the number beside it is the text (the bar only shows the proportion)
function meter(share, cls = "") {
  const w = Math.max(0, Math.min(1, +share || 0)) * 100;
  return `<span class="mtr${cls ? " " + cls : ""}" aria-hidden="true"><i style="width:${w.toFixed(1)}%"></i></span>`;
}

// pc_disk's count of the whole disk, above the answer (diskmap.figure, kept with it): how full the disk is and
// what takes it. Every number is printed; every bar is on one scale, the whole disk: the rows under "Used" add up to it
function diskFig(d) {
  const parts = (d && d.parts) || [];
  if (!parts.length && !(d && d.total)) return "";
  const name = String(d.disk || "").replace(/[\\/]+$/, "") || String(d.disk || "");
  const whole = d.total || Math.max(1, d.counted || 0, ...parts.map(p => p.size || 0));
  const row = (label, n, cls = "") => `<li${cls ? ` class="${cls}"` : ""} title="${esc(t("{p}% of the disk", { p: Math.round(n / whole * 100) }))}"><span class="nm">${label}</span>${meter(n / whole, cls === "used" ? "used" : "thin")}<span class="num">${bytes(n)}</span></li>`;
  const label = p => esc(typeof p.name === "string" ? p.name : t(p.kind === "files" ? "Files right on the disk" : "Other"));
  const free = d.total ? `<span class="dfig-free">${d.low ? icon("warn") : ""}<span>${esc(t("{free} free of {total}", { free: bytes(d.free), total: bytes(d.total) }))}${d.low ? " · " + esc(t("almost full")) : ""}</span></span>` : "";
  return `<figure class="dfig${d.low ? " low" : ""}"><figcaption><b>${icon("disk")}<span>${esc(t("Disk {d}", { d: name }))}</span></b>${free}</figcaption>
    <ul class="dfig-rows">${d.total ? row(esc(t("Used")), d.used || 0, "used") : ""}${parts.map(p => row(label(p), p.size || 0)).join("")}${d.uncounted ? row(esc(t("Not counted")), d.uncounted, "unc") : ""}</ul>
    ${d.whole ? "" : `<p class="dfig-note">${esc(t("Still counting: the sizes are at least these."))}</p>`}</figure>`;
}

// files on a card: one a row, with the icon of its kind; the folders it is in, quieter
const FILE_KINDS = [[/\.(mp4|mkv|avi|mov|wmv|webm|m4v|flv|mpe?g|ts|3gp)$/i, "film"],
  [/\.(jpe?g|png|heic|gif|bmp|tiff?|webp|raw|cr[23]|nef|arw|dng|psd|svg)$/i, "photo"],
  [/\.(mp3|flac|wav|m4a|ogg|aac|wma|opus)$/i, "music"],
  [/\.(zip|rar|7z|tar|gz|tgz|xz|bz2|zst|iso|img|vhdx?|exe|msix?|appx|dmg|pkg|deb|rpm|appimage|flatpak)$/i, "package"]];
function fileIcon(name) { const k = FILE_KINDS.find(([rx]) => rx.test(name)); return k ? k[1] : "file"; }
function fileList(files, count = 0, ic = "") {
  const more = count > files.length ? `<li class="more">… +${count - files.length}</li>` : "";
  return `<ul class="cc-files">${files.map(f => {
    const s = String(f), k = Math.max(s.lastIndexOf("/"), s.lastIndexOf("\\")) + 1;
    return `<li>${icon(ic || fileIcon(s))}<span class="f-tx">${k ? `<span class="f-dir">${esc(s.slice(0, k))}</span>` : ""}${esc(s.slice(k))}</span></li>`;
  }).join("")}${more}</ul>`;
}
// where a sort puts things: a row a folder (how many, a bar of the share, a few names), its whole list folded
function groupRows(groups, total, ic = "") {
  const all = Math.max(1, total || groups.reduce((n, g) => n + (g.count || 0), 0));
  return `<div class="cc-groups">${groups.map(g => {
    const names = g.files || [];
    const ex = names.slice(0, 3).join(", ") + (g.count > 3 ? ", …" : "");
    return `<details><summary><span class="g-nm">${icon("folder")}<b>${esc(g.to)}</b></span>${meter((g.count || 0) / all, "thin")}<span class="g-n">${(g.count || 0).toLocaleString(LANG)}</span><span class="g-ex">${esc(ex)}</span></summary>
      ${fileList(names, g.count, ic)}</details>`;
  }).join("")}</div>`;
}

// Hardware, Ollama status and recommended models with Download buttons. onChange runs when a download finishes.
async function localPanel(box, onChange) {
  box.innerHTML = `<div class="status"><span class="spinner"></span>${t("Checking this computer…")}</div>`;
  const [hw, st] = await Promise.all([api.hardware(), api.local_status()]);
  const H = hw.hw, A = hw.advice;
  const gpu = H.gpu ? `${esc(H.gpu)}${H.vram_gb ? ` · ${gb(H.vram_gb)}${H.vram_exact ? "" : "?"}` : ""}` : t("No graphics card found");
  const installed = new Set(st.models.map(m => m.name));
  box.innerHTML = `
    <div class="hw">
      <div><small>${t("Graphics card")}</small><b>${gpu}</b></div>
      <div><small>${t("RAM")}</small><b class="num">${gb(H.ram_gb)}</b></div>
      <div><small>${t("Free disk")}</small><b class="num">${bytes(H.disk_free_gb * 1073741824)}${H.disk_total_gb ? ` <span class="hw-of">${esc(t("of {total}", { total: bytes(H.disk_total_gb * 1073741824) }))}</span>` : ""}</b>
        ${H.disk_total_gb ? meter(1 - H.disk_free_gb / H.disk_total_gb, "used" + (H.disk_free_gb < Math.max(10, H.disk_total_gb * 0.1) ? " low" : "")) : ""}</div>
    </div>
    <p class="tier">${t(TIER_TEXT[A.tier])}</p>
    ${st.running ? `<div class="status ok">${icon("check")} ${t("Ollama {v} is running", { v: esc(st.version) })}</div>`
      : `<div class="note">${icon("info")}<span>${t("Local models need Ollama, a free app. Install it, start it, then press Check again.")}</span></div>
         <div class="row-btns">${st.can_install ? `<button class="btn primary small" data-install>${t("Install Ollama")}</button>` : ""}
         <button class="btn ${st.can_install ? "ghost" : "primary"} small" data-open="${esc(st.download_page)}">${t("Download Ollama")} ${icon("ext")}</button>
         <button class="btn ghost small" data-recheck>${icon("refresh")} ${t("Check again")}</button></div>`}
    <h4>${t("Recommended for this computer")}</h4>
    <div class="lmodels">${A.models.map(m => `<div class="lrow" data-m="${esc(m.name)}" data-size="${m.size_gb}">
      <div class="nm"><b>${esc(m.name)}</b><small>${t(ROLE_TEXT[m.role])} · ${gb(m.size_gb)}</small></div><div class="act"></div></div>`).join("")}</div>
    <p class="faint small-note">${t("Downloads start only when you press the button. Models are stored by Ollama on this computer.")}</p>
    <label class="check"><input type="checkbox" id="local-fallback" ${st.fallback !== false ? "checked" : ""}>
      <span><b>${t("Use a local model when the online limits run out")}</b><small>${t("In Cloud mode, when every free online model is out of its limit or there is no internet, a model downloaded here answers instead. It stays on this computer.")}</small></span></label>`;
  box.querySelectorAll("[data-open]").forEach(b => b.onclick = () => api.open_url(b.dataset.open));
  const lf = box.querySelector("#local-fallback");
  lf.onchange = async () => { S = await api.save_settings({ local_fallback: lf.checked }); };
  const inst = box.querySelector("[data-install]");
  if (inst) inst.onclick = async () => {
    if (!confirm(t("Install Ollama with winget? Windows may ask for administrator rights.") + "\n\nwinget install --id Ollama.Ollama --exact")) return;
    inst.disabled = true; inst.innerHTML = `<span class="spinner"></span>${t("Installing… this can take a few minutes.")}`;
    const r = await api.install_ollama();
    toast(r.text);
    localPanel(box, onChange);
  };
  const re = box.querySelector("[data-recheck]");
  if (re) re.onclick = () => localPanel(box, onChange);

  const paint = pulls => {
    const by = Object.fromEntries(pulls.map(p => [p.name, p]));
    let active = false;
    box.querySelectorAll(".lrow").forEach(row => {
      const name = row.dataset.m, p = by[name], act = row.querySelector(".act");
      if (p && p.status === "done") installed.add(name);
      if (installed.has(name)) act.innerHTML = `<span class="badge green">${icon("check")} ${t("Installed")}</span>`;
      else if (p && ["starting", "downloading", "verifying"].includes(p.status)) {
        active = true;
        const label = p.status === "verifying" ? t("Checking files…") : p.status === "starting" ? t("Starting…")
          : `${p.percent}% · ${gb(p.done_bytes / 1e9)} / ${gb(p.total_bytes / 1e9)}`;
        act.innerHTML = `<div class="bar"><i style="width:${p.percent}%"></i></div><span class="faint">${label}</span>
          <button class="btn ghost small" data-cancel>${t("Cancel")}</button>`;
        act.querySelector("[data-cancel]").onclick = async () => paint(await api.cancel_pull(name));
      } else {
        const size = +row.dataset.size, noDisk = H.disk_free_gb && H.disk_free_gb < size + 1;
        const err = p && p.status === "error" ? `<span class="status err">${esc(t("Download failed: {e}", { e: p.error }))}</span>` : "";
        act.innerHTML = `${err}<button class="btn ghost small" data-pull ${!st.running || noDisk ? "disabled" : ""}>
          ${noDisk ? t("Not enough disk space") : t("Download ({s})", { s: gb(size) })}</button>`;
        act.querySelector("[data-pull]").onclick = async () => { await api.pull_model(name); paint(await api.pulls()); };
      }
    });
    clearTimeout(pullTimer);
    if (active && document.body.contains(box)) pullTimer = setTimeout(async () => {
      const next = await api.pulls();
      if (next.some(p => p.status === "done" && !installed.has(p.name)) && onChange) onChange();
      paint(next);
    }, 700);
  };
  paint(st.pulls || []);
}

// Settings → Local models: any GGUF model from Hugging Face (what people use now, a search, the size of each file and
// whether it runs here); Ollama downloads the chosen file. Nothing is asked of Hugging Face until this is opened.
const HF_SORTS = [["trending", "Trending"], ["downloads", "Most downloaded"], ["likes", "Most liked"], ["new", "Recently updated"]];
const HF_FIT = { gpu: ["bolt", "Fast: fits the graphics card"], ram: ["chip", "Runs, but slower: uses the computer's memory"],
  no: ["warn", "Too big for this computer"] };
const HF_FIT_SHORT = { gpu: "fast", ram: "slower", no: "too big" };
const HF_ERR = { net: "Couldn't reach Hugging Face. Check the internet and try again.", busy: "Hugging Face asks to wait a little. Try again in a minute.",
  gated: "This model needs a Hugging Face account, so Lanterna can't download it.", gone: "This model is no longer on Hugging Face." };
const hfErr = e => HF_ERR[e] ? t(HF_ERR[e]) : t("Couldn't load the list: {error}", { error: e || "?" });
const compact = n => (+n || 0).toLocaleString(LANG, { notation: "compact", maximumFractionDigits: 1 });
const hfView = { q: "", sort: "trending", fits: true };
let hfTimer = 0;

// hf.co/<user>/<repo>:<file>.gguf → "<repo> · <quant>" (the lists and the model line stay readable)
function modelLabel(name) {
  const m = /^(?:hf\.co|huggingface\.co)\/[^/]+\/([^:]+):(.+)$/i.exec(String(name || ""));
  if (!m) return String(name || "");
  const q = /((?:UD-)?(?:I?Q\d(?:_[A-Z0-9]+)*|TQ\d_\d|MXFP4|BF16|F16|F32))\.gguf$/i.exec(m[2]);
  return m[1].replace(/-GGUF$/i, "") + (q ? " · " + q[1].toUpperCase() : "");
}

// facts in one line, each kept whole: a line breaks only between them, and the "·" of a fact that starts a line
// is out of sight (style.css: .facts)
const factLine = xs => `<span class="facts">${xs.filter(Boolean).map(x => `<span class="nw">${x}</span>`).join("")}</span>`;

function hfRow(m) {
  const fit = HF_FIT[m.fit];
  const when = m.updated ? t("updated {date}", { date: new Date(m.updated).toLocaleDateString(LANG) }) : "";
  const facts = factLine([m.params_b ? esc(t("{n}B parameters", { n: m.params_b.toLocaleString(LANG) })) : "",
    `<span title="${esc(t("Downloads"))}">${icon("save")}${compact(m.downloads)}</span>`,
    `<span title="${esc(t("Likes"))}">${icon("star")}${compact(m.likes)}</span>`,
    hfView.sort === "new" ? esc(when) : ""]);
  const fits = fit ? factLine([`${icon(fit[0])}${esc(t(fit[1]))}`, m.est_gb ? `~${gb(m.est_gb)}` : "",
    m.photos ? `${icon("photo")}${esc(t("Photos too"))}` : ""]) : "";
  return `<div class="lrow hf-row" data-id="${esc(m.id)}">
    <div class="nm"><b${when ? ` title="${esc(when)}"` : ""}>${esc(m.id)}</b>
      <small>${facts}</small>
      ${fit ? `<small class="hf-fit">${fits}</small>` : ""}</div>
    <div class="act">${m.installed ? `<span class="badge green">${icon("check")} ${t("Installed")}</span>` : ""}
      <button class="btn ghost small" data-files>${t("Choose a size")}</button></div>
    <button class="hf-open" data-open="${esc(m.url)}" title="${esc(t("Open on Hugging Face"))}" aria-label="${esc(t("Open on Hugging Face"))}">${icon("ext")}</button>
  </div>`;
}

async function hfPanel(box, onChange) {
  if (!box) return;
  box.innerHTML = `<details class="hf"><summary>${icon("down", "i hf-caret")}<b>${t("More models from Hugging Face")}</b>
      <small>${t("The models people use now, as on huggingface.co: a search, the size of each file and whether it runs on this computer. Ollama downloads the one you pick.")}</small></summary>
    <div class="hf-tools">
      <input class="field" id="hf-q" type="search" maxlength="80" spellcheck="false" placeholder="${esc(t("Search models, e.g. qwen, gemma, llama"))}"
        aria-label="${esc(t("Search models, e.g. qwen, gemma, llama"))}" value="${esc(hfView.q)}">
      <select class="field" id="hf-sort" aria-label="${esc(t("Sort"))}">${HF_SORTS.map(([v, l]) => `<option value="${v}" ${v === hfView.sort ? "selected" : ""}>${esc(t(l))}</option>`).join("")}</select>
    </div>
    <label class="check"><input type="checkbox" id="hf-fits" ${hfView.fits ? "checked" : ""}><span><b>${t("Only the ones that run on this computer")}</b></span></label>
    <div class="lmodels" id="hf-list"></div>
    <p class="faint small-note" id="hf-note" hidden></p>
    <div class="row-btns" id="hf-more-row" hidden><button class="btn ghost small" id="hf-more">${t("Show more")}</button></div>
  </details>`;
  const det = box.querySelector("details"), list = box.querySelector("#hf-list"), note = box.querySelector("#hf-note");
  const moreRow = box.querySelector("#hf-more-row"), q = box.querySelector("#hf-q");
  let next = "", st = null, H = null, seq = 0;
  const choose = async row => {
    const act = row.querySelector(".act");
    act.innerHTML = `<span class="status"><span class="spinner"></span>${t("Loading…")}</span>`;
    const r = await api.hf_files(row.dataset.id);
    if (!r.ok) { act.innerHTML = `<span class="status err">${icon("warn")} ${esc(hfErr(r.error))}</span>`; return; }
    if (!r.files.length) { act.innerHTML = `<span class="faint">${t("No file of this model can be downloaded through Ollama.")}</span>`; return; }
    act.innerHTML = `<select class="field hf-size" aria-label="${esc(t("Size"))}">${r.files.map((f, i) => `<option value="${i}" ${i === r.pick ? "selected" : ""}>${gb(f.size_gb)}${HF_FIT_SHORT[f.fit] ? " · " + esc(t(HF_FIT_SHORT[f.fit])) : ""} · ${esc(f.quant)}${i === r.pick ? " · " + esc(t("recommended")) : ""}</option>`).join("")}</select><span class="hf-go"></span>`;
    const sel = act.querySelector("select"), go = act.querySelector(".hf-go");
    let told = false;
    const paint = pulls => {
      const f = r.files[+sel.value], p = (pulls || []).find(x => x.name === f.name);
      clearTimeout(row._poll);
      if (p && p.status === "done") f.installed = true;
      if (f.installed) {
        go.innerHTML = `<span class="badge green">${icon("check")} ${t("Installed")}</span>`;
        if (p && !told && onChange) { told = true; onChange(); }
        return;
      }
      if (p && ["starting", "downloading", "verifying"].includes(p.status)) {
        const label = p.status === "verifying" ? t("Checking files…") : p.status === "starting" ? t("Starting…")
          : `${p.percent}% · ${gb(p.done_bytes / 1e9)} / ${gb(p.total_bytes / 1e9)}`;
        go.innerHTML = `<div class="bar"><i style="width:${p.percent}%"></i></div><span class="faint">${label}</span>
          <button class="btn ghost small" data-cancel>${t("Cancel")}</button>`;
        go.querySelector("[data-cancel]").onclick = async () => paint(await api.cancel_pull(f.name));
        row._poll = setTimeout(async () => { if (document.body.contains(row)) paint(await api.pulls()); }, 700);
        return;
      }
      const noDisk = H.disk_free_gb && H.disk_free_gb < f.size_gb + 1, tooBig = f.fit === "no";
      const err = p && p.status === "error" ? `<span class="status err">${esc(t("Download failed: {e}", { e: p.error }))}</span>` : "";
      go.innerHTML = `${err}<button class="btn ghost small" data-pull ${!st.running || noDisk || tooBig ? "disabled" : ""}
        ${st.running ? "" : `title="${esc(t("Start Ollama to download models."))}"`}>${noDisk ? t("Not enough disk space")
        : tooBig ? t("Too big for this computer") : t("Download ({s})", { s: gb(f.size_gb) })}</button>`;
      go.querySelector("[data-pull]").onclick = async () => {
        const x = await api.pull_model(f.name);
        if (!x.ok) toast(x.error === "ollama" ? t("Start Ollama to download models.") : t("Download failed: {e}", { e: x.error }));
        paint(await api.pulls());
      };
    };
    sel.onchange = () => paint([]);
    paint(await api.pulls());
  };
  const load = async more => {
    const my = ++seq;
    if (!more) { next = ""; list.innerHTML = `<div class="status"><span class="spinner"></span>${t("Loading…")}</div>`; moreRow.hidden = true; }
    if (!st) { const [hw, ls] = await Promise.all([api.hardware(), api.local_status()]); H = hw.hw; st = ls; }
    const r = await api.hf_models(hfView.q, hfView.sort, more ? next : "", hfView.fits);
    if (my !== seq) return;                                   // a newer search started meanwhile
    if (!more) list.innerHTML = "";
    if (!r.ok) {
      list.insertAdjacentHTML("beforeend", `<div class="status err">${icon("warn")} ${esc(hfErr(r.error))}</div>`);
      moreRow.hidden = true;
      return;
    }
    list.insertAdjacentHTML("beforeend", r.models.map(hfRow).join(""));
    if (!list.children.length) list.innerHTML = `<p class="faint small-note">${t("Nothing found.")}</p>`;
    note.textContent = t("Some models are hidden because they don't fit this computer. Untick the box to see them.");
    note.hidden = !(hfView.fits && r.hidden);
    next = r.next || "";
    moreRow.hidden = !next;
    list.querySelectorAll("[data-open]").forEach(b => b.onclick = () => api.open_url(b.dataset.open));
    list.querySelectorAll("[data-files]").forEach(b => b.onclick = () => choose(b.closest(".hf-row")));
  };
  q.oninput = () => { clearTimeout(hfTimer); hfTimer = setTimeout(() => { hfView.q = q.value.trim(); load(false); }, 450); };
  q.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); clearTimeout(hfTimer); hfView.q = q.value.trim(); load(false); } };
  box.querySelector("#hf-sort").onchange = e => { hfView.sort = e.target.value; load(false); };
  box.querySelector("#hf-fits").onchange = e => { hfView.fits = e.target.checked; load(false); };
  box.querySelector("#hf-more").onclick = () => load(true);
  det.ontoggle = () => { if (det.open && !list.children.length) load(false); };
}

function keyRow(id) {
  // a service may say what to paste (Cloudflare: its API token): the box's hint
  const hint = ((S && S.providers || []).find(x => x.id === id) || {}).key_hint || "Paste your key";
  return `<div class="keyrow" data-key="${id}">
      <div class="wrap"><input class="field" type="password" placeholder="${esc(t(hint))}" spellcheck="false" autocomplete="off">
        <button class="eye" type="button" title="Show">${icon("eye")}</button></div>
      <button class="btn ghost chk">${t("Check")}</button>
    </div><div class="status"></div>`;
}

function wireKeyRow(root, id, onOk) {
  const row = root.querySelector(`[data-key="${id}"]`);
  const inp = row.querySelector("input"), st = row.nextElementSibling, btn = row.querySelector(".chk");
  row.querySelector(".eye").onclick = () => { inp.type = inp.type === "password" ? "text" : "password"; };
  const go = async () => {
    if (!inp.value.trim()) return inp.focus();
    btn.disabled = true; st.className = "status"; st.innerHTML = `<span class="spinner"></span>${t("Checking…")}`;
    let r;
    try { r = await api.check_key(id, inp.value); } catch (e) { r = { ok: false, error: "other", message: String(e) }; }
    btn.disabled = false;
    if (r.ok) {
      inp.value = ""; st.className = "status ok"; st.innerHTML = `${icon("check")} ${t("The key works!")}`;
      S = await api.state(); onOk && onOk();
    } else {
      st.className = "status err";
      st.textContent = r.error === "auth" || r.error === "bad_request" ? t("This key doesn't work. Check that you copied all of it.")
        : r.error === "network" ? t("No internet connection to {p}.", { p: pname(id) })
        : r.error === "need_account" ? t("Lanterna couldn't find your Account ID. Paste it after the token, with a space: it is on Cloudflare's Workers AI page.")
        : r.error === "bad_reply" ? t("{p} answered, but not the way it should. The service may have changed or closed; try another one.", { p: pname(id) })
        : r.error === "vault" ? t("Your system has no secure key storage. Set the key as an environment variable instead, e.g. GROQ_API_KEY.") : t("Something went wrong: {e}", { e: r.message || r.error });
    }
  };
  btn.onclick = go;
  inp.onkeydown = e => { if (e.key === "Enter") go(); };
  inp.focus();
}

// ---------------------------------------------------------------- main
function renderMain() {
  const app = $("#app");
  app.className = "";
  const care = t("Lanterna can make mistakes. Check important facts."),     // under the box: the first sentence fits,
    careShort = care.slice(0, care.indexOf(". ") + 1 || care.length);       // the whole one shows on hover
  app.innerHTML = `<div class="shell">
    <aside class="side">
      <div class="brand">${lamp()}<b>Lanterna</b></div>
      <div class="newrow"><button class="btn ghost newchat" id="new" title="${esc(t("New chat"))} (Ctrl+N)" aria-keyshortcuts="Control+N">${icon("plus")} ${t("New chat")}</button>
        <button class="btn ghost newpriv" id="new-private" title="${esc(t("Private chat: not saved, memory not used"))}">${icon("incog")}</button></div>
      <label class="find"><span class="find-ic">${icon("search")}</span><input id="find" type="search" autocomplete="off" spellcheck="false"
        placeholder="${t("Search chats")}" aria-label="${t("Search chats")}" aria-keyshortcuts="Control+K"><button id="find-x" hidden title="${t("Close")}" aria-label="${esc(t("Close"))}">${icon("x")}</button><kbd class="find-key" aria-hidden="true">Ctrl K</kbd></label>
      <nav class="threads" id="threads" aria-label="${esc(t("Chats"))}"></nav>
      <div class="side-foot">
        <button id="open-connectors">${icon("plug")} ${t("Connectors")}</button>
        <button id="open-history">${icon("history")} ${t("What Lanterna did")}</button>
        <button id="open-settings">${icon("gear")} ${t("Settings")}</button>
        <button id="open-about">${icon("info")} ${t("About")}</button>
      </div>
    </aside>
    <main class="main">
      <div class="top"><button class="menu" id="menu" title="${esc(t("Chats"))}" aria-label="${esc(t("Chats"))}">${icon("menu")}</button><div class="title" id="title" role="heading" aria-level="1">Lanterna</div><div class="chip" id="model" hidden><i></i><span></span></div><button class="iconbtn" id="memory-chat" title="${esc(t("Chat memory"))}" aria-label="${esc(t("Chat memory"))}" hidden>${icon("pin")}<b class="mem-count" hidden></b></button><button class="iconbtn" id="save-chat" title="${esc(t("Save chat"))}" hidden>${icon("save")}</button></div>
      <div class="scroll" id="scroll"><div class="msgs" id="msgs"></div></div>
      <div class="composer">
        <button class="to-end" id="to-end" title="${esc(t("To the latest message"))}" aria-label="${esc(t("To the latest message"))}">${icon("down")}</button>
        <div class="files" id="files" hidden></div>
        <div class="box"><button class="attach" id="attach" title="${esc(t("Attach a file or photo"))}" aria-label="${esc(t("Attach a file or photo"))}">${icon("clip")}</button>
          <input type="file" id="file" multiple hidden>
          <textarea id="input" rows="1" placeholder="${t("Message Lanterna…")}" aria-label="${esc(t("Message Lanterna…"))}"></textarea>
          <button class="mic" id="mic" title="${esc(t("Voice input (F2)"))}" aria-label="${esc(t("Voice input (F2)"))}">${icon("mic")}</button>
          <button class="send" id="send" disabled title="${esc(t("Send"))}" aria-label="${esc(t("Send"))}">${icon("send")}</button></div>
        <div class="under">
          <div class="fold-wrap"><button class="fold" id="fold" aria-haspopup="menu" aria-expanded="false">${icon("folder")}<span></span>${icon("down", "i caret")}</button><button class="fold role-btn none" id="role-btn" title="${esc(t("Role of this chat"))}" aria-haspopup="menu" aria-expanded="false"><b class="role-ic">${icon("role")}</b><span></span>${icon("down", "i caret")}</button><button class="fold role-btn depth-btn none" id="depth-btn" title="${esc(t("How long to think"))}" aria-haspopup="menu" aria-expanded="false"><b class="role-ic">${icon("bulb")}</b><span></span>${icon("down", "i caret")}</button><button class="fold role-btn code-btn none" id="code-btn" aria-pressed="false"><b class="role-ic">${icon("code")}</b><span>${esc(t("Code"))}</span></button></div>
          <button class="lim" id="lim" hidden><span class="lim-track"><i></i></span><span class="lim-tx"></span></button>
          <span class="hint" title="${esc(care)}">${esc(careShort)}</span>
        </div>
      </div>
    </main>
    <div class="sr-only" id="sr-say" aria-live="polite" aria-atomic="true"></div>
  </div>`;
  $("#new").onclick = () => openThread(null);
  $("#new-private").onclick = () => { if (!busy) openThread(null, true); };
  windowKeys();
  setupFind();
  $("#open-settings").onclick = openSettings;
  $("#open-about").onclick = openAbout;
  $("#open-history").onclick = openHistory;
  $("#open-connectors").onclick = () => openConnectors();
  $("#menu").onclick = () => $(".shell").classList.toggle("open");
  const inp = $("#input");
  inp.value = drafts[draftKey()] || "";      // a redraw (Settings closed) keeps the unsent text, before anything saves
  const fit = () => {
    // empty box: natural one-line height (measuring before layout gives a huge scrollHeight)
    inp.style.height = "auto";
    if (inp.value) inp.style.height = Math.min(inp.scrollHeight, 200) + "px";
    $("#send").disabled = busy ? !!(live && live.stopping) : !inp.value.trim() && !pending.length;
    saveDraft(); };
  inp.oninput = fit;
  inp.onkeydown = e => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); }
    else if (e.key === "Enter" && e.shiftKey && listEnter(inp)) { e.preventDefault(); fit(); }
  };
  inp.addEventListener("input", shortcutMenu);           // "/" and a name: a saved shortcut
  inp.addEventListener("keydown", shortcutKeys, true);   // before Enter sends
  $("#send").onclick = () => (busy ? stopAnswer() : send());
  $("#mic").onclick = micClick;
  if (recording) $("#mic").classList.add("rec");
  if (!window.__micKey) {
    window.__micKey = true;
    document.addEventListener("keydown", e => {
      if (e.key === "F2" && $("#mic") && !document.querySelector(".veil:not(.closing)")) { e.preventDefault(); micClick(); }
      else if (e.key === "Escape" && recording) { e.stopImmediatePropagation(); e.preventDefault(); recording = false;
        $("#input").placeholder = t("Message Lanterna…"); $("#mic").classList.remove("rec"); api.voice_cancel(); }
    }, true);
  }
  $("#attach").onclick = () => $("#file").click();
  $("#file").onchange = e => { addFiles(e.target.files); e.target.value = ""; };
  const main = $(".main");
  main.dataset.drop = t("Drop files to attach them");
  $("#scroll").addEventListener("scroll", paintToEnd, { passive: true });
  $("#to-end").onclick = () => { const s = $("#scroll"); s.scrollTo({ top: s.scrollHeight, behavior: CALM.matches ? "auto" : "smooth" }); };
  main.ondragover = e => { e.preventDefault(); main.classList.add("drop"); };
  main.ondragleave = e => { if (e.target === main) main.classList.remove("drop"); };
  main.ondrop = e => { e.preventDefault(); main.classList.remove("drop"); addFiles(e.dataTransfer.files); };
  inp.onpaste = e => { const fs = e.clipboardData && e.clipboardData.files; if (fs && fs.length) { e.preventDefault(); addFiles(fs); } };
  pending = []; paintFiles();
  $("#lim").onclick = () => { openSettings(); setTimeout(() => { const l = $("#limits"); if (l) l.scrollIntoView({ block: "center" }); }, 300); };
  $("#fold").onclick = e => { e.stopPropagation(); folderMenu(); };
  $("#role-btn").onclick = e => { e.stopPropagation(); roleMenu(); };
  $("#depth-btn").onclick = e => { e.stopPropagation(); depthMenu(); };
  $("#code-btn").onclick = e => { e.stopPropagation(); toggleCode(); };
  // 7: the hint's first sentence shows whole or not at all (its whole text is on hover)
  const hint = $(".under .hint");
  if (hint && window.ResizeObserver) new ResizeObserver(() => hint.classList.toggle("gone", hint.scrollWidth > hint.clientWidth + 1)).observe(hint);
  paintLimit();
  // redrawn (a new language, the settings closed…): the chat that was open stays open, a private or a new one too;
  // the first time, the newest chat opens
  const was = drawn ? thread : undefined;
  drawn = true;
  refreshThreads().then(list => thread && thread < 0 ? openThread(thread) : privateNext ? openThread(null, true, was === null)
    : was === null ? openThread(null, false, true)
    : openThread(was && list.some(x => x.id === was) ? was : !QUICK && list.length ? list[0].id : null));
  api.models(false).then(r => setModel(r.current));
  if (!QUICK && !window.__alerts) { window.__alerts = true; watchAlerts(); watchSync(); }
}

// ---------------------------------------------------------------- voice input (the mic button / F2)
let recording = false;
const VOICE_ERR = { off: "Turn on voice input in Settings first.", no_engine: "Download the speech engine in Settings → Voice input first.", no_key: "Online voice input needs the Groq key (Settings → Keys).",
  no_mic: "No microphone found.", network: "Couldn't reach the speech service. Check the internet.", engine: "The speech engine didn't work this time.", empty: "I didn't hear anything. Try again a bit closer to the microphone." };
async function micClick() {
  const b = $("#mic");
  if (!b || b.disabled) return;
  if (!recording) {
    const r = await api.voice_start();
    if (!r.ok) {
      toast(t(VOICE_ERR[r.error] || VOICE_ERR.engine));
      if (["off", "no_engine"].includes(r.error) && !QUICK) { openSettings(); setTimeout(() => { const v = $("#voice-set"); if (v) v.scrollIntoView({ block: "center" }); }, 350); }
      return;
    }
    recording = true; b.classList.add("rec"); b.title = t("Stop and turn into text");
    $("#input").placeholder = t("Listening… Press F2 again to stop.");
    return;
  }
  recording = false; b.classList.remove("rec"); b.classList.add("wait"); b.disabled = true; b.innerHTML = `<span class="spinner"></span>`;
  $("#input").placeholder = t("Turning speech into text…");
  const r = await api.voice_stop();
  b.classList.remove("wait"); b.disabled = false; b.innerHTML = icon("mic"); b.title = t("Voice input (F2)");
  $("#input").placeholder = t("Message Lanterna…");
  if (!r.ok) return toast(t(VOICE_ERR[r.error] || VOICE_ERR.engine));
  const inp = $("#input");
  inp.value = (inp.value.trim() ? inp.value.trimEnd() + " " : "") + r.text;
  inp.oninput(); inp.focus();
}

// ---------------------------------------------------------------- the quick-question window (Windows)
let quickAt = 0;
function renderQuick() {
  renderMain();
  document.body.classList.add("quick");
  $(".top").innerHTML = `<div class="title" id="title">${esc(t("Quick question"))}</div><div class="chip" id="model" hidden><i></i><span></span></div>
    <button class="iconbtn" id="q-shot" title="${esc(t("Attach a screenshot"))}">${icon("camera")}</button>
    <button class="iconbtn" id="q-open" title="${esc(t("Open in Lanterna"))}">${icon("ext")}</button>
    <button class="iconbtn" id="q-close" title="${esc(t("Close"))}">${icon("x")}</button>`;
  api.models(false).then(r => setModel(r.current));
  $("#q-shot").onclick = async () => {
    const f = await api.screenshot();
    if (f && f.data) { pending.push(f); paintFiles(); $("#input").oninput(); }
    $("#input").focus();
  };
  $("#q-open").onclick = () => api.open_in_main(thread);
  $("#q-close").onclick = () => api.quick_hide();
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !document.querySelector(".veil:not(.closing)")) api.quick_hide(); });
}

// ---------------------------------------------------------------- Chrome's side panel (Lanterna's extension)
const MODES = [["ask", "Ask first"], ["semi", "Semi-automatic"], ["full", "Automatic"]];
const SYNC_ERR = { drive_full: "Your Google Drive is full, so Lanterna can't save its copy there. Free some space in Drive: Lanterna tries again by itself.", drive_busy: "Google Drive asked to wait a little. Lanterna tries again by itself in a few minutes." };   // sync stays signed in
let panelState = {};
// "Ask Lanterna" in the page's menu (sidepanel.js) arrives as soon as this page loads, often before Lanterna
// knows its extension's id: the listener starts at once and keeps early questions until then (third audit C9)
let panelAsks = [];
window.addEventListener("message", e => {
  if (!e.data || e.data.lanterna !== "ask" || !e.data.ask) return;
  panelAsks.push({ origin: e.origin, ask: e.data.ask, at: Date.now() });
  flushPanelAsks();
});
function flushPanelAsks() {
  // only Lanterna's own extension (its id is fixed by the manifest's key), not any other one (second audit B8)
  const own = panelState && panelState.id ? "chrome-extension://" + panelState.id : "";
  if (!own || !$("#p-tab")) return;
  const now = Date.now(), keep = panelAsks;
  panelAsks = [];
  for (const m of keep) if (m.origin === own && now - m.at < 30000) panelAsk(m.ask);
}
let recDialog = false;                                 // the "name this shortcut" dialog is open
function renderPanel() {
  renderMain();
  document.body.classList.add("panel");
  $(".main").insertBefore(h(`<div class="pbar">
      <span class="tabchip" id="p-tab">${icon("globe")}<span>${esc(t("No tab"))}</span></span>
      <select class="field p-mode" id="p-mode" aria-label="${esc(t("How much Lanterna asks first"))}" title="${esc(t("How much Lanterna asks first"))}">
        ${MODES.map(([m, l]) => `<option value="${m}">${esc(t(l))}</option>`).join("")}</select>
      <button class="iconbtn" id="p-rec" title="${esc(t("Record my steps"))}" aria-label="${esc(t("Record my steps"))}">${icon("rec")}</button>
    </div>`), $("#scroll"));
  $("#p-mode").onchange = async e => { S = await api.save_settings({ browser_mode: e.target.value }); paintPanel(); };
  $("#p-rec").onclick = async () => {
    const b = $("#p-rec");
    b.disabled = true;
    try {
      const r = panelState.recording ? await api.browser_record_stop() : await api.browser_record_start();
      if (!r.ok && r.error) toast(t("Couldn't do it: {error}", { error: r.error }));
      else if (!r.ok) toast(t("No steps were recorded."));
      else if (!r.tab) await takeRecorded();
      else toast(t("Do the steps in the tab, then press Stop recording."));
    } finally { b.disabled = false; paintPanel(); }
  };
  paintPanel();
  setInterval(paintPanel, 3000);
}

async function paintPanel() {
  let st;
  try { st = await api.browser_status(); } catch (e) { return; }
  panelState = st;
  const chip = $("#p-tab");
  if (!chip) return;
  if (panelAsks.length) flushPanelAsks();
  const tab = st.tab || {};
  chip.querySelector("span").textContent = tab.title || tab.url || t("No tab");
  chip.title = tab.url || "";
  const sel = $("#p-mode");
  if (sel && document.activeElement !== sel) sel.value = st.mode;
  const rec = $("#p-rec");
  rec.classList.toggle("rec", !!st.recording);
  rec.title = rec.ariaLabel = t(st.recording ? "Stop recording" : "Record my steps");
  if (st.recorded && !recDialog) await takeRecorded();
}

async function takeRecorded() {
  const r = await api.browser_recorded_take();
  if (r && r.text && !recDialog) shortcutDialog({ text: r.text, recorded: true });
}

function panelAsk(ask) {
  const inp = $("#input");
  if (!inp || busy) return;
  const title = String(ask.title || "").slice(0, 120);
  if (ask.kind === "selection" && ask.text) inp.value = t("About this text from «{title}»:", { title }) + "\n\n" + String(ask.text).slice(0, 4000) + "\n\n";
  else if (ask.kind === "link" && ask.url) inp.value = t("About this link: {url}", { url: ask.url }) + "\n";
  else inp.value = t("About the page «{title}»:", { title }) + " ";
  inp.oninput(); inp.focus();
  inp.setSelectionRange(inp.value.length, inp.value.length);
}

// "/" shortcuts: a saved message the user calls by its name (Settings → Chrome, or made from recorded steps)
let SHORTCUTS = null;
async function shortcutMenu() {
  const inp = $("#input");
  const m = /^\/([\w-]*)$/.exec(inp.value);
  let menu = document.querySelector(".sc-menu");
  if (!m) { if (menu) menu.remove(); return; }
  if (SHORTCUTS === null) SHORTCUTS = await api.shortcuts();
  if (!/^\/([\w-]*)$/.test(inp.value)) return;          // it changed while the list was coming
  const items = SHORTCUTS.filter(x => x.name.startsWith(m[1].toLowerCase())).slice(0, 8);
  if (!menu) { menu = h(`<div class="sc-menu" role="listbox" aria-label="${esc(t("Shortcuts"))}"></div>`); $(".composer .box").before(menu); }
  menu.innerHTML = items.map((x, i) => `<button role="option" data-n="${esc(x.name)}" class="${i ? "" : "on"}"><b>/${esc(x.name)}</b><span>${esc(x.text.replace(/\s+/g, " ").slice(0, 90))}</span></button>`).join("")
    + `<button role="option" data-new class="${items.length ? "" : "on"}">${icon("plus")}<span>${esc(t(SHORTCUTS.length ? "New shortcut" : "No shortcuts yet: make one"))}</span></button>`;
  menu.querySelectorAll("button").forEach(b => b.onmousedown = e => { e.preventDefault(); pickShortcut(b); });
}

function shortcutKeys(e) {
  const menu = document.querySelector(".sc-menu");
  if (!menu || e.isComposing) return;
  const opts = [...menu.querySelectorAll("button")];
  let i = opts.findIndex(o => o.classList.contains("on"));
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    e.preventDefault(); e.stopImmediatePropagation();
    if (opts[i]) opts[i].classList.remove("on");
    i = (i + (e.key === "ArrowDown" ? 1 : opts.length - 1)) % opts.length;
    opts[i].classList.add("on");
  } else if ((e.key === "Enter" && !e.shiftKey) || e.key === "Tab") {
    e.preventDefault(); e.stopImmediatePropagation();
    pickShortcut(opts[Math.max(0, i)]);
  } else if (e.key === "Escape") { e.preventDefault(); e.stopImmediatePropagation(); menu.remove(); }
}

function pickShortcut(b) {
  const inp = $("#input");
  const menu = document.querySelector(".sc-menu");
  if (menu) menu.remove();
  if (!b) return;
  if (b.dataset.new !== undefined) { inp.value = ""; inp.oninput(); shortcutDialog({}); return; }
  const x = (SHORTCUTS || []).find(s => s.name === b.dataset.n);
  if (x) { inp.value = x.text; inp.oninput(); inp.focus(); }
}

function shortcutDialog(sc, after) {
  recDialog = true;
  const v = dialog(t(sc.name ? "Edit the shortcut" : "New shortcut"), `<section class="sc-form">
      ${sc.recorded ? `<p class="muted">${esc(t("Lanterna wrote down your steps. Give them a name: typing / and the name does them again."))}</p>` : ""}
      <label class="cc-lbl" for="sc-name">${esc(t("Name (you type it after /)"))}</label>
      <input class="field" id="sc-name" maxlength="30" value="${esc(sc.name || "")}" placeholder="${esc(t("for example: homework"))}">
      <label class="cc-lbl" for="sc-text">${esc(t("What Lanterna should do"))}</label>
      <textarea class="field" id="sc-text" rows="8" maxlength="4000">${esc(sc.text || "")}</textarea>
      <div class="dlg-btns"><button class="btn ghost small" id="sc-no">${esc(t("Cancel"))}</button>
        <button class="btn primary small" id="sc-ok">${esc(t("Save"))}</button></div></section>`, () => { recDialog = false; });
  const close = () => v.querySelector("header button").click();
  $("#sc-no", v).onclick = close;
  $("#sc-ok", v).onclick = async () => {
    const r = await api.shortcut_save($("#sc-name", v).value, $("#sc-text", v).value, sc.name || "");
    if (!r.ok) { toast(t("Give the shortcut a name and what it should do.")); return; }
    SHORTCUTS = r.items;
    close();
    toast(t("Saved: type /{name} in the message box.", { name: r.name }));
    if (after) after();
  };
  setTimeout(() => $("#sc-name", v).focus(), 50);
}

// text the user copied a moment ago: one click to translate, explain or fix it (nothing is sent before the click)
const COPIED_MAX = 6000;
const COPIED_ASK = {
  translate: "Translate this text into English. If it is already in English, translate it into the language I usually write in. Answer with the translation only:",
  explain: "Explain simply what this text means:",
  fix: "Fix the spelling and grammar in this text. Keep its language and meaning, and answer with the corrected text only:",
};
function showCopied(text) {
  document.querySelectorAll(".copied").forEach(x => x.remove());
  if (!text) return;
  const cut = text.length > COPIED_MAX;
  const body = cut ? text.slice(0, COPIED_MAX) : text;
  const el = h(`<div class="copied"><div class="cp-head"><b>${esc(t("Text you copied"))}</b>
      <button class="cp-x" title="${esc(t("Close"))}">${icon("x")}</button></div>
    <div class="cp-text"></div>
    <div class="cp-acts">${Object.keys(COPIED_ASK).map(k => `<button class="btn ghost small" data-k="${k}">${esc(t({ translate: "Translate", explain: "Explain", fix: "Fix mistakes" }[k]))}</button>`).join("")}</div></div>`);
  el.querySelector(".cp-text").textContent = body.replace(/\s+/g, " ").slice(0, 220) + (body.length > 220 ? "…" : "");
  el.querySelector(".cp-x").onclick = () => el.remove();
  el.querySelectorAll("[data-k]").forEach(b => b.onclick = () => {
    if (busy) return;
    el.remove();
    $("#input").value = t(COPIED_ASK[b.dataset.k]) + "\n\n" + body + (cut ? "\n\n[" + t("The text was cut to the first {n} characters.", { n: COPIED_MAX }) + "]" : "");
    send();
  });
  $(".composer").prepend(el);
}

// a picture copied a moment ago (a snip from Win+Shift+S): explain it, translate its text, or attach it and ask
const PIC_ASK = {
  explain: "Explain what is in this picture:",
  translate: "Translate the text in this picture into English. If it is already in English, translate it into the language I usually write in. Answer with the translation only.",
};
function showCopiedPic(pic) {
  if (!pic || !pic.data) return;
  const el = h(`<div class="copied pic"><div class="cp-head"><b>${esc(t("Picture you copied"))}</b>
      <button class="cp-x" title="${esc(t("Close"))}">${icon("x")}</button></div>
    <div class="cp-pic"><img alt=""></div>
    <div class="cp-acts"><button class="btn ghost small" data-k="explain">${esc(t("Explain"))}</button>
      <button class="btn ghost small" data-k="translate">${esc(t("Translate"))}</button>
      <button class="btn ghost small" data-k="ask">${esc(t("Ask about it"))}</button></div></div>`);
  el.querySelector("img").src = "data:image/png;base64," + pic.data;
  el.querySelector(".cp-x").onclick = () => el.remove();
  el.querySelectorAll("[data-k]").forEach(b => b.onclick = () => {
    if (busy) return;
    el.remove();
    pending.push({ name: pic.name, size: pic.size, data: pic.data }); paintFiles();
    const inp = $("#input");
    if (b.dataset.k === "ask") { inp.oninput(); inp.focus(); return; }
    inp.value = t(PIC_ASK[b.dataset.k]);
    send();
  });
  $(".composer").prepend(el);
}

// called by the app when the hotkey (or the tray) opens the quick window; file = a screenshot to attach,
// copied = text copied a moment ago, pic = a picture copied a moment ago (when no text was)
window.quickOpen = (file, copied, pic) => {
  if (!$("#input")) return;
  const stale = Date.now() - quickAt > 10 * 60 * 1000;          // back within 10 minutes: the same quick chat
  quickAt = Date.now();
  if (stale && !busy) openThread(null);
  if (file && file.data) { pending.push(file); paintFiles(); $("#input").oninput(); }
  showCopied(copied || "");
  showCopiedPic(pic);
  setTimeout(() => $("#input").focus(), 60);
};

// the main window comes back from the tray (maybe with a quick chat to go on with)
window.onShown = tid => {
  if (!$("#threads")) return;
  refreshThreads();
  if (tid) openThread(tid);
};

let shownModel = "";
function setModel(label) {
  const c = $("#model");
  if (label) shownModel = label;
  if (!c) return;
  const sp = c.querySelector("span"), was = sp.textContent;
  c.hidden = !label;
  sp.textContent = label || "";
  if (label && was && was !== label) motion(c, [{ opacity: .2, transform: "translateY(-4px)" }, { opacity: 1, transform: "none" }], 320);
}

// the chat's name on top: a new one slides in softly
function setTitle(text) {
  const el = $("#title");
  if (!el || el.textContent === text) return;
  el.textContent = text;
  motion(el, [{ opacity: 0, transform: "translateY(5px)" }, { opacity: 1, transform: "none" }], 320);
}

// Lanterna is writing an answer: the page shows it (the message box glows, the model's dot pulses)
function setBusy(on) {
  busy = on;
  document.body.classList.toggle("busy", on);
  // while it answers, the send button is Stop (Esc does the same)
  const b = $("#send");
  if (!b) return;
  b.classList.toggle("stop", on);
  b.classList.remove("stopping");
  b.innerHTML = icon(on ? "stop" : "send");
  const name = on ? t("Stop (Esc)") : t("Send");
  b.title = name;
  b.setAttribute("aria-label", name);
  if (on) b.disabled = false;
}

// Stop: the answer ends where it is; the words written so far stay. The model is told at once, the page waits
// for its last word (so the next message comes after it in the chat)
function stopAnswer() {
  if (!busy || !live || live.stopping) return;
  live.stopping = true;
  const b = $("#send");
  if (b) { b.classList.add("stopping"); b.disabled = true; }
  if (live.sid) api.stop_answer(live.sid);            // pressed in its very first moment: send() tells it right after
}

// the mini-questionnaire before a big task: options as buttons, "Other" as text; the answers go as my next message
function askForm(qs) {
  const f = h(`<div class="ask"><b>${esc(t("Questions for you:"))}</b>${qs.map((q, i) => `<div class="ask-q" data-i="${i}">
      <div>${i + 1}. ${esc(q.question)}</div>
      <div class="ask-opts">${(q.options || []).map((o, j) => `<button class="btn ghost small" data-j="${j}">${esc(o)}</button>`).join("")}</div>
      <input class="field ask-other" placeholder="${esc(t("Other"))}…"></div>`).join("")}
    <div class="ask-act"><button class="btn primary small ask-send">${esc(t("Send answers"))}</button>
      <button class="btn ghost small ask-skip">${esc(t("Skip"))}</button></div></div>`);
  f.querySelectorAll(".ask-q").forEach(row => {
    const q = qs[+row.dataset.i], other = row.querySelector(".ask-other");
    row.querySelectorAll("[data-j]").forEach(b => b.onclick = () => {
      if (!q.multi) row.querySelectorAll("[data-j]").forEach(x => x !== b && x.classList.remove("on"));
      b.classList.toggle("on"); if (!q.multi) other.value = "";
    });
    other.oninput = () => { if (!q.multi && other.value) row.querySelectorAll("[data-j]").forEach(x => x.classList.remove("on")); };
  });
  const go = text => { if (busy) return; f.remove(); $("#input").value = text; send(); };
  f.querySelector(".ask-send").onclick = () => go(t("My answers to your questions:") + "\n" + qs.map((q, i) => {
    const row = f.querySelector(`.ask-q[data-i="${i}"]`);
    const picked = [...row.querySelectorAll("[data-j].on")].map(b => q.options[+b.dataset.j]);
    const own = row.querySelector(".ask-other").value.trim();
    const ans = [...picked, ...(own ? [own] : [])].join(", ");
    return `${i + 1}. ${q.question} — ${ans || t("(skipped)")}`;
  }).join("\n"));
  f.querySelector(".ask-skip").onclick = () => go(t("Skip the questions: do it your way and tell me what you assumed."));
  return f;
}

// the search box above the chat list: words in a chat's name or messages (2+ letters)
let findTimer = null;
const findQuery = () => { const f = $("#find"); return f ? f.value.trim() : ""; };
function setupFind() {
  const f = $("#find"), x = $("#find-x");
  if (!f) return;
  f.oninput = () => { x.hidden = !f.value; clearTimeout(findTimer); findTimer = setTimeout(refreshThreads, 180); };
  f.onkeydown = e => { if (e.key === "Escape" && f.value) { e.stopPropagation(); f.value = ""; f.oninput(); } };
  x.onclick = () => { f.value = ""; f.oninput(); f.focus(); };
}
function markWords(text, q) {               // the found words in bold, the rest escaped
  const lo = text.toLowerCase(), ql = q.toLowerCase();
  let out = "", at = 0, i;
  while (ql && (i = lo.indexOf(ql, at)) >= 0) { out += esc(text.slice(at, i)) + "<mark>" + esc(text.slice(i, i + q.length)) + "</mark>"; at = i + q.length; }
  return out + esc(text.slice(at));
}
async function showFound(q) {
  const found = await api.search_chats(q);
  if (q !== findQuery()) return;            // typed on meanwhile
  const nav = $("#threads");
  nav.innerHTML = found.length ? `<h6>${esc(t("Found: {n}", { n: found.length }))}</h6>` + found.map(x => `<button class="th found ${x.id === thread ? "on" : ""}" data-id="${x.id}">
      <span class="f-title">${markWords(x.title || t("New chat"), q)}</span>${x.snippet ? `<small class="f-snip">${markWords(x.snippet, q)}</small>` : ""}</button>`).join("")
    : `<p class="find-none">${esc(t("Nothing found."))}</p>`;
  nav.querySelectorAll(".th").forEach(b => b.onclick = async () => {
    await openThread(+b.dataset.id); $(".shell").classList.remove("open");
    showHit(q);
  });
}
function showHit(q) {                       // the first message with the words: scrolled to and lit up for a moment
  const ql = q.toLowerCase();
  const m = [...document.querySelectorAll("#msgs .msg")].find(el => el.textContent.toLowerCase().includes(ql));
  if (!m) return;
  m.scrollIntoView({ block: "center" });
  m.classList.add("hit"); setTimeout(() => m.classList.remove("hit"), 2200);
}

async function refreshThreads() {
  const [list, folders] = await Promise.all([api.threads(), api.folders()]);
  const q = findQuery();
  if (q.length >= 2) { showFound(q); return list; }
  if (chatMenuEl) { listStale = true; return list; }    // not under an open menu: it is drawn again when the menu closes
  // the list is drawn anew: the chat (or its "⋯") that had the keyboard keeps it
  const f = document.activeElement, box = $("#threads");
  const keep = f && box.contains(f) ? (f.dataset.more ? `.th-more[data-more="${f.dataset.more}"]` : f.dataset.id ? `.th[data-id="${f.dataset.id}"]`
    : f.dataset.fold !== undefined ? `.fl[data-fold="${CSS.escape(f.dataset.fold)}"]` : f.dataset.fmore !== undefined ? `.fl-more[data-fmore="${CSS.escape(f.dataset.fmore)}"]`
    : f.classList.contains("fl-add") ? ".fl-add" : "") : "";
  const dayStart = new Date().setHours(0, 0, 0, 0) / 1000;
  // a chat in a folder shows only there (its pin puts it first in the folder)
  const pinned = list.filter(x => x.pinned && !x.folder), rest = list.filter(x => !x.pinned && !x.folder);
  const today = rest.filter(x => x.updated >= dayStart), older = rest.filter(x => x.updated < dayStart);
  // a chat is two buttons side by side: open it, and its "⋯" menu (a button inside a button can't be reached by Tab)
  const item = x => `<div class="th-row"><button class="th ${x.id === thread ? "on" : ""}" data-id="${x.id}"${x.id === thread ? ' aria-current="true"' : ""}><span>${esc(x.title || t("New chat"))}</span></button>`
    + `<button class="th-more" data-more="${x.id}" aria-haspopup="menu" aria-expanded="false" aria-label="${esc(t("Chat options") + ": " + (x.title || t("New chat")))}" title="${esc(t("Chat options"))}">${icon("dots")}</button></div>`;
  const group = (name, xs) => xs.length ? `<h6>${name}</h6>${xs.map(item).join("")}` : "";
  // a folder: a row like a chat's (its caret on the left edge); folded with the open chat inside, it shows that chat's line
  const folder = fo => {
    const xs = list.filter(x => x.folder === fo.name), here = !fo.open && xs.some(x => x.id === thread);
    return `<div class="th-row fl-row" data-drop="${esc(fo.name)}"><button class="fl${here ? " has-on" : ""}" data-fold="${esc(fo.name)}" aria-expanded="${fo.open}">${icon("down", "i fl-caret")}<span>${esc(fo.name)}</span><small>${xs.length}</small></button>`
      + `<button class="th-more fl-more" data-fmore="${esc(fo.name)}" aria-haspopup="menu" aria-expanded="false" aria-label="${esc(t("Folder options") + ": " + fo.name)}" title="${esc(t("Folder options"))}">${icon("dots")}</button></div>`
      + (!fo.open ? "" : xs.length ? `<div class="fl-list">${xs.map(item).join("")}</div>`
        : `<p class="fl-empty" data-drop="${esc(fo.name)}">${esc(t("Drag a chat here to move it into this folder."))}</p>`);
  };
  const head = folders.length ? `<h6 class="fl-head"><span>${esc(t("Folders"))}</span><button class="fl-add" title="${esc(t("New folder"))}" aria-label="${esc(t("New folder"))}">${icon("plus")}</button></h6>` : "";
  $("#threads").innerHTML = group(t("Pinned"), pinned) + head + folders.map(folder).join("") + group(t("Today"), today) + group(t("Earlier"), older);
  const byId = new Map(list.map(x => [x.id, x]));
  $("#threads").querySelectorAll(".th-row:not(.fl-row)").forEach(row => {
    const b = row.querySelector(".th"), more = row.querySelector(".th-more"), x = byId.get(+b.dataset.id);
    b.onclick = () => { openThread(x.id); $(".shell").classList.remove("open"); };
    more.onclick = e => { e.stopPropagation(); chatMenuEl && chatMenuEl.dataset.id === String(x.id) ? closeChatMenu() : chatMenu(x, more); };
    // right-click (or the Menu key / Shift+F10) opens the same menu where the pointer is
    b.oncontextmenu = e => { e.preventDefault(); chatMenu(x, more, e.clientX || e.clientY ? [e.clientX, e.clientY] : null); };
    if (x.id > 0) {                       // dragged onto a folder, a chat goes into it
      b.draggable = true;
      b.ondragstart = e => { e.dataTransfer.setData("text/plain", `lanterna-chat:${x.id}`); e.dataTransfer.effectAllowed = "move"; row.classList.add("dragging"); };
      b.ondragend = () => row.classList.remove("dragging");
    }
  });
  const foBy = new Map(folders.map(fo => [fo.name, fo]));
  box.querySelectorAll(".fl-row").forEach(row => {
    const b = row.querySelector(".fl"), more = row.querySelector(".fl-more"), fo = foBy.get(b.dataset.fold);
    b.onclick = async () => { await api.fold_folder(fo.name, !fo.open); refreshThreads(); };
    more.onclick = e => { e.stopPropagation(); chatMenuEl && chatMenuEl.dataset.folder === fo.name ? closeChatMenu() : groupMenu(fo, more); };
    b.oncontextmenu = e => { e.preventDefault(); groupMenu(fo, more, e.clientX || e.clientY ? [e.clientX, e.clientY] : null); };
    // a chat dropped on the folder (or on the line of an empty one) goes into it, and the folder opens to show it
    const empty = row.nextElementSibling && row.nextElementSibling.classList.contains("fl-empty") ? row.nextElementSibling : null;
    [row, empty].filter(Boolean).forEach(zone => {
      zone.ondragover = e => { if ([...e.dataTransfer.types].includes("text/plain")) { e.preventDefault(); e.dataTransfer.dropEffect = "move"; zone.classList.add("drop"); } };
      zone.ondragleave = () => zone.classList.remove("drop");
      zone.ondrop = async e => {
        e.preventDefault(); zone.classList.remove("drop");
        const m = /^lanterna-chat:(\d+)$/.exec(e.dataTransfer.getData("text/plain") || "");
        if (!m) return;
        await api.move_to_folder(+m[1], fo.name);
        if (!fo.open) await api.fold_folder(fo.name, true);
        refreshThreads();
      };
    });
  });
  const add = box.querySelector(".fl-add");
  if (add) add.onclick = () => folderDialog(null);
  const back = keep && box.querySelector(keep);
  if (back) back.focus({ preventScroll: true });
  return list;
}

// ---------------------------------------------------------------- a chat's menu: pin, rename, delete
let chatMenuEl = null, listStale = false;

function closeChatMenu(refocus) {
  const m = chatMenuEl;
  if (!m) return;
  chatMenuEl = null;
  m._off();
  if (m._anchor.isConnected) {
    m._anchor.setAttribute("aria-expanded", "false");
    m._anchor.closest(".th-row").classList.remove("menu-open");
    if (refocus) m._anchor.focus();
  }
  m.remove();
  if (listStale) { listStale = false; refreshThreads(); }
}

function chatMenu(x, anchor, at) {
  closeChatMenu();
  const m = h(`<div class="th-menu" role="menu" aria-label="${esc(t("Chat options"))}" data-id="${x.id}">
    <button role="menuitem" data-act="pin">${icon("pin")}<span>${esc(x.pinned ? t("Unpin") : t("Pin to top"))}</span></button>
    <button role="menuitem" data-act="rename">${icon("edit")}<span>${esc(t("Rename"))}</span></button>
    ${x.id > 0 ? `<button role="menuitem" data-act="move">${icon("chats")}<span>${esc(t("Move to folder"))}</span></button>` : ""}
    <button role="menuitem" class="danger" data-act="del">${icon("trash")}<span>${esc(t("Delete"))}</span></button></div>`);
  openMenu(m, anchor, at);
  m.onclick = async e => {
    const b = e.target.closest("[data-act]");
    if (!b) return;
    closeChatMenu(!["rename", "move"].includes(b.dataset.act));
    if (b.dataset.act === "pin") { await api.pin_thread(x.id, !x.pinned); refreshThreads(); }
    else if (b.dataset.act === "rename") renameChat(x);
    else if (b.dataset.act === "move") moveDialog(x);
    else if (confirm(t("Delete this chat?"))) {
      await api.delete_thread(x.id);
      if (x.id === thread) thread = null;
      refreshThreads().then(l => openThread(thread || (l[0] && l[0].id) || null));
    }
  };
}

// a chat folder's menu: rename it, or delete it (its chats stay in the list). Not folderMenu(): that one is the
// working folder on disk under the message box, and two functions of one name are one function in this script
function groupMenu(fo, anchor, at) {
  closeChatMenu();
  const m = h(`<div class="th-menu" role="menu" aria-label="${esc(t("Folder options"))}" data-folder="${esc(fo.name)}">
    <button role="menuitem" data-act="rename">${icon("edit")}<span>${esc(t("Rename"))}</span></button>
    <button role="menuitem" class="danger" data-act="del">${icon("trash")}<span>${esc(t("Delete folder"))}</span></button></div>`);
  openMenu(m, anchor, at);
  m.onclick = async e => {
    const b = e.target.closest("[data-act]");
    if (!b) return;
    closeChatMenu(b.dataset.act !== "rename");
    if (b.dataset.act === "rename") folderDialog(fo);
    else if (confirm(t("Delete the folder «{name}»? Its chats stay in the list.", { name: fo.name }))) {
      await api.delete_folder(fo.name);
      refreshThreads();
    }
  };
}

// a new folder, or a folder's new name
function folderDialog(fo) {
  let saved = fo ? fo.name : "";
  const back = () => setTimeout(() => {
    const b = saved && $(`#threads .fl[data-fold="${CSS.escape(saved)}"]`);
    (b || $("#threads .fl-add") || $("#new")).focus();
  }, 0);
  const v = dialog(fo ? t("Rename folder") : t("New folder"), `<section class="mcp-risk">
    <label class="cn-field"><b>${esc(t("Folder name"))}</b><input class="field" id="fd-name" maxlength="40" autocomplete="off" placeholder="${esc(t("For example: School"))}"></label>
    <div class="dlg-btns"><button class="btn ghost small" id="fd-no">${esc(t("Cancel"))}</button><button class="btn primary small" id="fd-ok">${esc(fo ? t("Save") : t("Create"))}</button></div></section>`, back);
  const input = $("#fd-name", v), ok = $("#fd-ok", v), close = () => v.querySelector("header button").click();
  input.value = fo ? fo.name : "";
  const check = () => { ok.disabled = !input.value.trim(); };
  input.oninput = check;
  check();
  const save = async () => {
    if (!input.value.trim()) return;
    const r = fo ? await api.rename_folder(fo.name, input.value) : await api.add_folder(input.value);
    if (r && r.name) saved = r.name;
    await refreshThreads();
    close();
  };
  ok.onclick = save;
  $("#fd-no", v).onclick = close;
  input.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); save(); } };
  input.focus();
  input.select();
}

// a chat into a folder (or out of it), or into a new one
async function moveDialog(x) {
  const folders = await api.folders();
  const back = () => setTimeout(() => { const b = $(`#threads .th[data-id="${x.id}"]`); if (b) b.focus(); }, 0);
  const cur = x.folder || "";
  const opt = (name, label, ic, n) => `<button class="mv-opt" data-name="${esc(name)}"${cur === name ? ' aria-current="true"' : ""}>${icon(ic)}<span>${esc(label)}</span>${n === undefined ? "" : `<small>${n}</small>`}${cur === name ? icon("check", "i mv-on") : ""}</button>`;
  const v = dialog(t("Move to folder"), `<section class="mcp-risk mv">
    <div class="mv-list">${opt("", t("Not in a folder"), "chat")}${folders.map(fo => opt(fo.name, fo.name, "chats", fo.n)).join("")}</div>
    <label class="cn-field"><b>${esc(t("New folder"))}</b><span class="mv-new"><input class="field" id="mv-name" maxlength="40" autocomplete="off" placeholder="${esc(t("For example: School"))}"><button class="btn ghost small" id="mv-add">${esc(t("Create and move"))}</button></span></label></section>`, back);
  v.querySelector(".dialog").classList.add("dlg-narrow");
  const close = () => v.querySelector("header button").click();
  // the list is drawn anew first: the chat gets the keyboard back where it is now, inside its (opened) folder
  const go = async name => {
    const r = await api.move_to_folder(x.id, name), fo = r && r.name && folders.find(f => f.name === r.name);
    if (fo && !fo.open) await api.fold_folder(fo.name, true);
    await refreshThreads();
    close();
  };
  v.querySelectorAll(".mv-opt").forEach(b => b.onclick = () => go(b.dataset.name));
  const input = $("#mv-name", v), add = $("#mv-add", v);
  const check = () => { add.disabled = !input.value.trim(); };
  input.oninput = check;
  check();
  add.onclick = () => { if (input.value.trim()) go(input.value); };
  input.onkeydown = e => { if (e.key === "Enter" && input.value.trim()) { e.preventDefault(); go(input.value); } };
  (v.querySelector('.mv-opt[aria-current="true"]') || input).focus();
}

// a menu under its "⋯" button (or at the pointer), with the keys a menu has
function openMenu(m, anchor, at) {
  document.body.append(m);
  chatMenuEl = m;
  m._anchor = anchor;
  anchor.setAttribute("aria-expanded", "true");
  anchor.closest(".th-row").classList.add("menu-open");
  // under the "⋯" button (or at the pointer), turned up if there is no room below
  const r = anchor.getBoundingClientRect(), w = m.offsetWidth, hgt = m.offsetHeight;
  let left = at ? at[0] : r.right - w, top = at ? at[1] : r.bottom + 4;
  const up = top + hgt > innerHeight - 8;
  if (up) top = Math.max(8, (at ? at[1] : r.top - 4) - hgt);
  left = Math.max(8, Math.min(left, innerWidth - w - 8));
  m.style.left = left + "px";
  m.style.top = top + "px";
  m.style.transformOrigin = `${at ? "0" : "100%"} ${up ? "100%" : "0"}`;
  const items = [...m.querySelectorAll("button")];
  items[0].focus({ preventScroll: true });
  const out = e => { if (!m.contains(e.target) && !anchor.contains(e.target)) closeChatMenu(); };
  const gone = () => closeChatMenu();
  const list = $("#threads");
  document.addEventListener("pointerdown", out, true);
  addEventListener("resize", gone);
  addEventListener("blur", gone);
  list.addEventListener("scroll", gone, { passive: true });
  m._off = () => {
    document.removeEventListener("pointerdown", out, true);
    removeEventListener("resize", gone);
    removeEventListener("blur", gone);
    list.removeEventListener("scroll", gone);
  };
  m.onkeydown = e => {
    const i = items.indexOf(document.activeElement);
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); items[(i + (e.key === "ArrowDown" ? 1 : items.length - 1)) % items.length].focus(); }
    else if (e.key === "Home" || e.key === "End") { e.preventDefault(); items[e.key === "Home" ? 0 : items.length - 1].focus(); }
    else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); closeChatMenu(true); }
    else if (e.key === "Tab") closeChatMenu();
  };
}

// a card number, IBAN, password, PIN or key in a message for an online model: say what and where, offer to hide it
function privateDialog(w) {
  return new Promise(done => {
    let pick = null;
    const say = w.maybe ? "This message seems to have private data, and it may go to {service}, outside this computer:"
      : "This message seems to have private data, and it goes to {service}, outside this computer:";
    const v = dialog(t("Send this to an online model?"), `<section class="mcp-risk pv">
      <p id="pv-say">${esc(t(say, { service: w.service }))}</p>
      <ul class="pv-list">${w.found.map(f => `<li><b>${esc(f.what)}</b>${f.hint ? ` <code>${esc(f.hint)}</code>` : ""}</li>`).join("")}</ul>
      <p class="muted">${esc(t("Lanterna can send •••• in their place: the model can still help without them."))}</p>
      <div class="dlg-btns"><button class="btn ghost small" id="pv-no">${esc(t("Cancel"))}</button>
        <button class="btn ghost small" id="pv-send">${esc(t("Send as it is"))}</button>
        <button class="btn primary small" id="pv-hide">${esc(t("Hide and send"))}</button></div></section>`, () => done(pick));
    v.querySelector(".dialog").setAttribute("aria-describedby", "pv-say");    // a screen reader says why it asks
    const close = () => v.querySelector("header button").click();
    $("#pv-hide", v).onclick = () => { pick = "hide"; close(); };
    $("#pv-send", v).onclick = () => { pick = "send"; close(); };
    $("#pv-no", v).onclick = close;
    $("#pv-hide", v).focus();
  });
}

// ---------------------------------------------------------------- the chat's memory: notes and files Lanterna sees with
// every message. The model keeps them up to date itself (chat_notes, pinned_file); the user can change them here too
async function paintMemoryCount(id) {
  const b = $("#memory-chat .mem-count");
  if (!b) return;
  b.hidden = true;
  if (!id) return;
  const m = await api.pins(id);
  if (thread !== id) return;
  const n = (m.files || []).length + (m.notes ? 1 : 0);
  b.textContent = n > 9 ? "9+" : String(n);
  b.hidden = !n;
}

function pinError(r) {
  return t({ too_long: "It's too long: up to {n} characters.", exists: "A file with this name is already here.",
    not_text: "Only text files, documents and PDFs can be kept here.", too_many: "There can be up to {n} files here." }[r.error]
    || "Couldn't save. Try again.", { n: r.limit || "" });
}

async function chatMemory(tid) {
  let m = await api.pins(tid);
  const v = dialog(t("Chat memory"), `<section class="mem">
    <h3>${esc(t("Notes"))}</h3>
    <p class="muted">${esc(t("Lanterna keeps here what this chat must not forget: where you are, goals, decisions. It sees this with every message, and you can change it."))}</p>
    <textarea class="field mem-notes" id="mem-notes" rows="6" aria-label="${esc(t("Notes"))}"></textarea>
    <div class="dlg-btns"><small class="mem-state" id="mem-nstate" role="status"></small><button class="btn primary small" id="mem-nsave" disabled>${esc(t("Save"))}</button></div>
    <h3>${esc(t("Files"))}</h3>
    <p class="muted">${esc(t("Records Lanterna sees with every message, like a training diary or a plan."))}</p>
    <ul class="mem-files" id="mem-files"></ul>
    <div class="mem-edit" id="mem-edit" hidden>
      <label class="cn-field"><b>${esc(t("File name"))}</b><input class="field" id="mem-fname" maxlength="60" autocomplete="off"></label>
      <textarea class="field mem-text" id="mem-ftext" rows="14" aria-label="${esc(t("Files"))}"></textarea>
      <div class="dlg-btns"><small class="mem-state" id="mem-fstate" role="status"></small>
        <button class="btn ghost small danger" id="mem-fdel">${esc(t("Delete"))}</button>
        <button class="btn ghost small" id="mem-fno">${esc(t("Cancel"))}</button>
        <button class="btn primary small" id="mem-fsave">${esc(t("Save"))}</button></div>
    </div>
    <div class="dlg-btns" id="mem-fbtns"><button class="btn ghost small" id="mem-fnew">${icon("plus")} ${esc(t("New file"))}</button>
      <button class="btn ghost small" id="mem-fadd">${icon("clip")} ${esc(t("Add a file"))}</button>
      <input type="file" id="mem-fpick" hidden accept=".txt,.md,.csv,.json,.log,.pdf,.docx,.odt,.xlsx,text/*"></div>
  </section>`, () => paintMemoryCount(thread));
  const notes = $("#mem-notes", v), nsave = $("#mem-nsave", v), edit = $("#mem-edit", v);
  notes.value = m.notes || "";
  notes.maxLength = (m.limits && m.limits.notes) || 4000;
  notes.oninput = () => { nsave.disabled = notes.value === (m.notes || ""); $("#mem-nstate", v).textContent = ""; };
  nsave.onclick = async () => {
    nsave.disabled = true;
    const r = await api.save_pin_notes(tid, notes.value);
    if (!r.ok) { $("#mem-nstate", v).textContent = pinError(r); nsave.disabled = false; return; }
    m = { ...m, ...r };
    $("#mem-nstate", v).textContent = t("Saved");
  };
  let open = null;                                       // the file being changed: its name ("" = a new one)
  const list = () => {
    const files = m.files || [];
    $("#mem-files", v).innerHTML = files.length ? files.map((f, i) => `<li><button class="mem-file" data-i="${i}">${icon("file")}
        <span>${esc(f.name)}</span><small class="muted">${esc(f.at ? new Date(f.at * 1000).toLocaleString(LANG, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }) : "")}</small></button></li>`).join("")
      : `<li class="muted">${esc(t("No files yet."))}</li>`;
    v.querySelectorAll(".mem-file").forEach(b => { b.onclick = () => editFile(files[+b.dataset.i]); });
  };
  const editFile = f => {
    open = f ? f.name : "";
    $("#mem-fname", v).value = f ? f.name : "";
    $("#mem-ftext", v).value = f ? f.text : "";
    $("#mem-ftext", v).maxLength = (m.limits && m.limits.text) || 60000;
    $("#mem-fdel", v).hidden = !f;
    $("#mem-fstate", v).textContent = "";
    edit.hidden = false;
    $("#mem-fbtns", v).hidden = true;
    (f ? $("#mem-ftext", v) : $("#mem-fname", v)).focus();
  };
  const shut = () => { edit.hidden = true; $("#mem-fbtns", v).hidden = false; open = null; };
  $("#mem-fno", v).onclick = shut;
  $("#mem-fsave", v).onclick = async () => {
    const name = $("#mem-fname", v).value.trim();
    if (!name) { $("#mem-fname", v).focus(); return; }
    const r = await api.save_pin_file(tid, name, $("#mem-ftext", v).value, open || "");
    if (!r.ok) { $("#mem-fstate", v).textContent = pinError(r); return; }
    m = { ...m, ...r };
    shut(); list();
    toast(t("Saved"));
  };
  $("#mem-fdel", v).onclick = async () => {
    if (!open || !confirm(t("Delete this file?"))) return;
    const r = await api.delete_pin_file(tid, open);
    if (r.ok) { m = { ...m, ...r }; shut(); list(); }
  };
  $("#mem-fnew", v).onclick = () => editFile(null);
  $("#mem-fadd", v).onclick = () => $("#mem-fpick", v).click();
  $("#mem-fpick", v).onchange = async e => {
    const f = e.target.files[0];
    e.target.value = "";
    if (!f) return;
    if (f.size > MAX_FILE) { toast(`${f.name} ${t("is bigger than 20 MB")}`); return; }
    const r = await api.add_pin_file(tid, { name: f.name, data: await readFile(f) });
    if (!r.ok) { toast(pinError(r)); return; }
    m = { ...m, ...r };
    list();
    toast(t("Saved"));
  };
  list();
  notes.focus();
}

function renameChat(x) {
  const back = () => setTimeout(() => { const b = $(`#threads .th[data-id="${x.id}"]`); if (b) b.focus(); }, 0);
  const v = dialog(t("Rename chat"), `<section class="mcp-risk">
    <label class="cn-field"><b>${esc(t("Chat name"))}</b><input class="field" id="rn-name" maxlength="80" autocomplete="off"></label>
    <div class="dlg-btns"><button class="btn ghost small" id="rn-no">${esc(t("Cancel"))}</button><button class="btn primary small" id="rn-ok">${esc(t("Save"))}</button></div></section>`, back);
  const input = $("#rn-name", v), ok = $("#rn-ok", v), close = () => v.querySelector("header button").click();
  input.value = x.title || "";
  const check = () => { ok.disabled = !input.value.trim(); };
  input.oninput = check;
  check();
  const save = async () => {
    const name = input.value.trim();
    if (!name) return;
    await api.rename_thread(x.id, name);
    if (x.id === thread) setTitle(name);
    close();
    refreshThreads();
  };
  ok.onclick = save;
  $("#rn-no", v).onclick = close;
  input.onkeydown = e => { if (e.key === "Enter" && !e.isComposing) { e.preventDefault(); save(); } };
  input.focus();
  input.select();
}

// "Remembered: …" with Undo (the side model added a fact to Memory)
function memoryToast(f) {
  toast(t("Remembered: {fact}", { fact: f.text }));
  const all = document.querySelectorAll(".toast"), el = all[all.length - 1];
  if (!el) return;
  const undo = h(`<button class="btn ghost small">${esc(t("Undo"))}</button>`);
  undo.onclick = async () => { await api.delete_fact(f.id); el.querySelector("span").textContent = t("Removed from memory."); undo.remove(); };
  el.insertBefore(undo, el.lastElementChild);
}

async function savedToast(r) {
  if (!r || !r.ok) return toast(t("Nothing to save yet."));
  toast(t("Saved to {name}", { name: r.name }) + " · " + t("Show in folder"));
  const all = document.querySelectorAll(".toast"), last = all[all.length - 1];
  if (last) { last.style.cursor = "pointer"; last.onclick = () => api.show_saved(r.path); }
}

// a private chat lives only in memory (negative id): not saved, not synced, memory and other chats not used.
// It is gone for good when you leave it.
let privateNext = false;
function privBar() {
  return h(`<div class="priv-bar">${icon("incog")}<span><b>${esc(t("Private chat"))}</b> ${esc(t("It isn't saved, and memory and your other chats aren't used. It disappears when you leave it."))}</span></div>`);
}

// each openThread has its number: a slow one that ends after a newer one draws nothing (two chats never mix)
let openSeq = 0;
async function openThread(id, priv, keep) {   // keep: a redraw of the same new chat keeps its folder, role and depth
  const seq = ++openSeq;
  if (thread && thread < 0 && id !== thread) { api.forget_private(id && id < 0 ? id : 0); delete drafts[String(thread)]; }   // leaving a private chat
  if (privateNext && !(!id && priv)) delete drafts["-new"];   // leaving a new private chat: its draft goes
  privateNext = !id && !!priv;
  thread = id;
  putDraft();                                // this chat's own unsent text, not the last chat's
  if (!keep) closeNoticesFor(id);           // (a redraw after a new message keeps them)
  const sv = $("#save-chat");
  if (sv) { sv.hidden = !id; sv.onclick = async () => { if (thread) savedToast(await api.export_chat(thread)); }; }
  const mb = $("#memory-chat");
  if (mb) { mb.hidden = !id; mb.onclick = () => { if (thread) chatMemory(thread); }; }
  paintMemoryCount(id);
  if (!(keep && !id)) { newChatFolder = undefined; newChatRole = ""; newChatDepth = ""; newChatCode = false; }
  paintFolder();
  paintRole();
  paintDepth();
  paintCode();
  const msgs = $("#msgs");
  msgs.innerHTML = "";
  document.body.classList.toggle("private", privateNext || (id || 0) < 0);
  if (!id) { setTitle(QUICK ? t("Quick question") : privateNext ? t("Private chat") : t("New chat")); showEmpty(); if (privateNext) msgs.prepend(privBar()); paintPlan(null); refreshThreads(); $("#input").focus(); return; }
  const [list, items] = await Promise.all([api.threads(), api.messages(id)]);
  if (seq !== openSeq) return;                         // another chat was opened meanwhile
  const th = list.find(x => x.id === id);
  setTitle(id < 0 ? t("Private chat") : (th && th.title) || t("New chat"));
  if (!items.length) showEmpty();
  if (id < 0) msgs.prepend(privBar());
  items.forEach(m => {
    if (m.after_summary) msgs.append(h(`<div class="switch">${esc("↑ " + t("Older messages are summarized for the model"))}</div>`));
    const el = m.role === "user" ? addUser(m.content) : addBot(m.content, m.model, m.sent, m.second, m.sources, m.disk, m.morning, m.own);
    if (m.code && m.code.length && el) putCodeLog(el, m.code, m.code_turn);
  });
  // a chat only Lanterna wrote in (the morning summary): no model wrote it, so none is named on top
  const ch = $("#model");
  if (ch) ch.hidden = !shownModel || (!!items.length && items.every(m => m.role === "assistant" && (m.morning && m.morning.items || m.own && m.own.kind)));
  // an opened chat comes in as one piece, not every old message on its own
  msgs.querySelectorAll(".msg").forEach(m => m.classList.add("old"));
  if (items.length) motion(msgs, [{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], 360);
  // an answer still coming in this chat: put its live bubble ("Thinking…", switch note, cards) back at the end
  const back = busy && live && live.tid === id && thread === id && items.length && items[items.length - 1].role === "user";
  if (back) { if (live.sw) msgs.append(live.sw); msgs.append(live.el); }
  const waiting = back ? [] : await api.cards(id);    // changes still waiting for Confirm: not kept in the history
  if (seq !== openSeq) return;
  if (waiting.length && thread === id) {               // at the end: the reply that proposed them may still be coming
    const last = msgs.lastElementChild;
    const host = last && last.classList.contains("bot") ? last : addBot("");
    const box = h(`<div class="ccs"></div>`);
    waiting.forEach(c => box.append(actCard(c)));
    host.querySelector(".md").after(box);
  }
  if (!back) paintLastActions();                       // Retry / Edit come when the live answer is done
  refreshThreads();
  scrollDown(true);
  $("#input").focus();
  paintAuto();
  loadPlan();
}

// "Lanterna acts on its own in this chat": a bar over the message box with the time left and Stop
let autoTimer = 0;
async function paintAuto() {
  clearTimeout(autoTimer);
  const old = $(".auto-bar");
  const tid = thread;
  const st = tid && tid > 0 ? await api.auto_status(tid) : { on: false };
  if (tid !== thread) return;
  if (!st.on) { if (old) old.remove(); return; }
  const el = h(`<div class="auto-bar"><span>${esc(t("Lanterna acts on its own in this chat: {n} min left", { n: Math.ceil(st.left / 60) }))}</span>
    <button class="btn ghost small">${esc(t("Stop"))}</button></div>`);
  el.querySelector("button").onclick = async () => { await api.auto_stop(tid); paintAuto(); };
  if (old) old.replaceWith(el); else $(".composer").prepend(el);
  autoTimer = setTimeout(paintAuto, 30000);
}

// The task plan of a big job (a game, a program, a mod): its steps over the message box.
// ✓ done, the step Lanterna is on (it glows while the answer is coming), then the next ones. × hides it.
let planFolded = false, planFor = 0;
function paintPlan(view, working = false) {
  const old = $(".plan-box");
  if (!view || !view.steps || !view.steps.length) { if (old) old.remove(); planFor = 0; return; }
  const tid = thread, finished = view.done >= view.total;
  const head = finished ? t("Plan done: {n} of {n}", { n: view.total })
    : t("Plan: {done} of {total} done", { done: view.done, total: view.total });
  const el = h(`<section class="plan-box${planFolded ? " folded" : ""}${finished ? " finished" : ""}${working ? " working" : ""}" aria-label="${esc(t("Task plan"))}">
    <div class="plan-head">
      <button class="plan-fold" aria-expanded="${!planFolded}">${icon("down", "i caret")}<span>${esc(head)}</span></button>
      ${view.project ? `<button class="plan-proj" title="${esc(t("Open the project folder"))}">${icon("folder")}<span>${esc(view.project)}</span></button>` : ""}
      <button class="cp-x plan-x" title="${esc(t("Hide the plan"))}" aria-label="${esc(t("Hide the plan"))}">${icon("x")}</button>
    </div>
    <div class="plan-bar" aria-hidden="true">${view.steps.map(s => `<i class="${s.state}"></i>`).join("")}</div>
    <ol class="plan-list">${view.steps.map(s => `<li class="${s.state}"${s.state === "now" ? ' aria-current="step"' : ""}><span class="plan-mk" aria-hidden="true">${s.state === "done" ? icon("check") : ""}</span><span class="plan-tx">${esc(s.text)}</span></li>`).join("")}</ol>
  </section>`);
  const fold = el.querySelector(".plan-fold");
  fold.onclick = () => { planFolded = !planFolded; el.classList.toggle("folded", planFolded); fold.setAttribute("aria-expanded", String(!planFolded)); };
  const pj = el.querySelector(".plan-proj");
  if (pj) pj.onclick = async () => { const r = await api.open_project(view.project); if (r && !r.ok) toast(r.error || t("Something went wrong: {e}", { e: "" })); };
  el.querySelector(".plan-x").onclick = async () => { el.remove(); planFor = 0; await api.clear_plan(tid); };
  if (old || planFor === tid) el.style.animation = "none";      // only a new plan rises in
  planFor = tid;
  if (old) old.replaceWith(el);
  else { const bar = $(".composer .auto-bar"); bar ? bar.after(el) : $(".composer").prepend(el); }
}
function planWorking(on) { const el = $(".plan-box"); if (el) el.classList.toggle("working", on); }
function planNow() { const el = $(".plan-box .now .plan-tx"); return el ? el.textContent : ""; }
async function loadPlan() {
  const tid = thread;
  const view = tid ? await api.plan(tid) : {};
  if (tid === thread) paintPlan(view, busy && !!live && live.tid === tid);
}

// "Edit" under my last message and "Retry" under the last answer (no branches: the old ones are replaced)
function clearLastActions() { document.querySelectorAll(".last-act").forEach(x => x.remove()); }
function paintLastActions() {
  clearLastActions();
  const all = [...document.querySelectorAll("#msgs > .msg")];
  const bot = all[all.length - 1];
  let ui = all.length - 1;
  while (ui >= 0 && all[ui].classList.contains("bot")) ui--;     // a second opinion: the answers after the question
  const user = all[ui], bots = all.slice(ui + 1);
  if (!bot || !user || !bot.classList.contains("bot") || !user.classList.contains("user") || bot.querySelector(".ask")) return;
  if (bot.querySelector(".own-tag")) return;      // Lanterna wrote after the answer on its own: not an answer to retry
  const edit = h(`<div class="last-act user-act"><button class="btn ghost small">${icon("edit")} ${esc(t("Edit"))}</button></div>`);
  edit.querySelector("button").onclick = async () => {
    if (busy) return;
    const r = await api.edit_last(thread);
    if (!r.ok) return;
    bots.forEach(b => b.remove()); user.remove(); clearLastActions();
    const inp = $("#input"); inp.value = r.text; inp.oninput(); inp.focus();
  };
  user.after(edit);
  if (bot.querySelector(".md > .note-line:only-child")) return;   // a card's result, a status line: no buttons under it
  const again = h(`<button class="btn ghost small last-act">${icon("refresh")} ${esc(t("Retry"))}</button>`);
  again.onclick = () => { if (busy) return; bots.forEach(b => b.remove()); clearLastActions(); send({ retry: true, text: "", files: [], again: true }); };
  bot.querySelector(".body").append(again);
  if (bots.length < 3 && bot.querySelector(".meta")) {          // a model wrote it (a video saved from a link: none)
    const two = h(`<button class="btn ghost small last-act" title="${esc(t("The same question to another model, to compare. The first answer stays."))}">${icon("users")} ${esc(t("Second opinion"))}</button>`);
    two.onclick = () => { if (busy) return; clearLastActions(); send({ retry: true, text: "", files: [], second: true }); };
    bot.querySelector(".body").append(two);
  }
}

// a name as Ukrainian calls a person (Олена → Олено, Марія → Маріє, Таня → Таню) for the regular endings only;
// any other name, or another language, stays as it was typed
function calling(name) {
  const n = String(name || "").trim();
  if (LANG !== "uk" || !/^[А-ЩЬЮЯҐЄІЇ][а-щьюяґєії'’]+$/u.test(n)) return n;
  if (n === "Ілля") return "Ілле";
  if (/[аеєиіїоуюяй]я$/u.test(n)) return n.slice(0, -1) + "є";        // Марія → Маріє, Зоя → Зоє
  if (/[^аеєиіїоуюяйь'’]я$/u.test(n)) return n.slice(0, -1) + "ю";    // Таня → Таню
  if (/[^аеєиіїоуюяйь'’]а$/u.test(n)) return n.slice(0, -1) + "о";    // Олена → Олено, Ганна → Ганно
  return n;
}

function showEmpty() {
  // the lamp and a hello, then numbered things to try. A click sends the example; the scam check and Fixes only put
  // their words in the box (the message, the link or the program's name goes after them). Without the computer: the
  // weather and a plan instead (and no Fixes). A new chat with one of your helpers shows that helper's own examples.
  const mine = !thread && HELPERS.find(x => x.id === newChatRole);
  if (mine) return helperStart(mine);
  const name = S.settings.name;
  const pc = S.settings.pc_access !== false, fix = pc && (S.platform === "win32" || S.platform === "linux");   // finding what doesn't work
  const rows = (pc
    ? [["folder", "Files", "Sort my Downloads"], ["disk", "Disk", "What takes up space on my disk?"]]
    : [["sun", "Weather", "What's the weather tomorrow?"], ["calendar", "Plan", "Help me plan my week"]])
    .concat(fix ? [["wrench", "Fixes", "A game or a program doesn't work? Find the cause", "fix"]] : [])
    .concat([["bell", "Reminders", "Remind me in 20 minutes to take a break"], ["bulb", "Explanations", "Explain simply why the sky is blue"]]);
  const row = (n, ic, nm, ex) => `<span class="n" aria-hidden="true">0${n}</span>${icon(ic)}<span class="nm">${t(nm)}</span><span class="ex">${ex}</span>${icon("arrow", "i go")}`;
  $("#msgs").innerHTML = `<div class="empty">
    <div class="start-head"><div class="start-lamp">${lamp()}</div>
      <h2>${name ? t("Hi, {n}.", { n: esc(calling(name)) }) : t("Hi.")}</h2><p>${t("What's on your mind?")}</p></div>
    <ol class="start-list">${rows.map(([ic, nm, ex, f], k) => `<li><button${f ? ` data-fill="${f}"` : ""}>${row(k + 1, ic, nm, t(ex))}</button></li>`).join("")}
      <li><button data-fill="scam">${row(rows.length + 1, "shield", "Safety", t("Is this a scam? Check a message or a link"))}</button></li></ol></div>`;
  $("#msgs").querySelectorAll(".start-list button").forEach(b => b.onclick = () => {   // one click sends it
    const i = $("#input");
    if (b.dataset.fill === "fix") {                       // the name of the game or program goes after it
      i.value = t("Doesn't work:") + " "; i.oninput(); i.focus();
      i.setSelectionRange(i.value.length, i.value.length);
      toast(t("Name the game or program and say what goes wrong. Lanterna looks for the cause first, then offers a fix on a card."), false, null, "wrench");
      return;
    }
    if (b.dataset.fill) {                                 // the question first: the message or link is pasted after it
      i.value = t("Is this a scam? ").trim() + String.fromCharCode(10); i.oninput(); i.focus();
      i.setSelectionRange(i.value.length, i.value.length);
      toast(t("Paste the message or the link after the question and send it. Lanterna doesn't open the link."), false, null, "shield");
      return;
    }
    i.value = b.querySelector(".ex").textContent; i.oninput(); if (!busy) $("#send").click(); else i.focus();
  });
}

// the start of a new chat with one of your helpers: the same lamp and hello, then the helper's example questions.
// A click puts the question in the box (to send as it is, or to change first)
function helperStart(x) {
  const name = S.settings.name;
  const row = (n, ex) => `<span class="n" aria-hidden="true">0${n}</span>${icon(x.icon)}<span class="ex">${esc(ex)}</span>${icon("arrow", "i go")}`;
  $("#msgs").innerHTML = `<div class="empty">
    <div class="start-head"><div class="start-lamp">${lamp()}</div>
      <h2>${name ? t("Hi, {n}.", { n: esc(calling(name)) }) : t("Hi.")}</h2><p>${esc(t("«{name}» answers in this chat.", { name: x.name }))}
      ${esc(t(x.examples.length ? "Pick a question or write your own." : "What's on your mind?"))}</p></div>
    ${x.examples.length ? `<ol class="start-list mine">${x.examples.map((ex, k) => `<li><button title="${esc(ex)}">${row(k + 1, ex)}</button></li>`).join("")}</ol>` : ""}</div>`;
  $("#msgs").querySelectorAll(".start-list button").forEach(b => b.onclick = () => {
    const i = $("#input");
    i.value = b.querySelector(".ex").textContent; i.oninput(); i.focus();
    i.setSelectionRange(i.value.length, i.value.length);
  });
}

const FILE_LINE = /^(📎|🖼) (.+)$/u;
function addUser(text, pics = null) {        // pics: {name: data URL} of photos just sent, shown small
  const e = $(".empty"); if (e) e.remove();
  const el = h(`<div class="msg user"></div>`);
  const files = [];
  text = String(text || "").split("\n").filter(l => { const f = FILE_LINE.exec(l); if (f) files.push(f); return !f; }).join("\n").trim();
  if (LIST_LINE.test(text)) { el.classList.add("rich"); el.innerHTML = md(text, true); } else el.textContent = text;
  if (files.length) el.append(h(`<div class="msg-files${text ? "" : " only"}">${files.map(f =>
    `<span class="mf${pics && pics[f[2]] ? " pic" : ""}">${pics && pics[f[2]] ? `<img class="mf-thumb" alt="" src="${pics[f[2]]}">` : icon(f[1] === "📎" ? "file" : "photo")}<span>${esc(f[2])}</span></span>`).join("")}</div>`));
  el.prepend(h(`<span class="sr-only">${esc(t("You"))}: </span>`));
  $("#msgs").append(el); return el;
}

function sentBox(lines) {
  if (!lines || !lines.length) return "";
  return `<details class="sent"><summary>${icon("lock")} ${t("What went to the model")}</summary>
    <ul>${lines.map(x => `<li>${esc(x)}</li>`).join("")}</ul></details>`;
}

// what Lanterna saved for this reply (a video from a link): its name opens it (its player; a playlist: its folder),
// «Show in folder» beside it. The backend opens only video and sound files inside Downloads, not any path.
function savedBox(src) {
  const saved = (src && src.saved) || [];
  if (!saved.length) return "";
  return `<div class="saved">${saved.map(f => `<div class="saved-f"><a class="link" data-file="${esc(f.path)}" title="${esc(f.path)}" role="link" tabindex="0">${icon(f.folder ? "folder" : fileIcon(f.label))}<span>${esc(f.label)}</span></a>${f.size ? `<span class="saved-n">${esc(fileSize(f.size))}</span>` : f.count ? `<span class="saved-n">${esc(t("Files: {n}", { n: f.count }))}</span>` : ""}<button class="btn ghost small" data-show="${esc(f.path)}">${icon("folder")}${esc(t("Show in folder"))}</button></div>`).join("")}</div>`;
}

// «Sources» under a reply: only the pages its tools really opened (and, folded, the search results it saw),
// never links the model wrote itself. The label is short; the whole address shows on hover before a click.
// what the answer showed in the chat (chat_show, a screenshot, a QR code): pictures inline, other files as links
// "site/src/components/menu.html": the name first, its folder after it, dimmed and cut first (sixteenth audit P14)
function shownName(label) {
  const i = label.lastIndexOf("/");
  return i < 0 ? `<span>${esc(label)}</span>`
    : `<span class="sf-t"><span class="sf-name">${esc(label.slice(i + 1))}</span><span class="sf-dir">${esc(label.slice(0, i))}</span></span>`;
}

function shownBox(src) {
  const shown = (src && src.shown) || [];
  if (!shown.length) return "";
  const pics = shown.filter(f => f.image), files = shown.filter(f => !f.image);
  return `<div class="shown">${pics.map(f => `<figure class="shown-p${/\.svg$/i.test(f.path) ? " qr" : ""}"><img data-shown="${esc(f.path)}" alt="${esc(f.caption || f.label)}" title="${esc(t("Open"))}: ${esc(f.label)}">${f.caption ? `<figcaption>${esc(f.caption)}</figcaption>` : ""}</figure>`).join("")}${files.map(f => `<div class="saved-f"><a class="link" data-shown="${esc(f.path)}" title="${esc(f.path)}" role="link" tabindex="0">${icon(fileIcon(f.label))}${shownName(f.label)}</a>${f.size ? `<span class="saved-n">${esc(fileSize(f.size))}</span>` : ""}<button class="btn ghost small" data-shown-dir="${esc(f.path)}">${icon("folder")}${esc(t("Show in folder"))}</button></div>`).join("")}</div>`;
}

function sourcesBox(src) {
  const read = (src && src.read) || [], found = (src && src.found) || [];
  if (!read.length && !found.length) return shownBox(src) + savedBox(src);
  const link = s => s.url.startsWith("https://")
    ? `<a class="link" data-href="${esc(s.url)}" title="${esc(s.url)}">${esc(s.label)}</a>`
    : `<span title="${esc(s.url)}">${esc(s.label)}</span>`;          // the browser opens https links only
  return `${shownBox(src)}${savedBox(src)}<div class="srcs">${read.length ? `<div class="srcs-r"><span class="srcs-h" title="${esc(t("Only pages Lanterna really opened for this answer, not links the model wrote itself"))}">${esc(t("Sources:"))}</span>${read.map(link).join("")}</div>` : ""}${found.length ? `<details class="srcs-s"><summary>${icon("search")} ${esc(t("Search results: {n}", { n: found.length }))}</summary>
    <ol>${found.map(s => `<li>${link(s)} <span class="srcs-site">${esc(s.site)}</span></li>`).join("")}</ol></details>` : ""}</div>`;
}

// the morning summary: one card of the day (morning.card), drawn by the window; the text stays for copy and 🔊
const SKY = { clear: ["sun", "Clear sky"], partly: ["wx-partly", "Partly cloudy"], cloudy: ["cloud", "Cloudy"],
  fog: ["wx-fog", "Fog"], rain: ["wx-rain", "Rain"], snow: ["wx-snow", "Snow"], storm: ["wx-storm", "Thunderstorm"] };
const deg = n => (n > 0 ? "+" : n < 0 ? "−" : "") + Math.abs(n);
function morningCard(d) {
  if (!d || !d.items) return "";
  const w = d.weather;
  const sky = w && !w.error ? SKY[w.sky] || ["cloud", ""] : null;
  const wx = !w ? "" : w.error
    ? `<p class="mc-wx-none">${icon("warn")}<span>${esc(t("Couldn't get the weather for {place} right now.", { place: w.place }))}</span></p>`
    : `<div class="mc-wx">${icon(sky[0], "i mc-sky")}<div><b class="mc-deg">${esc(w.tmin == null ? "" : deg(w.tmin))}…${esc(w.tmax == null ? "" : deg(w.tmax))}°C</b>
        <span class="mc-wx-tx">${esc([w.place, sky[1] && t(sky[1]), w.rain == null ? "" : t("chance of rain {n}%", { n: w.rain })].filter(Boolean).join(" · "))}</span></div></div>`;
  const KIND = { task: ["auto", "Regular task"], event: ["calendar", "From your calendar"], reminder: ["bell", "Reminder"] };
  const rows = d.items.map(x => { const [ic, what] = KIND[x.kind] || KIND.reminder;
    return `<li${x.all_day ? ' class="mc-allday"' : ""}><span class="mc-at">${esc(x.all_day ? t("All day") : x.at)}</span>${icon(ic)}<span class="mc-tx" title="${esc(t(what))}">${esc(x.text)}</span></li>`; }).join("")
    + (d.more ? `<li class="mc-more"><span class="mc-at"></span><span></span><span class="mc-tx">… +${d.more}</span></li>` : "");
  return `<figure class="mcard"><figcaption>${esc(d.day)}</figcaption>
    <p class="mc-hi">${esc(d.hello)}</p>${wx}
    <h5 class="mc-h">${esc(t("Today"))}</h5>
    ${rows ? `<ul class="mc-list">${rows}</ul>` : `<p class="mc-none">${esc(t("Nothing planned for today."))}</p>`}
    <div class="mc-acts"><button class="btn ghost small" data-mc="remind">${icon("plus")}<span>${esc(t("Add a reminder"))}</span></button>
      <button class="btn ghost small" data-mc="set">${icon("gear")}<span>${esc(t("Settings"))}</span></button></div></figure>`;
}
function morningActs(el) {
  el.querySelectorAll("[data-mc]").forEach(b => b.onclick = () => {
    if (b.dataset.mc === "set") { setTab = "memory"; openSettings(); setTimeout(() => { const m = $("#morning"); if (m) m.scrollIntoView({ block: "center" }); }, 300); return; }
    const inp = $("#input");
    if (!inp) return;
    inp.value = t("Remind me") + " ";
    inp.focus();
    inp.dispatchEvent(new Event("input"));
  });
}

function addBot(text, model, sent, second = false, sources = null, disk = null, morning = null, own = null) {    // second: a second opinion, with its own small title
  const e = $(".empty"); if (e) e.remove();
  const el = h(`<div class="msg bot${second ? " second" : ""}"><div class="body">${second ? `<div class="second-tag">${icon("users")} ${esc(t("Second opinion"))}</div>` : ownTag(own)}<span class="sr-only">Lanterna: </span>${diskFig(disk)}<div class="md"></div>${sourcesBox(sources)}${model ? `<div class="meta">${esc(model)}</div>` : ""}${sentBox(sent)}</div></div>`);
  if (text === null) {      // still working: the small lamp burns (its flame breathes) and goes out at the end
    el.classList.add("live");
    el.querySelector(".md").before(h(`<div class="think"><span class="lamp">${lamp()}</span><span class="think-tx"><span>${t("Thinking…")}</span></span></div>`));
  }
  else if (!model && !second && noteLine(text)) el.querySelector(".md").innerHTML = noteLine(text);
  else if (morning && morning.items) { el.classList.add("morning"); el.querySelector(".md").innerHTML = morningCard(morning); morningActs(el); addSay(el, text); addCopy(el, text); }
  else { el.querySelector(".md").innerHTML = md(text); addSay(el, text); addCopy(el, text); }
  const less = el.querySelector("[data-less]");
  if (less) less.onclick = async () => {
    less.disabled = true;
    const r = await api.agent_less(less.dataset.less);
    if (r && r.ok) { less.replaceWith(h(`<span class="own-less-done">${esc(t(r.n >= 2 ? "Got it: no more on this topic." : "Got it: only important ones on this topic."))}</span>`)); S = await api.state(); }
    else less.disabled = false;
  };
  $("#msgs").append(el); return el;
}

// Settings → Memory: when each fact was saved and where it came from (store.add_fact's src)
function factMeta(f) {
  const d = f.at ? new Date(f.at * 1000) : null;
  const when = d ? `${String(d.getDate()).padStart(2, "0")}.${String(d.getMonth() + 1).padStart(2, "0")}.${d.getFullYear()}` : "";
  const kind = String(f.src || "").split(":")[0];
  const chat = f.chat && f.chat_title ? `<a class="link" data-chat="${f.chat}">«${esc(f.chat_title)}»</a>` : "";
  const where = kind === "you" ? esc(t("added by you"))
    : kind === "chat" ? (chat ? esc(t("from the chat")) + " " + chat : esc(t("from a chat")))
    : kind === "auto" ? (chat ? esc(t("noticed in the chat")) + " " + chat : esc(t("noticed in a chat"))) : "";
  const line = [when, where].filter(Boolean).join(" · ");
  return line ? `<small class="fact-meta">${line}</small>` : "";
}

// Settings → Lanterna writes first: the topics «Less of this» turned down, and a way to bring them back
const TOPIC_WORDS = { plans: "Plans and deadlines", study: "Studies", pc: "The computer", mail: "Mail", news: "News on what you asked about", other: "Other" };
function paintLess(box) {
  if (!box) return;
  const less = Object.entries(S.settings.agent_less || {}).filter(([k, v]) => v && TOPIC_WORDS[k]);
  box.innerHTML = less.length ? `<p class="muted" style="margin:8px 0 4px;font-size:13px">${t("Less of:")} ${less.map(([k, v]) =>
    `${esc(t(TOPIC_WORDS[k]))} (${esc(t(v >= 2 ? "never" : "only important"))})`).join(", ")}</p>
    <button class="btn ghost small" id="agent-reset">${t("Bring back every topic")}</button>` : "";
  const b = box.querySelector("#agent-reset");
  if (b) b.onclick = async () => { S = await api.agent_reset(); paintLess(box); };
}

// a message Lanterna wrote on its own (agent.py): said so on top, «Less of this» under her own ideas
const OWN_TAGS = { notice: "Lanterna wrote first", digest: "Lanterna wrote first", later: "As you asked earlier", done: "Lanterna wrote first" };
function ownTag(own) {
  if (!own || !OWN_TAGS[own.kind]) return "";
  const less = own.kind === "notice" && own.topic
    ? `<button class="own-less" data-less="${esc(own.topic)}" title="${esc(t("Lanterna will write less about this"))}">${t("Less of this")}</button>` : "";
  return `<div class="second-tag own-tag">${icon(own.kind === "later" ? "hourglass" : "spark")} <span>${esc(t(OWN_TAGS[own.kind]))}</span>${less}</div>`;
}

// what a card did, kept in the chat by Lanterna (✅ done, ✖ cancelled, ⚠️ failed; chat.CARD_MARKS): a line, not an answer
const NOTE_MARKS = [["✅ ", "ok", "check"], ["✖ ", "no", "x"], ["⚠️ ", "bad", "warn"]];
function noteLine(text) {
  const k = typeof text === "string" && NOTE_MARKS.find(x => text.startsWith(x[0]));
  return k ? `<div class="note-line ${k[1]}">${icon(k[2])}<span>${esc(text.slice(k[0].length))}</span></div>` : "";
}

function addCopy(el, text) {
  if (!text || el.querySelector(".copy-ans")) return;
  const b = h(`<button class="copy-ans" title="${esc(t("Copy"))}" aria-label="${esc(t("Copy"))}">${icon("copy")}</button>`);
  b.onclick = async () => { if (await copyText(text)) copiedTick(b); };
  el.querySelector(".body").append(b);
}

// a line that is no longer needed folds away instead of jumping
function fold(el) {
  if (!el || !el.isConnected) return;
  if (CALM.matches || !el.animate) { el.remove(); return; }
  const a = el.animate([{ height: el.offsetHeight + "px", opacity: 1 }, { height: "0px", opacity: 0, paddingTop: "0px", paddingBottom: "0px" }],
    { duration: 240, easing: EASE });
  el.style.overflow = "hidden";
  a.onfinish = () => el.remove();
}

// ---------------------------------------------------------------- reading answers aloud (Settings → Reading aloud)
let speaking = null;           // {btn, audio} while something is being read
const voicesView = { open: false, lang: "", getting: "" };   // Settings → More voices: open?, which language, downloading

function speakable(text) {
  return String(text || "").replace(/```[\s\S]*?```/g, " ").replace(/`([^`]*)`/g, "$1").replace(/!\[[^\]]*\]\([^)]*\)/g, " ")
    .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1").replace(/https?:\/\/\S+/g, " ").replace(/^\s{0,3}(#{1,6}|>|[-*+•]|\d+[.)])\s+/gm, "")
    .replace(/[*_~#$|]+/g, " ").replace(/[ \t]+/g, " ").trim().slice(0, 6000);
}

function stopSpeaking() {
  if (!speaking) return;
  try { window.speechSynthesis && speechSynthesis.cancel(); } catch (e) { /* no speech */ }
  if (speaking.audio) speaking.audio.pause();
  if (speaking.btn) { speaking.btn.innerHTML = icon("speak"); speaking.btn.classList.remove("on"); }
  speaking = null;
}

async function systemVoice(lang) {
  let all = (window.speechSynthesis && speechSynthesis.getVoices()) || [];
  if (window.speechSynthesis && !all.length)            // the list comes a moment later the first time
    all = await new Promise(ok => {
      const done = () => ok(speechSynthesis.getVoices() || []);
      speechSynthesis.addEventListener("voiceschanged", done, { once: true });
      setTimeout(done, 1500);
    });
  return all.find(v => v.lang && v.lang.toLowerCase().startsWith(lang) && /natural|online/i.test(v.name) && v.localService)
    || all.find(v => v.lang && v.lang.toLowerCase().startsWith(lang) && v.localService)
    || all.find(v => v.lang && v.lang.toLowerCase().startsWith(lang));
}

const WEB_RATE = { slow: 0.8, normal: 1, fast: 1.25 };   // speechSynthesis, like speech._WEB_RATE

async function speak(text, btn, sample) {           // sample: a language, for Settings → Listen
  const was = speaking && speaking.btn === btn;
  stopSpeaking();
  if (was) return;                                     // pressed again: stop
  const words = sample ? "-" : speakable(text);
  if (!words) return;
  const done = () => { if (speaking && speaking.btn === btn) stopSpeaking(); };
  if (btn) { btn.innerHTML = icon("stop"); btn.classList.add("on"); }
  speaking = { btn };
  const r = await (sample ? api.tts_try(sample) : api.tts_say(words));   // Windows' voices or Piper make a WAV; the page plays it
  if (!speaking || speaking.btn !== btn) return;
  if (r.ok) {
    const audio = new Audio("data:audio/wav;base64," + r.wav);
    speaking.audio = audio; audio.onended = done; audio.play().catch(done);
    return;
  }
  if (r.error !== "platform") {
    done();
    return toast(t(r.error === "not_ready" ? "Download Piper first: Settings → Reading aloud."
      : r.error === "no_voice" ? "There is no Windows voice for this language. Add one in Windows Settings → Time & language → Speech, or choose Piper in Settings → Reading aloud."
      : r.error === "path" ? "Piper can't work in a folder whose name has non-Latin letters. Choose Windows voices in Settings → Reading aloud."
      : "Couldn't read it aloud this time."));
  }
  if (!window.speechSynthesis) { done(); return toast(t("This window can't speak. Choose Piper in Settings → Reading aloud.")); }
  const voice = (r.lang && r.lang !== LANG && await systemVoice(r.lang)) || await systemVoice(LANG);   // the text's language first
  if (!speaking || speaking.btn !== btn) return;
  if (!voice) { done(); return toast(t("There is no Windows voice for this language. Add one in Windows Settings → Time & language → Speech, or choose Piper in Settings → Reading aloud.")); }
  const u = new SpeechSynthesisUtterance(words);
  u.voice = voice; u.lang = voice.lang; u.onend = done; u.onerror = done;
  u.rate = WEB_RATE[S.settings.tts_rate] || 1;
  speechSynthesis.speak(u);
}

async function playSample(key, btn) {                // Settings → More voices: Piper's own sample of a voice
  const was = speaking && speaking.btn === btn;
  stopSpeaking();
  if (was) return;
  btn.innerHTML = icon("stop"); btn.classList.add("on");
  speaking = { btn };
  const done = () => { if (speaking && speaking.btn === btn) stopSpeaking(); };
  const r = await api.tts_sample(key, "");
  if (!speaking || speaking.btn !== btn) return;
  if (!r.ok) { done(); return toast(t("Couldn't play the sample. Check the internet.")); }
  const audio = new Audio("data:audio/mpeg;base64," + r.mp3);
  speaking.audio = audio; audio.onended = done; audio.play().catch(done);
}

function addSay(el, text) {
  if ((S.settings.tts || "system") === "off" || !text || el.querySelector(".say")) return;
  const b = h(`<button class="say" title="${esc(t("Read aloud"))}" aria-label="${esc(t("Read aloud"))}">${icon("speak")}</button>`);
  b.onclick = () => speak(text, b);
  el.querySelector(".body").append(b);
  return b;
}

function scrollDown(force) {
  const s = $("#scroll");
  if (force || s.scrollHeight - s.scrollTop - s.clientHeight < 160) s.scrollTop = s.scrollHeight;
  paintToEnd();
}

// the round "down" button over the message box: shown when you've scrolled up away from the latest messages
function paintToEnd() {
  const s = $("#scroll"), b = $("#to-end");
  if (s && b) b.classList.toggle("show", s.scrollHeight - s.scrollTop - s.clientHeight > 260);
}

async function send(retryText) {
  const inp = $("#input");
  const retry = typeof retryText === "object" && retryText !== null && retryText.retry === true;
  let text = retry ? retryText.text : inp.value.trim();
  const files = retry ? retryText.files : pending;
  const again = retry && retryText.again === true;     // answer the last question again: the server replaces it
  const second = retry && retryText.second === true;   // the same question to another model, under the first answer
  if ((!text && !files.length && !again && !second) || busy || privateOpen) return;
  if (!retry && text) {                                // a card number, password or key for an online model: ask first
    privateOpen = true;
    let w = { found: [] };
    try { w = await api.check_private(text); } catch (e) { /* the check never stops a message */ }
    const pick = w.found && w.found.length ? await privateDialog(w) : "send";
    privateOpen = false;
    if (!pick || busy) { inp.focus(); return; }          // back to the message, to change it
    if (pick === "hide") text = w.masked;
  }
  setBusy(true);
  document.querySelectorAll(".follow").forEach(x => x.remove());   // old follow-up ideas go when you write
  const newKey = thread ? "" : draftKey();             // a new chat's draft goes when it is sent, no other (P10)
  if (!thread) {
    thread = (await api.new_thread(privateNext)).id;
    privateNext = false;
    if (newChatFolder !== undefined) { await api.set_chat_folder(thread, newChatFolder, false); newChatFolder = undefined; }
    if (newChatRole) { await api.set_chat_role(thread, newChatRole); newChatRole = ""; }
    if (newChatDepth) { await api.set_chat_depth(thread, newChatDepth); newChatDepth = ""; }
    if (newChatCode) { await api.set_chat_code(thread, true); newChatCode = false; }
  }
  if (!retry) {
    pending = []; inp.value = ""; if (newKey) delete drafts[newKey]; saveDraft(); paintFiles();
    const names = files.map(f => (/[.](png|jpe?g|webp|gif|bmp)$/i.test(f.name) ? "🖼 " : "📎 ") + f.name);
    addUser([text, ...names].filter(Boolean).join(String.fromCharCode(10, 10)),
      Object.fromEntries(files.filter(f => IMG_RE.test(f.name) && f.data).map(f => [f.name, dataUrl(f)])));
  }
  const bot = addBot(null, "", null, second);
  announce(t("Thinking…"));
  const box = bot.querySelector(".md");
  live = { tid: thread, el: bot, sw: null };
  if (!second) planWorking(true);                    // its step glows while the answer is coming
  scrollDown(true);
  clearLastActions();
  const r = second ? await api.second_opinion(thread) : await api.send(thread, text, files.map(f => ({ name: f.name, data: f.data })), again, PANEL ? "panel" : "");
  if (live && live.el === bot && r.ok) { live.sid = r.stream; if (live.stopping) api.stop_answer(r.stream); }
  refreshThreads().then(l => { const th = l.find(x => x.id === thread); if (th && thread > 0) setTitle(th.title || t("New chat")); });
  if (!r.ok) {
    setBusy(false); live = null; inp.oninput(); bot.classList.remove("live"); fold(bot.querySelector(".think"));
    if (r.error === "file") box.innerHTML = `<div class="err-box">${esc(r.message || "")}</div>`;
    else if (r.error === "busy") box.innerHTML = `<div class="err-box">${esc(t("Lanterna is still answering in this chat (maybe from your phone). Wait a moment and send it again."))}</div>`;
    else if (second && r.error === "no_other") box.innerHTML = `<div class="err-box">${esc(t("No other model is free right now. Add a key for one more free service in Settings → Keys, or try later."))}</div>`;
    else { bot.remove(); if (second) paintLastActions(); }
    return;
  }
  let text_ = "", offset = 0, notes = 0, tools = 0, cards = 0, titling = false, suggesting = false, learning = false, weak = "";
  codeSeen = 0;
  const sentTo = thread;
  const roleWas = $("#role-btn") ? $("#role-btn").dataset.role || "" : "";   // helper_save may pick another
  const chips = h(`<div class="tools"></div>`);
  bot.querySelector(".body").prepend(chips);
  const acts = h(`<div class="ccs"></div>`);
  bot.querySelector(".md").after(acts);
  const think = bot.querySelector(".think");
  let liveSeen = "", writing = false;                  // the step on the line; the answer itself is coming in
  const thinkDone = steps => {                         // the lamp goes out, then the line becomes the list of steps
    if (!think.isConnected) return;
    const swap = () => {
      if (!think.isConnected) return;
      if (!steps || !steps.length) { fold(think); return; }
      // a tool's step takes the icon of its line above the answer, and that line goes: the list says it once
      const lines = [...chips.querySelectorAll(".tool")];
      const mark = text => {
        const c = lines.find(l => !l.dataset.used && text.startsWith(l.textContent.trim()));
        if (c) c.dataset.used = "1";
        return c && c.querySelector("svg") ? c.querySelector("svg").outerHTML : icon("wrench");
      };
      const d = h(`<details class="thinks"><summary>${esc(t("Steps ({n})", { n: steps.length }))}</summary>
        <ol>${steps.map(x => x.kind === "tool" ? `<li class="st-tool">${mark(x.text)}${esc(x.text)}</li>` : `<li class="st-think">${esc(x.text)}</li>`).join("")}</ol></details>`);
      think.replaceWith(d);
      lines.forEach(l => { if (l.dataset.used) l.remove(); });
    };
    if (CALM.matches) return swap();
    think.classList.add("out");
    setTimeout(swap, 320);
  };
  const step = async () => {
    let p;
    try { p = await api.poll(r.stream, offset); } catch (e) { p = { done: true, error: { kind: "network", message: String(e) } }; }
    // at the end before this step: stay at the end, even when a big piece (a card) comes in at once
    const sc = $("#scroll"), stick = !!sc && sc.scrollHeight - sc.scrollTop - sc.clientHeight < 160;
    (p.notes || []).slice(notes).forEach((m, i) => {   // one line, updated: not a ladder of "switched to" notes
      let sw = bot.previousElementSibling;
      if (sw && sw.classList.contains("weak-model")) sw = sw.previousElementSibling;   // the line under it stays
      if (!sw || !sw.classList.contains("switch")) { sw = h(`<div class="switch"></div>`); if (bot.isConnected) bot.before(sw); }
      if (live && live.el === bot) live.sw = sw;
      const tried = notes + i + 2;                        // the first model plus every switch so far
      sw.innerHTML = icon("swap") + `<span>${esc(capital(t("switched to {m}", { m })) +(tried > 2 ? " " + t("(tried {n} models)", { n: tried }) : ""))}</span>`;
      setModel(m);
    });
    notes = (p.notes || []).length;
    if (p.weak && p.weak !== weak && bot.isConnected) {  // a weaker model makes changes on the computer: once per chat
      weak = p.weak;
      bot.before(h(`<div class="weak-model">${icon("warn")}<span>${esc(t("{m} is a weaker model: it makes more mistakes with changes on the computer. Check each card before you confirm it.", { m: weak }))}</span></div>`));
    }
    (p.tools || []).slice(tools).forEach(s => chips.insertAdjacentHTML("beforeend", toolChip(s)));
    tools = (p.tools || []).length;
    if (p.disk && !bot.querySelector(".dfig")) box.insertAdjacentHTML("beforebegin", diskFig(p.disk));   // counted: the disk, over the words
    if (p.code && p.code.length && (p.code.length !== codeSeen || p.code_turn)) { codeSeen = p.code.length; putCodeLog(bot, p.code, p.code_turn || ""); }
    (p.cards || []).slice(cards).forEach(c => acts.append(actCard(c)));
    if ((p.cards || []).length > cards && thread === sentTo) announce(t("A change is waiting for your Confirm."));
    cards = (p.cards || []).length;
    if (p.plan !== undefined && thread === sentTo) {     // the task plan changed: a step done, the next one going
      const was = planNow();
      paintPlan(p.plan, !p.done);
      const now = planNow();
      if (now && now !== was) announce(t("Now: {step}", { step: now }));
    }
    if (think.isConnected && think.tagName !== "DETAILS" && !p.done) {  // what it is doing now: a new step fades in (at the end it keeps its words)
      if ((p.live || "") !== liveSeen) { liveSeen = p.live || ""; writing = false; }    // a new step (a tool in the middle too)
      if (p.text) writing = true;                                                        // the words of the answer are coming
      const last = chips.lastElementChild;                    // the step going on is the live line: its own line waits
      if (last) last.classList.toggle("now", !writing && !!p.live && p.live.startsWith(last.textContent.trim()));
      const tx = think.querySelector(".think-tx"), now = writing ? t("Writing the answer…") : p.live || t("Thinking…");
      if (tx.textContent !== now) {
        tx.firstElementChild.textContent = now;
        motion(tx, [{ opacity: .3, transform: "translateY(4px)" }, { opacity: 1, transform: "none" }], 200);
      }
    }
    if (p.final !== undefined && p.stopped && !p.final.trim()) { bot.remove(); if (thread === sentTo) announce(t("Stopped.")); }   // stopped before a word
    else if (p.final !== undefined) { text_ = p.final; titling = !!p.titling; suggesting = !!p.suggesting; learning = !!p.learning; box.innerHTML = md(text_);
      // cards already answered go above the words: the answer itself ends the chat, not a done card (the user,
      // 13.12: "I didn't see at first that I had to scroll up to read what it wrote"); one still waiting stays under it
      if (acts.children.length && !acts.querySelector(".cc:not([class*='st-'])")) box.before(acts);
      bot.querySelector(".body").insertAdjacentHTML("beforeend", sourcesBox(p.sources));                    // under the words
      if (p.model) { setModel(p.model); bot.querySelector(".body").insertAdjacentHTML("beforeend", `<div class="meta">${esc(p.model)}</div>`); }
      if (p.sent && p.sent.length) bot.querySelector(".body").insertAdjacentHTML("beforeend", sentBox(p.sent));   // as in an opened chat:
      const sayBtn = !(p.questions && p.questions.length) && addSay(bot, text_);                                 // the buttons in one row
      if (!(p.questions && p.questions.length)) addCopy(bot, text_);
      if (sayBtn && S.settings.tts_auto && thread === sentTo) speak(text_, sayBtn);
      if (p.questions && p.questions.length && !box.querySelector(".ask")) { box.innerHTML = ""; box.append(askForm(p.questions)); }
      if (thread === sentTo) announce((p.stopped ? t("Stopped.") + " " : "") + t("Lanterna answered:") + " " + box.innerText); }
    else if (p.replace) { text_ = p.text || ""; offset = p.offset; box.innerHTML = md(streamTail(text_)); }   // Lanterna's check: the answer starts again
    else if (p.text) { text_ += p.text; offset = p.offset; box.innerHTML = md(streamTail(text_)); }
    scrollDown(stick && bot.isConnected);
    if (p.error) {
      const k = p.error.kind;
      const back = p.error.back_in || 0;
      const msg = k === "rate" ? (back > 120 ? t("All free models are out of limits for now. The first one is back in about {time}.", { time: backIn(back) })
          : t("All free models are busy or out of limits. Try again in a minute.")) + " "
          + (p.error.more_keys ? t("Tip: add a key for one more free service (Settings → Keys) to get more answers a day.") : t("Tip: a local model (Settings → Local models) answers when the limits run out."))
        : k === "network" ? (S.settings.mode === "local" ? t("Ollama isn't running. Start it, or switch to Cloud in Settings.") : t("No connection. Check your internet.")) : k === "auth" ? t("Add a key in Settings to start.")
        : k === "vision" ? (S.settings.mode === "local" ? t("To understand photos, download a photo model in Settings → Local models.") : t("To understand photos, add a free Gemini key in Settings."))
        : k === "local" ? (p.error.message === "no local models" ? t("No local model yet. Download one in Settings → Local models.") : t("Ollama isn't running. Start it, or switch to Cloud in Settings."))
        : k === "empty" ? t("The model sent no answer. Press Retry or ask in other words.")
        : k === "file" ? p.error.message
        : k === "timeout" || k === "dropped" ? t("The model stopped answering. Retry uses another one.")
        : k === "bad_request" ? t("The service didn't take this request (the chat may be too long). Press Retry, or start a new chat.")
        : t("Something went wrong. Press Retry; if it happens again, send a bug report.");
      const later = p.error.retry_at ? " " + t("I'll try again by myself at {time} and write here.", { time: p.error.retry_at }) : "";
      const kept = p.error.partial && text_.trim() ? md(streamTail(text_)) : "";   // the words before it broke off, no half-written mark
      box.innerHTML = `${kept}<div class="err-box" title="${esc(p.error.message || "")}">${esc(msg + later)}</div><button class="btn ghost small" style="margin-top:10px">${icon("refresh")} ${t("Retry")}</button>`;
      if (thread === sentTo) announce(msg);
      box.querySelector("button").onclick = () => { bot.remove(); send(second ? { retry: true, text: "", files: [], second: true } : { retry: true, text, files, again: true }); };
    }
    if (p.done) {
      if (!p.error && thread === sentTo && (p.tools || []).some(s => String(s).includes("👤"))) madeHelper(bot, roleWas);
      chips.querySelectorAll(".now").forEach(x => x.classList.remove("now"));
      if (live && live.el === bot) live = null;
      if (thread === sentTo) planWorking(false);
      thinkDone(p.error ? [] : p.steps); setBusy(false); bot.classList.remove("live"); inp.oninput(); paintLimit();
      if ((!bot.isConnected || p.error && p.error.saved) && thread === sentTo) {   // the chat was redrawn meanwhile (Settings closed…), or the broken-off code work was kept with its changes
        // an error isn't kept in the chat: after the redraw it comes back under the question, with its Retry (13.12:
        // an answer that broke off while the chat was redrawn left nothing at all on screen)
        const lost = p.error && !p.error.saved && !bot.isConnected;
        openThread(thread).then(() => { if (lost && thread === sentTo && !bot.isConnected) $("#msgs").append(bot); });
      }
      else if (!p.error && thread === sentTo) paintLastActions();
      if (titling) api.wait_title(sentTo).then(tt => {    // a fast model is naming the new chat
        refreshThreads(); if (tt && thread === sentTo) setTitle(tt); });
      if (learning) api.wait_memory(sentTo).then(list => (list || []).forEach(memoryToast));   // memory updated itself
      if (suggesting) api.wait_follow_ups(sentTo).then(list => {   // follow-up buttons under the answer
        if (!list || !list.length || !bot.isConnected || busy || thread !== sentTo) return;
        const row = h(`<div class="follow">${list.map(x => `<button class="btn ghost small">${esc(x)}</button>`).join("")}</div>`);
        row.querySelectorAll("button").forEach((b, i) => b.onclick = () => { if (busy) return; $("#input").value = list[i]; send(); });
        bot.querySelector(".body").append(row); scrollDown();
      });
      return;
    }
    setTimeout(step, 60);
  };
  step();
}

// ---------------------------------------------------------------- the theme: dark, light or like the system (this computer)
const THEMES = ["dark", "light", "system"];
const lightSystem = matchMedia("(prefers-color-scheme: light)");
let theme = (() => { try { const v = localStorage.getItem("theme"); return THEMES.includes(v) ? v : "dark"; } catch (e) { return "dark"; } })();

function setTheme(v) {
  theme = THEMES.includes(v) ? v : "dark";
  document.documentElement.dataset.theme = theme === "system" ? (lightSystem.matches ? "light" : "dark") : theme;
  try { localStorage.setItem("theme", theme); } catch (e) { /* only for this time */ }
}
setTheme(theme);
lightSystem.addEventListener("change", () => { if (theme === "system") setTheme("system"); });   // the system switched
window.addEventListener("focus", () => { if (theme === "system") setTheme("system"); });       // switched while away

// ---------------------------------------------------------------- bigger text (kept on this computer)
const TEXT_SIZES = [0.9, 1, 1.15, 1.3, 1.5];
let textScale = (() => { try { const v = +localStorage.getItem("text-scale"); return TEXT_SIZES.includes(v) ? v : 1; } catch (e) { return 1; } })();

function setTextScale(v, say) {
  textScale = TEXT_SIZES.includes(v) ? v : 1;
  document.documentElement.style.setProperty("--text-scale", String(textScale));
  try { localStorage.setItem("text-scale", String(textScale)); } catch (e) { /* only for this time */ }
  if (!say) return;
  document.querySelectorAll(".toast.size").forEach(x => x.remove());     // pressed again: one notice, not a pile
  toast(t("Text size: {n}%", { n: Math.round(textScale * 100) }));
  const all = document.querySelectorAll(".toast");
  if (all.length) all[all.length - 1].classList.add("size");
}
setTextScale(textScale);

// Ctrl+= / Ctrl++ bigger, Ctrl+− smaller, Ctrl+0 as it was: also over a dialog, with any keyboard layout
function sizeKey(e) {
  if (!(e.ctrlKey || e.metaKey) || e.altKey) return false;
  const i = TEXT_SIZES.indexOf(textScale);
  if (e.code === "Equal" || e.code === "NumpadAdd") setTextScale(TEXT_SIZES[Math.min(i + 1, TEXT_SIZES.length - 1)], true);
  else if (e.code === "Minus" || e.code === "NumpadSubtract") setTextScale(TEXT_SIZES[Math.max(i - 1, 0)], true);
  else if ((e.code === "Digit0" || e.code === "Numpad0") && !e.shiftKey) setTextScale(1, true);
  else return false;
  e.preventDefault();
  return true;
}

// ---------------------------------------------------------------- screen readers and keys
// a screen reader (NVDA, Narrator, Orca) says these words without moving the user away from where they are
function announce(text) {
  const el = $("#sr-say");
  const say = String(text || "").replace(/\s+/g, " ").trim().slice(0, 3000);
  if (!el || !say) return;
  el.textContent = "";
  setTimeout(() => { el.textContent = say; }, 80);          // the same words twice in a row are said again too
}

// Ctrl+N: a new chat. Ctrl+K: find a chat. Esc: the chat list (in a narrow window) goes away.
// The keys work by their place on the keyboard, so they work with a Ukrainian layout too.
function windowKeys() {
  if (window.__winKeys || QUICK) return;
  window.__winKeys = true;
  document.addEventListener("keydown", e => {
    if (sizeKey(e)) return;
    if (document.querySelector(".veil:not(.closing)") || !$("#input")) return;     // a dialog is open
    const ctrl = (e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey;
    if (ctrl && e.code === "KeyN") { e.preventDefault(); openThread(null); }
    else if (ctrl && e.code === "KeyK") { e.preventDefault(); $(".shell").classList.add("open"); const f = $("#find"); f.focus(); f.select(); }
    else if (e.key === "Escape" && !e.defaultPrevented && $(".shell").classList.contains("open")) { $(".shell").classList.remove("open"); }
    else if (e.key === "Escape" && !e.defaultPrevented && busy) { e.preventDefault(); stopAnswer(); }
  });
}

// ---------------------------------------------------------------- dialogs
// the same element after its page drew itself again: its tag and its data-… attributes, and which of the elements
// that have them it was (a service in the popular row has the same + in its category too); null when it has none
function spotOf(el, root = document) {
  const d = el && el.attributes ? [...el.attributes].filter(a => a.name.startsWith("data-")) : [];
  if (!d.length) return null;
  const key = el.tagName.toLowerCase() + d.map(a => `[${a.name}="${CSS.escape(a.value)}"]`).join("");
  return { key, nth: [...root.querySelectorAll(key)].indexOf(el) };
}
function spotAgain(spot, root = document) {
  if (!spot) return null;
  const all = root.querySelectorAll(spot.key);
  return all[spot.nth] || all[0] || null;
}

function dialog(title, html, onClose) {
  const v = h(`<div class="veil"><div class="dialog" role="dialog" aria-modal="true" tabindex="-1" aria-label="${esc(title)}"><header><h2>${esc(title)}</h2><button aria-label="${esc(t("Close"))}" title="${esc(t("Close"))}">${icon("x")}</button></header>${html}</div></div>`);
  const before = document.activeElement, spot = spotOf(before);   // where the focus goes back to
  let gone = false;
  const done = () => {                                   // however it goes (×, Escape, d.remove()): keys and focus back
    if (gone) return;
    gone = true;
    document.removeEventListener("keydown", keys);
    const back = before && before.isConnected ? before : spotAgain(spot);   // or its new copy
    if (back && back.focus && !v.contains(back)) back.focus();
  };
  const remove = v.remove.bind(v);
  v.remove = () => { done(); remove(); };
  const close = () => {                                  // it sinks away for a moment, then it is gone
    if (v.classList.contains("closing")) return;
    v.classList.add("closing");
    done();
    setTimeout(remove, CALM.matches ? 0 : 190);
    onClose && onClose();
  };
  const keys = e => {                                    // only the dialog on top answers
    if (v !== [...document.querySelectorAll(".veil:not(.closing)")].pop()) return;
    if (e.key === "Escape" && !e.defaultPrevented) { e.preventDefault(); close(); return; }
    if (e.key !== "Tab") return;                         // Tab goes round inside it, never to the window behind
    const f = [...v.querySelectorAll("button, [href], input, select, textarea, summary, [tabindex]:not([tabindex='-1'])")]
      .filter(x => !x.disabled && x.getClientRects().length);
    if (!f.length) return;
    const i = f.indexOf(document.activeElement);
    if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
    else if (!e.shiftKey && (i === -1 || i === f.length - 1)) { e.preventDefault(); f[0].focus(); }
  };
  v.onclick = e => { if (e.target === v) close(); };
  v.querySelector("header button").onclick = close;
  v.close = close;
  document.addEventListener("keydown", keys);
  document.body.append(v);
  // the dialog itself takes the focus (a screen reader says its name), unless it focused a field of its own;
  // Tab then goes to its first control, so Enter never presses a button by surprise
  setTimeout(() => { if (!gone && !v.contains(document.activeElement)) v.querySelector(".dialog").focus(); }, 0);
  return v;
}

// Settings are long: tabs by topic on top (they stay in view) and a box that finds a setting by its words
// Settings → Reminders: what starts Lanterna for a moment at a reminder's time while it is closed (wake.py)
const WAKES = {
  win32: "At a reminder's time Windows starts Lanterna for a moment (Task Scheduler) to show it; if the computer was off, right after you sign in. Nothing runs in between.",
  linux: "At a reminder's time the system starts Lanterna for a moment (a systemd timer) to show it; if the computer was off, right after it starts. Nothing runs in between.",
};
const remindNote = on => on ? WAKES[S.platform] : "Reminders pop up while Lanterna is open.";

const SET_TABS = [
  ["general", "General", ["Language", "Text size", "Theme", "Name", "Mode", "Local models", "Updates"]],
  ["models", "Models", ["Services", "Limits", "Free models right now"]],
  ["memory", "Memory", ["Memory", "Reminders", "Lanterna writes first", "Regular tasks"]],
  ["chats", "Chats", ["Working folder", "Chats", "Instructions and roles", "Backups"]],
  ["voice", "Voice", ["Voice input", "Reading aloud"]],
  ["pc", "Computer", ["Always at hand", "Computer", "Code", "MCP servers", "Connectors"]],
  ["chrome", "Chrome", ["Chrome", "Shortcuts"]],
  ["account", "Account", ["Account and sync", "Found a bug?"]],
];
let setTab = (() => { try { return localStorage.getItem("set-tab") || "general"; } catch (e) { return "general"; } })();

function settingsTabs(v, body) {
  const head = v.querySelector("header");
  const tabOf = {};
  SET_TABS.forEach(([id, , secs]) => secs.forEach(s => { tabOf[t(s)] = id; }));
  // each heading starts a group: it and everything after it until the next heading
  const groups = [];
  let cur = null;
  [...body.children].forEach(el => {
    const h4 = el.tagName === "H4" ? el : (el.matches("div[id]") && el.querySelector(":scope > h4"));
    if (h4) {
      const name = (h4.childNodes[0] && h4.childNodes[0].textContent || "").trim();
      cur = h(`<div class="set-grp" data-tab="${tabOf[name] || "general"}"></div>`);
      el.before(cur);
      groups.push(cur);
    }
    if (cur) cur.append(el);
  });
  groups.forEach(g => { const x = g.querySelector("h4"); if (x) x.style.marginTop = "0"; });   // the space is between groups (style.css)
  head.querySelector(".set-nav") && head.querySelector(".set-nav").remove();
  const nav = h(`<div class="set-nav"><div class="set-tabs" role="tablist">${SET_TABS.map(([id, label]) => `<button role="tab" data-t="${id}">${esc(t(label))}</button>`).join("")}</div>
    <label class="set-find">${icon("search")}<input id="set-find" placeholder="${esc(t("Find a setting"))}" aria-label="${esc(t("Find a setting"))}"></label></div>`);
  head.append(nav);
  const find = nav.querySelector("#set-find");
  const show = () => {
    const q = find.value.trim().toLowerCase();
    nav.querySelectorAll("[data-t]").forEach(b => b.classList.toggle("on", !q && b.dataset.t === setTab));
    let any = false;
    groups.forEach(g => {
      const on = q ? g.textContent.toLowerCase().includes(q) : g.dataset.tab === setTab;
      g.hidden = !on; any = any || on;
    });
    let none = body.querySelector(".set-none");
    if (!any && !none) body.prepend(none = h(`<p class="faint set-none">${esc(t("No setting with these words."))}</p>`));
    if (none) none.hidden = any;
  };
  nav.querySelectorAll("[data-t]").forEach(b => b.onclick = () => {
    setTab = b.dataset.t; find.value = "";
    try { localStorage.setItem("set-tab", setTab); } catch (e) { /* private window */ }
    show(); v.querySelector(".dialog").scrollTop = 0;
  });
  find.oninput = show;
  show();
}

function openSettings() {
  const v = dialog(t("Settings"), `<section id="set-body"></section>`, () => { LANG = S.settings.lang; renderMain(); });
  v.querySelector(".dialog").classList.add("settings");
  const body = v.querySelector("#set-body");
  const paint = () => {
    body.innerHTML = `
      <h4>${t("Language")}</h4>
      <div class="seg" id="seg">${Object.entries(S.langs).map(([k, n]) => `<button data-l="${k}" class="${k === LANG ? "on" : ""}">${n}</button>`).join("")}</div>
      <h4 style="margin-top:22px">${t("Text size")}</h4>
      <div class="seg" id="seg-size">${TEXT_SIZES.map(v => `<button data-size="${v}" class="${v === textScale ? "on" : ""}" aria-pressed="${v === textScale}">${Math.round(v * 100)}%</button>`).join("")}</div>
      <p class="muted" style="margin:6px 0 0;font-size:13px">${t("Ctrl+= and Ctrl+− change it too.")}</p>
      <h4 style="margin-top:22px">${t("Theme")}</h4>
      <div class="seg" id="seg-theme">${THEMES.map(v => `<button data-th="${v}" class="${v === theme ? "on" : ""}" aria-pressed="${v === theme}">${t({ dark: "Dark", light: "Light", system: "Like the system" }[v])}</button>`).join("")}</div>
      <h4 style="margin-top:22px">${t("Name")}</h4>
      <div class="keyrow"><div class="wrap"><input class="field" id="set-name" maxlength="40" value="${esc(S.settings.name || "")}"></div><button class="btn ghost" id="save-name">${t("Save")}</button></div>
      <h4 style="margin-top:22px">${t("Mode")}</h4>
      <div class="seg" id="seg-mode">${["cloud", "local", "auto"].map(m => `<button data-mode="${m}" class="${m === S.settings.mode ? "on" : ""}">${t({ cloud: "Cloud", local: "Local", auto: "Auto" }[m])}</button>`).join("")}</div>
      ${S.settings.mode === "auto" ? `<label class="check"><input type="checkbox" id="auto-cloud" ${S.settings.auto_cloud ? "checked" : ""}>
        <span><b>${t("Send hard questions to the cloud")}</b><small>${t("Long questions, proofs, code and analysis go to a bigger online model. Private chats: turn it off.")}</small></span></label>` : ""}
      ${S.settings.mode !== "local" ? `<label class="check"><input type="checkbox" id="warn-private" ${S.settings.warn_private !== false ? "checked" : ""}>
        <span><b>${t("Warn before private data goes online")}</b><small>${t("A card number, IBAN, password, PIN or key in your message: Lanterna asks first and can hide it. The check runs on this computer.")}</small></span></label>` : ""}
      ${S.settings.mode !== "cloud" ? `<h4 style="margin-top:22px">${t("Local models")}</h4>
        <div id="picks"></div><div class="card local-card" id="local"></div><div class="card local-card" id="hf"></div>` : ""}
      <h4 style="margin-top:22px">${t("Services")}</h4>
      <p class="muted" style="margin:0 0 6px;font-size:13px">${t("Add keys for more services: when one runs out of free limit, Lanterna switches to the next.")}</p>
      <div>${S.providers.filter(p => !p.local).map(p => `<div class="row" data-p="${p.id}">
        <div class="grow"><b>${esc(p.name)}</b><small>${p.has_key ? esc(p.masked) : t("No key")}</small>${p.note ? `<small class="plain faint">${esc(t(p.note))}</small>` : ""}</div>
        <a class="link" style="font-size:13px" data-href="${esc(p.key_url)}">${icon("ext")}</a>
        ${p.has_key ? `<button class="btn ghost small" data-act="rm">${t("Remove")}</button>` : ""}
        <button class="btn ghost small" data-act="add">${p.has_key ? t("Change") : t("Add")}</button>
      </div>`).join("")}</div>
      <h4 style="margin-top:22px;display:flex;align-items:center">${t("Limits")}<button class="btn ghost small" id="lim-refresh" style="margin-left:auto" title="${esc(t("Check again"))}" aria-label="${esc(t("Check again"))}">${icon("refresh")}</button></h4>
      <p class="muted" style="margin:0 0 6px;font-size:13px">${t("How much of the free limits is left. Counted on this computer from what the services answer; nothing is sent.")}</p>
      <div id="limits"></div>
      <h4 style="margin-top:22px">${t("Memory")}</h4>
      <p class="muted" style="margin:0 0 6px;font-size:13px">${t("Facts Lanterna remembers about you. They stay on this computer and are sent to the model with each message.")}</p>
      <div id="facts"></div>
      <div class="keyrow"><div class="wrap"><input class="field" id="fact-new" maxlength="300" placeholder="${t("Add a fact")}"></div><button class="btn ghost" id="fact-add" title="${esc(t("Add a fact"))}" aria-label="${esc(t("Add a fact"))}">${icon("plus")}</button></div>
      <h4 style="margin-top:22px">${t("Reminders")}</h4>
      <div id="rems"></div>
      ${WAKES[S.platform] ? `<label class="check"><input type="checkbox" id="remind-closed" ${S.settings.remind_closed !== false ? "checked" : ""}>
        <span><b>${t("Remind me when Lanterna is closed too")}</b><small id="remind-closed-note">${t(remindNote(S.settings.remind_closed !== false))}</small></span></label>`
        : `<p class="muted" style="margin:6px 0;font-size:13px">${t("Reminders pop up while Lanterna is open.")}</p>`}
      <label class="check"><input type="checkbox" id="morning" ${S.settings.morning ? "checked" : ""}>
        <span><b>${t("Morning summary")}</b><small>${t("Once a day at this time: the weather in your city, today's reminders and regular tasks. Made on this computer without a model; only the weather is asked from Open-Meteo.")}</small></span></label>
      <div class="morning-set" ${S.settings.morning ? "" : "hidden"}>
        <input class="field" id="morning-at" type="time" value="${esc(S.settings.morning_at || "08:00")}">
        <input class="field" id="morning-city" maxlength="40" placeholder="${esc(t("City for the weather (optional)"))}" value="${esc(S.settings.morning_city || "")}">
        <button class="btn ghost small" id="morning-show">${t("Show it now")}</button>
      </div>
      <div id="morning-card" class="morning-prev" hidden></div>
      <h4 style="margin-top:22px" id="agent">${t("Lanterna writes first")}</h4>
      <label class="check"><input type="checkbox" id="agent-on" ${S.settings.agent_on !== false ? "checked" : ""}>
        <span><b>${t("Lanterna may write to you first")}</b><small>${t("What you asked for later, an answer it finishes after the limits come back, and once or twice a day a word if your plans, chats or mail need it. Most days it says nothing.")}</small></span></label>
      <div class="agent-set" ${S.settings.agent_on !== false ? "" : "hidden"}>
        <label class="agent-row"><span>${t("Look for something worth saying")}</span><select class="field" id="agent-checks">
          ${[[2, "Twice a day (10:00 and 18:30)"], [1, "Once a day (10:00)"], [0, "Never: only what I ask for"]].map(([v, l]) => `<option value="${v}" ${+S.settings.agent_checks === v ? "selected" : ""}>${t(l)}</option>`).join("")}</select></label>
        <label class="agent-row"><span>${t("Where its messages go")}</span><select class="field" id="agent-where">
          <option value="chat" ${S.settings.agent_where !== "one" ? "selected" : ""}>${t("Into the chat they are about")}</option>
          <option value="one" ${S.settings.agent_where === "one" ? "selected" : ""}>${t("All into one chat «From Lanterna»")}</option></select></label>
        <label class="agent-row"><span>${t("At most a day")}</span><input class="field" id="agent-cap" type="number" min="1" max="20" value="${esc(S.settings.agent_cap || 8)}"></label>
        <div class="agent-row"><span>${t("Quiet hours")}</span><span class="agent-quiet"><input class="field" id="agent-qf" type="time" value="${esc(S.settings.agent_quiet_from || "23:00")}" aria-label="${esc(t("From"))}"><span>–</span><input class="field" id="agent-qt" type="time" value="${esc(S.settings.agent_quiet_to || "07:30")}" aria-label="${esc(t("To"))}"></span></div>
        <label class="check"><input type="checkbox" id="agent-notify" ${S.settings.agent_notify !== false ? "checked" : ""}>
          <span><b>${t("Notifications")}</b><small>${t("A notification for each of its own messages. Off: they wait quietly in the chat. What you asked for always comes with one.")}</small></span></label>
        <div id="agent-less"></div>
        <div class="agent-try"><button class="btn ghost small" id="agent-try">${t("Check now")}</button><small class="faint">${t("One request to a model")}</small></div>
      </div>
      <h4 style="margin-top:22px">${t("Regular tasks")}</h4>
      <p class="muted" style="margin:0 0 6px;font-size:13px">${t("Lanterna does these on its own and sends you the result. They run while Lanterna is open or in the tray and stay on this computer.")}</p>
      <div id="tasks"></div>
      <details class="task-new"><summary class="btn ghost small">${icon("plus")} ${t("Add a task")}</summary>
        <div class="task-form">
          <input class="field" id="task-text" maxlength="300" placeholder="${esc(t("What should Lanterna do? For example: the weather in Kyiv for today"))}">
          <div class="task-when">
            <select class="field" id="task-every"><option value="day">${t("Every day")}</option><option value="weekday">${t("On weekdays")}</option><option value="week">${t("Every week")}</option><option value="hour">${t("Every hour")}</option></select>
            <select class="field" id="task-day" hidden>${["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"].map((d, i) => `<option value="${i}">${t(d)}</option>`).join("")}</select>
            <input class="field" id="task-at" type="time" value="08:00">
          </div>
          <input class="field" id="task-if" maxlength="200" placeholder="${esc(t("Only tell me if… (optional), for example: it will rain"))}">
          <button class="btn primary small" id="task-add">${t("Add")}</button>
        </div></details>
      <h4 style="margin-top:22px">${t("Working folder")}</h4>
      <div id="workdir"></div>
      <h4 style="margin-top:22px">${t("Chats")}</h4>
      <label class="check" style="margin-top:0"><input type="checkbox" id="ai-titles" ${S.settings.ai_titles !== false ? "checked" : ""}>
        <span><b>${t("Name new chats automatically")}</b><small>${t("After the first answer, a fast online model (or the local one in Local mode) gives the chat a short name. One small extra request.")}</small></span></label>
      <label class="check"><input type="checkbox" id="follow-ups" ${S.settings.follow_ups !== false ? "checked" : ""}>
        <span><b>${t("Suggest what to ask next")}</b><small>${t("Up to 3 buttons under an answer with follow-up questions, written by a fast online model (not Gemini, and not in Local mode). One small extra request per answer.")}</small></span></label>
      <label class="check"><input type="checkbox" id="compact-chats" ${S.settings.compact_chats !== false ? "checked" : ""}>
        <span><b>${t("Remember long chats")}</b><small>${t("When a chat gets long, a fast model writes a short summary of its older part, so Lanterna still remembers it. The summary stays on this device. One small extra request every 10 messages.")}</small></span></label>
      <label class="check"><input type="checkbox" id="ask-first" ${S.settings.ask_first !== false ? "checked" : ""}>
        <span><b>${t("Ask before big tasks")}</b><small>${t("Before a big task (a program, a plan, a project) the model may first ask you 1-4 short questions with options. Your answers become its instructions.")}</small></span></label>
      <label class="check"><input type="checkbox" id="auto-memory" ${S.settings.auto_memory ? "checked" : ""}>
        <span><b>${t("Learn about me from chats")}</b><small>${t("When you tell something about yourself (job, city, what you like), a fast model adds it to Memory. You see each new fact and can undo it. Never passwords or numbers. Off by default.")}</small></span></label>
      <h4 style="margin-top:22px">${t("Instructions and roles")}</h4>
      <p class="muted" style="margin:0 0 6px;font-size:13px">${t("Tell Lanterna how to answer in every chat: about you, the tone, the length. For example: “Answer briefly. I study at a technical school, explain in simple words.”")}</p>
      <textarea class="field" id="instructions" rows="4" maxlength="1500" placeholder="${esc(t("Your instructions (optional)"))}">${esc(S.settings.instructions || "")}</textarea>
      <div style="display:flex;align-items:center;gap:10px;margin-top:8px"><button class="btn ghost small" id="instr-save">${icon("check")} ${t("Save")}</button><small class="muted" id="instr-left" style="font:400 12px/1.4 var(--mono)"></small></div>
      <p class="muted" style="margin:10px 0 0;font-size:13px">${t("A role changes how Lanterna answers in one chat: Tutor, Translator, Proofreader or one of your own helpers. Pick it with the {i} button under the message box.", { i: icon("role", "i inl") })}</p>
      <p class="mcp-sub">${t("My helpers")}<small>${t("A helper is a role you write yourself: for example a chef, an English teacher or a fitness coach. Sync takes it to your other computers too.")}</small></p>
      <div id="helpers"></div>
      <button class="btn ghost small" id="hp-add" style="margin-top:8px">${icon("plus")} ${t("New helper")}</button>
      <h4 style="margin-top:22px">${t("Backups")}</h4>
      <div id="backup-set"></div>
      <button class="btn ghost small" id="backup-all" style="margin-top:12px">${icon("save")} ${t("Save a backup of all chats")}</button>
      <small class="muted" style="display:block;margin-top:6px;font-size:13px">${t("All chats, memory and reminders in one JSON file in Downloads. It is plain text: keep it somewhere safe.")}</small>
      <div id="voice-set">
      <h4 style="margin-top:22px">${t("Voice input")}</h4>
      <p class="muted" style="margin:0 0 6px;font-size:13px">${t("Press the microphone next to the message box (or F2), speak, and press it again: your words appear in the box.")}</p>
      <div class="voice-opts">
        <label class="check"><input type="radio" name="voice" value="off"><span><b>${t("Off")}</b></span></label>
        <label class="check"><input type="radio" name="voice" value="groq"><span><b>${t("Online (Groq Whisper)")}</b><small>${t("Fast and accurate. Your recording goes to Groq to be turned into text. Needs the Groq key.")}</small></span></label>
        <label class="check"><input type="radio" name="voice" value="local"><span><b>${t("On this computer (whisper.cpp)")}</b><small>${t("Nothing leaves your PC. A one-time download: the speech engine and a model. Slower on older computers.")}</small></span></label>
      </div>
      <div id="voice-local" hidden>
        <div class="row-field"><span>${t("Speech model")}</span><select class="field" id="voice-model"></select></div>
        <div id="voice-dl" style="margin-top:10px"></div>
      </div>
      </div>
      <div id="tts-set">
      <h4 style="margin-top:22px">${t("Reading aloud")}</h4>
      <p class="muted" style="margin:0 0 6px;font-size:13px">${t("Press {i} under an answer to hear it. Code and links are skipped.", { i: icon("speak", "i inl") })}</p>
      <div class="voice-opts">
        <label class="check"><input type="radio" name="tts" value="off"><span><b>${t("Off")}</b></span></label>
        <label class="check"><input type="radio" name="tts" value="system"><span><b>${t("Windows voices")}</b><small>${t("The voices already on your computer. Nothing to download, works offline. More voices: Windows Settings → Time & language → Speech.")}</small></span></label>
        <label class="check"><input type="radio" name="tts" value="piper"><span><b>${t("Piper (natural voices)")}</b><small>${t("A separate free program with more natural voices, offline after a one-time download from its own page. It has its own license (GPL), so it is not part of Lanterna.")}</small></span></label>
      </div>
      <div id="tts-piper" hidden></div>
      <div id="tts-more"></div>
      <label class="check"><input type="checkbox" id="tts-auto" ${S.settings.tts_auto ? "checked" : ""}>
        <span><b>${t("Read each new answer aloud")}</b><small>${t("Starts by itself when an answer is ready. Press ■ to stop.")}</small></span></label>
      </div>
      <div id="mcp-set">
      <h4 style="margin-top:22px">${t("MCP servers")}</h4>
      <p class="muted" style="margin:0 0 6px;font-size:13px">${t("Add outside tools made by other people: a program on this computer or a web address. Lanterna asks before each use of a tool.")}</p>
      <label class="check" style="margin-top:0"><input type="checkbox" id="mcp-on"><span><b>${t("Use MCP servers")}</b><small>${t("Off by default. Turning it on first shows what can go wrong.")}</small></span></label>
      <div id="mcp-body" hidden>
        <div id="mcp-list"></div>
        <p class="mcp-sub">${t("Ready-made servers")} <small class="faint">${t("checked, with the version fixed: their code doesn't change until a Lanterna update")}</small></p>
        <div id="mcp-presets"></div>
        <details class="task-new" id="mcp-new"><summary class="btn ghost small">${icon("plus")} ${t("Add a server")}</summary>
          <div class="task-form">
            <select class="field" id="mcp-kind"><option value="stdio">${t("A program on this computer")}</option><option value="http">${t("A web address")}</option></select>
            <input class="field" id="mcp-name" maxlength="40" placeholder="${esc(t("Name, for example: Memory"))}">
            <input class="field" id="mcp-where" maxlength="600" spellcheck="false" placeholder="${esc(t("Command, for example: npx -y @modelcontextprotocol/server-memory"))}">
            <input class="field" id="mcp-sname" maxlength="60" spellcheck="false" placeholder="${esc(t("Key variable (optional), for example: GITHUB_TOKEN"))}">
            <input class="field" id="mcp-secret" type="password" autocomplete="off" spellcheck="false" placeholder="${esc(t("Key or token (optional)"))}">
            <button class="btn primary small" id="mcp-add">${t("Add")}</button>
            <textarea class="field" id="mcp-json" rows="3" spellcheck="false" placeholder="${esc(t("Or paste the JSON from the server's page ({\"mcpServers\": …})"))}"></textarea>
            <button class="btn ghost small" id="mcp-add-json">${t("Add from JSON")}</button>
          </div></details>
      </div>
      </div>
      <div id="desk-set" hidden>
      <h4 style="margin-top:22px">${t("Always at hand")}</h4>
      <label class="check"><input type="checkbox" id="tray" ${S.settings.tray !== false ? "checked" : ""}>
        <span><b>${t("Keep Lanterna in the tray")}</b><small>${t("Closing the window keeps Lanterna running next to the clock: reminders and regular tasks still work, and the hotkey opens a quick question. Quit from the tray icon's menu.")}</small></span></label>
      <label class="check"><input type="checkbox" id="autostart">
        <span><b>${t("Start with Windows")}</b><small>${t("Lanterna starts hidden in the tray when you sign in to Windows.")}</small></span></label>
      <div class="row-field"><span>${t("Quick question hotkey")}</span><select class="field" id="hotkey"></select></div>
      <small class="muted" id="hotkey-warn" hidden style="display:block;margin-top:6px">${t("Another app already uses this hotkey. Pick another one.")}</small>
      <label class="check"><input type="checkbox" id="copied-text" ${S.settings.copied_text !== false ? "checked" : ""}>
        <span><b>${t("Offer help with text you just copied")}</b><small>${t("Copy some text, then press the hotkey: the quick window offers Translate, Explain and Fix mistakes. Lanterna looks at the clipboard only at that moment, and sends nothing until you press a button.")} ${t("A picture you copied or snipped (Win+Shift+S) works too: Explain, Translate or Ask about it.")}</small></span></label>
      </div>
      <h4 style="margin-top:22px">${t("Computer")}</h4>
      <label class="check" style="margin-top:0"><input type="checkbox" id="pc-access" ${S.settings.pc_access !== false ? "checked" : ""}>
        <span><b>${t("Let Lanterna help with this computer")}</b><small>${t("Your folders (Downloads, Desktop, Documents, Pictures, Videos, Music), programs and a few safe settings. Lanterna looks on its own; whether it asks before a change (moving, the Recycle Bin, installing, a setting) depends on the mode below. File names and the files it opens go to the model in use.")}</small></span></label>
      <label class="check"><input type="checkbox" id="tidy-weekly" ${S.settings.tidy_weekly ? "checked" : ""}>
        <span><b>${t("Weekly tidy-up of Downloads")}</b><small>${t("Once a week, if new files are lying loose in Downloads, Lanterna makes a chat with a card to sort them into folders. Nothing moves until you confirm.")}</small></span></label>
      <label class="check"><input type="checkbox" id="space-help" ${S.settings.space_help ? "checked" : ""}>
        <span><b>${t("Help free up disk space")}</b><small>${t("Lanterna can show what takes up space (big and old files, old installers, the Recycle Bin) and warns you when the disk is almost full. Removing goes only to the Recycle Bin.")}</small></span></label>
      <div class="mode-set"><b>${t("How much Lanterna asks first")}</b>${modeSeg("pc-mode", S.settings.pc_mode)}
        <small class="muted" id="pc-mode-note">${esc(t(PC_MODE_NOTE[S.settings.pc_mode] || PC_MODE_NOTE.semi))}</small>
        <small class="muted">${esc(t("Never, in any mode: passwords, card details, payments, new accounts."))}</small></div>
      <h4 style="margin-top:22px" id="code-set">${t("Code")}</h4>
      <p class="muted" style="margin:0 0 6px;font-size:13px">${esc(t("The «Code» button under the message box turns a chat into a coder: Lanterna reads, changes and runs the code of a project in the chat's folder, then checks its work with the tests or the build."))}</p>
      <div class="mode-set"><b>${t("How much the coder asks first")}</b>${modeSeg("code-mode", S.settings.code_mode)}
        <small class="muted" id="code-mode-note">${esc(t(CODE_MODE_NOTE[S.settings.code_mode] || CODE_MODE_NOTE.semi))}</small>
        <small class="muted">${esc(t("Always ask, in any mode: pushing, publishing or deploying code, deleting files, anything outside the project's folder."))}</small></div>
      <h4 style="margin-top:22px">${t("Chrome")}</h4>
      <div id="chrome-set"></div>
      <h4 style="margin-top:22px">${t("Shortcuts")}</h4>
      <p class="muted" style="margin:0 0 6px;font-size:13px">${t("A shortcut is a message you save once and call with / and its name in the message box. Lanterna can also write one from the steps you do in Chrome (the record button in its side panel).")}</p>
      <div id="shortcuts"></div>
      <button class="btn ghost small" id="sc-add" style="margin-top:8px">${icon("plus")} ${t("New shortcut")}</button>
      <h4 style="margin-top:22px">${t("Updates")}</h4>
      <label class="check" style="margin-top:0"><input type="checkbox" id="upd-check" ${S.settings.update_check !== false ? "checked" : ""}>
        <span><b>${t("Check for a new version when Lanterna starts")}</b><small>${t("A plain request to the project's release page, nothing about you.")}</small></span></label>
      <label class="check"><input type="checkbox" id="upd-tests" ${(S.settings.update_tests ?? S.beta) ? "checked" : ""}>
        <span><b>${t("Get test versions")}</b><small>${t("Test versions come before a release, to try new things early. They can have bugs. Your chats, settings and keys stay as they are.")}</small></span></label>
      <h4 style="margin-top:22px">${t("Account and sync")}</h4>
      <div id="sync"></div>
      <h4 style="margin-top:22px">${t("Connectors")}</h4>
      <p class="muted" style="margin:0 0 8px;font-size:13px">${t("Mail, Notion, Jira, Canva and dozens more: all in one place.")} <button class="link" id="set-conn">${t("Open Connectors")} →</button></p>
      <div id="connectors"></div>
      <h4 style="margin-top:22px">${t("Found a bug?")}</h4>
      <p class="muted" style="margin:0 0 8px;font-size:13px">${t("Tell what went wrong. You see the whole text first, and you send it yourself.")}</p>
      <button class="btn ghost small" id="set-bug">${t("Report a bug")}</button>
      <h4 style="margin-top:22px;display:flex;align-items:center">${t("Free models right now")}<button class="btn ghost small" id="refresh" style="margin-left:auto">${icon("refresh")} ${t("Search again")}</button></h4>
      <div class="models" id="models"></div>`;
    body.querySelectorAll("[data-l]").forEach(b => b.onclick = async () => { LANG = b.dataset.l; S = await api.save_settings({ lang: LANG }); v.querySelector("header h2").textContent = t("Settings"); paint(); });
    $("#save-name", body).onclick = async e => { S = await api.save_settings({ name: $("#set-name", body).value.trim() }); e.target.textContent = t("Saved"); };
    body.querySelectorAll(".row[data-p]").forEach(row => {
      const id = row.dataset.p;
      row.querySelectorAll("[data-act]").forEach(b => b.onclick = async () => {
        if (b.dataset.act === "rm") { if (confirm(t("Remove the key for {p}?", { p: pname(id) }))) { S = await api.delete_key(id); paint(); } return; }
        if (row.nextElementSibling && row.nextElementSibling.classList.contains("keyrow")) return;
        row.insertAdjacentHTML("afterend", keyRow(id));
        wireKeyRow(body, id, () => setTimeout(paint, 900));
      });
    });
    body.querySelectorAll("#seg-mode [data-mode]").forEach(b => b.onclick = async () => { S = await api.save_settings({ mode: b.dataset.mode }); paint(); });
    body.querySelectorAll("#seg-size [data-size]").forEach(b => b.onclick = () => {
      setTextScale(+b.dataset.size);
      body.querySelectorAll("#seg-size [data-size]").forEach(x => { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", String(x === b)); });
    });
    body.querySelectorAll("#seg-theme [data-th]").forEach(b => b.onclick = async () => {
      setTheme(b.dataset.th);                                       // at once; the window's own color follows next start
      body.querySelectorAll("#seg-theme [data-th]").forEach(x => { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", String(x === b)); });
      S = await api.save_settings({ theme });
    });
    const ac = $("#auto-cloud", body);
    if (ac) ac.onchange = async () => { S = await api.save_settings({ auto_cloud: ac.checked }); };
    const wp = $("#warn-private", body);
    if (wp) wp.onchange = async () => { S = await api.save_settings({ warn_private: wp.checked }); };
    const pa = $("#pc-access", body);
    pa.onchange = async () => { S = await api.save_settings({ pc_access: pa.checked }); };
    $("#code-mode", body).querySelectorAll("[data-m]").forEach(b => b.onclick = async () => {
      S = await api.save_settings({ code_mode: b.dataset.m });
      paintModeSeg($("#code-mode", body), S.settings.code_mode);
      $("#code-mode-note", body).textContent = t(CODE_MODE_NOTE[S.settings.code_mode]);
    });
    $("#pc-mode", body).querySelectorAll("[data-m]").forEach(b => b.onclick = async () => {
      S = await api.save_settings({ pc_mode: b.dataset.m });
      paintModeSeg($("#pc-mode", body), S.settings.pc_mode);
      $("#pc-mode-note", body).textContent = t(PC_MODE_NOTE[S.settings.pc_mode]);
      chromeSettings($("#chrome-set", body));
    });
    chromeSettings($("#chrome-set", body));
    paintShortcuts($("#shortcuts", body));
    $("#sc-add", body).onclick = () => shortcutDialog({}, () => paintShortcuts($("#shortcuts", body)));
    for (const [id, key] of [["#tidy-weekly", "tidy_weekly"], ["#space-help", "space_help"], ["#ai-titles", "ai_titles"], ["#follow-ups", "follow_ups"], ["#compact-chats", "compact_chats"], ["#ask-first", "ask_first"], ["#auto-memory", "auto_memory"]]) {
      const el = $(id, body);
      el.onchange = async () => { S = await api.save_settings({ [key]: el.checked }); };
    }
    $("#backup-all", body).onclick = async () => savedToast(await api.export_all());
    paintBackup($("#backup-set", body));
    const ins = $("#instructions", body), left = () => { $("#instr-left", body).textContent = `${ins.value.length} / 1500`; };
    ins.oninput = left; left();
    $("#instr-save", body).onclick = async () => { S = await api.save_settings({ instructions: ins.value }); ins.value = S.settings.instructions; left(); toast(t("Saved")); };
    paintHelpers($("#helpers", body));
    $("#hp-add", body).onclick = () => helperDialog(null, () => { paintHelpers($("#helpers", body)); paintRole(); });
    const rc = $("#remind-closed", body);
    if (rc) rc.onchange = async () => {                // the alarm for the next reminder is set or taken away at once
      S = await api.save_settings({ remind_closed: rc.checked });
      $("#remind-closed-note", body).textContent = t(remindNote(rc.checked));
    };
    const mo = $("#morning", body);
    mo.onchange = async () => { S = await api.save_settings({ morning: mo.checked }); $(".morning-set", body).hidden = !mo.checked; };
    $("#morning-at", body).onchange = async e => { S = await api.save_settings({ morning_at: e.target.value }); };
    $("#morning-city", body).onchange = async e => { S = await api.save_settings({ morning_city: e.target.value.trim() }); };
    const ag = $("#agent-on", body);
    ag.onchange = async () => { S = await api.save_settings({ agent_on: ag.checked }); $(".agent-set", body).hidden = !ag.checked; };
    [["#agent-checks", "agent_checks", v => +v], ["#agent-where", "agent_where", v => v], ["#agent-cap", "agent_cap", v => +v],
     ["#agent-qf", "agent_quiet_from", v => v], ["#agent-qt", "agent_quiet_to", v => v]].forEach(([sel, key, f]) => {
      $(sel, body).onchange = async e => { S = await api.save_settings({ [key]: f(e.target.value) }); e.target.value = S.settings[key]; };
    });
    $("#agent-notify", body).onchange = async e => { S = await api.save_settings({ agent_notify: e.target.checked }); };
    paintLess($("#agent-less", body));
    $("#agent-try", body).onclick = async e => {
      e.target.disabled = true;
      try {
        const said = await api.agent_try();
        toast(said ? t("Lanterna wrote to you: {text}", { text: said.slice(0, 160) }) : t("Nothing worth saying right now."), false, null, "spark");
        if (said) refreshThreads();
      } finally { e.target.disabled = false; }
    };
    $("#morning-show", body).onclick = async e => {
      e.target.disabled = true;
      try {
        const box = $("#morning-card", body);
        box.innerHTML = morningCard(await api.morning_card());
        box.hidden = !box.innerHTML;
        morningActs(box);
      } finally { e.target.disabled = false; }
    };
    paintVoice();
    paintMcp();
    $("#mcp-on", body).onchange = async e => {
      if (!e.target.checked) { await api.mcp_enable(false); return paintMcp(); }
      e.target.checked = false;
      mcpRisks(async () => { await api.mcp_enable(true); paintMcp(); });
    };
    $("#mcp-kind", body).onchange = e => {
      const web = e.target.value === "http";
      $("#mcp-where", body).placeholder = web ? "https:// …" : t("Command, for example: npx -y @modelcontextprotocol/server-memory");
      $("#mcp-sname", body).hidden = web;
    };
    const mcpErr = r => toast(t(r.error || "Couldn't do it: {error}", { error: "" }));
    $("#mcp-add", body).onclick = () => {
      const item = { name: $("#mcp-name", body).value.trim(), kind: $("#mcp-kind", body).value, where: $("#mcp-where", body).value.trim(),
        secret_name: $("#mcp-sname", body).value.trim(), secret: $("#mcp-secret", body).value };
      if (!item.where) return $("#mcp-where", body).focus();
      mcpConfirm([{ kind: item.kind, where: item.where }], async () => {
        const r = await api.mcp_add(item);
        if (!r.ok) return mcpErr(r);
        ["#mcp-name", "#mcp-where", "#mcp-sname", "#mcp-secret"].forEach(s => { $(s, body).value = ""; });
        $("#mcp-new", body).open = false; paintMcp();
      });
    };
    $("#mcp-add-json", body).onclick = () => {
      const text = $("#mcp-json", body).value.trim();
      if (!text) return $("#mcp-json", body).focus();
      let list = [];
      try {
        const d = JSON.parse(text), servers = d.mcpServers || d.servers || d;
        list = Object.values(servers).filter(s => s && typeof s === "object")
          .map(s => s.url || s.serverUrl ? { kind: "http", where: s.url || s.serverUrl } : { kind: "stdio", where: [s.command, ...(s.args || [])].join(" ") });
      } catch (e) { return toast(t("That isn't valid JSON.")); }
      if (!list.length) return toast(t("No servers found in that JSON."));
      mcpConfirm(list, async () => {
        const r = await api.mcp_import(text);
        if (!r.ok) return mcpErr(r);
        $("#mcp-json", body).value = ""; $("#mcp-new", body).open = false;
        toast(t("Added: {n}", { n: r.added })); paintMcp();
      });
    };
    body.querySelectorAll('input[name="voice"]').forEach(r => r.onchange = async () => { S = await api.save_settings({ voice: r.value }); paintVoice(); });
    body.querySelectorAll('input[name="tts"]').forEach(r => r.onchange = async () => { stopSpeaking(); S = await api.save_settings({ tts: r.value }); paintTts(); });
    $("#tts-auto", body).onchange = async e => { S = await api.save_settings({ tts_auto: e.target.checked }); };
    paintTts();
    $("#voice-model", body).onchange = async e => { S = await api.save_settings({ voice_model: e.target.value }); paintVoice(); };
    api.desktop_status().then(d => {             // Windows window app: tray, Start with Windows, hotkey
      const box = $("#desk-set", body);
      if (!box || !d.available) return;
      box.hidden = false;
      const tr = $("#tray", body), au = $("#autostart", body), hk = $("#hotkey", body), warn = $("#hotkey-warn", body);
      au.checked = d.autostart;
      hk.innerHTML = d.hotkeys.map(x => `<option value="${esc(x.id)}">${esc(x.id ? x.label : t("Off"))}</option>`).join("");
      hk.value = d.hotkey;
      warn.hidden = !d.hotkey || d.hotkey_ok;
      tr.onchange = async () => { S = await api.save_settings({ tray: tr.checked }); };
      const cp = $("#copied-text", body);
      cp.onchange = async () => { S = await api.save_settings({ copied_text: cp.checked }); };
      au.onchange = async () => { await api.save_settings({ autostart: au.checked }); au.checked = (await api.desktop_status()).autostart; };
      hk.onchange = async () => { S = await api.save_settings({ hotkey: hk.value }); const n = await api.desktop_status(); warn.hidden = !n.hotkey || n.hotkey_ok; };
    });
    const uc = $("#upd-check", body);
    uc.onchange = async () => { S = await api.save_settings({ update_check: uc.checked }); };
    const ut = $("#upd-tests", body);
    ut.onchange = async () => { S = await api.save_settings({ update_tests: ut.checked }); };
    $("#set-bug", body).onclick = () => openBugReport();
    $("#set-conn", body).onclick = () => { v.remove(); openConnectors(); };
    syncPanel($("#sync", body));
    limitsPanel($("#limits", body));
    $("#lim-refresh", body).onclick = () => limitsPanel($("#limits", body));
    workdirPanel($("#workdir", body));
    connectorsPanel($("#connectors", body));
    if ($("#local", body)) {
      paintPicks(); localPanel($("#local", body), () => { paintPicks(); loadModels(false); });
      hfPanel($("#hf", body), () => { paintPicks(); loadModels(false); });
    }
    $("#refresh", body).onclick = () => loadModels(true);
    loadModels(false);
    paintFacts(); paintRems(); paintTasks();
    $("#task-every", body).onchange = e => { $("#task-day", body).hidden = e.target.value !== "week"; };
    $("#task-add", body).onclick = async () => {
      const text = $("#task-text", body).value.trim();
      if (!text) return $("#task-text", body).focus();
      const r = await api.task_add({ text, every: $("#task-every", body).value, day: +$("#task-day", body).value,
        at: $("#task-at", body).value, only_if: $("#task-if", body).value.trim() });
      if (!r.ok) return toast(t("You already have 10 regular tasks. Delete one first."));
      $("#task-text", body).value = ""; $("#task-if", body).value = "";
      $(".task-new", body).open = false; paintTasks();
    };
    $("#fact-add", body).onclick = async () => { const i = $("#fact-new", body); if (i.value.trim()) { await api.add_fact(i.value.trim()); i.value = ""; paintFacts(); } };
    $("#fact-new", body).onkeydown = e => { if (e.key === "Enter") $("#fact-add", body).click(); };
    settingsTabs(v, body);
  };
  const paintPicks = async () => {
    const st = await api.local_status(), box = $("#picks", body);
    if (!box || !st.running || !st.models.length) { if (box) box.innerHTML = ""; return; }
    const sel = (role, list, none) => `<select class="field" data-role="${role}">
        <option value="">${t(none)}</option>${list.map(m => `<option value="${esc(m.name)}" ${st.picks[role] === m.name ? "selected" : ""}>${esc(modelLabel(m.name))}</option>`).join("")}</select>`;
    box.innerHTML = `<div class="picks">
      <label><small>${t("Chat model")}</small>${sel("chat", st.models, "Automatic")}</label>
      <label><small>${t("Photo model")}</small>${sel("vision", st.models.filter(m => m.vision), "Automatic")}</label></div>`;
    box.querySelectorAll("select").forEach(s => s.onchange = async () => { await api.set_local_model(s.dataset.role, s.value); loadModels(false); });
  };
  const paintFacts = async () => {
    const list = await api.facts(), box = $("#facts", body);
    box.innerHTML = list.length ? list.map(f => `<div class="row"><div class="grow">${esc(f.text)}${factMeta(f)}</div><button class="btn ghost small" data-f="${f.id}" title="${t("Remove")}">${icon("trash")}</button></div>`).join("")
      : `<p class="faint" style="margin:4px 0;font-size:13px">${t("Nothing yet. Say “remember that…” in a chat.")}</p>`;
    box.querySelectorAll("[data-f]").forEach(b => b.onclick = async () => { await api.delete_fact(+b.dataset.f); paintFacts(); });
    box.querySelectorAll("[data-chat]").forEach(a => a.onclick = () => {      // the chat it came from
      const id = +a.dataset.chat;
      v.querySelector("header button").click();
      setTimeout(() => openThread(id), 50);
    });
  };
  const paintMcp = async () => {
    const st = await api.mcp_status();
    if (!$("#mcp-on", body)) return;
    $("#mcp-on", body).checked = st.enabled;
    $("#mcp-body", body).hidden = !st.enabled;
    const box = $("#mcp-list", body);
    box.innerHTML = st.servers.length ? st.servers.map(s => {
      const state = !s.on ? t("Off") : s.state === "ready" ? t("{n} tools", { n: s.tools.length })
        : s.state === "error" ? t("Didn't start: {error}", { error: s.error }) : t("Starting…");
      const tools = s.on && s.tools.length ? `<details class="mcp-tools"><summary class="faint">${esc(t("Tools: tick the ones that may run without asking"))}</summary>
        ${s.home ? `<p class="mcp-home">${esc(t("Tools that change something in your home always ask first. Only the ones that just look can run without asking."))}</p>` : ""}
        ${s.tools.map(x => { const asks = s.home && !x.reads; return `<label class="check"${asks ? ` title="${esc(t("It changes something in your home: Lanterna asks every time."))}"` : ""}><input type="checkbox" data-allow="${esc(s.id)}" value="${esc(x.name)}" ${s.allow.includes(x.name) ? "checked" : ""} ${asks ? "disabled" : ""}>
          <span><b>${esc(x.name)}</b>${x.description ? `<small>${esc(x.description)}</small>` : ""}</span></label>`; }).join("")}</details>` : "";
      const pin = s.unpinned ? `<small class="plain mcp-warn">${esc(t("No version fixed: each start may run newer code that nobody checked. Add @version to the package to fix it."))}</small>`
        : s.preset && s.version ? `<small class="plain faint">${esc(t("Version {v}", { v: s.version }))}</small>` : "";
      const newer = s.newer ? `<button class="btn ghost small" data-newer="${esc(s.id)}">${esc(t("Update to {v}", { v: s.newer }))}</button>` : "";
      return `<div class="row mcp-row"><div class="grow"><b>${icon("puzzle")} ${esc(s.preset ? t(s.name) : s.name)}</b><small>${esc(s.where)}</small>
          <small class="plain ${s.state === "error" && s.on ? "sync-err" : "faint"}">${esc(state)}</small>${pin}${tools}</div>${newer}
        <button class="btn ghost small" data-restart="${esc(s.id)}" title="${esc(t("Restart"))}" ${s.on ? "" : "hidden"}>${icon("refresh")}</button>
        <button class="btn ghost small" data-on="${esc(s.id)}" data-v="${s.on ? 0 : 1}">${esc(s.on ? t("Pause") : t("Resume"))}</button>
        <button class="btn ghost small" data-del="${esc(s.id)}" title="${t("Remove")}">${icon("trash")}</button></div>`;
    }).join("") : `<p class="faint" style="margin:4px 0;font-size:13px">${t("No servers yet.")}</p>`;
    box.querySelectorAll("[data-del]").forEach(b => b.onclick = async () => { await api.mcp_remove(b.dataset.del); paintMcp(); });
    box.querySelectorAll("[data-newer]").forEach(b => b.onclick = async () => { b.disabled = true; await api.mcp_update_preset(b.dataset.newer); paintMcp(); });
    paintPresets();
    box.querySelectorAll("[data-on]").forEach(b => b.onclick = async () => { await api.mcp_update(b.dataset.on, { on: b.dataset.v === "1" }); paintMcp(); });
    box.querySelectorAll("[data-restart]").forEach(b => b.onclick = async () => { b.disabled = true; b.innerHTML = `<span class="spinner"></span>`; await api.mcp_restart(b.dataset.restart); paintMcp(); });
    box.querySelectorAll("[data-allow]").forEach(c => c.onchange = async () => {
      const sid = c.dataset.allow;
      const allow = [...box.querySelectorAll("[data-allow]")].filter(x => x.dataset.allow === sid && x.checked).map(x => x.value);
      await api.mcp_update(sid, { allow });
    });
    if (st.servers.some(s => s.on && s.state === "starting")) setTimeout(() => { if (box.isConnected) paintMcp(); }, 1000);
  };
  // ready-made servers: one button each; a folder one asks for the folder first, then shows the exact command
  const paintPresets = async () => {
    const pbox = $("#mcp-presets", body);
    if (!pbox || pbox.dataset.busy) return;
    const { presets } = await api.mcp_presets();
    pbox.innerHTML = presets.map(p => {
      const need = p.missing === "node-old" ? t("Needs {name} {v} or newer", { name: p.needs, v: p.node }) : t("Needs {name}", { name: p.needs });
      const btn = p.added ? `<span class="faint mcp-added">${icon("check")} ${t("Added")}</span>`
        : p.missing ? `<button class="btn ghost small" data-get="${esc(p.link)}" title="${esc(p.link)}">${esc(need)} ${icon("ext")}</button>`
        : `<button class="btn primary small" data-preset="${esc(p.id)}">${t(p.folder ? "Pick a folder and add" : "Add")}</button>`;
      return `<div class="row mcp-row mcp-preset"><div class="grow"><b>${icon({ files: "folder", git: "branch", browser: "globe", thinking: "bulb" }[p.id] || "puzzle")} ${esc(t(p.name))}</b><small class="plain">${esc(t(p.about))}</small>
        <small class="faint">${esc(t("Version {v}", { v: p.version }))}${p.missing ? "" : " · " + esc(t("Uses {name}", { name: p.needs }))}</small></div>${btn}</div>`;
    }).join("");
    pbox.querySelectorAll("[data-get]").forEach(b => b.onclick = () => api.open_url(b.dataset.get));
    pbox.querySelectorAll("[data-preset]").forEach(b => b.onclick = async () => {
      const p = presets.find(x => x.id === b.dataset.preset);
      let folder = "";
      if (p.folder) {
        const errs = { not_found: t("There is no such folder."), too_broad: t("Choose a smaller folder: not a whole disk, your whole home folder or a system folder.") };
        let r = await api.choose_folder("");
        if (r.error === "no_dialog") {                    // browser mode: type the path
          const typed = (prompt(t("Folder")) || "").trim();
          if (!typed) return;
          r = await api.check_folder(typed);
        }
        if (!r.ok) { if (r.error !== "cancelled") toast(errs[r.error] || r.error); return; }
        if (!r.path) return;
        folder = r.path;
      }
      mcpConfirm([{ kind: "stdio", where: p.command.replace("<folder>", folder) }], async () => {
        pbox.dataset.busy = "1"; b.disabled = true; b.innerHTML = `<span class="spinner"></span>`;
        const r = await api.mcp_add_preset(p.id, folder);
        delete pbox.dataset.busy;
        if (!r.ok) { toast(t(r.error)); return paintPresets(); }
        toast(t("Added. The first start can take a minute: it downloads the server."));
        paintMcp();
      });
    });
  };
  const paintVoice = async () => {
    const v = await api.voice_status();
    body.querySelectorAll('input[name="voice"]').forEach(r => { r.checked = r.value === v.engine; });
    $("#voice-local", body).hidden = v.engine !== "local";
    const labels = { base: "Quick ({mb} MB)", small: "Better ({mb} MB)", turbo: "Best, slow without a strong PC ({mb} MB)" };
    const sel = $("#voice-model", body);
    sel.innerHTML = v.models.map(m => `<option value="${m.id}">${esc(t(labels[m.id], { mb: m.mb }))}</option>`).join("");
    sel.value = v.model;
    const box = $("#voice-dl", body), L = v.local;
    if (v.engine !== "local") return;
    if (L.engine && L.model) box.innerHTML = `<p class="muted" style="margin:0">${icon("check")} ${esc(t("Ready. Everything is on this computer."))}</p>`;
    else if (L.phase === "downloading") {
      box.innerHTML = `<div class="status"><span class="spinner"></span>${esc(t("Downloading… {done} of {total} MB", { done: Math.round(L.done / 1e6), total: Math.round(L.total / 1e6) }))}</div>
        <button class="btn ghost small" id="voice-cancel" style="margin-top:6px">${t("Cancel")}</button>`;
      $("#voice-cancel", box).onclick = async () => { await api.voice_setup_cancel(); setTimeout(paintVoice, 400); };
      setTimeout(() => { if (box.isConnected) paintVoice(); }, 800);
    } else if (!L.platform_ok && !L.engine) box.innerHTML = `<p class="muted" style="margin:0">${esc(t("There is no ready speech engine for this system. Install whisper.cpp (the whisper-cli command) and Lanterna will use it."))}</p>`;
    else {
      const mb = (L.engine ? 0 : v.engine_mb) + (L.model ? 0 : v.models.find(m => m.id === v.model).mb);
      box.innerHTML = `${L.phase === "error" ? `<p class="muted" style="margin:0 0 6px">${esc(t("The download didn't work. Check the internet and try again."))}</p>` : ""}
        <button class="btn primary small" id="voice-get">${icon("save")} ${esc(t("Download ({mb} MB)", { mb }))}</button>`;
      $("#voice-get", box).onclick = async () => { await api.voice_setup(); paintVoice(); };
    }
  };
  const paintTtsMore = v => {                          // speed, and a voice for each language that has more than one
    const more = $("#tts-more", body);
    if (!more) return;
    if (v.engine === "off") { more.innerHTML = ""; return; }
    const sex = g => g === "female" ? " · " + t("female voice") : g === "male" ? " · " + t("male voice") : "";
    const one = (v.voices || []).length === 1 && v.voices[0].lang === LANG;
    more.innerHTML = (v.voices || []).map(x => `<div class="row-field"><span>${esc(one ? t("Voice") : t("Voice: {lang}", { lang: S.langs[x.lang] || x.lang }))}</span>
        <span class="tts-pick"><select class="field" data-vlang="${esc(x.lang)}" aria-label="${esc(t("Voice: {lang}", { lang: S.langs[x.lang] || x.lang }))}">${x.choices.map(c =>
          `<option value="${esc(c.id)}" ${c.id === x.chosen ? "selected" : ""}>${esc(c.name + sex(c.gender))}</option>`).join("")}</select>
        <button class="btn ghost small" data-try="${esc(x.lang)}">${icon("speak")} ${esc(t("Listen"))}</button></span></div>`).join("")
      + `<div class="row-field"><span>${esc(t("Speed"))}</span><select class="field" id="tts-rate">${[["slow", "Slower"], ["normal", "Normal"], ["fast", "Faster"]]
          .map(([k, n]) => `<option value="${k}" ${k === (v.rate || "normal") ? "selected" : ""}>${esc(t(n))}</option>`).join("")}</select></div>`
      + (v.engine === "piper" && v.piper.platform_ok ? `<details class="hf" id="tts-cat" ${voicesView.open ? "open" : ""}><summary>${icon("down", "i hf-caret")}<b>${t("More voices")}</b>
          <small>${t("Men's and women's voices in {n} languages. Listen to one first, then download it (20–140 MB). Everything stays on this computer.", { n: 8 })}</small></summary>
          <div class="hf-tools"><select class="field" id="tts-cat-lang" aria-label="${esc(t("Language"))}"></select></div>
          <div id="tts-cat-list"></div></details>` : "");
    more.querySelectorAll("select[data-vlang]").forEach(sel => sel.onchange = async () => {
      stopSpeaking();
      paintTtsMore(await api.tts_pick(sel.dataset.vlang, sel.value));
      const b = $(`button[data-try="${sel.dataset.vlang}"]`, more);
      if (b) speak(" ", b, sel.dataset.vlang);         // let the new voice say something at once
    });
    more.querySelectorAll("button[data-try]").forEach(b => b.onclick = () => speak(" ", b, b.dataset.try));
    $("#tts-rate", more).onchange = async e => {
      stopSpeaking();
      S = await api.save_settings({ tts_rate: e.target.value });
    };
    const cat = $("#tts-cat", more);
    if (cat) {
      cat.ontoggle = () => { voicesView.open = cat.open; if (cat.open) paintVoices(); };
      if (cat.open) paintVoices();
    }
  };
  // Settings → Reading aloud → More voices: every Piper voice Lanterna offers, a sample before the download
  const sexWord = g => g === "female" ? t("female voice") : g === "male" ? t("male voice") : "";
  const paintVoices = async c => {
    const box = $("#tts-cat-list", body), sel = $("#tts-cat-lang", body);
    if (!box || !sel) return;
    c = c || await api.tts_catalog();
    if (!box.isConnected) return;
    if (!c.langs.includes(voicesView.lang)) voicesView.lang = c.langs[0];
    if (!sel.options.length) {
      sel.innerHTML = c.langs.map(lg => `<option value="${lg}" ${lg === voicesView.lang ? "selected" : ""}>${esc(S.langs[lg] || { ru: "Русский" }[lg] || lg)} · ${c.voices.filter(x => x.lang === lg).length}</option>`).join("");
      sel.onchange = () => { voicesView.lang = sel.value; stopSpeaking(); paintVoices(); };
    }
    const P = c.piper, busy = P.phase === "downloading";
    box.innerHTML = c.voices.filter(x => x.lang === voicesView.lang).map(x => {
      const sub = [x.people.length ? t("Voices: {n}", { n: x.people.length }) : sexWord(x.gender),
        x.quality === "high" ? t("high quality") : "", t("{mb} MB", { mb: x.mb })].filter(Boolean).join(" · ");
      const act = busy && P.key === x.key
        ? `<span class="muted tts-dl"><span class="spinner"></span>${esc(t("{done} of {total} MB", { done: Math.round(P.done / 1e6), total: Math.round(P.total / 1e6) }))}</span>
           <button class="btn ghost small" data-cancel>${esc(t("Cancel"))}</button>`
        : x.installed ? `<span class="muted tts-dl">${icon("check")} ${esc(t("Downloaded"))}</span>
           <button class="btn ghost small" data-del="${esc(x.key)}" title="${esc(t("Delete"))}" aria-label="${esc(t("Delete") + ": " + x.name)}">${icon("trash")}</button>`
        : `<button class="btn small" data-get="${esc(x.key)}" ${busy ? "disabled" : ""}>${icon("save")} ${esc(t("Download"))}</button>`;
      return `<div class="row tts-voice"><div class="grow"><b>${esc(x.name)}</b><small>${esc(sub)}</small></div>
        <button class="btn ghost small" data-sample="${esc(x.key)}" title="${esc(t("Listen"))}" aria-label="${esc(t("Listen") + ": " + x.name)}">${icon("speak")}</button><span class="tts-act">${act}</span></div>`;
    }).join("");
    box.querySelectorAll("[data-sample]").forEach(b => b.onclick = () => playSample(b.dataset.sample, b));
    box.querySelectorAll("[data-get]").forEach(b => b.onclick = async () => {
      stopSpeaking(); voicesView.getting = b.dataset.get; paintVoices(await api.tts_get(b.dataset.get));
    });
    box.querySelectorAll("[data-del]").forEach(b => b.onclick = async () => { paintVoices(await api.tts_delete(b.dataset.del)); paintTts(); });
    const cancel = $("[data-cancel]", box);
    if (cancel) cancel.onclick = async () => { voicesView.getting = ""; await api.tts_setup_cancel(); setTimeout(() => paintVoices(), 400); };
    if (busy) { setTimeout(() => { if (box.isConnected) paintVoices(); }, 800); return; }
    const got = voicesView.getting;
    if (got) {                                         // the voice just downloaded becomes this language's voice
      voicesView.getting = "";
      const x = c.voices.find(y => y.key === got);
      if (x && x.installed) {
        await api.tts_pick(x.lang, x.people.length ? `${x.key}#${x.people[0].id}` : x.key);
        toast(t("{name} is ready. It reads this language now.", { name: x.people.length ? x.people[0].name : x.name }));
        paintTts();
      } else if (P.phase === "error") toast(t("The download didn't work. Check the internet and try again."));
    }
  };
  const paintTts = async () => {
    const v = await api.tts_status(), box = $("#tts-piper", body);
    if (!box) return;
    paintTtsMore(v);
    body.querySelectorAll('input[name="tts"]').forEach(r => { r.checked = r.value === v.engine; });
    box.hidden = v.engine !== "piper";
    if (v.engine === "system" && v.platform === "win32" && !(v.windows_langs || []).includes(LANG)) {
      box.hidden = false;                                 // say it now, not on the first 🔊
      box.innerHTML = `<p class="muted" style="margin:0">${esc(t("There is no Windows voice for this language. Add one in Windows Settings → Time & language → Speech, or choose Piper in Settings → Reading aloud."))}</p>`;
    }
    if (v.engine !== "piper") return;
    const P = v.piper;
    const try_ = (v.voices || []).some(x => x.lang === LANG) ? "" : `<button class="btn ghost small" id="tts-try">${icon("speak")} ${esc(t("Try it"))}</button>`;
    if (P.engine && P.voice) box.innerHTML = `<p class="muted" style="margin:0 0 6px">${icon("check")} ${esc(t("Ready. Everything is on this computer."))}</p>${try_}`;
    else if (P.phase === "downloading") {
      box.innerHTML = `<div class="status"><span class="spinner"></span>${esc(t("Downloading… {done} of {total} MB", { done: Math.round(P.done / 1e6), total: Math.round(P.total / 1e6) }))}</div>
        <button class="btn ghost small" id="tts-cancel" style="margin-top:6px">${t("Cancel")}</button>`;
      $("#tts-cancel", box).onclick = async () => { await api.tts_setup_cancel(); setTimeout(paintTts, 400); };
      setTimeout(() => { if (box.isConnected) paintTts(); }, 800);
      return;
    } else if (!P.platform_ok) box.innerHTML = `<p class="muted" style="margin:0">${esc(t("Piper has no ready download for this system."))}</p>`;
    else {
      const mb = (P.engine ? 0 : P.engine_mb) + (P.voice ? 0 : P.voice_mb);
      box.innerHTML = `${P.phase === "error" ? `<p class="muted" style="margin:0 0 6px">${esc(t("The download didn't work. Check the internet and try again."))}</p>` : ""}
        <button class="btn primary small" id="tts-get">${icon("save")} ${esc(t("Download ({mb} MB)", { mb }))}</button>`;
      $("#tts-get", box).onclick = async () => { await api.tts_setup(); paintTts(); };
    }
    const tb = $("#tts-try", box);
    if (tb) tb.onclick = () => speak(t("Hello! This is how Lanterna sounds."), tb);
  };
  const paintTasks = async () => {
    const list = await api.task_list(), box = $("#tasks", body);
    box.innerHTML = list.length ? list.map(x => `<div class="row"><div class="grow"><b>${esc(x.title || x.text)}</b>${x.title && x.title !== x.text ? `<small class="plain">${esc(x.text)}</small>` : ""}<small>${esc(x.when)}${x.only_if ? " · " + esc(x.only_if) : ""} · ${x.paused ? esc(t("paused")) : esc(t("next: {time}", { time: x.next_text }))}</small>${x.last_result ? `<small class="faint">${esc(x.last_text)}: ${esc(x.last_result.slice(0, 140))}</small>` : ""}</div>
      <button class="btn ghost small" data-run="${x.id}" title="${esc(t("Run now"))}">${icon("refresh")}</button>
      <button class="btn ghost small" data-pause="${x.id}" data-p="${x.paused ? 0 : 1}">${esc(x.paused ? t("Resume") : t("Pause"))}</button>
      <button class="btn ghost small" data-del="${x.id}" title="${t("Remove")}">${icon("trash")}</button></div>`).join("")
      : `<p class="faint" style="margin:4px 0;font-size:13px">${t("No regular tasks. Say “every morning at 8 tell me the weather” in a chat, or add one here.")}</p>`;
    box.querySelectorAll("[data-del]").forEach(b => b.onclick = async () => { await api.task_delete(+b.dataset.del); paintTasks(); });
    box.querySelectorAll("[data-pause]").forEach(b => b.onclick = async () => { await api.task_pause(+b.dataset.pause, b.dataset.p === "1"); paintTasks(); });
    box.querySelectorAll("[data-run]").forEach(b => b.onclick = async () => {
      b.disabled = true; b.innerHTML = `<span class="spinner"></span>`;
      const r = await api.task_run(+b.dataset.run);
      toast(r.ok ? r.text || t("Nothing to tell this time.") : t("The task didn't work this time. Check the internet and the model keys."), r.ok && !!r.text, null, r.ok ? "auto" : "warn");
      if (r.tid) refreshThreads();
      paintTasks();
    });
  };
  const paintRems = async () => {
    const list = await api.reminders(), box = $("#rems", body);
    const again = { day: "Every day", weekday: "On weekdays", week: "Every week", month: "Every month" };
    box.innerHTML = list.length ? list.map(r => `<div class="row"><div class="grow"><b>${esc(r.text)}</b><small>${esc(r.when)}${r.repeat && again[r.repeat] ? " · " + esc(t(again[r.repeat])) : ""}</small></div><button class="btn ghost small" data-r="${r.id}">${t("Cancel")}</button></div>`).join("")
      : `<p class="faint" style="margin:4px 0;font-size:13px">${t("No reminders. Say “remind me in 20 minutes…” in a chat.")}</p>`;
    box.querySelectorAll("[data-r]").forEach(b => b.onclick = async () => { await api.cancel_reminder(+b.dataset.r); paintRems(); });
  };
  const loadModels = async refresh => {
    const box = $("#models", body);
    box.innerHTML = `<div class="status"><span class="spinner"></span>${t("Searching for free models…")}</div>`;
    const r = await api.models(refresh);
    if (!r.ok) { box.innerHTML = `<div class="status err">${t("Add a key in Settings to start.")}</div>`; return; }
    const cls = { ok: "green", limited: "amber", untested: "" };
    box.innerHTML = r.models.slice(0, 12).map(m => `<div class="mrow"><div class="nm"><small>${esc(m.provider)}</small>${esc(m.model)}</div>
      <span class="faint lat">${m.latency ? t("{n} s", { n: m.latency.toLocaleString(LANG, { minimumFractionDigits: 1, maximumFractionDigits: 1 }) }) : ""}</span><span class="badge ${cls[m.status] || ""}">${t(m.status)}</span></div>`).join("");
    setModel(r.current);
  };
  paint();
}

// ---------------------------------------------------------------- MCP: the risk window and the "add this?" check
// ---------------------------------------------------------------- Connectors: Yours · Browse (a directory)
let connTab = "browse";
const CONN_POPULAR = ["mail", "gdrive-builtin", "notion", "github-builtin", "home-assistant", "canva", "atlassian", "linear", "asana",
  "dropbox", "zapier", "airtable", "miro", "clickup", "stripe", "supabase", "vercel"];

const LOGO_ALIAS = { gdrive: "gdrive-builtin", github: "github-builtin" };
function connLogo(name, id) {
  const lg = typeof LOGOS !== "undefined" && LOGOS[LOGO_ALIAS[id] || id];
  if (lg) {                                  // the service's own mark (Simple Icons) in its color, on a plain tile
    const [hex, d] = lg;
    const [r, g, b] = [0, 2, 4].map(i => parseInt(hex.slice(i, i + 2), 16));
    const dark = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 < 0.28;   // black marks: in the text color
    return `<span class="cn-logo img" aria-hidden="true">
      <svg viewBox="0 0 24 24" width="22" height="22"><path fill="${dark ? "var(--text)" : "#" + hex}" d="${d}"/></svg></span>`;
  }
  if (id === "calendar") return `<span class="cn-logo img mail" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none"
      stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><rect x="4" y="5.5" width="16" height="14.5" rx="2"/><path d="M4 10h16M8.5 3.5v4M15.5 3.5v4"/></svg></span>`;
  if (id === "phone_app") return `<span class="cn-logo img mail" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none"
      stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><rect x="6.5" y="2.5" width="11" height="19" rx="2"/><path d="M9.5 8.5h5M9.5 11.5h5M9.5 14.5h3"/></svg></span>`;
  if (id === "ntfy") return `<span class="cn-logo img mail" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none"
      stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><rect x="6.5" y="2.5" width="11" height="19" rx="2"/><path d="M10.5 18.5h3"/><path d="M12 7.5v4M12 14v.01"/></svg></span>`;
  if (id === "telegram") return `<span class="cn-logo img mail" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none"
      stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M21 4 3 11.2l6.3 2.3L19 7l-7.4 8.1 6.4 4.9z"/><path d="M9.3 13.5V19l2.9-3.1"/></svg></span>`;
  if (id === "mail") return `<span class="cn-logo img mail" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none"
      stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><rect x="3" y="5.5" width="18" height="13" rx="2.5"/><path d="m4 7.5 8 6 8-6"/></svg></span>`;
  const ch = ((name || "").match(/[\p{L}\p{N}]/u) || ["?"])[0].toUpperCase();
  let hue = 0;
  for (const c of name || "") hue = (hue * 31 + c.charCodeAt(0)) % 360;
  return `<span class="cn-logo" style="--h:${hue}" aria-hidden="true">${esc(ch)}</span>`;
}

function openConnectors(tab) {
  if (tab) connTab = tab;
  let C = null, query = "", cat = "", all = false, reg = { items: [], next: "", q: null, busy: false, ok: true }, timer = 0, alive = true;
  const v = dialog(t("Connectors"), `<section class="cn-body" id="cn-body"><p class="faint"><span class="spinner"></span></p></section>`,
    () => { alive = false; clearTimeout(timer); });
  v.querySelector(".dialog").classList.add("connectors");
  const head = v.querySelector("header"), body = $("#cn-body", v);
  head.querySelector("h2").insertAdjacentHTML("afterend", `<div class="seg cn-seg"><button data-ct="yours">${t("Yours")}</button><button data-ct="browse">${t("Browse")}</button></div>
    <label class="set-find cn-find">${icon("search")}<input id="cn-q" type="search" placeholder="${esc(t("Search"))}" aria-label="${esc(t("Search"))}"></label>
    <button class="btn ghost small cn-own" id="cn-own">${icon("plus")} ${t("Add your own")}</button>`);
  const q = $("#cn-q", head);
  head.querySelectorAll("[data-ct]").forEach(b => b.onclick = () => { connTab = b.dataset.ct; paint(); });
  $("#cn-own", head).onclick = () => { v.remove(); setTab = "pc"; openSettings(); setTimeout(() => { const d = $("#mcp-new"); if (d) { d.open = true; d.scrollIntoView({ block: "center" }); } }, 300); };
  q.oninput = () => {
    query = q.value.trim(); connTab = "browse";
    clearTimeout(q._t); q._t = setTimeout(() => { reg = { items: [], next: "", q: null, busy: false, ok: true }; paint(); if (query) more(); }, 300);
  };

  // the catalog comes in English: descriptions (and the names of the built-in ones) in the window's language
  const local = r => { (r.catalog || []).forEach(c => { if (c.builtin) c.name = t(c.name); if (c.about) c.about = t(c.about); }); return r; };
  let raw = "";                                         // the last answer as it came: a refresh draws again only if it changed
  const load = async () => { const r = await api.connectors(); raw = JSON.stringify(r); C = local(r); return C; };
  const keyOf = el => el && body.contains(el) ? spotOf(el, body) : null;   // the same card or button after a new drawing
  const mcpOn = fn => C.mcp.enabled ? fn() : mcpRisks(async () => { await api.mcp_enable(true); await load(); fn(); });
  const settingsAt = () => { v.remove(); setTab = "pc"; openSettings(); };

  const card = c => {
    const closed = c.auth === "closed", alt = closed && c.instead && C.catalog.find(x => x.id === c.instead);
    const right = closed ? `<span class="cn-badge">${t("Unavailable")}</span>`
      : c.added ? `<span class="cn-badge on">${t("Added")}</span>`     // a word: the tick after a name means "official"
      : `<button class="cn-add" data-add="${esc(c.id)}" title="${esc(t("Add"))}" aria-label="${esc(t("Add"))} ${esc(c.name)}">${icon("plus")}</button>`;
    return `<div class="cn-card${closed ? " closed" : ""}" data-c="${esc(c.id)}"${closed ? ' role="button" tabindex="0"' : ""}>${connLogo(c.name, c.id)}
      <div class="cn-txt"><b>${esc(c.name)}${c.official && !closed ? `&nbsp;<span class="cn-ok" title="${esc(t("Made by the service itself"))}">${icon("check")}</span>` : ""}</b>
        <small class="cn-about">${esc(alt ? t("Use {name} instead.", { name: alt.name }) : closed ? t(c.why) : c.about)}</small>
        <small class="faint">${esc(t("Made by {who}", { who: c.by }))}</small></div>${right}</div>`;
  };
  const regCard = (e, i) => `<div class="cn-card reg" data-r="${i}">${connLogo(e.name)}
      <div class="cn-txt"><b>${esc(e.name)}</b><small class="cn-about">${esc(e.about || "")}</small>
        <small class="faint">${esc(t("Made by {who}", { who: e.by }))}${e.through ? " · " + esc(t("through {host}", { host: e.through })) : ""}${e.kind === "stdio" ? " · " + esc(t("a program on this computer")) : ""}</small></div>
      ${e.added ? `<span class="cn-badge on">${t("Added")}</span>` : `<button class="cn-add" data-radd="${i}" title="${esc(t("Add"))}">${icon("plus")}</button>`}</div>`;

  const match = c => {
    if (!query) return true;
    const hay = [c.name, c.by, c.about, c.why || "", t(c.why || "")].join(" ").toLowerCase();
    return query.toLowerCase().split(/\s+/).every(w => hay.includes(w));
  };

  // the start page: the popular ones, then every category with its first few
  const inCat = k => { const l = C.catalog.filter(c => c.cat === k); return [...l.filter(c => c.auth !== "closed"), ...l.filter(c => c.auth === "closed")]; };
  const catSection = (k, n) => {
    const l = inCat(k);
    return l.length ? `<div class="cn-bar"><h3>${esc(t(n))} <span class="cn-count">${l.length}</span></h3>
        ${l.length > 6 ? `<button class="link cn-all" data-cat="${k}">${t("Show all")} →</button>` : ""}</div>
      <div class="cn-grid">${l.slice(0, 6).map(card).join("")}</div>` : "";
  };

  function paintBrowse() {
    const home = !query && !cat && !all;
    const ready = C.catalog.filter(c => (!cat || c.cat === cat) && match(c));
    const open = ready.filter(c => c.auth !== "closed"), closed = ready.filter(c => c.auth === "closed");
    const show = !home ? [...open, ...closed] : CONN_POPULAR.map(id => C.catalog.find(c => c.id === id)).filter(Boolean);
    const total = C.catalog.filter(c => c.auth !== "closed").length;
    body.innerHTML = `<div class="cn-bar"><h3>${esc(query ? t("Ready to connect") : cat ? t(C.categories[cat]) : all ? t("All connectors") : t("Popular connectors"))}
        <span class="cn-count">${query || cat ? show.length : total}</span></h3>
      <select class="field cn-cat" id="cn-cat"><option value="">${esc(t("All categories"))}</option>${Object.entries(C.categories).map(([k, n]) => `<option value="${k}" ${k === cat ? "selected" : ""}>${esc(t(n))}</option>`).join("")}</select>
      ${home ? `<button class="link cn-all" id="cn-all">${t("Show all")} →</button>`
        : all && !query && !cat ? `<button class="link cn-all" id="cn-back">← ${t("Popular connectors")}</button>` : ""}</div>
      ${show.length ? `<div class="cn-grid">${show.map(card).join("")}</div>` : `<p class="faint">${esc(t("No ready-made connector with these words."))}</p>`}
      ${home ? Object.entries(C.categories).map(([k, n]) => catSection(k, n)).join("")
        + `<p class="muted cn-more-hint">${esc(t("Didn't find it? Type its name in Search: Lanterna also looks in the public MCP catalog, which has thousands more servers made by other people."))}</p>` : ""}
      ${query ? `<div class="cn-bar"><h3>${esc(t("From the public MCP catalog"))}</h3></div>
        <p class="muted cn-warn">${esc(t("Made by other people and not checked by Lanterna. Add only what you trust: what a tool is asked goes to its maker."))}</p>
        <div class="cn-grid" id="cn-reg">${reg.items.map(regCard).join("")}</div>
        ${reg.busy ? `<p class="faint"><span class="spinner"></span>${t("Searching…")}</p>` : !reg.ok ? `<p class="faint">${esc(t("The public catalog didn't answer. Try again later."))}</p>`
          : reg.items.length === 0 && reg.q === query ? `<p class="faint">${esc(t("Nothing found there either."))} <button class="link" id="cn-ask">${esc(t("Ask Lanterna how to connect “{q}”", { q: query }))}</button></p>`
          : reg.next ? `<button class="btn ghost small" id="cn-more">${t("Show more")}</button>` : ""}` : ""}`;
    const sel = $("#cn-cat", body);
    sel.onchange = () => { cat = sel.value; paint(); };
    const allBtn = $("#cn-all", body);
    if (allBtn) allBtn.onclick = () => { all = true; paint(); };
    const back = $("#cn-back", body);
    const toTop = () => { v.querySelector(".dialog").scrollTop = 0; };    // the dialog scrolls, not the body
    if (back) back.onclick = () => { all = false; paint(); toTop(); };
    body.querySelectorAll("[data-cat]").forEach(b => b.onclick = () => { cat = b.dataset.cat; paint(); toTop(); });
    const mo = $("#cn-more", body);
    if (mo) mo.onclick = more;
    const ask = $("#cn-ask", body);
    if (ask) ask.onclick = () => { v.remove(); askLanterna(t("I want you to work with {q}. How can I connect it to you? If there is no connector, suggest another way.", { q: query })); };
    body.querySelectorAll("[data-add]").forEach(b => b.onclick = e => { e.stopPropagation(); add(C.catalog.find(c => c.id === b.dataset.add)); });
    body.querySelectorAll(".cn-card.closed").forEach(el => {
      el.onclick = () => whyClosed(C.catalog.find(c => c.id === el.dataset.c));
      el.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); el.onclick(); } };
    });
    body.querySelectorAll("[data-radd]").forEach(b => b.onclick = e => { e.stopPropagation(); addEntry(reg.items[+b.dataset.radd]); });
  }

  async function more() {
    if (reg.busy) return;
    const asked = query;
    reg.busy = true; paint();
    const r = await api.connectors_search(asked, reg.q === asked ? reg.next : "");
    if (!alive || asked !== query) { reg.busy = false; return; }
    reg = { items: reg.q === asked ? [...reg.items, ...r.registry] : r.registry, next: r.next, q: asked, busy: false, ok: r.ok };
    paint();
  }

  function row(id, name, sub, buttons, extra = "", logoId = "") {
    return `<div class="cn-row" data-s="${esc(id)}">${connLogo(name, logoId || id)}<div class="cn-txt"><b>${esc(name)}</b><small>${sub}</small>${extra}</div>
      <div class="cn-btns">${buttons}</div></div>`;
  }

  function paintYours() {
    const m = C.mail, k = C.calendar || {}, d = C.drive, g = C.github, servers = C.mcp.servers, ph = C.phone || {}, nt = C.ntfy || {}, pa = C.phone_app || {};
    const label = s => s.state === "ready" ? esc(t("Ready · {n} tools", { n: s.tools.length }))
      : s.signing ? `<span class="spinner"></span>${esc(t("Waiting for you to sign in in the browser…"))}`
      : s.sign_error ? `<span class="sync-err">${esc(t("Sign-in failed: {error}", { error: s.sign_error }))}</span>`
      : s.state === "signin" ? esc(t("Sign in to use it"))
      : s.state === "starting" ? `<span class="spinner"></span>${esc(t("Connecting…"))}`
      : s.state === "error" ? `<span class="sync-err">${esc(t("Didn't start: {error}", { error: s.error }))}</span>`
      : !C.mcp.enabled ? esc(t("Off: MCP servers are turned off")) : esc(t("Off"));
    const sBtns = s => (s.signing ? `<button class="btn ghost small" data-x="cancel">${t("Cancel")}</button>${s.sign_url ? `<button class="btn ghost small" data-x="again">${t("Open again")} ${icon("ext")}</button>` : ""}`
        : s.auth === "oauth" && (s.state === "signin" || s.sign_error) ? `<button class="btn primary small" data-x="signin">${t("Sign in")}</button>` : "")
      + `<label class="cn-switch" title="${esc(t(s.on ? "On" : "Off"))}"><input type="checkbox" data-x="on" ${s.on ? "checked" : ""}><i></i></label>`
      + `<details class="cn-menu"><summary class="btn ghost small" aria-label="${esc(t("More"))}">⋯</summary><div>
          ${s.auth === "oauth" && s.state === "ready" ? `<button data-x="signout">${t("Sign out")}</button>` : ""}
          <button data-x="tools">${t("Tools")}</button><button data-x="rm" class="danger">${t("Remove")}</button></div></details>`;
    body.innerHTML = `
      ${!C.mcp.enabled && servers.length ? `<div class="cn-note">${esc(t("MCP servers are turned off, so these connectors don't work now."))} <button class="btn primary small" id="cn-on">${t("Turn on")}</button></div>` : ""}
      <div class="cn-bar"><h3>${t("Built into Lanterna")}</h3></div>
      ${row("mail", t("Mail"), m.connected ? esc(m.address) : esc(t("Not connected")), m.connected ? `<button class="btn ghost small" data-b="mail-off">${t("Disconnect")}</button>` : `<button class="btn primary small" data-b="mail">${t("Connect")}</button>`)}
      ${row("calendar", t("Calendar"), k.connected ? esc(t("Read only · {host}", { host: k.host })) : esc(t("Not connected")), k.connected ? `<button class="btn ghost small" data-b="cal-off">${t("Disconnect")}</button>` : `<button class="btn primary small" data-b="cal">${t("Connect")}</button>`)}
      ${row("telegram", "Telegram", ph.paired ? esc(t("Your phone · {who}", { who: ph.who || "@" + ph.bot })) : ph.on ? esc(t("Waiting for your phone")) : esc(t("Not connected")),
        `<button class="btn ${ph.on ? "ghost" : "primary"} small" data-b="phone">${t(ph.on ? "Settings" : "Connect")}</button>`)}
      ${row("phone_app", t("Lanterna app on the phone"), pa.on ? esc(t("On · phones: {n}", { n: (pa.devices || []).length })) : esc(t("Not connected")),
        `<button class="btn ${pa.on ? "ghost" : "primary"} small" data-b="phone_app">${t(pa.on ? "Settings" : "Connect")}</button>`)}
      ${row("ntfy", t("Notices on the phone (ntfy)"), nt.on ? esc(t("On · {server}", { server: nt.server.replace("https://", "") })) : esc(t("Not connected")),
        `<button class="btn ${nt.on ? "ghost" : "primary"} small" data-b="ntfy">${t(nt.on ? "Settings" : "Connect")}</button>`)}
      ${row("gdrive", "Google Drive", d.phase === "ready" ? esc(d.account || t("Connected")) : esc(t("Not connected")), `<button class="btn ghost small" data-b="set">${t(d.phase === "ready" ? "Settings" : "Connect")}</button>`)}
      ${row("github", "GitHub", g.phase === "ready" ? esc(g.login || t("Connected")) : esc(t("Not connected")), `<button class="btn ghost small" data-b="set">${t(g.phase === "ready" ? "Settings" : "Connect")}</button>`)}
      <div class="cn-bar"><h3>${t("Added by you")} <span class="cn-count">${servers.length}</span></h3></div>
      ${servers.length ? servers.map(s => row(s.id, s.name, label(s), sBtns(s), "", s.catalog)).join("")
        : `<p class="faint">${esc(t("Nothing here yet. Find a connector in Browse and press +."))} <button class="link" id="cn-go">${t("Browse")} →</button></p>`}`;
    const on = $("#cn-on", body);
    if (on) on.onclick = () => mcpRisks(async () => { await api.mcp_enable(true); refresh(); });
    const go = $("#cn-go", body);
    if (go) go.onclick = () => { connTab = "browse"; paint(); };
    body.querySelectorAll("[data-b]").forEach(b => b.onclick = async () => {
      if (b.dataset.b === "mail") return openMail(refresh);
      if (b.dataset.b === "cal") return openCalendar(refresh);
      if (b.dataset.b === "phone") return openPhone(refresh);
      if (b.dataset.b === "ntfy") return openNtfy(refresh);
      if (b.dataset.b === "phone_app") return openPhoneApp(refresh);
      if (b.dataset.b === "cal-off") { if (confirm(t("Disconnect the calendar? Its link is removed from this computer."))) { await api.calendar_disconnect(); refresh(); } return; }
      if (b.dataset.b === "mail-off") { if (confirm(t("Disconnect mail? The app password is removed from this computer."))) { await api.mail_disconnect(); refresh(); } return; }
      settingsAt();
    });
    body.querySelectorAll(".cn-row[data-s] [data-x]").forEach(b => {
      const sid = b.closest("[data-s]").dataset.s, s = servers.find(x => x.id === sid);
      const act = b.dataset.x;
      const run = async () => {
        if (act === "signin") await api.mcp_sign_in(sid);
        else if (act === "cancel") await api.mcp_sign_cancel(sid);
        else if (act === "again") api.open_url(s.sign_url);
        else if (act === "signout") await api.mcp_sign_out(sid);
        else if (act === "tools") return settingsAt();
        else if (act === "rm") { if (!confirm(t("Remove {name}? Its sign-in is removed from this computer too.", { name: s.name }))) return; await api.mcp_remove(sid); }
        refresh();
      };
      if (act === "on") b.onchange = async () => { await api.mcp_update(sid, { on: b.checked }); refresh(); };
      else b.onclick = run;
    });
  }

  function paint() {
    if (!alive || !C) return;
    const f = document.activeElement, at = keyOf(f);     // the keyboard stays where it was
    head.querySelectorAll("[data-ct]").forEach(b => b.classList.toggle("on", b.dataset.ct === connTab));
    if (connTab === "yours") paintYours(); else paintBrowse();
    if (at && !body.contains(f)) {                       // gone from this tab (an added service is in Yours): the tab itself
      const g = spotAgain(at, body) || head.querySelector(`[data-ct="${connTab}"]`);
      if (g) g.focus();
    }
    later();
  }
  function later() {
    clearTimeout(timer);
    const busy = C.mcp.servers.some(s => s.signing || s.state === "starting");
    timer = setTimeout(refresh, busy ? 1200 : 4000);
  }
  async function refresh() {                             // an answer that didn't come keeps the page and tries again
    if (!alive) return;
    const was = raw;
    try { await load(); } catch (e) { return later(); }
    if (raw !== was) paint(); else later();
  }

  function add(c) {
    if (!c) return;
    if (c.builtin === "mail") return openMail(refresh);
    if (c.builtin === "calendar") return openCalendar(() => { connTab = "yours"; refresh(); });
    if (c.builtin) return settingsAt();
    if (c.auth === "home") return mcpOn(() => homeDialog(c));
    mcpOn(async () => {
      const r = await api.connector_add(c.id);
      if (!r.ok) return toast(t(r.error === "off" ? "MCP servers are off." : r.error));
      C = local(r);
      if (c.auth === "oauth") toast(t("A sign-in page for {name} opened in your browser. Sign in there and come back.", { name: c.name }));
      connTab = "yours"; paint();
    });
  }

  // Home Assistant: its address at home and a token made in it; Lanterna checks both before adding it
  function homeDialog(c) {
    const d = dialog(t("Connect Home Assistant"), `<section class="mcp-risk">
      <ol class="keysteps">
        <li>${esc(t("In Home Assistant: Settings → Devices & services → Add integration → «Model Context Protocol Server»."))}</li>
        <li>${esc(t("Settings → Voice assistants → Expose: tick the devices Lanterna may see and control."))}</li>
        <li>${esc(t("Your profile → Security → Long-lived access tokens → Create token. Copy it here."))}</li></ol>
      <label class="cn-field"><b>${esc(t("Address of Home Assistant"))}</b><input class="field" id="ha-a" type="text" value="http://homeassistant.local:8123" autocomplete="off" spellcheck="false"></label>
      <label class="cn-field"><b>${esc(t("Token"))}</b><input class="field" id="ha-t" type="password" autocomplete="off" spellcheck="false"></label>
      <p class="muted">${esc(t("The token is kept in the system's secure store. Lanterna asks before every change in your home."))}</p>
      <p class="sync-err" id="ha-err" role="alert"></p>
      <div class="dlg-btns"><button class="btn ghost small" id="ha-no">${t("Cancel")}</button><button class="btn primary small" id="ha-ok">${t("Connect")}</button></div></section>`);
    const addr = $("#ha-a", d), tok = $("#ha-t", d), err = $("#ha-err", d);
    const errs = { address: "Type the address of your Home Assistant, like http://homeassistant.local:8123 or http://192.168.1.20:8123. Plain http works only inside your home network.",
      token: "Home Assistant didn't accept the token. Make a new long-lived access token and paste all of it.",
      mcp_off: "Home Assistant answers, but its MCP server is off. Add the «Model Context Protocol Server» integration (step 1) and try again.",
      down: "Home Assistant didn't answer at this address. Check that this computer is on the same network and the address is right." };
    const ok = $("#ha-ok", d);
    const fail = (text, field) => {                      // the field it is about gets the red edge and is read with it
      err.textContent = text;
      if (!field) return;
      field.setAttribute("aria-invalid", "true"); field.setAttribute("aria-describedby", "ha-err"); field.focus();
    };
    const fresh = f => { f.removeAttribute("aria-invalid"); f.removeAttribute("aria-describedby"); };
    const go = async () => {
      if (ok.disabled) return;
      [addr, tok].forEach(fresh);
      if (!addr.value.trim()) return fail(t(errs.address), addr);
      if (!tok.value.trim()) return fail(t("Paste the long-lived access token you made in Home Assistant (step 3)."), tok);
      ok.disabled = true; err.textContent = "";
      const r = await api.connector_add_home(addr.value.trim(), tok.value);
      ok.disabled = false;
      if (!r.ok) return fail(t(errs[r.error] || (r.error === "off" ? "MCP servers are off." : r.message || r.error)),
        r.error === "address" || r.error === "down" ? addr : r.error === "token" ? tok : null);
      d.remove(); C = local(r); toast(t("Added {name}.", { name: c.name })); connTab = "yours"; paint();
    };
    $("#ha-no", d).onclick = () => d.close();
    ok.onclick = go;
    [addr, tok].forEach(f => {
      f.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); go(); } };
      f.oninput = () => fresh(f);                        // typing in it takes the red edge away
    });
    tok.focus();
  }

  function whyClosed(c) {
    if (!c) return;
    const alt = c.instead && C.catalog.find(x => x.id === c.instead);
    const d = dialog(c.name, `<section class="mcp-risk"><p>${esc(t(c.why))}</p>
      <div class="dlg-btns"><button class="btn ghost small" id="w-ask">${esc(t("Ask Lanterna for another way"))}</button>
      ${alt ? `<button class="btn primary small" id="w-alt">${esc(t("Use {name}", { name: alt.name }))}</button>` : ""}</div></section>`);
    $("#w-ask", d).onclick = () => { d.remove(); v.remove(); askLanterna(t("I want you to work with {q}. How can I connect it to you? If there is no connector, suggest another way.", { q: c.name })); };
    if (alt) $("#w-alt", d).onclick = () => { d.remove(); add(alt); };
  }

  function addEntry(e, values = {}) {
    if (!e) return;
    const go = async vals => {
      const r = await api.connector_add_entry(e, vals);
      if (r.ok) { C = local(r); toast(t("Added {name}.", { name: e.name })); connTab = "yours"; return paint(); }
      if (r.error === "token") return askValues(e, [{ name: "token", secret: true, about: t("This server wants a key or token. Make one on its website and paste it here.") }], go);
      if (r.error === "values") return askValues(e, (e.env || []).filter(x => r.missing.includes(x.name)), go);
      toast(t(r.error === "off" ? "MCP servers are off." : r.error));
    };
    mcpOn(() => mcpConfirm([{ kind: e.kind, where: e.kind === "http" ? e.url : (e.command || []).join(" ") }],
      () => (e.env || []).length ? askValues(e, e.env, go) : go(values)));
  }

  function askValues(e, fields, done) {
    const d = dialog(e.name, `<section class="mcp-risk">${fields.map((f, i) => `<label class="cn-field"><b>${esc(f.name === "token" ? t("Key or token") : f.name)}</b>
        ${f.about ? `<small class="muted">${esc(f.about)}</small>` : ""}<input class="field" data-i="${i}" type="${f.secret ? "password" : "text"}" autocomplete="off" spellcheck="false"></label>`).join("")}
      <p class="muted">${esc(t("Kept in the system's secure store, not in files."))}</p>
      <div class="dlg-btns"><button class="btn ghost small" id="av-no">${t("Cancel")}</button><button class="btn primary small" id="av-ok">${t("Add")}</button></div></section>`);
    $("#av-no", d).onclick = () => d.remove();
    $("#av-ok", d).onclick = () => {
      const vals = {};
      d.querySelectorAll("[data-i]").forEach(x => { vals[fields[+x.dataset.i].name] = x.value.trim(); });
      if (Object.values(vals).some(x => !x)) return d.querySelector("[data-i]").focus();
      d.remove(); done(vals);
    };
    const first = d.querySelector("[data-i]");
    if (first) first.focus();
  }

  load().then(paint);
  setTimeout(() => q.focus(), 50);
}

function openMail(after) {
  api.mail_status().then(st => {
    const ps = st.presets;
    const v = dialog(t("Connect mail"), `<section class="mcp-risk mail-set">
      <p class="muted">${esc(t("Lanterna connects to your mailbox with an app password: a separate password your mail service makes just for Lanterna. You can revoke it there any time. It is kept only in the system's secure store."))}</p>
      <label class="cn-field"><b>${t("Mail service")}</b><select class="field" id="ml-p">${ps.map(p => `<option value="${p.id}">${esc(t(p.name))}</option>`).join("")}</select></label>
      <label class="cn-field"><b>${t("Email address")}</b><input class="field" id="ml-a" type="email" autocomplete="email" spellcheck="false" placeholder="you@example.com"></label>
      <label class="cn-field"><b>${t("App password")}</b><input class="field" id="ml-w" type="password" autocomplete="off" spellcheck="false"></label>
      <p class="ml-how" id="ml-how"></p>
      <details id="ml-adv"><summary class="faint">${t("Servers")}</summary><div class="ml-srv">
        <input class="field" id="ml-ih" placeholder="IMAP: imap.example.com"><input class="field" id="ml-ip" inputmode="numeric" value="993">
        <input class="field" id="ml-sh" placeholder="SMTP: smtp.example.com"><input class="field" id="ml-sp" inputmode="numeric" value="465"></div></details>
      <p class="muted">${esc(t("Lanterna reads without marking letters as read. Sorting, drafts and sending happen only after you confirm a card."))}</p>
      <p class="sync-err" id="ml-err"></p>
      <div class="dlg-btns"><button class="btn ghost small" id="ml-no">${t("Cancel")}</button><button class="btn primary small" id="ml-ok">${t("Connect")}</button></div></section>`);
    const sel = $("#ml-p", v), addr = $("#ml-a", v), how = $("#ml-how", v), adv = $("#ml-adv", v);
    const showHow = () => {
      const p = ps.find(x => x.id === sel.value);
      how.innerHTML = `${esc(t(p.how))}${p.help ? ` <a class="link" data-href="${esc(p.help)}">${t("Open")} ${icon("ext")}</a>` : ""}`;
      adv.open = p.id === "other";
      if (p.id !== "other") { $("#ml-ih", v).value = p.imap; $("#ml-sh", v).value = p.smtp; }
    };
    const guess = { "gmail.com": "gmail", "googlemail.com": "gmail", "ukr.net": "ukrnet", "icloud.com": "icloud", "me.com": "icloud", "yahoo.com": "yahoo", "zoho.com": "zoho" };
    addr.oninput = () => { const dom = (addr.value.split("@")[1] || "").toLowerCase(); if (guess[dom] && sel.value !== guess[dom]) { sel.value = guess[dom]; showHow(); } };
    sel.onchange = showHow; showHow();
    $("#ml-no", v).onclick = () => v.remove();
    const errs = { auth: "The mail service didn't accept the address or the app password. Check that it is an app password, not your usual one.",
      network: "Couldn't reach the mail server. Check the server name and your internet.", address: "Check the email address.",
      password: "Paste the app password.", server: "Check the server names.", vault: "The system's secure store isn't available." };
    $("#ml-ok", v).onclick = async e => {
      const b = e.target; b.disabled = true; $("#ml-err", v).textContent = "";
      const r = await api.mail_connect({ preset: sel.value, address: addr.value.trim(), password: $("#ml-w", v).value,
        imap: $("#ml-ih", v).value.trim(), imap_port: $("#ml-ip", v).value.trim(), smtp: $("#ml-sh", v).value.trim(), smtp_port: $("#ml-sp", v).value.trim() });
      b.disabled = false;
      if (!r.ok) { $("#ml-err", v).textContent = t(errs[r.error] || "Couldn't do it: {error}", { error: r.message || r.error }); return; }
      v.remove(); toast(t("Mail connected: {a}", { a: r.address })); after && after();
    };
    addr.focus();
  });
}

// Calendar: its private iCal link (read only). How to find it differs by service, so the steps follow the choice.
const CAL_HOW = {
  google: ["Google Calendar on a computer: Settings (the gear) → on the left, under «Settings for my calendars», pick the calendar → «Integrate calendar» → copy «Secret address in iCal format».", "https://calendar.google.com/calendar/r/settings"],
  icloud: ["iCloud Calendar: next to the calendar press the share icon → turn on «Public Calendar» → copy the link. Note: anyone with this link can see that calendar.", "https://www.icloud.com/calendar/"],
  outlook: ["Outlook on the web: Settings → Calendar → Shared calendars → «Publish a calendar» → pick the calendar and «Can view all details» → Publish → copy the ICS link.", "https://outlook.live.com/calendar/0/options/calendar/SharedCalendars"],
  other: ["In your calendar's settings, look for «iCal», «ICS» or «subscribe» and copy that link. It starts with https:// or webcal://.", ""],
};
function openCalendar(after) {
  const v = dialog(t("Connect calendar"), `<section class="mcp-risk mail-set">
    <p class="muted">${esc(t("Lanterna sees your events through the calendar's private iCal link: today's ones on the morning card, and the rest when you ask. Read only: nothing in the calendar is changed. The link is kept only in the system's secure store."))}</p>
    <label class="cn-field"><b>${t("Calendar")}</b><select class="field" id="cl-p">
      <option value="google">Google Calendar</option><option value="icloud">iCloud</option><option value="outlook">Outlook</option><option value="other">${esc(t("Other"))}</option></select></label>
    <p class="ml-how" id="cl-how"></p>
    <label class="cn-field"><b>${t("Calendar link (iCal)")}</b><input class="field" id="cl-u" type="password" autocomplete="off" spellcheck="false" placeholder="https:// … basic.ics"></label>
    <p class="muted">${esc(t("Treat this link like a password: anyone who has it can see the calendar. If it gets out, make a new one in the calendar's settings (Google: «Reset»)."))}</p>
    <p class="sync-err" id="cl-err" role="alert"></p>
    <div class="dlg-btns"><button class="btn ghost small" id="cl-no">${t("Cancel")}</button><button class="btn primary small" id="cl-ok">${t("Connect")}</button></div></section>`);
  const sel = $("#cl-p", v), how = $("#cl-how", v), url = $("#cl-u", v), err = $("#cl-err", v);
  const showHow = () => {
    const [text, link] = CAL_HOW[sel.value];
    how.innerHTML = `${esc(t(text))}${link ? ` <a class="link" data-href="${esc(link)}">${t("Open")} ${icon("ext")}</a>` : ""}`;
  };
  sel.onchange = showHow; showHow();
  const errs = { link: "This doesn't look like a working calendar link. Copy the whole secret (private) iCal address: it starts with https:// or webcal://.",
    network: "Couldn't reach the calendar. Check your internet and try again.", format: "This link doesn't give a calendar file. Copy the iCal (ICS) address, not the page address.",
    vault: "The system's secure store isn't available." };
  const ok = $("#cl-ok", v);
  const go = async () => {
    if (ok.disabled) return;
    if (!url.value.trim()) { err.textContent = t(errs.link); return url.focus(); }
    ok.disabled = true; err.textContent = "";
    const r = await api.calendar_connect(url.value.trim());
    ok.disabled = false;
    if (!r.ok) { err.textContent = t(errs[r.error] || "Couldn't do it: {error}", { error: r.message || r.error }); return url.focus(); }
    v.remove(); toast(t("Calendar connected: {n} events.", { n: r.events })); after && after();
  };
  $("#cl-no", v).onclick = () => v.remove();
  ok.onclick = go;
  url.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); go(); } };
  url.focus();
}

// The phone through the user's own Telegram bot (phone.py): make a bot, pair the phone, then a log and the switch.
const PHONE_LOG = { bot: "Bot connected", paired: "Phone paired", unpaired: "Phone disconnected", removed: "Bot removed",
  message: "From the phone", card: "Card sent to the phone", confirmed: "Confirmed on the phone", cancelled: "Cancelled on the phone",
  ntfy: "ntfy notices on", ntfy_off: "ntfy notices off", app_on: "Phone app on", app_off: "Phone app off",
  app_paired: "Phone app paired", app_removed: "Phone removed from the app" };
function openPhone(after) {
  let alive = true, timer = 0;
  const v = dialog(t("Lanterna on your phone"), `<section class="mcp-risk mail-set" id="ph-body"><p class="faint"><span class="spinner"></span></p></section>`,
    () => { alive = false; clearTimeout(timer); after && after(); });
  const body = $("#ph-body", v);
  const when = s => new Date(s * 1000).toLocaleString(S.settings.lang, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  const paint = st => {
    if (!alive) return;
    const warn = st.full_mode ? `<p class="sync-err">${esc(t("The Automatic mode is on (Settings → Computer or Code): it shows no cards, so whoever writes from your Telegram can do anything Lanterna can on this computer."))}</p>` : "";
    if (!st.on) {
      body.innerHTML = `<p class="muted">${esc(t("Write to Lanterna from your phone through your own Telegram bot: the answers come back there, and cards come as Confirm and Cancel buttons. It works while this computer is on and Lanterna is running. The text goes through Telegram's servers."))}</p>
        <ol class="ph-steps"><li>${esc(t("In Telegram, open @BotFather and send /newbot. Give it any name; it answers with a token."))} <a class="link" data-href="https://t.me/BotFather">${t("Open")} ${icon("ext")}</a></li>
        <li>${esc(t("Paste the token here. It is kept only in the system's secure store."))}</li></ol>
        <label class="cn-field"><b>${t("Bot token")}</b><input class="field" id="ph-t" type="password" autocomplete="off" spellcheck="false" placeholder="123456789:AA…"></label>
        <p class="sync-err" id="ph-err" role="alert"></p>
        <div class="dlg-btns"><button class="btn primary small" id="ph-ok">${t("Connect")}</button></div>`;
      const tok = $("#ph-t", body), err = $("#ph-err", body), ok = $("#ph-ok", body);
      const errs = { token: "Telegram doesn't know this token. Copy the whole token from @BotFather.", network: "Telegram can't be reached now. Check the internet and try again.",
        conflict: "Another program is using this bot. Make a new bot for Lanterna.", vault: "The system's secure store isn't available." };
      const go = async () => {
        if (ok.disabled) return;
        ok.disabled = true; err.textContent = "";
        const r = await api.phone_connect(tok.value.trim());
        ok.disabled = false;
        if (!r.ok) { err.textContent = t(errs[r.error] || "Couldn't do it: {error}", { error: r.message || r.error }); return tok.focus(); }
        paint(r);
      };
      ok.onclick = go;
      tok.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); go(); } };
      tok.focus();
      return;
    }
    const log = (st.log || []).map(x => `<li><span class="faint">${esc(when(x.at))}</span> ${esc(t(PHONE_LOG[x.kind] || x.kind))}${x.text ? ` · ${esc(x.text)}` : ""}</li>`).join("");
    const pairing = `<p class="muted">${esc(t("On your phone, open @{bot} in Telegram, press Start and send this code. It works for 15 minutes.", { bot: st.bot }))}</p>
        <p class="ph-code" aria-label="${esc(t("Code"))}">${esc(st.code)}</p>
        <p class="muted">${esc(t("Or open this link on the phone:"))} <a class="link" data-href="${esc(st.link)}">t.me/${esc(st.bot)}</a></p>`;
    body.innerHTML = `${warn}
      ${st.paired ? `<p><b>${esc(t("Connected: {who}", { who: st.who }))}</b> <span class="faint">${esc(t("since {when}", { when: when(st.since) }))}</span></p>` : pairing}
      ${st.error ? `<p class="sync-err">${esc(t({ token: "Telegram doesn't know this token any more. Remove the bot and connect a new one.", conflict: "Another program is using this bot. Make a new bot for Lanterna.", network: "Telegram can't be reached now. Lanterna keeps trying." }[st.error] || st.error))}</p>` : ""}
      <label class="check"><input type="checkbox" id="ph-n" ${st.notices ? "checked" : ""}><span><b>${t("Reminders and Lanterna's own messages to the phone too")}</b></span></label>
      ${log ? `<h4>${t("What came from the phone")}</h4><ul class="ph-log">${log}</ul>` : ""}
      <div class="dlg-btns"><button class="btn ghost small danger" id="ph-rm">${t("Remove the bot")}</button>
        ${st.paired ? `<button class="btn primary small" id="ph-off">${t("Disconnect the phone")}</button>` : ""}</div>`;
    $("#ph-n", body).onchange = async e => paint(await api.phone_notices(e.target.checked));
    const off = $("#ph-off", body);
    if (off) off.onclick = async () => paint(await api.phone_unpair());
    $("#ph-rm", body).onclick = async () => { if (confirm(t("Remove the bot? Its token is removed from this computer and the phone is no longer heard."))) paint(await api.phone_remove()); };
    clearTimeout(timer);
    if (!st.paired) timer = setTimeout(async () => paint(await api.phone_status()), 2500);   // until the phone pairs
  };
  api.phone_status().then(paint);
}

// The Lanterna app on the phone (phoneapp.py): a small server here, a Cloudflare quick tunnel, a code to pair.
// a QR code from its rows of 1 (dark) and 0 (light): qr.py makes them on the computer
function qrSvg(rows) {
  const n = rows.length, b = 4;
  let d = "";
  rows.forEach((r, y) => { for (let x = 0; x < n; x++) if (r[x] === "1") d += `M${x + b} ${y + b}h1v1h-1z`; });
  return `<svg class="pa-qr" viewBox="0 0 ${n + 2 * b} ${n + 2 * b}" aria-hidden="true" shape-rendering="crispEdges">
    <rect width="100%" height="100%" fill="#fff"/><path d="${d}" fill="#000"/></svg>`;
}

function openPhoneApp(after) {
  let alive = true, timer = 0;
  const v = dialog(t("Lanterna app on the phone"), `<section class="mcp-risk mail-set" id="pa-body"><p class="faint"><span class="spinner"></span></p></section>`,
    () => { alive = false; clearTimeout(timer); after && after(); });
  const body = $("#pa-body", v);
  const when = s => new Date(s * 1000).toLocaleString(S.settings.lang, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  const intro = `<p class="muted">${esc(t("Chat with Lanterna from an app on your phone's home screen (iPhone or Android), with cards as on the computer. The phone reaches this computer through a free Cloudflare tunnel: cloudflared, a small program from Cloudflare, no account needed. The text goes through Cloudflare. It works while this computer is on and Lanterna is running."))}</p>`;
  const go = async (fn, btn) => { if (btn) btn.disabled = true; const r = await fn(); if (btn) btn.disabled = false; paint(r); };
  const paint = st => {
    if (!alive) return;
    clearTimeout(timer);
    if (!st.on) {
      const err = st.error === "cloudflared" ? "" : st.error;
      body.innerHTML = `${intro}
        ${st.cloudflared ? "" : `<p>${esc(t("First install cloudflared."))} ${st.can_install ? "" : `<a class="link" data-href="${esc(st.page)}">${t("Cloudflare's page")} ${icon("ext")}</a>`}</p>`}
        <p class="sync-err" id="pa-err" role="alert">${esc(st.text || err || "")}</p>
        <div class="dlg-btns">${st.cloudflared ? `<button class="btn primary small" id="pa-on">${t("Turn on")}</button>`
          : st.can_install ? `<button class="btn primary small" id="pa-inst">${t("Install cloudflared")}</button>` : ""}</div>`;
      const on = $("#pa-on", body), inst = $("#pa-inst", body);
      if (on) { on.onclick = () => go(api.phone_app_on, on); on.focus(); }
      if (inst) inst.onclick = async () => {
        inst.disabled = true; inst.innerHTML = `<span class="spinner"></span> ${t("Installing… this can take a few minutes.")}`;
        const r = await api.phone_app_install();
        paint(r.ok ? r : { ...(await api.phone_app_status()), text: r.text });
      };
      return;
    }
    const warn = st.full_mode ? `<p class="sync-err">${esc(t("The Automatic mode is on (Settings → Computer or Code): it shows no cards, so whoever has a paired phone can do anything Lanterna can on this computer."))}</p>` : "";
    let tunnel;
    if (st.tunnel === "on") {
      tunnel = `${st.qr && st.qr.length ? `<div class="pa-scan">${qrSvg(st.qr)}<p>${esc(t("Scan this code with the phone's camera: the phone pairs by itself. Or do it by hand:"))}</p></div>` : ""}
        <ol class="ph-steps"><li>${esc(t("On the phone, open this address in Safari or Chrome:"))}
          <span class="nt-topic"><code>${esc(st.site || st.url)}</code><button class="btn ghost small" id="pa-copy">${t("Copy")}</button>
          ${st.can_send ? `<button class="btn ghost small" id="pa-send">${t("Send it to my phone")}</button>` : ""}</span></li>
        <li>${st.code ? `${esc(t("Type this code there. It works for 15 minutes."))}<span class="ph-code">${esc(st.code)}</span>`
          : esc(t("To pair another phone, make a new code."))}</li>
        <li>${esc(t("Add it to the home screen: in Safari, Share → Add to Home Screen; in Chrome, ⋮ → Add to Home screen."))}</li></ol>
        ${st.site ? `<p class="faint">${esc(t("If that page doesn't open, use this computer's own address (it changes each time Lanterna starts):"))} <code>${esc(st.url)}</code></p>`
          : `<p class="faint">${esc(t("The address changes each time Lanterna starts; a paired phone finds the new one by itself."))}</p>`}`;
    } else if (st.tunnel === "error") {
      tunnel = `<p class="sync-err">${esc(t("The tunnel didn't start: {error}", { error: st.error || "?" }))}</p>
        <div class="dlg-btns"><button class="btn ghost small" id="pa-again">${t("Try again")}</button></div>`;
    } else {
      tunnel = `<p class="faint"><span class="spinner"></span> ${esc(t("Starting the tunnel…"))}</p>`;
    }
    const devs = (st.devices || []).map(d => `<li><span><b>${esc(d.name)}</b> <span class="faint">${esc(t("since {when}", { when: when(d.added) }))}</span></span>
        <button class="btn ghost small" data-forget="${esc(d.id)}">${t("Remove")}</button></li>`).join("");
    body.innerHTML = `${warn}${tunnel}
      <p class="sync-err" id="pa-err" role="alert"></p>
      ${devs ? `<h4>${t("Paired phones")}</h4><ul class="pa-devs">${devs}</ul>` : ""}
      <div class="dlg-btns"><button class="btn ghost small danger" id="pa-off">${t("Turn off the app")}</button>
        ${st.tunnel === "on" && !st.code ? `<button class="btn primary small" id="pa-code">${t("New code")}</button>` : ""}</div>`;
    const el = id => $(id, body);
    if (el("#pa-copy")) el("#pa-copy").onclick = async e => { if (await copyText(st.site || st.url)) e.target.textContent = t("Copied"); };
    if (el("#pa-send")) el("#pa-send").onclick = async e => {
      e.target.disabled = true;
      const r = await api.phone_app_send_link();
      e.target.disabled = false;
      if (r.ok) toast(t("Sent. It should be on the phone in a moment."));
      else el("#pa-err").textContent = t("Couldn't do it: {error}", { error: r.error });
    };
    if (el("#pa-again")) el("#pa-again").onclick = e => go(api.phone_app_on, e.target);
    if (el("#pa-code")) el("#pa-code").onclick = e => go(api.phone_app_code, e.target);
    el("#pa-off").onclick = () => { if (confirm(t("Turn off the phone app? The tunnel closes and the phones can't reach Lanterna until you turn it on again."))) go(api.phone_app_off); };
    for (const b of body.querySelectorAll("[data-forget]"))
      b.onclick = () => { if (confirm(t("Remove this phone? It can't reach Lanterna any more until it pairs again."))) go(() => api.phone_app_forget(b.dataset.forget)); };
    // until the tunnel is up and while a code waits for a phone
    if (st.tunnel === "starting" || st.code) timer = setTimeout(async () => paint(await api.phone_app_status()), 2000);
  };
  api.phone_app_status().then(paint);
}

// Notices on the phone through ntfy (phone.py): a secret topic, the app subscribes to it. Notices only, no replies.
function openNtfy(after) {
  const v = dialog(t("Notices on the phone (ntfy)"), `<section class="mcp-risk mail-set" id="nt-body"><p class="faint"><span class="spinner"></span></p></section>`,
    () => after && after());
  const body = $("#nt-body", v);
  const errs = { server: "The server address must start with https:// and have no spaces.", vault: "The system's secure store isn't available.",
    network: "The ntfy server can't be reached now. Check the internet and try again.", limit: "The ntfy server says too many notices for now. Later ones will go through." };
  const paint = st => {
    if (!st.on) {
      body.innerHTML = `<p class="muted">${esc(t("Reminders, the morning card and Lanterna's own messages as notices on your phone, through ntfy, a free app for notices. Only notices: you can't answer them (for a chat, use Telegram). The text goes through the ntfy server."))}</p>
        <ol class="ph-steps"><li>${esc(t("Install ntfy on the phone:"))} <a class="link" data-href="${esc(st.apps.ios)}">iPhone ${icon("ext")}</a> · <a class="link" data-href="${esc(st.apps.android)}">Android ${icon("ext")}</a></li>
        <li>${esc(t("Press Turn on here: Lanterna makes a secret topic only you know."))}</li>
        <li>${esc(t("In ntfy, press + and subscribe to that topic."))}</li></ol>
        <details class="nt-more"><summary class="link">${t("Your own ntfy server")}</summary>
          <label class="cn-field"><b>${t("Server")}</b><input class="field" id="nt-s" type="url" spellcheck="false" placeholder="https://ntfy.sh"></label></details>
        <p class="sync-err" id="nt-err" role="alert"></p>
        <div class="dlg-btns"><button class="btn primary small" id="nt-on">${t("Turn on")}</button></div>`;
      const ok = $("#nt-on", body), err = $("#nt-err", body);
      ok.onclick = async () => {
        ok.disabled = true; err.textContent = "";
        const r = await api.ntfy_on(($("#nt-s", body).value || "").trim());
        ok.disabled = false;
        if (!r.ok) { err.textContent = t(errs[r.error] || "Couldn't do it: {error}", { error: r.message || r.error }); return; }
        paint(r);
      };
      ok.focus();
      return;
    }
    body.innerHTML = `<p class="muted">${esc(t("In ntfy on the phone, press +, paste this topic and press Subscribe. Server: {server}.", { server: st.server.replace("https://", "") }))}</p>
      <div class="nt-topic"><code id="nt-t">${esc(st.topic)}</code><button class="btn ghost small" id="nt-copy">${t("Copy")}</button></div>
      <p class="muted">${esc(t("Keep the topic like a password: whoever knows it can read the notices."))}</p>
      <label class="check"><input type="checkbox" id="nt-x" ${st.text ? "checked" : ""}><span><b>${t("Show the text in the notice")}</b><small>${esc(t("Off: the notice only says that something came; the text stays on the computer."))}</small></span></label>
      <p class="sync-err" id="nt-err" role="alert">${st.error ? esc(t(errs[st.error] || "Couldn't do it: {error}", { error: st.error })) : ""}</p>
      <div class="dlg-btns"><button class="btn ghost small danger" id="nt-off">${t("Turn off notices")}</button>
        <button class="btn primary small" id="nt-test">${t("Send a test")}</button></div>`;
    $("#nt-copy", body).onclick = async e => { if (await copyText(st.topic)) e.target.textContent = t("Copied"); };
    $("#nt-x", body).onchange = async e => paint(await api.ntfy_text(e.target.checked));
    $("#nt-off", body).onclick = async () => { if (confirm(t("Turn off notices through ntfy? The topic is removed from this computer."))) paint(await api.ntfy_off()); };
    $("#nt-test", body).onclick = async e => {
      e.target.disabled = true;
      const r = await api.ntfy_test();
      e.target.disabled = false;
      if (r.ok) toast(t("Sent. It should be on the phone in a moment."));
      else paint(r);
    };
  };
  api.ntfy_status().then(paint);
}

function askLanterna(text) {
  const i = $("#input");
  if (!i) return;
  i.value = text; i.focus();
  if (i.oninput) i.oninput();
}

function mcpRisks(onYes) {
  const v = dialog(t("Before you turn on MCP servers"), `<section class="mcp-risk">
    <p>${esc(t("MCP servers are made by other people, not by Lanterna. Add only servers you trust: from the official MCP list or from a company you already use."))}</p>
    <ul>${["A program server runs on your computer with your rights: it can read and change your files and use the internet.", "What a tool is asked goes to that server. A web address gets it over the internet.", "A server can send back text that tries to trick the assistant. Lanterna marks it as outside data, but read each card before you confirm.", "Before every tool call Lanterna shows a card and waits for your Confirm, unless you let that tool run without asking.", "Keys and tokens for servers are kept in the system's secure store, not in files."].map(x => `<li>${esc(t(x))}</li>`).join("")}</ul>
    <label class="check"><input type="checkbox" id="risk-ok"><span><b>${esc(t("I understand the risks"))}</b></span></label>
    <div class="dlg-btns"><button class="btn ghost small" id="risk-no">${t("Cancel")}</button>
      <button class="btn primary small" id="risk-yes" disabled>${esc(t("Turn on"))}</button></div></section>`);
  v.querySelector("#risk-ok").onchange = e => { v.querySelector("#risk-yes").disabled = !e.target.checked; };
  v.querySelector("#risk-no").onclick = () => v.remove();
  v.querySelector("#risk-yes").onclick = () => { v.remove(); onYes(); };
}

function mcpConfirm(list, onYes) {
  const v = dialog(t("Add this server?"), `<section class="mcp-risk">
    ${list.map(s => `<p>${esc(t(s.kind === "http" ? "Lanterna will send tool requests to this address:" : "Lanterna will start this program with your rights each time it opens:"))}</p><pre class="cc-prev">${esc(s.where)}</pre>`).join("")}
    <p class="muted">${esc(t("Add it only if you trust where it comes from."))}</p>
    <div class="dlg-btns"><button class="btn ghost small" id="add-no">${t("Cancel")}</button>
      <button class="btn primary small" id="add-yes">${t("Add")}</button></div></section>`);
  v.querySelector("#add-no").onclick = () => v.remove();
  v.querySelector("#add-yes").onclick = () => { v.remove(); onYes(); };
}

function openAbout() {
  const v = dialog(t("About"), `<div class="about">
    ${heroLamp()}
    <div class="wordmark">Lanterna</div>
    <div class="byline">${t("Made by")} <b>${esc(S.author)}</b> · ${t("Version {v}", { v: esc(S.version) })}</div>
    <p class="about-text">${t("Free and open source (MIT). No ads, no tracking — your chats stay on your computer.")}
      ${t("Lanterna can make mistakes. Check important facts.")}</p>
    <div class="update" id="update"></div>
    <div class="about-acts">
      <button class="btn primary" data-o="1">${icon("star")} ${t("Star on GitHub")}</button>
      <button class="btn ghost" data-o="1">${t("Project page")} ${icon("ext")}</button>
    </div>
    <div class="about-acts">
      <button class="btn ghost small" id="about-doctor">${t("Check Lanterna")}</button>
      <button class="btn ghost small" id="about-bug">${t("Report a bug")}</button></div></div>`);
  $("#about-bug", v).onclick = () => { v.remove(); openBugReport(); };
  $("#about-doctor", v).onclick = () => { v.remove(); openDoctor(); };
  v.querySelectorAll("[data-o]").forEach(b => b.onclick = () => api.open_url(S.homepage));
  const box = $("#update", v);
  box.innerHTML = `<span class="spinner"></span>${t("Checking for updates…")}`;
  api.check_update().then(u => {
    if (!u.latest) { box.innerHTML = ""; return; }                 // offline or no release yet: stay quiet
    box.innerHTML = u.newer
      ? `<b>${t("Version {v} is available", { v: esc(u.latest) })}</b> <button class="btn primary small" id="get-update">${t("How to update")}</button>`
      : `${icon("check")} ${t("You have the latest version")}`;
    const b = $("#get-update", v);
    if (b) b.onclick = () => { v.remove(); showUpdate(u); };
  }).catch(() => { box.innerHTML = ""; });
}

// ---------------------------------------------------------------- what Lanterna did
function openHistory() {
  const v = dialog(t("What Lanterna did"), `<section class="hist">
    <p class="muted" style="margin:0 0 12px">${t("Changes you confirmed on this computer, newest first. Undo puts files back, takes them out of the Recycle Bin or switches a setting back.")}</p>
    <div id="hist-list"><span class="spinner"></span></div>
    <div class="upd-actions"><button class="btn ghost small" id="hist-clear">${t("Clear the list")}</button>
      <span style="flex:1"></span><button class="btn primary" id="hist-close">${t("Close")}</button></div></section>`);
  $("#hist-close", v).onclick = () => v.remove();
  const when = s => new Date(s * 1000).toLocaleString(LANG, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  const fill = list => {
    const box = $("#hist-list", v);
    if (!list.length) { box.innerHTML = `<p class="muted">${t("Nothing yet. When you confirm a change on a card, it shows up here.")}</p>`; return; }
    box.innerHTML = list.map(x => `<div class="hist-row${x.undone ? " undone" : ""}" data-id="${esc(x.id)}">
      <span class="hist-when">${when(x.at)}</span>
      <span class="hist-title">${esc(x.title)}${x.undone ? `<small>${icon("undo")}${esc(x.note || t("Undone"))}</small>` : ""}</span>
      ${x.can_undo ? `<button class="btn ghost small" data-undo="1">${t("Undo")}</button>` : "<span></span>"}</div>`).join("");
    box.querySelectorAll("[data-undo]").forEach(b => b.onclick = async () => {
      const row = b.closest(".hist-row");
      b.disabled = true; b.innerHTML = `<span class="spinner"></span>`;
      const r = await api.history_undo(row.dataset.id);
      if (!r.ok) toast(r.text);
      fill(await api.history_list());
    });
  };
  $("#hist-clear", v).onclick = async () => fill(await api.history_clear());
  api.history_list().then(fill);
}

// ---------------------------------------------------------------- check Lanterna
function openDoctor() {
  const v = dialog(t("Check Lanterna"), `<section class="doctor">
    <div id="doc-list"><span class="spinner"></span>${t("Checking Lanterna…")}</div>
    <p id="doc-sum" class="muted"></p>
    <div class="upd-actions">
      <button class="btn ghost" id="doc-copy" disabled>${t("Copy")}</button>
      <button class="btn ghost" id="doc-bug">${t("Report a bug")}</button>
      <span style="flex:1"></span>
      <button class="btn primary" id="doc-close">${t("Close")}</button>
    </div></section>`);
  $("#doc-close", v).onclick = () => v.remove();
  $("#doc-bug", v).onclick = () => { v.remove(); openBugReport(); };
  const mark = { ok: icon("check"), warn: icon("warn"), fail: icon("x"), info: icon("info") };
  api.doctor(true).then(res => {
    $("#doc-list", v).innerHTML = res.checks.map(c => `<div class="doc-row doc-${c.status}">
      <span class="doc-mark">${mark[c.status]}</span><b>${esc(c.title)}</b><span>${esc(c.detail)}</span></div>`).join("");
    $("#doc-sum", v).textContent = t(res.worst === "ok" ? "Everything works." : "Something needs attention (see the lines above).");
    const cp = $("#doc-copy", v);
    cp.disabled = false;
    cp.onclick = async () => { try { await navigator.clipboard.writeText(res.text); cp.textContent = t("Copied"); } catch (e) { /* no clipboard */ } };
  });
}

// ---------------------------------------------------------------- update notice
function showUpdate(u) {
  const notes = (u.notes || []).map(n => `<li>${esc(n)}</li>`).join("");
  const cmd = u.command ? `<div class="upd-cmd"><code id="upd-cmd">${esc(u.command)}</code><button class="btn ghost small" id="upd-copy">${t("Copy")}</button></div>` : "";
  let cmdShown = false;                                     // the command goes right under the "run:" step
  const steps = (u.steps || []).map(s => {
    const here = cmd && !cmdShown && s.endsWith(":");
    if (here) cmdShown = true;
    return `<li>${esc(s)}${here ? cmd : ""}</li>`;
  }).join("");
  const v = dialog(t("Lanterna {v} is out", { v: u.latest }), `<section class="upd">
    <p class="muted" style="margin:0 0 14px">${t("You have {v}.", { v: esc(u.current) })}</p>
    ${notes ? `<h4>${t("What's new")}</h4><ul class="upd-notes">${notes}</ul>` : ""}
    ${u.auto ? `<p class="upd-auto" id="upd-auto">${t(u.auto_kind === "files" ? "Lanterna downloads only the files that changed, checks each one, puts them in place and opens again by itself. Your chats, settings and keys stay as they are."
      : u.all_users ? "Lanterna downloads the update, checks it and installs it over this version. Lanterna is installed for all users here, so Windows asks for permission: choose Yes. Then Lanterna opens again. Your chats, settings and keys stay as they are."
      : "Lanterna downloads the update, checks it, installs it over this version and opens again. Your chats, settings and keys stay as they are.")}</p>
      <details class="upd-hand"><summary>${t("Update by hand")}</summary><ol class="upd-steps">${steps}</ol></details>`
      : `<h4>${t("How to update")}</h4><ol class="upd-steps">${steps}</ol>`}
    ${cmdShown ? "" : cmd}
    <div class="upd-actions">
      <button class="btn ghost" id="upd-page">${t("Release page")} ${icon("ext")}</button>
      <span style="flex:1"></span>
      <button class="btn ghost" id="upd-later">${t("Later")}</button>
      ${u.download ? `<button class="btn ${u.auto ? "ghost" : "primary"}" id="upd-dl">${t("Download")}</button>` : ""}
      ${u.auto ? `<button class="btn primary" id="upd-now">${t("Update now")}</button>` : ""}
    </div><span class="sr-only" role="status" id="upd-say"></span></section>`);
  $("#upd-page", v).onclick = () => api.open_url(u.url);
  $("#upd-later", v).onclick = () => v.remove();
  const dl = $("#upd-dl", v);
  if (dl) dl.onclick = () => api.open_url(u.download);
  const now = $("#upd-now", v);
  if (now) now.onclick = async () => {
    now.disabled = true; if (dl) dl.disabled = true;
    const box = $("#upd-auto", v);
    const mb = n => (n / 1048576).toLocaleString(LANG, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
    const sr = $("#upd-say", v);
    let said = "";                                         // a reader hears each new phase once, inside the dialog
    const tick = st => {
      if (st.phase !== said) { said = st.phase; sr.textContent = "";
        setTimeout(() => { sr.textContent = box.textContent.replace(/\s+/g, " ").trim(); }, 80); }
      if (st.phase === "checking") {
        box.innerHTML = `<span class="spinner"></span>${t("Checking which files changed…")}`;
      } else if (st.phase === "restarting") {
        box.innerHTML = `<span class="spinner"></span>${t("Done. Lanterna opens again…")}`;
        return;
      } else if (st.phase === "permission") {
        box.innerHTML = `<span class="spinner"></span><span class="upd-tx">${t("Windows asks for permission to install: choose Yes. Lanterna will close and open again.")}</span>`;
      } else if (st.phase === "downloading" && u.auto_kind === "files") {
        const pct = st.total ? Math.round(st.done * 100 / st.total) : 0;
        box.innerHTML = `<span class="spinner"></span>${t("Downloading the changed files… {done} of {total} MB", { done: mb(st.done), total: st.total ? mb(st.total) : "?" })}
          <span class="upd-bar"><i style="width:${pct}%"></i></span>`;
      } else if (st.phase === "downloading") {
        const pct = st.total ? Math.round(st.done * 100 / st.total) : 0;
        box.innerHTML = `<span class="spinner"></span>${t("Downloading the update… {done} of {total} MB", { done: mb(st.done), total: st.total ? mb(st.total) : "?" })}
          <span class="upd-bar"><i style="width:${pct}%"></i></span>`;
      } else if (st.phase === "installing") {
        box.innerHTML = `<span class="spinner"></span><span class="upd-tx">${u.auto_kind === "pipx" ? t("Updating with pipx… this can take a minute or two.")
          : t("Installing… Lanterna will close and open again in a moment.")}</span>`;
        if (u.auto_kind !== "pipx") return;
      } else if (st.phase === "restart") {
        box.innerHTML = `${icon("check")} ${t("Lanterna {v} is installed. Start it again to use it.", { v: esc(u.latest) })}`;
        now.remove(); if (dl) dl.remove();
        return;
      } else if (st.phase === "error") {
        box.innerHTML = `<span class="sync-err">${esc(t("The update didn't work: {error}", { error: st.error }))}</span> ${t("This version keeps working. You can update by hand.")}`;
        now.disabled = false; if (dl) dl.disabled = false;
        return;
      }
      setTimeout(async () => tick(await api.update_status()), 400);
    };
    tick(await api.update_install());
  };
  const cp = $("#upd-copy", v);
  if (cp) cp.onclick = async () => {
    try { await navigator.clipboard.writeText(u.command); }
    catch (e) {                                          // older webviews: copy through a selection
      const r = document.createRange(); r.selectNodeContents($("#upd-cmd", v));
      const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); document.execCommand("copy");
    }
    cp.textContent = t("Copied");
  };
  return v;
}

// ---------------------------------------------------------------- under the message box: limit bar, folder of the chat
const PERIOD = { day: "per day", minute: "per minute", hour: "per hour" };
let limitTimer = null;
async function paintLimit() {
  const b = $("#lim");
  if (!b) return;
  clearTimeout(limitTimer);
  limitTimer = setTimeout(paintLimit, 60000);              // the reset countdown moves
  let r;
  try { r = await api.limit_now(); } catch (e) { return; }
  if (!r || !r.label) { b.hidden = true; return; }
  b.hidden = false;
  const fill = b.querySelector("i"), tx = b.querySelector(".lim-tx");
  b.classList.remove("low", "out", "unknown", "local");
  if (r.local) {
    b.classList.add("local"); fill.style.width = "100%";
    tx.textContent = t("Local model · no limits"); b.title = r.label; return;
  }
  if (r.limit == null) {
    b.classList.add("unknown"); fill.style.width = "0";
    tx.textContent = t("{n} requests today", { n: +r.used || 0 });
    b.title = t("{m}: {n} requests today; the service doesn't say its limit.", { m: r.label, n: +r.used || 0 }) + "\n" + t("Click for all limits");
    return;
  }
  const frac = Math.max(0, Math.min(1, r.left / Math.max(1, r.limit)));
  fill.style.width = (frac * 100).toFixed(1) + "%";
  if (r.left <= 0) b.classList.add("out"); else if (frac < 0.25) b.classList.add("low");
  const left = (r.approx ? "≈" : "") + (+r.left || 0).toLocaleString(LANG), limit = (+r.limit || 0).toLocaleString(LANG);
  // when it comes back matters once little is left: then it is on the line too (always in the tooltip)
  tx.textContent = t("{left} of {limit} left", { left, limit }) + (r.reset_in != null && frac < 0.25 ? " · " + t("full again in {t}", { t: fmtSecs(r.reset_in) }) : "");
  b.title = t("{m}: {left} of {limit} requests left ({period}). Resets in {t}.", { m: r.label, left, limit,
    period: t(PERIOD[r.period] || "per day"), t: r.reset_in != null ? fmtSecs(r.reset_in) : "?" })
    + (r.approx ? "\n≈ " + t("about — Google tells the exact number only when it is reached") : "") + "\n" + t("Click for all limits");
}

let newChatFolder;      // a folder picked for a chat that has no messages yet (applied when it is created)
// ---------------------------------------------------------------- encrypted weekly backups (Settings → Chats)
const BACKUP_ERR = { password: "The password is wrong.", format: "This file isn't a Lanterna backup, or it is damaged.",
  folder: "Lanterna can't write to this folder. Choose another one.", no_key: "Set a backup password first." };
// "Restored: 3 chats, 40 messages, 2 reminders." each count in its form; empty memory, reminders, tasks left out
const RESTORED = [["{n} chats", "chats"], ["{n} messages", "messages"], ["{n} memory facts", "facts"],
  ["{n} reminders", "reminders"], ["{n} regular tasks", "tasks"], ["{n} helpers", "helpers"]];
const restoredText = r => t("Restored: {list}.", { list: RESTORED.filter(([, f], i) => i < 2 || r[f])
  .map(([k, f]) => t(k, { n: +r[f] || 0 })).join(", ") });

async function paintBackup(box) {
  if (!box) return;
  const s = await api.backup_status();
  const when = s.last ? new Date(s.last * 1000).toLocaleString() : "";
  box.innerHTML = `<p class="muted" style="margin:0 0 8px;font-size:13px">${esc(t("Once a week Lanterna saves all chats, memory, reminders and regular tasks in one encrypted file. The last {n} are kept. With the password you can open a backup on any computer; without it nobody can, not even Lanterna.", { n: s.keep }))} ${esc(t("Also kept: one backup a month for the last {m} months.", { m: s.months || 6 }))}</p>
    ${s.on ? `<div class="note ok">${icon("check")}<span>${esc(t("Weekly backups are on."))}${when ? " " + esc(t("Last one: {when}", { when })) : ""}</span></div>`
      : `<div class="note">${icon("lock")}<span>${esc(t("Set a password to turn on weekly backups. Lanterna keeps only a key made from it, in the Windows secure store, like your API keys. If you forget the password, the backups can't be opened."))}</span></div>`}
    <div class="row-field bk-pw"><input class="field" type="password" id="bk-pw" autocomplete="new-password" placeholder="${esc(s.on ? t("New password") : t("Password (at least {n} characters)", { n: s.min }))}">
      <input class="field" type="password" id="bk-pw2" autocomplete="new-password" placeholder="${esc(t("The same password again"))}">
      <button class="btn ghost small" id="bk-set">${esc(s.on ? t("Change password") : t("Turn on"))}</button></div>
    <p class="sync-err" id="bk-err"></p>
    <div class="row-field"><span>${esc(t("Folder"))}</span><input class="field" id="bk-dir" value="${esc(s.folder)}">
      <button class="btn ghost small" id="bk-dir-save">${esc(t("Save"))}</button>${s.custom ? `<button class="btn ghost small" id="bk-dir-def">${esc(t("Default"))}</button>` : ""}</div>
    <div class="bk-acts">${s.on ? `<button class="btn ghost small" id="bk-now">${icon("save")} ${esc(t("Back up now"))}</button>` : ""}
      ${s.files.length ? `<button class="btn ghost small" id="bk-open">${icon("folder")} ${esc(t("Show backups ({n})", { n: s.files.length }))}</button>` : ""}
      <button class="btn ghost small" id="bk-restore">${icon("refresh")} ${esc(t("Restore from a backup…"))}</button>
      ${s.on ? `<button class="btn ghost small" id="bk-off">${icon("x")} ${esc(t("Turn off backups"))}</button>` : ""}</div>
    <input type="file" id="bk-file" accept=".lanterna-backup,.json" hidden>
    <div id="bk-ask" hidden><p class="muted" style="margin:8px 0 6px;font-size:13px">${esc(t("This backup was made with another password (or on another computer). Type its password:"))}</p>
      <div class="row-field"><input class="field" type="password" id="bk-open-pw" autocomplete="off"><button class="btn primary small" id="bk-open-go">${esc(t("Restore"))}</button></div></div>`;
  const err = box.querySelector("#bk-err");
  const say = r => { err.textContent = r && !r.ok ? t(BACKUP_ERR[r.error] || "Something went wrong: {e}", { e: r.message || r.error }) : ""; };
  box.querySelector("#bk-set").onclick = async () => {
    const a = box.querySelector("#bk-pw").value, b = box.querySelector("#bk-pw2").value;
    if (a.length < s.min) { err.textContent = t("The password needs at least {n} characters.", { n: s.min }); return; }
    if (a !== b) { err.textContent = t("The two passwords are different."); return; }
    err.textContent = t("Saving the first backup…");
    const r = await api.backup_set_password(a);
    if (!r.ok && r.error === "password") { say(r); return; }
    if (r.ok) toast(t("Backup saved: {name}", { name: r.name }));
    paintBackup(box).then(() => say(r));
  };
  box.querySelector("#bk-dir-save").onclick = async () => {
    const r = await api.backup_set_folder(box.querySelector("#bk-dir").value);
    if (!r.ok) { say(r); return; }
    toast(t("Saved")); paintBackup(box);
  };
  const def = box.querySelector("#bk-dir-def");
  if (def) def.onclick = async () => { await api.backup_set_folder(""); paintBackup(box); };
  const now = box.querySelector("#bk-now");
  if (now) now.onclick = async () => {
    now.disabled = true;
    const r = await api.backup_now();
    if (r.ok) toast(t("Backup saved: {name}", { name: r.name }));
    paintBackup(box).then(() => say(r));
  };
  const open = box.querySelector("#bk-open");
  if (open) open.onclick = () => api.backup_open_folder();
  const off = box.querySelector("#bk-off");
  if (off) off.onclick = async () => {
    if (!confirm(t("Turn off weekly backups? The backups already saved stay in their folder."))) return;
    await api.backup_off(); paintBackup(box);
  };
  const file = box.querySelector("#bk-file");
  let picked = null;
  const restore = async pw => {
    err.textContent = t("Restoring…");
    const r = await api.backup_restore(picked.name, picked.data, pw || "");
    if (!r.ok && r.error === "password" && r.sealed) {
      err.textContent = pw ? t("The password is wrong.") : "";
      box.querySelector("#bk-ask").hidden = false; box.querySelector("#bk-open-pw").focus(); return;
    }
    if (!r.ok) { say(r); return; }
    err.textContent = ""; box.querySelector("#bk-ask").hidden = true;
    const n = r.chats + r.messages + r.facts + r.reminders + r.tasks + (r.helpers || 0);
    toast(n ? restoredText(r) : t("Nothing to restore: everything in this backup is already here."), true);
    refreshThreads();
    // the backup's settings differ from these: they come back only when you say so (the window opens again in them)
    if (r.settings) toast(t("This backup also has your settings: language, models, voice, how much Lanterna asks first and the rest."), true,
      { label: t("Bring back the settings"), run: async () => { const s = await api.backup_restore_settings(); if (s && s.ok) location.reload(); } }, "gear");
  };
  box.querySelector("#bk-restore").onclick = () => file.click();
  file.onchange = () => {
    const f = file.files[0];
    if (!f) return;
    const rd = new FileReader();
    rd.onload = () => { picked = { name: f.name, data: String(rd.result).split(",")[1] || "" }; file.value = ""; restore(""); };
    rd.readAsDataURL(f);
  };
  box.querySelector("#bk-open-go").onclick = () => { if (picked) restore(box.querySelector("#bk-open-pw").value); };
}

// a role for one chat (Tutor, Translator, Proofreader, or one of your own helpers); the user's own instructions for
// all are in Settings → Chats
const ROLES = [["", "No role", "role", "Lanterna as usual."],
  ["tutor", "Tutor", "cap", "Explains step by step and asks you questions instead of giving the answer straight away."],
  ["translator", "Translator", "globe", "Translates every message: from your language into English, from any other into yours."],
  ["proofreader", "Proofreader", "edit", "Corrects spelling, grammar and punctuation and lists the changes."]];
// your own helpers (1.1.11b16, roles.py): a name, an icon, instructions and up to 3 example questions; kept with the
// chats and synced with them. The icons are roles.ICONS, each with the name a screen reader says
const HELPER_ICONS = [["role", "Person"], ["cap", "Study"], ["book", "Books"], ["globe", "Languages"], ["edit", "Writing"],
  ["bulb", "Ideas"], ["chat", "Talk"], ["calc", "Math"], ["chart", "Numbers"], ["code", "Code"], ["palette", "Art"],
  ["music", "Music"], ["camera", "Photos"], ["gamepad", "Games"], ["heart", "Health"], ["users", "Family"],
  ["calendar", "Plans"], ["mail", "Letters"], ["wrench", "Repairs"], ["star", "Favourites"]];
let HELPERS = [];
const loadHelpers = async () => (HELPERS = await api.helpers());
// what a helper does, in one line: the first sentence of its instructions
function helperWords(x) {
  const s = String(x.text || "").replace(/\s+/g, " ").trim();
  if (!s) return t("Your own helper.");
  const m = /^.{12,140}?[.!?…](?=\s|$)/u.exec(s);
  return m ? m[0] : s.length > 120 ? s.slice(0, 120).replace(/\s+\S*$/, "") + "…" : s;
}
let newChatRole = "";
// the answer saved what the user described as one of their helpers and picked it (helper_save, 1.1.11b17): the
// Role button shows it, and a line under the answer says so, with Change
async function madeHelper(bot, was) {
  await loadHelpers();
  await paintRole();
  const now = $("#role-btn") ? $("#role-btn").dataset.role : "";
  const x = HELPERS.find(y => y.id === now);
  if (!x || !bot.isConnected || bot.querySelector(".made-helper")) return;
  const row = h(`<div class="made-helper">${icon(x.icon)}<span></span><button class="btn ghost small">${icon("edit")} ${esc(t("Change"))}</button></div>`);
  row.querySelector("span").textContent = t(now === was ? "Your helper «{name}» is changed and picked for this chat." : "Saved as your helper «{name}» and picked for this chat.", { name: x.name });
  row.querySelector("button").onclick = () => helperDialog(HELPERS.find(y => y.id === x.id) || x, () => paintRole());
  bot.querySelector(".body").append(row);
  announce(row.querySelector("span").textContent);
}
async function paintRole() {
  const b = $("#role-btn");
  if (!b) return;
  let r;
  if (thread) {
    const c = await api.chat_role(thread);
    r = c.name ? [c.role, c.name, c.icon] : ROLES.find(x => x[0] === c.role);
  } else {
    const x = HELPERS.find(y => y.id === newChatRole);
    r = x ? [x.id, x.name, x.icon] : ROLES.find(y => y[0] === newChatRole);
  }
  r = r || ROLES[0];
  const mine = !ROLES.some(x => x[0] === r[0]);
  b.dataset.role = r[0];
  b.querySelector(".role-ic").innerHTML = icon(r[2]);
  b.querySelector("span").textContent = !r[0] ? t("Role") : mine ? r[1] : t(r[1]);
  b.classList.toggle("none", !r[0]);
}
// the chat gets another role; a new chat that shows its start screen shows the helper's own one
async function setRole(a) {
  if (thread) await api.set_chat_role(thread, a); else newChatRole = a;
  await paintRole();
  if (!thread && $("#msgs .empty")) freshStart();
}
function freshStart() {
  showEmpty();
  if (privateNext) $("#msgs").prepend(privBar());
}
// a menu over its chip under the message box (the working folder, the role, how long to think): it starts at the
// chip's left edge and stays inside the column; the keyboard goes into it, arrows move, Escape and Tab close it
function chipMenu(m, chip) {
  const wrap = chip.parentElement;
  wrap.append(m);
  const col = wrap.closest(".under") || wrap.parentElement;
  const room = col.getBoundingClientRect().right - wrap.getBoundingClientRect().left - m.offsetWidth;
  m.style.left = Math.max(0, Math.min(chip.offsetLeft, room)) + "px";
  chip.setAttribute("aria-expanded", "true");
  const items = () => [...m.querySelectorAll("button[data-a]")];
  const out = e => { if (!m.contains(e.target) && !chip.contains(e.target)) close(); };
  const close = back => {
    if (!m.isConnected) return;
    m.remove();
    document.removeEventListener("mousedown", out);
    chip.setAttribute("aria-expanded", "false");
    if (back) chip.focus();
  };
  m._close = close;
  setTimeout(() => document.addEventListener("mousedown", out), 0);
  m.addEventListener("keydown", e => {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); close(true); return; }
    if (e.target.tagName === "INPUT") return;
    const xs = items(), i = xs.indexOf(document.activeElement);
    if (!xs.length) return;
    if (e.key === "ArrowDown") { e.preventDefault(); xs[(i + 1) % xs.length].focus(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); xs[i <= 0 ? xs.length - 1 : i - 1].focus(); }
    else if (e.key === "Home" || e.key === "End") { e.preventDefault(); xs[e.key === "Home" ? 0 : xs.length - 1].focus(); }
    else if (e.key === "Tab") close();
  });
  const first = m.querySelector('button[data-a][aria-checked="true"]') || items()[0];
  if (first) first.focus({ preventScroll: true });
  return close;
}

// one choice of a chip's menu: its icon, name and words; the current one has a check (and says so to a screen reader)
const chipChoice = (a, ic, name, words, on) => `<button role="menuitemradio" aria-checked="${on}" data-a="${a}"><span class="r-ic">${icon(ic)}</span><span class="r-tx"><b>${esc(name)}</b><small>${esc(words)}</small></span>${on ? icon("check", "i r-on") : ""}</button>`;

// the built-in roles, then your own helpers, then a new helper (or a change to the one this chat has)
async function roleMenu() {
  const old = $(".role-menu");
  if (old) { old._close(); return; }
  await loadHelpers();
  if ($(".role-menu")) return;                          // a second click while the list came
  const b = $("#role-btn"), cur = b.dataset.role || "", mine = HELPERS.find(x => x.id === cur);
  const m = h(`<div class="fold-menu role-menu" role="menu" aria-label="${esc(t("Role of this chat"))}">
    <div class="fm-head"><b>${esc(t("Role of this chat"))}</b><p>${esc(t("Your own instructions for every chat are in Settings → Chats."))}</p></div>
    <div class="fm-list">${ROLES.map(r => chipChoice(r[0], r[2], t(r[1]), t(r[3]), r[0] === cur)).join("")}
    ${HELPERS.length ? `<div class="fm-group" role="group" aria-label="${esc(t("My helpers"))}"><div class="fm-label" aria-hidden="true">${esc(t("My helpers"))}</div>
      ${HELPERS.map(x => chipChoice(x.id, x.icon, x.name, helperWords(x), x.id === cur)).join("")}</div>` : ""}</div>
    <div class="fm-acts"><button role="menuitem" data-a="+new">${icon("plus")}<span>${esc(t("New helper"))}</span></button>
    ${mine ? `<button role="menuitem" data-a="+edit">${icon("edit")}<span>${esc(t("Change this helper"))}</span></button>` : ""}</div></div>`);
  const close = chipMenu(m, b);
  const on = m.querySelector('[aria-checked="true"]');
  if (on) on.scrollIntoView({ block: "nearest" });       // a helper far down the list
  m.querySelectorAll("button[data-a]").forEach(x => x.onclick = async () => {
    const a = x.dataset.a;
    if (a === "+new" || a === "+edit") {               // the dialog gives the focus back to the chip
      close(true);
      helperDialog(a === "+edit" ? mine : null, async made => {
        if (a === "+new") { await setRole(made.id); toast(t("«{name}» answers in this chat.", { name: made.name }), false, null, made.icon); }
        else { await paintRole(); if (!thread && $("#msgs .empty")) freshStart(); }
      });
      return;
    }
    close(true);
    await setRole(a);
  });
}

// a helper of your own, new or to change: its name, icon, instructions and up to 3 example questions.
// after(helper) runs once it is saved; a deleted one comes back as after(null)
const HELPER_HINT = "Who it is, what it does and how it answers. For example: “You are a chef. Suggest simple recipes from what I have at home, with the steps and the time.”";
const HELPER_ERRS = { name: "Give the helper a name.", same: "You already have a helper with this name.", many: "You already have {n} helpers. Delete one first." };
function helperDialog(x, after) {
  const cur = x || { id: "", name: "", icon: HELPER_ICONS[0][0], text: "", examples: [] };
  const v = dialog(t(x ? "Change the helper" : "New helper"), `<section class="hp-form">
      <label class="cc-lbl" for="hp-name">${esc(t("Name"))}</label>
      <input class="field" id="hp-name" maxlength="40" autocomplete="off" placeholder="${esc(t("For example: Chef"))}">
      <p class="sync-err" id="hp-err" role="alert"></p>
      <span class="cc-lbl" id="hp-ic-l">${esc(t("Icon"))}</span>
      <div class="hp-icons" role="radiogroup" aria-labelledby="hp-ic-l">${HELPER_ICONS.map(([ic, nm]) => `<button type="button" role="radio" data-ic="${ic}" aria-checked="${ic === cur.icon}" tabindex="${ic === cur.icon ? 0 : -1}" title="${esc(t(nm))}" aria-label="${esc(t(nm))}">${icon(ic)}</button>`).join("")}</div>
      <label class="cc-lbl" for="hp-text">${esc(t("Instructions"))}</label>
      <p class="hp-note" id="hp-text-n">${esc(t(HELPER_HINT))}</p>
      <textarea class="field" id="hp-text" rows="6" maxlength="1500" aria-describedby="hp-text-n"></textarea>
      <small class="hp-left" id="hp-left"></small>
      <span class="cc-lbl" id="hp-ex-l">${esc(t("Example questions (optional)"))}</span>
      <p class="hp-note" id="hp-ex-n">${esc(t("They show as buttons in a new chat with this helper."))}</p>
      ${[1, 2, 3].map(n => `<input class="field hp-ex" maxlength="200" autocomplete="off" aria-label="${esc(t("Question {n}", { n }))}" aria-describedby="hp-ex-n" placeholder="${esc(t("Question {n}", { n }))}">`).join("")}
      <div class="dlg-btns">${x ? `<button class="btn ghost small danger" id="hp-del">${icon("trash")} ${esc(t("Delete"))}</button>` : ""}<button class="btn ghost small" id="hp-no">${esc(t("Cancel"))}</button>
        <button class="btn primary small" id="hp-ok">${esc(t(x ? "Save" : "Create"))}</button></div></section>`);
  const name = $("#hp-name", v), text = $("#hp-text", v), ok = $("#hp-ok", v), err = $("#hp-err", v);
  const close = () => v.querySelector("header button").click();
  name.value = cur.name;
  text.value = cur.text;
  v.querySelectorAll(".hp-ex").forEach((e, i) => { e.value = cur.examples[i] || ""; });
  const left = () => { $("#hp-left", v).textContent = `${text.value.length} / 1500`; };
  text.oninput = left;
  left();
  const check = () => { ok.disabled = !name.value.trim(); };
  const calm = () => { err.textContent = ""; name.removeAttribute("aria-invalid"); name.removeAttribute("aria-describedby"); };
  name.oninput = () => { calm(); check(); };
  check();
  // the icons are one radio group: Tab comes to the chosen one, the arrows choose another
  const icons = [...v.querySelectorAll(".hp-icons [data-ic]")];
  const pick = b => { icons.forEach(y => { const on = y === b; y.setAttribute("aria-checked", on); y.tabIndex = on ? 0 : -1; }); b.focus(); };
  icons.forEach((b, i) => {
    b.onclick = () => pick(b);
    b.onkeydown = e => {
      const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
      if (step) { e.preventDefault(); pick(icons[(i + step + icons.length) % icons.length]); }
      else if (e.key === "Home" || e.key === "End") { e.preventDefault(); pick(icons[e.key === "Home" ? 0 : icons.length - 1]); }
    };
  });
  const save = async () => {
    if (!name.value.trim()) {
      err.textContent = t(HELPER_ERRS.name);
      name.setAttribute("aria-invalid", "true"); name.setAttribute("aria-describedby", "hp-err");
      name.focus();
      return;
    }
    const chosen = icons.find(b => b.getAttribute("aria-checked") === "true");
    const r = await api.save_helper({ id: cur.id, name: name.value, icon: chosen ? chosen.dataset.ic : "role", text: text.value,
      examples: [...v.querySelectorAll(".hp-ex")].map(e => e.value) });
    if (!r.ok) {
      err.textContent = HELPER_ERRS[r.error] ? t(HELPER_ERRS[r.error], { n: r.max }) : t("Couldn't do it: {error}", { error: r.error });
      if (r.error !== "many") { name.setAttribute("aria-invalid", "true"); name.setAttribute("aria-describedby", "hp-err"); }
      name.focus();
      return;
    }
    HELPERS = r.items;
    close();
    if (after) after(r.helper);
  };
  ok.onclick = save;
  name.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); save(); } };
  $("#hp-no", v).onclick = close;
  const del = $("#hp-del", v);
  if (del) del.onclick = async () => {
    if (!confirm(t("Delete the helper «{name}»? Chats with it go on without a role.", { name: cur.name }))) return;
    HELPERS = (await api.delete_helper(cur.id)).items;
    if (newChatRole === cur.id) newChatRole = "";
    close();
    await paintRole();
    if (!thread && $("#msgs .empty")) freshStart();
    if (after) after(null);
  };
  name.focus();
  if (x) name.select();
}

// Settings → Chats: your helpers, each to change or delete, and a new one
async function paintHelpers(box) {
  if (!box || !box.isConnected) return;
  await loadHelpers();
  const spot = box.contains(document.activeElement) ? spotOf(document.activeElement, box) : null;   // drawn anew:
  box.innerHTML = HELPERS.length ? HELPERS.map(x => `<div class="row hp-row"><div class="grow"><b>${icon(x.icon)}${esc(x.name)}</b><small>${esc(helperWords(x))}</small></div>
      <button class="btn ghost small" data-e="${esc(x.id)}">${esc(t("Change"))}</button><button class="btn ghost small" data-d="${esc(x.id)}">${esc(t("Delete"))}</button></div>`).join("")
    : `<p class="faint hp-none">${esc(t("No helpers yet."))}</p>`;
  const back = spotAgain(spot, box);                    // the keyboard stays on the same button
  if (back) back.focus();
  const again = () => { paintHelpers(box); paintRole(); };
  box.querySelectorAll("[data-e]").forEach(b => b.onclick = () => helperDialog(HELPERS.find(x => x.id === b.dataset.e), again));
  box.querySelectorAll("[data-d]").forEach(b => b.onclick = async () => {
    const x = HELPERS.find(y => y.id === b.dataset.d);
    if (!x || !confirm(t("Delete the helper «{name}»? Chats with it go on without a role.", { name: x.name }))) return;
    HELPERS = (await api.delete_helper(x.id)).items;
    if (newChatRole === x.id) newChatRole = "";
    await paintHelpers(box);
    paintRole();
    const add = box.parentElement && box.parentElement.querySelector("#hp-add");
    if (add) add.focus();                              // the row is gone: the keyboard stays near it
  });
}

// how long the model thinks in one chat: Quick, Medium (as usual, nothing stored) or Long (1.1.11b11)
const DEPTHS = [["quick", "Quick", "bolt", "Answers at once and briefly, without long thinking. For simple questions."],
  ["", "Medium", "bulb", "As usual: the model thinks as much as it needs."],
  ["deep", "Long thinking", "hourglass", "Thinks for a long time and checks itself. For hard tasks: math, code, plans. Slower."]];
let newChatDepth = "";
async function paintDepth() {
  const b = $("#depth-btn");
  if (!b) return;
  const depth = thread ? (await api.chat_depth(thread)).depth : newChatDepth;
  const d = DEPTHS.find(x => x[0] === depth) || DEPTHS[1];
  b.dataset.depth = d[0];
  b.querySelector(".role-ic").innerHTML = icon(d[2]);
  b.querySelector("span").textContent = d[0] ? t(d[1]) : t("Thinking");
  b.classList.toggle("none", !d[0]);
}
function depthMenu() {
  const old = $(".depth-menu");
  if (old) { old._close(); return; }
  const b = $("#depth-btn"), cur = b.dataset.depth || "";
  const m = h(`<div class="fold-menu depth-menu" role="menu" aria-label="${esc(t("How long to think in this chat"))}">
    <div class="fm-head"><b>${esc(t("How long to think in this chat"))}</b></div>
    ${DEPTHS.map(d => chipChoice(d[0], d[2], t(d[1]), t(d[3]), d[0] === cur)).join("")}</div>`);
  const close = chipMenu(m, b);
  m.querySelectorAll("button[data-a]").forEach(x => x.onclick = async () => {
    if (thread) await api.set_chat_depth(thread, x.dataset.a); else newChatDepth = x.dataset.a;
    close(true); paintDepth();
  });
}

async function paintFolder() {
  const b = $("#fold");
  if (!b) return;
  const f = await api.chat_folder(thread || 0);
  const path = newChatFolder !== undefined ? newChatFolder : f.path;
  const name = newChatFolder !== undefined ? (newChatFolder.split(/[\\/]/).filter(Boolean).pop() || newChatFolder) : f.name;
  b.querySelector("span").textContent = path ? (name || path) : t("No folder");
  b.classList.toggle("none", !path);
  b.classList.toggle("missing", newChatFolder === undefined && !!f.missing);   // !!: toggle(x, undefined) would flip it
  b.title = t("Working folder") + ": " + (path || t("No folder"));
  b.setAttribute("aria-label", b.title);
  b.dataset.path = path || "";
  b.dataset.def = f.default || "";
  b.dataset.own = newChatFolder !== undefined || f.own ? "1" : "";
}

function folderMenu() {
  const old = $(".dir-menu");
  if (old) { old._close(); return; }
  const b = $("#fold"), path = b.dataset.path, def = b.dataset.def;
  const defName = def ? def.split(/[\\/]/).filter(Boolean).pop() : "";
  const m = h(`<div class="fold-menu dir-menu" role="menu" aria-label="${esc(t("Working folder"))}">
    <div class="fm-head"><b>${esc(t("Working folder"))}</b><small>${esc(path || t("No folder"))}</small>
      <p>${esc(t("Lanterna can read and change files only in this folder."))}</p></div>
    <button role="menuitem" data-a="pick">${icon("folder")} ${esc(t("Choose another folder…"))}</button>
    ${path ? `<button role="menuitem" data-a="none">${icon("x")} ${esc(t("No folder for this chat"))}</button>` : ""}
    ${b.dataset.own && def !== path ? `<button role="menuitem" data-a="def">${icon("refresh")} ${esc(def ? t("Same as in Settings: {name}", { name: defName }) : t("Same as in Settings (none)"))}</button>` : ""}
    <div class="fm-row" hidden><input class="field" placeholder="${esc(t("Folder path"))}"><button class="btn primary small">${t("Save")}</button></div>
    <p class="sync-err fm-err"></p></div>`);
  const close = chipMenu(m, b);
  const errs = { not_found: t("There is no such folder."), too_broad: t("Choose a smaller folder: not a whole disk, your whole home folder or a system folder.") };
  const apply = async (p, followDefault) => {
    if (!thread) {                                       // no chat yet: remember it for the first message
      const chk = followDefault ? { ok: true } : (p ? await api.check_folder(p) : { ok: true, path: "" });
      if (!chk.ok) { m.querySelector(".fm-err").textContent = errs[chk.error] || chk.error; return; }
      newChatFolder = followDefault ? undefined : chk.path;
    } else {
      const r = await api.set_chat_folder(thread, p, !!followDefault);
      if (!r.ok) { m.querySelector(".fm-err").textContent = errs[r.error] || r.error; return; }
    }
    close(true); paintFolder();
  };
  m.querySelectorAll("[data-a]").forEach(x => x.onclick = async () => {
    const a = x.dataset.a;
    if (a === "none") return apply("", false);
    if (a === "def") return apply("", true);
    const r = await api.choose_folder(path || def || "");
    if (r.error === "no_dialog") {                          // browser mode: type the path
      const row = m.querySelector(".fm-row"); row.hidden = false;
      const inp = row.querySelector("input"); inp.value = path || ""; inp.focus();
      row.querySelector("button").onclick = () => apply(inp.value.trim(), false);
      inp.onkeydown = e => { if (e.key === "Enter") apply(inp.value.trim(), false); };
      return;
    }
    if (r.ok) return apply(r.path, false);
    if (r.error !== "cancelled") m.querySelector(".fm-err").textContent = errs[r.error] || r.error;
  });
}

// ---------------------------------------------------------------- code mode (coder.py)
let newChatCode = false, codeSeen = 0;
async function paintCode() {
  const b = $("#code-btn");
  if (!b) return;
  const on = thread ? (thread > 0 && (await api.chat_code(thread)).on) : newChatCode;
  b.classList.toggle("none", !on);
  b.classList.toggle("on", !!on);
  b.setAttribute("aria-pressed", on ? "true" : "false");
  b.title = t(on ? "Code mode is on: Lanterna works as a coder in this chat's folder. Press to turn it off."
    : "Code mode: Lanterna reads, changes and runs the code in a project folder you pick, and checks its work.");
  document.body.classList.toggle("code-on", !!on);
}
async function toggleCode() {
  if (thread < 0) return toast(t("Code mode doesn't work in a private chat."));
  const b = $("#code-btn"), on = !b.classList.contains("on");
  if (thread) await api.set_chat_code(thread, on); else newChatCode = on;
  await paintCode();
  if (on) {
    toast(t("Code mode is on. Lanterna works only inside the chosen folder; pushing, publishing, deleting and anything outside it always ask."));
    if (!$("#fold").dataset.path) folderMenu();        // a coder needs the project's folder first
  }
}
const shortCmd = c => { const s = String(c || "").split(/\s+/).join(" "); return s.length > 70 ? s.slice(0, 69) + "…" : s; };
function diffHtml(d) {
  return String(d || "").split("\n").map(l => {
    const k = l.startsWith("@@") ? "dh" : l.startsWith("+") ? "da" : l.startsWith("-") ? "dd" : l.startsWith("…") ? "dm" : "";
    return `<span${k ? ` class="${k}"` : ""}>${esc(l) || " "}</span>`;
  }).join("\n");
}
const CODE_WHY = { publish: "It sends code out of this computer (push, publishing, deploying).", delete: "It deletes files.",
  outside: "It reaches outside the project's folder.", inline: "It runs code written right in the command, which can do anything.",
  unknown: "Lanterna doesn't know this command well, so it asks once in this chat.",
  fresh: "It runs a file Lanterna has just written, which you haven't seen yet.",
  force: "It overwrites what is already on the server (a forced push), so it asks every time." };
function codeCardExtra(k, d) {
  if (k === "code_run") {
    return `<pre class="cc-prev cc-cmd">${esc(d.cmd || "")}</pre>
      ${(d.why || []).map(w => `<div class="cc-meta cc-warn">${icon("warn")}${esc(t(CODE_WHY[w] || w))}</div>`).join("")}
      ${d.background ? `<div class="cc-meta">${esc(t("It keeps running in the background (a server or a watcher)."))}</div>` : ""}
      ${d.goes_on ? `<div class="cc-meta">${esc(t("After your OK, commands like «{p}» go on in this chat without asking.", { p: d.prefix }))}</div>` : ""}
      <div class="cc-meta">${esc(t("What a command changes can't be undone by Lanterna."))}</div>`;
  }
  return `<div class="cc-meta">+${d.add || 0} −${d.del || 0}</div>${d.diff ? `<pre class="cc-prev cl-diff">${diffHtml(d.diff)}</pre>` : ""}
    <div class="cc-meta">${esc(t("The old text is kept: «Undo changes» under the answer puts it back."))}</div>`;
}
function codeLogHtml(evs, turn) {
  const rows = evs.map(e => {
    if (e.k === "edit" || e.k === "write") {
      const what = e.k === "write" ? (e.new ? t("Created") : t("Rewrote")) : t("Changed");
      return `<details class="cl-item cl-file"><summary>${icon(e.new ? "plus" : "edit")}<span class="cl-what">${esc(what)}</span><code>${esc(e.path || "")}</code>
        <span class="cl-n"><b class="da">+${e.add || 0}</b> <b class="dd">−${e.del || 0}</b></span></summary>${e.diff ? `<pre class="cl-diff">${diffHtml(e.diff)}</pre>` : ""}</details>`;
    }
    if (e.k === "run") {
      const st = e.bg ? `<span class="cl-st">${esc(t("in the background"))}</span>` : e.code === 0 ? `<span class="cl-st ok">✓ ${e.s != null ? esc(e.s + " s") : ""}</span>`
        : `<span class="cl-st bad">${e.code == null ? esc(t("stopped")) : esc(t("exit code {n}", { n: e.code }))}</span>`;
      return `<details class="cl-item cl-run"${e.code != null && e.code !== 0 ? " open" : ""}><summary>${icon("code")}<code class="cl-cmd">${esc(e.cmd || "")}</code>${st}</summary>
        ${e.out ? `<pre class="cl-out">${esc(e.out)}</pre>` : ""}</details>`;
    }
    if (e.k === "stop") return `<div class="cl-item cl-stop">${icon("stop")}<span>${esc(t("Stopped: {c}", { c: shortCmd(e.cmd) }))}</span></div>`;
    return "";
  }).join("");
  const changed = evs.filter(e => e.k === "edit" || e.k === "write").length;
  return `<div class="code-log">${rows}${changed && turn ? `<div class="cl-foot"><button class="btn ghost small" data-undo="${esc(turn)}">${icon("undo")} ${esc(t("Undo changes"))}</button>
    <small class="muted">${esc(t("{n} files changed in this answer", { n: new Set(evs.filter(e => e.path).map(e => e.path)).size }))}</small></div>` : ""}</div>`;
}
function putCodeLog(bot, evs, turn) {
  const body = bot.querySelector(".body"), md_ = bot.querySelector(".md");
  if (!body || !md_) return;
  const open = new Set([...bot.querySelectorAll(".code-log details[open]")].map(x => [...x.parentNode.children].indexOf(x)));
  const old = bot.querySelector(".code-log");
  const el = h(codeLogHtml(evs, turn));
  [...el.children].forEach((x, i) => { if (open.has(i) && x.tagName === "DETAILS") x.open = true; });
  if (old) old.replaceWith(el); else md_.before(el);
  const u = el.querySelector("[data-undo]");
  if (u) u.onclick = async () => {
    const files = (await api.code_undo_files(thread, u.dataset.undo)).files || [];
    if (!files.length) { toast(t("Nothing to undo here: these changes were already undone.")); return; }
    if (!confirm(t("Put these files back as they were before this answer?\n{files}\nWhat its commands changed stays.", { files: files.join("\n") }))) return;
    const r = await api.code_undo(thread, u.dataset.undo);
    if (r.ok) { toast(t("Undone: {n} files are back as they were.", { n: r.files.length })); openThread(thread); }
    else toast(t("Nothing to undo here: these changes were already undone."));
  };
}

// ---------------------------------------------------------------- confirmation cards
const ACT_KEYS = { write_new: "Create {path}", write_replace: "Rewrite {path}", write_append: "Add to {path}",
  mkdir: "Create the folder {path}", move: "Move {path} → {to}", drive_folder: "Create the folder {name} in Google Drive",
  drive_upload: "Upload {path} to Google Drive", drive_text: "Save {name} to Google Drive",
  github_push: "Push {count} files to {repo}", github_new_repo: "Create the repository {name} on GitHub",
  pc_sort: "Sort {count} files in {place}", pc_move: "Move {count} items to {to}", pc_rename: "Rename {path} → {to}",
  pc_mkdir: "Create the folder {path}", pc_write: "Create {path} in {place}", auto_on: "Let Lanterna act on its own in this chat for {count} min", pc_trash: "Move {count} items to the Recycle Bin",
  app_install: "Install {name}", app_upgrade: "Update {name}", app_uninstall: "Remove {name}", app_add: "Add {to} to {name}",
  model_remove: "Remove the model {name} from Ollama", game_remove: "Remove the game {name} (Steam)", space_on: "Turn on Help free up disk space",
  sys_power: "Switch the power plan to {name}", mcp_call: "Use {name}",
  mail_sort: "Sort {count} emails into folders", mail_draft: "Save a draft to {name}", mail_send: "Send an email to {name}",
  fix_rename: "Rename {path} → {to} in {name}", fix_setting: "Change {key} in {name}", fix_aside: "Turn off mods of {name} ({count})",
  fix_verify: "Check the files of {name} in Steam", fix_dns: "Clear the DNS cache", fix_proxy: "Turn off the proxy",
  fix_printer: "Make {name} the default printer", fix_queue: "Clear the print queue of {name}",
  fix_sound: "Send the sound to {name}", fix_unmute: "Turn on the sound of {name}", fix_sound_restart: "Restart the sound service",
  video_playlist: "Download {count} videos from «{name}»", code_run: "Run the command «{name}»", code_edit: "Change {path}" };
const placeName = p => p ? t(p.charAt(0).toUpperCase() + p.slice(1)) : "";
function actKey(c) {
  const d = c.details || {};
  if (c.kind === "fix_cache") return d.driver ? "Clear the shader cache" : "Clear the cache of {name}";
  if (c.kind === "code_write") return d.new ? "Create {path}" : "Rewrite {path}";
  if (c.kind === "fix_unmute" && d.mic) return "Turn on the microphone {name}";   // an output and a mic share names
  if (c.kind === "sys_theme") return d.theme === "dark" ? "Switch to the dark theme" : "Switch to the light theme";
  if (c.kind === "sys_startup") return d.on ? "Start {name} with the computer" : "Don't start {name} with the computer";
  if (c.kind === "sys_look") return (d.count || 1) === 1 ? "Change: {name}" : "Change {count} settings of the look";
  return ACT_KEYS[c.kind] || "Change";
}
const cardIcon = k => k.startsWith("code_") ? "code" : k === "auto_on" ? "auto" : k === "sys_look" ? "palette" : k === "model_remove" || k === "game_remove" ? "trash" : k === "space_on" ? "chart" : k === "mcp_call" ? "puzzle" : k.startsWith("mail_") ? "mail" : k.startsWith("github_") ? "branch" : k.startsWith("drive_") ? "cloud" : k === "pc_trash" ? "trash" :
  k === "fix_cache" ? "trash" : k.startsWith("fix_") ? "wrench" : k === "video_playlist" ? "film" : k.startsWith("pc_") ? "folder" : k.startsWith("app_") ? "package" : k.startsWith("sys_") ? "gear" : "file";

// a fix card (fixit): why, where, what changes and what Undo does; the same as fix_card_lines in app.py
const FIX_PLACES = { install: "The program's folder", local: "Its folder in AppData\\Local", roaming: "Its folder in AppData\\Roaming",
  locallow: "Its folder in AppData\\LocalLow", mygames: "Its folder in Documents\\My Games", documents: "Its folder in Documents",
  steam_shaders: "Steam's shader cache", nvidia_cache: "The NVIDIA driver's shader cache", amd_cache: "The AMD driver's shader cache",
  d3d_cache: "The DirectX shader cache", intel_cache: "The Intel driver's shader cache",
  config: "Its settings folder", data: "Its data folder", cache: "Its cache folder", mesa_cache: "The Mesa driver's shader cache" };
const FIX_TEXT = { fix_rename: "Undo puts the old name back.", fix_setting: "The old file is kept: Undo puts it back.",
  fix_aside: "They go to the folder {to} next to them: Undo puts them back.",
  fix_cache: "It goes to the Recycle Bin, and a new one is made (the first start may take a little longer).",
  fix_verify: "Steam checks the game's files and downloads again what is missing or changed. Mods that replaced the game's files may be undone.",
  fix_dns: "Windows forgets the addresses of sites it remembered and asks for them again. Nothing else changes.",
  fix_proxy: "Programs will connect to the internet directly. Undo turns the proxy back on.",
  fix_printer: "Windows stops choosing the default printer by itself. Undo puts the old one back.",
  fix_queue: "The stuck print jobs are removed: print what you need again. This can't be undone.",
  fix_cache_linux: "It goes to the Trash, and a new one is made (the first start may take a little longer).",
  fix_printer_linux: "It becomes your default printer. Undo puts the old one back.",
  fix_sound: "Programs play their sound there from now on. Undo puts the old output back.",
  fix_unmute: "Undo puts the volume back as it was.",
  fix_sound_restart: "The sound service starts again: the sound stops for a moment, and a program that was playing may need to start again. Nothing else changes." };
const fixPlace = p => t(FIX_PLACES[String(p || "").replace(/\d+$/, "")] || "The program's folder");
function fixExtra(k, d) {
  const line = s => `<div class="cc-meta">${esc(s)}</div>`;
  const where = `<span class="cc-fold">${icon("folder")}${esc(fixPlace(d.place))}</span>`;
  let out = d.why ? `<p class="cc-desc">${esc(t("Reason: {r}", { r: d.why }))}</p>` : "";
  if (k === "fix_rename") {
    out += `<div class="cc-meta">${where}</div><pre class="cc-prev">${esc(d.path || "")}\n→ ${esc(d.to || "")}</pre>`;
  } else if (k === "fix_setting") {
    out += `<div class="cc-meta">${where} · ${esc(d.path || "")}</div><pre class="cc-prev">${esc((d.section ? `[${d.section}]\n` : "") +
      `${d.key || ""} = ${d.from || "—"}\n→ ${d.key || ""} = ${d.to || ""}`)}</pre>`;
  } else if (k === "fix_aside") {
    out += `<div class="cc-meta">${where}</div><div class="cc-lbl">${t("Files")}</div>${fileList(d.files || [], d.count)}`;
  } else if (k === "fix_cache") {
    const p = String(d.path || ""), inside = p.startsWith(d.place + "/") ? p.slice(d.place.length + 1) : "";
    out += `<div class="cc-meta">${where}${inside ? " · " + esc(inside) : ""}${d.size ? " · " + esc(sizeStr(d.size)) : ""}</div>`;
  } else if ((k === "fix_proxy" && d.server) || ((k === "fix_printer" || k === "fix_sound") && d.was)) {
    out += line(t("Now: {x}", { x: d.server || d.was }));
  } else if (k === "fix_unmute" && d.volume != null) {
    out += line(t("Now: {x}", { x: `${d.volume}%${d.muted ? " 🔇" : ""}${d.to ? ` → ${d.to}%` : ""}` }));
  }
  const key = d.linux && FIX_TEXT[k + "_linux"] ? k + "_linux" : k;   // the same text as Linux's in fix_card_lines
  return out + (FIX_TEXT[key] ? line(t(FIX_TEXT[key], { to: d.to || "" })) : "");
}

const BROWSER_KEYS = { open: "Open {url} in Chrome", go: "Go to {url} in Chrome", read: "Look at {site} in Chrome",
  click: "Click «{target}» on {site}", hover: "Point at «{target}» on {site}", type: "Type on {site}",
  key: "Press {keys} on {site}", scroll: "Scroll the page on {site}", drag: "Drag on the page on {site}",
  fill: "Fill in fields on {site} ({count})", js: "Run a script on {site}", close: "Close the tab «{target}»",
  upload: "Give {file} to {site}", download: "Download {file}" };
const BROWSER_WHY = { send: "It sends, publishes or confirms something.", delete: "It deletes or removes something.",
  download: "It downloads a file to this computer.", form: "It sends a form.",
  access: "It gives a site access to your account or data.", install: "It installs something.",
  login: "It signs in to a site.", local: "It opens a page of this computer or of the home network.",
  upload: "It gives a file from this computer to the site.", script: "The script can change the page or send data.",
  shortcut: "A key that can do something on this site (send, delete…).", close: "It closes a tab Lanterna didn't open.",
  risky_site: "A bank, payment, crypto or government site." };
const MODE_NAME = { ask: "Ask first", semi: "Semi-automatic", full: "Automatic" };
function browserTitle(d) {
  let act = d.action || "";
  if (act === "double_click" || act === "right_click") act = "click";
  const key = act === "click" && !d.target ? "Click on {site}" : act === "close" && !(d.target || d.title) ? "Close a tab"
    : BROWSER_KEYS[act] || "Do this in Chrome";
  const short = String(d.url || "").replace(/^https?:\/\/(www\.)?/, "").replace(/\/$/, "");
  return t(key, { url: short.length > 60 ? short.slice(0, 60) + "…" : short, site: d.site || "", target: String(d.target || d.title || "").slice(0, 60),
    keys: d.keys || "", count: d.count || (d.fields || []).length, file: d.file || "" });
}
function browserCard(c) {
  const d = c.details || {};
  let body = d.reason && BROWSER_WHY[d.reason] ? `<p class="cc-desc">${esc(t(BROWSER_WHY[d.reason]))}</p>` : "";
  if (d.url && !["open", "go", "download"].includes(d.action)) body += `<div class="cc-meta">${esc(String(d.url).slice(0, 160))}</div>`;
  if (d.action === "download" && d.url) body += `<div class="cc-meta">${esc(t("From {site}", { site: d.site || "" }))}${d.size ? " · " + esc(typeof d.size === "number" ? bytes(d.size) : sizeStr(d.size)) : ""}</div>`;
  if (d.text) body += `<div class="cc-lbl">${esc(t("Text"))}</div><pre class="cc-prev">${esc(d.text)}</pre>`;
  if ((d.fields || []).length) body += `<div class="cc-lbl">${esc(t("Fields"))}</div><pre class="cc-prev">${esc(d.fields.join("\n"))}</pre>`;
  if (d.code) body += `<div class="cc-lbl">${esc(t("Script"))}</div><pre class="cc-prev">${esc(d.code)}</pre>`;
  if (d.file && d.action === "upload") body += `<div class="cc-meta">${esc(t("File: {f}", { f: d.file }))}</div>`;
  body += `<div class="cc-meta">${esc(t("Mode: {m} · Settings → Chrome", { m: t(MODE_NAME[d.mode] || "Ask first") }))}</div>`;
  const el = h(`<div class="cc browser-cc"><div class="cc-h">${icon("globe", "i cc-ic")}<b>${esc(browserTitle(d))}</b></div>${body}
    <div class="cc-foot"><span class="cc-q">${t("Lanterna waits for your answer.")}</span>
      <button class="btn ghost small" data-a="no">${t("Don't allow")}</button>
      ${d.site_ok ? `<button class="btn ghost small" data-a="site">${t("Allow on this site")}</button>` : ""}
      <button class="btn primary small" data-a="yes">${t("Allow")}</button></div></div>`);
  const foot = el.querySelector(".cc-foot");
  const done = r => {
    el.classList.add("st-" + (r.state === "done" ? "done" : r.state === "cancelled" ? "cancelled" : "expired"));
    const site = ((r.details || {}).chosen || d.chosen) === "site";
    foot.innerHTML = `<span class="cc-q">${r.state === "done" ? `${icon("check", "i ok-ic")}<span class="ok">${esc(t(site ? "Allowed on {site}" : "Allowed", { site: d.site || "" }))}</span>`
      : r.state === "cancelled" ? `${icon("x")}<span>${esc(t("Not allowed"))}</span>` : `${icon("info")}<span>${esc(t("This card has expired. Ask again."))}</span>`}</span>`;
  };
  if (c.state !== "pending") done(c);
  el.querySelectorAll("[data-a]").forEach(b => b.onclick = async () => {
    el.querySelectorAll("[data-a]").forEach(x => x.disabled = true);
    const a = b.dataset.a;
    const r = await (a === "yes" ? api.action_confirm(c.id) : a === "site" ? api.action_confirm_site(c.id) : api.action_cancel(c.id));
    done(a === "site" && r.state === "done" ? { ...r, details: { chosen: "site" } } : r);
  });
  return el;
}

function actCard(c) {
  if (c.kind === "browser_act") return browserCard(c);
  const d = c.details || {};
  let to = d.to || "";
  if (c.kind === "pc_move" && d.to_place) to = placeName(d.to_place) + (to && to !== "." ? "/" + to : "");
  if (c.kind === "app_add") to = (d.parts || []).map(p => t(p)).join(", ");
  const fix = c.kind.startsWith("fix_");                // its places are Lanterna's words, its name is a program's
  const path = c.kind === "fix_rename" ? String(d.path || "").split(/[\\/]/).pop() : d.path || "";
  const cmdName = c.kind === "code_run" ? shortCmd(d.cmd) : null;      // a command is its own words, never translated
  const title = t(actKey(c), { path, to, name: cmdName !== null ? cmdName : fix ? d.name || "" : t(d.name || ""), repo: d.repo || "", key: d.key || "",
    count: c.kind === "auto_on" ? d.minutes : d.count || 0, place: fix ? "" : placeName(d.place) });
  const meta = [];
  let fold = "";                                       // the folder a file goes to, with its icon before the other details
  const gh = c.kind.startsWith("github_");
  let extra = "";
  if (c.kind === "github_push") {
    meta.push(d.branch ? t("branch {b}", { b: d.branch }) : t("main branch"));
    meta.push(bytes(d.size));
    extra = `<div class="cc-lbl">${t("Commit message")}</div><pre class="cc-prev">${esc(d.message || "")}</pre>
      <div class="cc-meta">${esc(t("Co-author: Lanterna Assistant"))}</div>
      <div class="cc-lbl">${t("Files")}</div>${fileList(d.files || [], d.count)}
      ${(d.skipped || []).length ? `<div class="cc-meta sync-err">${esc(t("Left out (look like passwords or keys, or too big):"))} ${esc(d.skipped.join("; "))}</div>` : ""}`;
  } else if (c.kind === "github_new_repo") {
    meta.push(t(d.private ? "private" : "public"));
    extra = `<div class="cc-meta">${esc(t("Confirm opens GitHub with the form filled in: press “Create repository” there, then add it to Lanterna."))}</div>`;
  } else if (c.kind === "mail_sort") {
    extra = `${groupRows(d.groups || [], d.count, "mail")}
      <div class="cc-meta">${esc(t("Missing folders (in Gmail: labels) are created. Nothing is deleted."))}</div>`;
  } else if (c.kind === "mail_send" || c.kind === "mail_draft") {
    meta.push(t(c.kind === "mail_send" ? "The whole letter, as it will be sent:" : "The draft:"));
  } else if (c.kind === "pc_sort") {
    meta.push(bytes(d.size));
    extra = `${groupRows(d.groups || [], d.count)}
      ${d.skipped ?`<div class="cc-meta">${esc(t("{n} files still downloading are left alone.", { n: d.skipped }))}</div>` : ""}
      <div class="cc-meta">${esc(t("You can undo the sort afterwards."))}</div>`;
  } else if (c.kind === "pc_move" || c.kind === "pc_trash") {
    meta.push(bytes(d.size));
    extra = `${d.rule ? `<div class="cc-meta">${esc(t("Which files: {r}", { r: d.rule }))}</div>` : ""}
      <div class="cc-lbl">${t("Files")}</div>${fileList(d.files || [], d.count)}
      ${d.skipped ? `<div class="cc-meta">${esc(t("{n} files still downloading are left alone.", { n: d.skipped }))}</div>` : ""}
      ${d.claimed ? `<div class="cc-meta">${esc(t("Already on another card: {n}", { n: d.claimed }))}</div>` : ""}
      ${d.reason ? `<div class="cc-meta">${esc(t("Reason: {r}", { r: d.reason }))}</div>` : ""}
      ${c.kind === "pc_trash" ? `<div class="cc-meta">${esc(t("They go to the Recycle Bin: you can restore them from there."))}</div>` : ""}`;
  } else if (c.kind.startsWith("app_")) {
    if (d.publisher) meta.push(t("Publisher: {p}", { p: d.publisher }));
    if (d.version) meta.push(t("Version {v}", { v: d.version }));
    meta.push(t("from {s}", { s: d.source || "" }));
    extra = `${d.description ? `<p class="cc-desc">${esc(d.description)}</p>` : ""}
      ${(d.parts || []).length ? `<div class="cc-meta">${esc(t("Parts: {p}", { p: d.parts.map(p => t(p)).join(", ") }))}</div>` : ""}
      ${(d.notes || []).map(n => `<div class="cc-meta">${esc(t(n))}</div>`).join("")}
      <div class="cc-lbl">${t("Command")}</div><pre class="cc-prev">${esc(d.command || "")}</pre>
      ${d.admin ? `<div class="cc-meta">${esc(t(d.source === "winget" ? "Windows may ask for administrator rights." : "The system will ask for your password."))}</div>` : ""}`;
  } else if (c.kind === "sys_startup") {
    extra = `<pre class="cc-prev">${esc(d.command || "")}</pre><div class="cc-meta">${esc(t("It can be turned back on the same way."))}</div>`;
  } else if (c.kind === "mcp_call") {
    meta.push(t("MCP server: {s}", { s: d.server || "" }), t(d.kind === "http" ? "a web address" : "a program on this computer"));
    if (d.home) extra = `<div class="cc-meta">${esc(t("This changes something in your home."))}</div>`;
    meta.push(t("What goes to the server:"));
  } else if (c.kind === "sys_look") {
    extra = `<pre class="cc-prev">${esc((d.changes || []).map(x => `${t(x.label)}: ${t(x.from) || "—"} → ${t(x.to)}`).join("\n"))}</pre>
      <div class="cc-meta">${esc(t("The old values are kept: Undo puts them back."))}</div>`;
  } else if (c.kind === "auto_on") {
    extra = `${d.plan ? `<p class="cc-desc">${esc(d.plan)}</p>` : ""}<div class="cc-meta">${esc(t("Without asking: files and folders (deleting only to the Recycle Bin), the look and settings, installing programs from the catalog. Still asks: removing programs, mail, GitHub, Google Drive, other services. Every change is in What Lanterna did, with Undo. You can stop it any time."))}</div>`;
  } else if (c.kind === "model_remove") {
    extra = `<div class="cc-meta">${esc(t("Frees {s}. It can be downloaded again later in Settings → Local models.", { s: sizeStr(d.size) }))}</div>`;
  } else if (c.kind === "game_remove") {
    extra = `<div class="cc-meta">${esc(t("Steam asks once more, then removes it: about {s} is freed. Steam can download it again later.", { s: sizeStr(d.size) }))}</div>`;
  } else if (c.kind === "space_on") {
    extra = `<div class="cc-meta">${esc(t("Lanterna can show what takes up space (big and old files, old installers, the Recycle Bin) and warns you when the disk is almost full. Removing goes only to the Recycle Bin."))}</div>`;
  } else if (c.kind === "sys_theme" || c.kind === "sys_power") {
    if (d.was) meta.push(t("Now: {x}", { x: t(d.was) }));
  } else if (fix) {
    extra = fixExtra(c.kind, d);
  } else if (c.kind.startsWith("code_")) {
    fold = String(d.folder || "").split(/[\\/]/).filter(Boolean).pop() || "";
    extra = codeCardExtra(c.kind, d);
  } else if (c.kind === "video_playlist") {         // the videos of the playlist, and where they go
    const more = (d.total || 0) > (d.count || 0) ? t("Only the first {count} of {total}.", { count: d.count, total: d.total }) + " " : "";
    const where = d.audio ? "Into a folder of its own in Downloads, only the sound (MP3)." : "Into a folder of its own in Downloads, up to 1080p (MP4).";
    extra = `${fileList(d.files || [], d.count || 0, d.audio ? "music" : "film")}<div class="cc-meta">${esc(more + t(where))}</div>`;
  } else if (c.kind.startsWith("drive_")) {
    if (d.folder !== undefined) meta.push(d.folder ? t("Folder in Google Drive: {f}", { f: d.folder }) : t("Folder in Google Drive: My Drive"));
    if (c.kind === "drive_text") meta.push(d.doc ? t("as a Google Doc") : t("as a text file"));
    if (d.size != null) meta.push(bytes(d.size));
  } else {
    if (d.folder) fold = d.folder.split(/[\\/]/).filter(Boolean).pop();
    if (d.doc) meta.push(d.doc === "odt" ? t("a LibreOffice document (headings, lists and bold become real formatting)")
      : t("a Word document (headings, lists and bold become real formatting)"));
    if (d.chars != null) meta.push(t("{n} characters", { n: d.chars }));
  }
  const cut = d.cut !== undefined ? d.cut : (d.chars || 0) > 1500;    // mail says it itself (the subject is apart)
  const prev = d.preview ? `<pre class="cc-prev">${esc(d.preview)}${cut ? "\n…" : ""}</pre>` : "";
  const el = h(`<div class="cc"><div class="cc-h">${icon(cardIcon(c.kind), "i cc-ic")}<b>${esc(title)}</b></div>
    ${fold || meta.length ? `<div class="cc-meta">${fold ? `<span class="cc-fold">${icon("folder")}${esc(fold)}</span>${meta.length ? " · " : ""}` : ""}${esc(meta.join(" · "))}</div>` : ""}${prev}${extra}
    <div class="cc-foot"><span class="cc-q">${t("Lanterna will do this only after you confirm.")}</span>
      <button class="btn ghost small" data-a="no">${t("Cancel")}</button><button class="btn primary small" data-a="yes">${t("Confirm")}</button></div></div>`);
  const foot = el.querySelector(".cc-foot");
  const done = r => {
    el.classList.add("st-" + (["done", "cancelled", "failed"].includes(r.state) ? r.state : "expired"));   // the card's colour follows
    const link = (r.result || "").includes("|https://") ? r.result.split("|")[1] : "";
    const msg = r.state === "done" ? `${icon("check", "i ok-ic")}<span class="ok">${esc((r.text || t("Done")).replace(/ — https:\/\/\S+$/, ""))}</span>`
      : r.state === "cancelled" ? `${icon("x")}<span>${esc(t("Cancelled"))}</span>`
      : r.state === "failed" ? `${icon("warn", "i no-ic")}<span class="ok">${esc(t("Couldn't do it: {error}", { error: r.result }))}</span>`
      : `${icon("info")}<span>${esc(t("This card has expired. Ask again."))}</span>`;
    const inst = c.kind === "github_new_repo" && r.state === "done" && d.install
      ? `<button class="btn primary small" data-inst>${t("Add it to Lanterna")} ${icon("ext")}</button>` : "";
    const own = (r.auto || c.auto || d.auto) && r.state === "done" ? `<span class="muted">· ${esc(t("on its own; Undo is in What Lanterna did"))}</span>` : "";
    if (c.kind === "auto_on" && r.state === "done") paintAuto();
    foot.innerHTML = `<span class="cc-q">${msg}${own}</span>${link && c.kind !== "github_new_repo" ? `<button class="btn ghost small" data-open>${t(gh ? "Open on GitHub" : "Open in Google Drive")} ${icon("ext")}</button>` : ""}${inst}`;
    const o = foot.querySelector("[data-open]");
    if (o) o.onclick = () => api.open_url(link);
    const ins = foot.querySelector("[data-inst]");
    if (ins) ins.onclick = () => api.open_url(d.install);
    const undo = c.kind === "pc_sort" && r.state === "done" && d.undo;
    if (undo && !foot.querySelector("[data-undo]")) {
      const b = h(`<button class="btn ghost small" data-undo>${t("Undo")}</button>`);
      foot.appendChild(b);
      b.onclick = async () => { b.disabled = true; const u = await api.pc_undo(d.undo); b.replaceWith(h(`<span class="cc-q">${u.ok ? icon("undo") : icon("warn", "i no-ic")}<span>${esc(u.text)}</span></span>`)); };
    }
  };
  if (c.state !== "pending") done(c);
  el.querySelectorAll("[data-a]").forEach(b => b.onclick = async () => {
    el.querySelectorAll("[data-a]").forEach(x => x.disabled = true);
    if (b.dataset.a === "yes") foot.querySelector(".cc-q").innerHTML = `<span class="spinner"></span>${t(c.kind.startsWith("app_") ? "Installing… this can take a few minutes." : "Working…")}`;
    done(await (b.dataset.a === "yes" ? api.action_confirm(c.id) : api.action_cancel(c.id)));
  });
  return el;
}

// ---------------------------------------------------------------- Settings → Chrome and the modes
const PC_MODE_NOTE = {
  ask: "A card before every change: nothing happens until you confirm it.",
  semi: "Changes that can be undone (files and folders, the look and settings, installing from the catalog) happen at once. Mail, GitHub, Google Drive, removing programs and other services still ask.",
  full: "No cards: Lanterna does the changes at once. Every change is in What Lanterna did." };
const CODE_MODE_NOTE = {
  ask: "A card before every command and every change of a file.",
  semi: "Files change at once (Undo puts them back). A command asks once; after your OK the same kind of command goes on by itself in that chat.",
  full: "Commands and changes go on by themselves; only what always asks shows a card." };
const CHROME_MODE_NOTE = {
  ask: "A card before every action in Chrome. «Allow on this site» lets ordinary actions there go on without asking.",
  semi: "Reading, clicking, typing and scrolling go on at once. Sending, publishing, deleting, downloads and giving access ask first.",
  full: "No cards in Chrome. Lanterna still never types passwords or card details, never buys or pays, never makes accounts or solves CAPTCHAs." };
const modeSeg = (id, cur) => `<div class="seg" id="${id}">${MODES.map(([m, l]) => `<button data-m="${m}" class="${m === cur ? "on" : ""}" aria-pressed="${m === cur}">${esc(t(l))}</button>`).join("")}</div>`;
function paintModeSeg(seg, cur) {
  seg.querySelectorAll("[data-m]").forEach(b => { b.classList.toggle("on", b.dataset.m === cur); b.setAttribute("aria-pressed", b.dataset.m === cur); });
}

async function chromeSettings(box) {
  if (!box || !box.isConnected) return;
  const st = await api.browser_status();
  const steps = ["Open chrome://extensions in Chrome and turn on Developer mode (top right).",
    "Press «Load unpacked» and choose the folder the button below opens.",
    "Pin Lanterna on Chrome's toolbar: its button (or Alt+L) opens Lanterna next to the page.",
    "Leave Developer mode on: without it Chrome turns off extensions loaded from a folder, Lanterna's too."];
  const state = st.connected ? t("Connected: {b}", { b: st.browser || "Chrome" }) : st.listening ? t("Not connected yet") : t("Off");
  const list = (items, kind) => items.length ? `<div class="site-list">${items.map(x => `<span class="site">${esc(x)}<button data-rm="${esc(x)}" data-k="${kind}" title="${esc(t("Remove"))}" aria-label="${esc(t("Remove"))}">${icon("x")}</button></span>`).join("")}</div>`
    : `<p class="faint" style="margin:4px 0 0;font-size:13px">${esc(t(kind === "allow" ? "None yet." : "None."))}</p>`;
  box.innerHTML = `
    <label class="check" style="margin-top:0"><input type="checkbox" id="br-on" ${st.on ? "checked" : ""}>
      <span><b>${t("Let Lanterna work in Chrome")}</b><small>${t("With Lanterna's extension it can read pages, click, type and fill forms in your Chrome, in the tabs you see. Lanterna must be running (in the tray is enough).")}</small></span></label>
    <div class="card chrome-card"><div class="row"><div class="grow"><b>${esc(state)}</b>${st.connected && st.tab ? `<small>${esc(t("Tab in front: {t}", { t: st.tab.title || st.tab.url || "" }))}</small>` : ""}</div>
      ${!st.connected && st.listening ? `<button class="btn ghost small" id="br-pair">${t("Connect Chrome")}</button>` : ""}
      <button class="btn ghost small" id="br-folder">${icon("folder")} ${t("Open the extension's folder")}</button></div>
      ${st.connected ? "" : `<ol class="steps">${steps.map(x => `<li>${esc(t(x))}</li>`).join("")}</ol>`}</div>
    <div class="mode-set"><b>${t("How much Lanterna asks first in Chrome")}</b>${modeSeg("br-mode", st.mode)}
      <small class="muted">${esc(t(CHROME_MODE_NOTE[st.mode] || CHROME_MODE_NOTE.semi))}</small>
      <label class="check"><input type="checkbox" id="br-linked" ${st.linked ? "checked" : ""}>
        <span><b>${t("The same as on the computer")}</b><small>${t("One mode for changes on this computer and for Chrome.")}</small></span></label></div>
    <div class="cc-lbl">${t("Sites allowed without asking (Ask first mode)")}</div>${list(st.sites || [], "allow")}
    <div class="cc-lbl" style="margin-top:10px">${t("Sites Lanterna never touches")}</div>${list(st.never || [], "never")}
    <div class="keyrow" style="margin-top:6px"><div class="wrap"><input class="field" id="br-never" maxlength="100" placeholder="${esc(t("for example: mybank.com"))}"></div>
      <button class="btn ghost" id="br-never-add" title="${esc(t("Add"))}" aria-label="${esc(t("Add"))}">${icon("plus")}</button></div>`;
  $("#br-on", box).onchange = async e => { S = await api.save_settings({ browser_on: e.target.checked }); chromeSettings(box); };
  $("#br-folder", box).onclick = async () => { const r = await api.browser_folder(); if (!r.ok) toast(t("Couldn't do it: {error}", { error: r.error || "" })); };
  const pair = $("#br-pair", box);
  if (pair) pair.onclick = async () => { await api.browser_pair(); toast(t("Lanterna lets a new Chrome connect for the next 2 minutes: open Lanterna's panel in Chrome.")); };
  $("#br-linked", box).onchange = async e => { S = await api.save_settings({ modes_linked: e.target.checked }); chromeSettings(box); };
  $("#br-mode", box).querySelectorAll("[data-m]").forEach(b => b.onclick = async () => {
    S = await api.save_settings({ browser_mode: b.dataset.m });
    chromeSettings(box);
    const pc = document.querySelector("#pc-mode");
    if (pc) { paintModeSeg(pc, S.settings.pc_mode); $("#pc-mode-note").textContent = t(PC_MODE_NOTE[S.settings.pc_mode]); }
  });
  box.querySelectorAll("[data-rm]").forEach(b => b.onclick = async () => { await api.browser_site(b.dataset.rm, ""); chromeSettings(box); });
  const add = async () => {
    const v = $("#br-never", box).value.trim();
    if (!v) return;
    const r = await api.browser_site(v, "never");
    if (!r.ok) toast(t("This isn't a site's address.")); else chromeSettings(box);
  };
  $("#br-never-add", box).onclick = add;
  $("#br-never", box).onkeydown = e => { if (e.key === "Enter") add(); };
}

async function paintShortcuts(box) {
  if (!box || !box.isConnected) return;
  SHORTCUTS = await api.shortcuts();
  box.innerHTML = SHORTCUTS.length ? SHORTCUTS.map(x => `<div class="row sc-row"><div class="grow"><b>/${esc(x.name)}</b><small>${esc(x.text.replace(/\s+/g, " ").slice(0, 140))}</small></div>
      <button class="btn ghost small" data-e="${esc(x.name)}">${t("Change")}</button><button class="btn ghost small" data-d="${esc(x.name)}">${t("Remove")}</button></div>`).join("")
    : `<p class="faint" style="margin:0;font-size:13px">${esc(t("No shortcuts yet."))}</p>`;
  box.querySelectorAll("[data-e]").forEach(b => b.onclick = () => shortcutDialog(SHORTCUTS.find(x => x.name === b.dataset.e), () => paintShortcuts(box)));
  box.querySelectorAll("[data-d]").forEach(b => b.onclick = async () => { SHORTCUTS = (await api.shortcut_delete(b.dataset.d)).items; paintShortcuts(box); });
}

// ---------------------------------------------------------------- working folder
async function workdirPanel(box) {
  if (!box || !box.isConnected) return;
  const w = await api.workdir();
  const errs = { not_found: t("There is no such folder."), too_broad: t("Choose a smaller folder: not a whole disk, your whole home folder or a system folder.") };
  box.innerHTML = `<p class="muted sync-p">${t("Lanterna can look at the files in one folder you choose, and create or change files there (with a card first or at once, as the mode in Settings → Computer says). It never deletes anything and sees nothing outside this folder.")}
      ${t("The files it opens are sent to the model in use (to the online service in Cloud mode).")}
      ${t("New chats start with this folder; each chat can change it under the message box.")}</p>
    ${w.path ? `<div class="row"><div class="grow"><b>${icon("folder")} ${esc(w.name || w.path)}</b><small>${esc(w.path)}${w.missing ? " · " + t("not found") : ""}</small></div>
      <button class="btn ghost small" id="wd-off">${t("Stop using it")}</button><button class="btn ghost small" id="wd-pick">${t("Change")}</button></div>`
      : `<button class="btn ghost small" id="wd-pick">${t("Choose a folder")}</button>`}
    <div class="keyrow" id="wd-row" style="display:none"><div class="wrap"><input class="field" id="wd-path" placeholder="${t("Folder path")}"></div><button class="btn ghost" id="wd-save">${t("Save")}</button></div>
    <p class="sync-err" id="wd-err"></p>`;
  const show = r => { if (r.ok) workdirPanel(box); else if (r.error !== "cancelled") $("#wd-err", box).textContent = errs[r.error] || r.error; };
  $("#wd-pick", box).onclick = async () => {
    const r = await api.pick_folder();
    if (r.error === "no_dialog") { $("#wd-row", box).style.display = ""; $("#wd-path", box).focus(); return; }
    show(r);
  };
  $("#wd-save", box).onclick = async () => show(await api.set_workdir($("#wd-path", box).value));
  const off = $("#wd-off", box);
  if (off) off.onclick = async () => show(await api.set_workdir(""));
}

// ---------------------------------------------------------------- connectors
async function connectorsPanel(box) {
  if (!box || !box.isConnected) return;
  box.innerHTML = `<div id="cn-drive"></div><div id="cn-gh"></div>`;
  drivePanel($("#cn-drive", box));
  githubPanel($("#cn-gh", box));
}

async function githubPanel(box) {
  if (!box || !box.isConnected) return;
  const st = await api.github_status();
  const again = ms => setTimeout(() => githubPanel(box), ms);
  const errs = { signed_out: t("GitHub was disconnected. Connect it again."), expired: t("The code expired. Press Connect again."),
    not_configured: t("The GitHub connector isn't set up in this version yet.") };
  const err = st.error ? `<p class="sync-err">${esc(errs[st.error] || st.error)}</p>` : "";
  const ready = st.phase === "ready";
  box.innerHTML = `<div class="row"><div class="grow"><b>${icon("branch")} GitHub</b><small class="plain">${ready ? esc(t("Connected as @{account}", { account: st.account || "?" }))
      : !st.configured ? t("The GitHub connector isn't set up in this version yet.")
      : t("Lets the assistant push files from the chat's folder to the repositories you choose, after you confirm each push. It can't delete repositories or change their settings.")}</small></div>
    ${ready ? `<button class="btn ghost small" id="gh-repos">${t("Choose repositories")} ${icon("ext")}</button><button class="btn ghost small" id="gh-off">${t("Disconnect")}</button>`
      : st.phase === "waiting" ? `<button class="btn ghost small" id="gh-cancel">${t("Cancel")}</button>`
      : st.configured ? `<button class="btn ghost small" id="gh-on">${t("Connect")}</button>` : ""}</div>
    ${st.phase === "waiting" ? `<div class="gh-code"><span class="muted">${t("Type this code on GitHub:")}</span><b>${esc(st.code)}</b>
      <button class="btn ghost small" id="gh-copy">${t("Copy code")}</button><button class="btn primary small" id="gh-open">${t("Open GitHub")} ${icon("ext")}</button>
      <small class="muted"><span class="spinner"></span>${t("Waiting for GitHub…")}</small></div>` : ""}
    ${ready ? `<p class="faint" style="font-size:13px;margin:10px 0 0">${t("Every commit shows Lanterna Assistant next to you as a co-author. That is only a name on the commit, not access.")}</p>
      <p class="faint" style="font-size:13px;margin:6px 0 0">${t("Disconnect forgets the sign-in on this computer. To remove the access on GitHub too: GitHub → Settings → Applications.")}</p>` : ""}
    ${err}`;
  const on = $("#gh-on", box), off = $("#gh-off", box), cancel = $("#gh-cancel", box), cp = $("#gh-copy", box),
    op = $("#gh-open", box), repos = $("#gh-repos", box);
  if (on) on.onclick = async () => { const r = await api.github_connect(); if (r.code) copyText(r.code); githubPanel(box); };
  if (off) off.onclick = async () => { await api.github_disconnect(); githubPanel(box); };
  if (cancel) cancel.onclick = async () => { await api.github_cancel(); githubPanel(box); };
  if (cp) cp.onclick = async () => { await copyText(st.code); cp.textContent = t("Copied"); };
  if (op) op.onclick = () => api.open_url(st.url);
  if (repos) repos.onclick = () => api.open_url(st.install_url);
  if (st.phase === "waiting") again(2000);
}

async function drivePanel(box) {
  if (!box || !box.isConnected) return;
  const st = await api.drive_status();
  const again = ms => setTimeout(() => drivePanel(box), ms);
  const err = st.error ? `<p class="sync-err">${esc(st.error === "signed_out" ? t("Google Drive was disconnected. Connect it again.") : SYNC_ERR[st.error] ? t(SYNC_ERR[st.error]) : st.error)}</p>` : "";
  const head = `<div class="row"><div class="grow"><b>${icon("cloud")} Google Drive</b><small class="plain">${st.phase === "ready" ? esc(st.account ? t("Connected as {account}", { account: st.account }) : t("Connected"))
    : t("Lets the assistant create folders and save files in your Google Drive, after you confirm each one. It sees only what it created itself.")}</small></div>
    ${st.phase === "ready" ? `<button class="btn ghost small" id="gd-off">${t("Disconnect")}</button>`
      : st.phase === "waiting" ? `<button class="btn ghost small" id="gd-cancel">${t("Cancel")}</button>`
      : `<button class="btn ghost small" id="gd-on">${t("Connect")}</button>`}</div>`;
  const wait = st.phase === "waiting" ? `<p class="muted sync-p"><span class="spinner"></span>${t("Finish signing in in your browser…")}
      ${st.url ? `<button class="btn ghost small" id="gd-copy">${t("Copy link")}</button>` : ""}</p>` : "";
  box.innerHTML = head + wait + err;
  const on = $("#gd-on", box), off = $("#gd-off", box), cancel = $("#gd-cancel", box), cp = $("#gd-copy", box);
  if (on) on.onclick = async () => { await api.drive_connect(); drivePanel(box); };
  if (off) off.onclick = async () => { await api.drive_disconnect(); drivePanel(box); };
  if (cancel) cancel.onclick = async () => { await api.drive_cancel(); again(600); };
  if (cp) cp.onclick = async () => { await copyText(st.url); cp.textContent = t("Copied"); };
  if (st.phase === "waiting") again(1000);
}

// ---------------------------------------------------------------- limits
function fmtSecs(s) {
  if (s == null) return "";
  if (s < 90) return t("{n} s", { n: Math.max(1, Math.round(s)) });
  if (s < 5400) return t("{n} min", { n: Math.round(s / 60) });
  return t("{n} h", { n: Math.round(s / 3600) });
}

async function limitsPanel(box) {
  if (!box || !box.isConnected) return;
  const rows = await api.limits();
  if (!rows.length) { box.innerHTML = `<p class="faint" style="margin:4px 0;font-size:13px">${t("No requests to online models yet today.")}</p>`; return; }
  const LBL = {
    "requests:day": "Requests left today", "requests:minute": "Requests left this minute", "requests:hour": "Requests left this hour",
    "requests:month": "Requests left this month", "requests:": "Requests left",
    "tokens:day": "Tokens left today", "tokens:minute": "Tokens left this minute", "tokens:hour": "Tokens left this hour",
    "tokens:month": "Tokens left this month", "tokens:": "Tokens left" };
  // the bar of a row: what is left, picked like the bar under the message box (limits.current): what the service
  // said (requests a day, other requests, the scarcest), else Lanterna's own count of the day
  const share = r => {
    const heads = r.left.filter(x => x.limit);
    const pick = heads.find(x => x.kind === "requests" && x.period === "day") || heads.find(x => x.kind === "requests")
      || heads.slice().sort((a, b) => a.remaining / a.limit - b.remaining / b.limit)[0];
    if (!pick && !r.limit) return null;
    if (r.resting) return 0;
    return pick ? Math.max(0, pick.remaining) / pick.limit : Math.max(0, r.limit - r.used) / r.limit;
  };
  box.innerHTML = `<div class="limits">${rows.map(r => {
    const left = share(r);
    const bar = left == null ? "" : meter(left, `lmtr${left <= 0 ? " out" : left < 0.25 ? " low" : ""}`);
    const parts = [];
    const n = v => (+v || 0).toLocaleString(LANG);
    if (r.limit) parts.push(capital(t("{left} of {limit} left today", { left: `<b class="ln">${n(r.resting ? 0 : Math.max(0, r.limit - r.used))}</b>`,
                                                                      limit: `<span class="ln">${n(r.limit)}</span>` })));
    r.left.forEach(x => parts.push(`${t(LBL[x.kind + ":" + x.period] || "Requests left")}: <span class="ln"><b>${n(x.remaining)}</b>${x.limit ? " / " + n(x.limit) : ""}</span>${x.reset_in != null ? ` <span class="faint">· ${t("full again in {t}", { t: fmtSecs(x.reset_in) })}</span>` : ""}`));
    if (!r.limit && !r.left.length && !r.resting) parts.push(`<span class="faint">${t("The service doesn't say how much is left; it is shown when the limit is reached.")}</span>`);
    if (r.resting) parts.unshift(`<span class="amber-t">${capital(t("resting, back in {t}", { t: fmtSecs(r.resting) }))}</span>`);
    else if (r.paused) parts.unshift(`<span class="faint">${esc(t("It didn't answer in time lately, so Lanterna asks the others for {t}. Its limit isn't used up.", { t: fmtSecs(r.paused) }))}</span>`);
    return `<div class="limrow"><div class="nm"><small>${esc(r.service)}</small>${esc(r.model)}</div>
      <div class="lnum">${t("Requests today: {n}", { n: n(r.used) })}${r.refused ? ` · <span class="amber-t">${t("Refused: {n}", { n: n(r.refused) })}</span>` : ""}</div>
      ${bar}<div class="ldet">${parts.join("<br>")}</div></div>`;
  }).join("")}</div>`;
}

// ---------------------------------------------------------------- Google sign-in & sync
async function syncPanel(box, onReady) {
  if (!box.isConnected) return;
  const st = await api.sync_status();
  if (onReady && st.phase === "ready" && st.last) return onReady();
  const errText = { password: t("Wrong password."), short: t("At least 8 characters."),
    changed: t("The sync password was changed on another device. Enter the new one."),
    gone: t("The copy in Google Drive was deleted on another device. Enter the new password from that device, or set sync up again here."),
    has_password: t("The copy in Google Drive has a password. Enter it, or start over if you forgot it."),
    signed_out: t("You were signed out. Sign in again to keep syncing."),
    drive_full: t(SYNC_ERR.drive_full), drive_busy: t(SYNC_ERR.drive_busy),
    scope: t("Google didn't give Lanterna the permission it needs. Sign in again and leave the box for Lanterna's own folder ticked.") };
  const err = st.error ? `<p class="sync-err">${esc(errText[st.error] || t("Couldn't sync: {error}", { error: st.error }))}</p>` : "";
  const again = ms => setTimeout(() => syncPanel(box, onReady), ms);
  if (st.phase === "off") {
    box.innerHTML = `<p class="muted sync-p">${onReady ? "" : t("Sign in with Google to see your chats on all your devices.")}
      ${t("Lanterna uses only a hidden folder of its own in your Google Drive. You choose next: a sync password only you know, or just your Google account.")}</p>
      ${err}<button class="btn primary${onReady ? "" : " small"}" id="sync-in">${t("Sign in with Google")}</button>`;
    $("#sync-in", box).onclick = async () => { await api.sync_sign_in(); syncPanel(box, onReady); };
  } else if (st.phase === "waiting") {
    box.innerHTML = `<div class="status"><span class="spinner"></span>${t("Finish signing in in your browser…")}
      <button class="btn ghost small" id="sync-x" style="margin-left:auto">${t("Cancel")}</button></div>`;
    if (st.url) {
      box.insertAdjacentHTML("beforeend", `<p class="muted sync-p">${t("Opened in the wrong browser? Copy the link and open it in the browser you use for Google.")}
        <button class="btn ghost small" id="sync-link">${t("Copy link")}</button></p>`);
      $("#sync-link", box).onclick = async e => { if (await copyText(st.url)) e.target.textContent = t("Copied"); };
    }
    $("#sync-x", box).onclick = async () => { await api.sync_cancel(); again(700); };
    if (!box.dataset.waiting) { box.dataset.waiting = "1"; (function wait() { api.sync_status().then(s2 => { if (s2.phase === "waiting") setTimeout(wait, 1000); else { delete box.dataset.waiting; syncPanel(box, onReady); } }); })(); }
  } else if (st.phase === "password") {
    const intro = st.cloud ? t("Enter the sync password you chose on your other device.")
      : `${t("Choose a sync password (at least 8 characters). You will need it on your other devices.")} ${t("If you forget it, the chats on your devices stay, but the copy in Google Drive can't be opened.")}`;
    box.innerHTML = `${st.account ? `<p class="sync-who">${t("Signed in as {account}", { account: esc(st.account) })}</p>` : ""}
      <p class="muted sync-p">${intro}</p>${err}
      <div class="keyrow"><div class="wrap"><input class="field" type="password" id="sync-pw" autocomplete="new-password" placeholder="${t("Sync password")}"></div>
      <button class="btn primary" id="sync-ok">${t("Continue")}</button></div>
      ${st.cloud ? "" : `<div class="sync-open"><button class="btn ghost small" id="sync-open">${t("Sync without a password")}</button>
        <p class="muted sync-p">${t("Just your Google account: other devices only need to sign in. Anyone who gets into that account could read the chats, so API keys aren't synced this way: you add them on each device.")}</p></div>`}
      <div class="sync-actions">${st.cloud ? `<button class="btn ghost small" id="sync-reset">${t("Forgot your password? Start over")}</button>` : ""}
      <button class="btn ghost small" id="sync-out">${t("Sign out")}</button></div>`;
    const busy = id => { const b = $(id, box); b.disabled = true; b.innerHTML = `<span class="spinner"></span>`; };
    const done = () => { syncPanel(box, onReady); if (!onReady) refreshThreads(); };
    const go = async () => { busy("#sync-ok"); await api.sync_password($("#sync-pw", box).value); done(); };
    $("#sync-ok", box).onclick = go;
    $("#sync-pw", box).onkeydown = e => { if (e.key === "Enter") go(); };
    if (!st.cloud) $("#sync-open", box).onclick = async () => { busy("#sync-open"); await api.sync_no_password(); done(); };
    if (st.cloud) $("#sync-reset", box).onclick = async () => {
      if (!confirm(t("Delete the copy in Google Drive and set sync up again? The chats on your devices stay and go into the new copy. Other devices will then need the new password, or nothing if you sync without one."))) return;
      busy("#sync-reset"); await api.sync_start_over(); syncPanel(box, onReady);
    };
    $("#sync-out", box).onclick = async () => { await api.sync_sign_out(false); syncPanel(box, onReady); };
    $("#sync-pw", box).focus();
  } else {
    const when = st.last ? new Date(st.last * 1000).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : "";
    box.innerHTML = `<p class="sync-who">${st.account ? t("Signed in as {account}", { account: esc(st.account) }) : t("Signed in with Google")}</p>
      <p class="muted sync-p">${st.phase === "syncing" ? `<span class="spinner"></span>${t("Syncing…")}` : when ? t("Last synced at {time}", { time: when }) : ""}</p>${err}
      ${st.no_password ? `<p class="muted sync-p">${t("Without a password: API keys stay on each device.")}</p>` : ""}
      <div class="sync-actions"><button class="btn ghost small" id="sync-now">${icon("refresh")} ${t("Sync now")}</button>
      <button class="btn ghost small" id="sync-out">${t("Sign out")}</button>
      <button class="btn ghost small danger" id="sync-del">${t("Sign out and delete the copy in Google Drive")}</button></div>`;
    $("#sync-now", box).onclick = async () => { box.querySelector(".sync-p").innerHTML = `<span class="spinner"></span>${t("Syncing…")}`; await api.sync_now(); syncPanel(box); refreshThreads(); };
    $("#sync-out", box).onclick = async () => { await api.sync_sign_out(false); syncPanel(box); };
    $("#sync-del", box).onclick = async () => { if (confirm(t("Delete the encrypted copy of your chats from Google Drive? Chats on this device stay."))) { await api.sync_sign_out(true); syncPanel(box); } };
    if (st.phase === "syncing") again(1000);
  }
}

let syncSeen = null;
async function watchSync() {                      // a sync brought chats from another device: show them
  try {
    const st = await api.sync_status();
    if (syncSeen !== null && st.last && st.last !== syncSeen && !busy) {
      await refreshThreads();
      await loadHelpers();                         // helpers made, changed or deleted there, and the chat's role
      if (newChatRole && !HELPERS.some(x => x.id === newChatRole) && !ROLES.some(x => x[0] === newChatRole)) newChatRole = "";
      await paintRole();
      if (!thread && $("#msgs .empty") && !$("#input").value) freshStart();
      if (thread && !$("#input").value) {
        const items = await api.messages(thread);
        if (items.length !== $("#msgs").querySelectorAll(".msg").length) openThread(thread);
      }
    }
    syncSeen = st.last || 0;
  } catch (e) { /* app closing */ }
  setTimeout(watchSync, 10000);
}

// ---------------------------------------------------------------- bug report
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); return true; }
  catch (e) {                                            // older webviews: copy through a hidden field
    const ta = h(`<textarea style="position:fixed;opacity:0"></textarea>`);
    ta.value = text; document.body.append(ta); ta.select();
    const ok = document.execCommand("copy"); ta.remove(); return ok;
  }
}

function openBugReport() {
  const v = dialog(t("Report a bug"), `<section class="bug">
    <p class="muted" style="margin:0 0 12px">${t("Tell what went wrong. You see the whole text first, and you send it yourself.")}</p>
    <textarea class="field bug-text" id="bug-text" maxlength="4000" placeholder="${t("What did you do, what happened, and what did you expect?")}"></textarea>
    <label class="check"><input type="checkbox" id="bug-info" checked>
      <span><b>${t("Add app and system info")}</b><small>${t("Version, system, mode and the last errors. Never chats, keys or your name.")}</small></span></label>
    <h4 style="margin-top:16px">${t("This is exactly what will be sent:")}</h4>
    <pre class="bug-preview" id="bug-preview"></pre>
    <p class="bug-note" id="bug-note"></p>
    <h4 style="margin-top:16px">${t("Lanterna's log")}</h4>
    <p class="muted" style="margin:0 0 8px;font-size:13px">${t("What went wrong and where, kept only on this computer. No chats, keys or your name. Add it to a report when asked.")} <span id="log-count"></span></p>
    <div class="upd-actions" style="margin-bottom:14px">
      <button class="btn ghost small" id="log-copy">${t("Copy the log")}</button>
      <button class="btn ghost small" id="log-open">${t("Open its folder")}</button>
    </div>
    <div class="upd-actions">
      <button class="btn ghost" id="bug-copy">${t("Copy text")}</button>
      <button class="btn ghost" id="bug-gh">${t("Open on GitHub")} ${icon("ext")}</button>
      <span style="flex:1"></span>
      <button class="btn primary" id="bug-mail" hidden>${t("Write e-mail")}</button>
    </div></section>`);
  const text = $("#bug-text", v), info = $("#bug-info", v), note = $("#bug-note", v);
  let r = null, seq = 0;
  const say = (msg, warn) => { note.textContent = msg; note.classList.toggle("warn", !!warn); };
  const hint = () => r && r.email ? t("No mail app? Copy the text and send it to {email} from any mail.", { email: r.email })
    : t("Reports by e-mail are coming soon. For now open it on GitHub (free account) or copy the text.");
  const refresh = async () => {
    const n = ++seq, res = await api.bug_report(text.value, info.checked);
    if (n !== seq) return;                               // an older answer arrived late
    r = res;
    $("#bug-preview", v).textContent = r.body || "…";
    $("#bug-mail", v).hidden = !r.email;
    say(hint());
  };
  let timer = 0;
  text.oninput = () => { clearTimeout(timer); timer = setTimeout(refresh, 250); };
  info.onchange = refresh;
  const need = async () => { await refresh(); if (r && r.ok) return true; say(t("Write a few words first."), true); text.focus(); return false; };
  $("#bug-copy", v).onclick = async e => { if (await need() && await copyText(r.body)) e.target.textContent = t("Copied"); };
  $("#bug-gh", v).onclick = async () => { if (await need()) api.open_url(r.issue); };
  $("#bug-mail", v).onclick = async () => {
    if (!(await need())) return;
    if (r.cut) { await copyText(r.body); say(t("The text is long, so the letter is shortened. The full text is copied: paste it into the letter."), true); }
    else say(t("Your mail app opens with the letter ready. Check it and press Send.") + " " + hint());
    api.open_mail(r.mailto);
  };
  api.app_log().then(l => { if (l) $("#log-count", v).textContent = l.errors ? t("Errors in the last day: {n}", { n: l.errors }) : t("No errors in the last day."); });
  $("#log-copy", v).onclick = async e => { const l = await api.app_log(); if (l && await copyText(l.text)) e.target.textContent = t("Copied"); };
  $("#log-open", v).onclick = () => api.open_log_folder();
  refresh();
  setTimeout(() => text.focus(), 50);
  return v;
}

let updateAsked = false;
function checkUpdateOnStart() {
  if (updateAsked) return;
  updateAsked = true;
  setTimeout(() => api.update_notice().then(u => {
    if (u && u.newer && !document.querySelector(".veil:not(.closing)")) showUpdate(u);
  }).catch(() => {}), 1500);
}

// pywebview injects its API a moment after load; dev mode (token) can start right away
if (TOKEN) boot();
else if (window.pywebview && window.pywebview.api) boot();
else window.addEventListener("pywebviewready", boot);
