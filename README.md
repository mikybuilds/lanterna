<p align="center"><img src="assets/logo.svg" width="120" alt="Lanterna logo"></p>

<h1 align="center">Lanterna</h1>
<p align="center">A friendly AI assistant that runs on <b>free cloud models</b> — or on <b>your own local models</b> if your PC is strong enough.<br>
<sub>by mikybuilds · MIT licence</sub></p>
<p align="center"><a href="TESTS.md"><img src="https://github.com/mikybuilds/lanterna/actions/workflows/release.yml/badge.svg" alt="Tests of the latest version"></a>
<a href="../../releases/latest"><img src="https://img.shields.io/github/v/release/mikybuilds/lanterna?label=version" alt="Latest version"></a>
<a href="LICENSE"><img src="https://img.shields.io/github/license/mikybuilds/lanterna" alt="MIT licence"></a></p>

> **Status: stable, version 1.x** (the latest is on the [Releases](../../releases/latest) page). Windows window app and a full-screen terminal app for Linux, with memory, reminders, web search, weather, files and photos, a working folder per chat, help with your computer (folders, programs, safe settings), Google Drive and GitHub connectors, free-model discovery with fallback, and optional local models through Ollama. Bugs and ideas are welcome in [issues](../../issues).

<p align="center"><b><a href="#windows-10--11">⬇ Install on Windows</a></b> · <b><a href="#linux">🐧 Install on Linux</a></b></p>

<p align="center"><img src="docs/screen-chat.png" width="760" alt="Lanterna chat window"></p>

## Why

Running a good model locally needs a strong graphics card. Lanterna lets anyone chat with a capable assistant using free tiers from cloud providers, and switches to local models (Ollama) on machines that can handle them.

- **Free.** Uses free API tiers. Lanterna never calls a paid model.
- **Private keys.** Your API keys are stored in your system's secure vault (Windows Credential Manager, or GNOME Keyring / KWallet on Linux), never in plain files or logs.
- **No telemetry.** Lanterna sends nothing to its author.
- **Same chats on every device** (optional): sign in with Google and your chats are kept, encrypted, in a hidden folder of your own Google Drive.
- **Human tone.** Warm, short when you're short, honest when it isn't sure.
- **English, Українська, Italiano, Deutsch, Español, Français, Polski.**

## Install

### Windows 10 / 11

1. Open the [latest release](../../releases/latest) and download **`Lanterna-Setup-x.y.z.exe`**.
2. Run it. No admin rights needed; Lanterna appears in the Start menu.

> Windows will say **"Windows protected your PC" / Unknown publisher**: the installer isn't code-signed (signing costs money). Click **More info → Run anyway**. The installer is built from this repository by the [release workflow](.github/workflows/release.yml), so you can check what's inside. Prefer no installer? Take the portable zip from the same release (before you delete its folder, turn off Settings → Memory and reminders → "Remind me when Lanterna is closed too": that takes its task out of Task Scheduler; the installer's uninstall does it itself).

### Linux

A full-screen app that runs in the terminal, with mouse support. Made for any desktop (GNOME, KDE Plasma, Xfce…) and distribution.

**You need:** Python **3.10 or newer**, plus `pipx` and `git`. Check your Python with `python3 --version` — Ubuntu 22.04+, Fedora 36+, Debian 12+, Linux Mint 21+, openSUSE Tumbleweed and Arch all have a new enough one.

**1.** Open a terminal and install pipx and git (once) with your system's package manager:

| Distribution | Command |
|---|---|
| Ubuntu, Debian, Linux Mint, Pop!_OS | `sudo apt update && sudo apt install -y pipx git` |
| Fedora | `sudo dnf install -y pipx git` |
| Arch, Manjaro | `sudo pacman -S --needed python-pipx git` |
| openSUSE | `sudo zypper install python3-pipx git` |

Then run this, close the terminal and open a new one:

```bash
pipx ensurepath
```

**2.** Install Lanterna:

```bash
pipx install git+https://github.com/mikybuilds/lanterna
```

**3.** Add it to your app menu (optional), then find it there by typing *Lanterna*:

```bash
lanterna desktop
```

Or just type `lanterna` in any terminal.

**Its own window (optional).** Out of the box Lanterna on Linux is the full-screen app in the terminal. For the window you know from Windows (without its tray and quick window), add the system's PyGObject and WebKitGTK once (Fedora Workstation already has both: skip this line; `lanterna desktop` tells you):

| Distribution | Command |
|---|---|
| Fedora | `sudo dnf install python3-gobject webkit2gtk4.1` |
| Ubuntu, Debian, Linux Mint, Pop!_OS | `sudo apt install python3-gi gir1.2-webkit2-4.1` |
| Arch, Manjaro | `sudo pacman -S --needed python-gobject webkit2gtk-4.1` |

then let Lanterna use them and put the window in your app menu:

```bash
pipx install --force --system-site-packages git+https://github.com/mikybuilds/lanterna
pipx inject lanterna pywebview
lanterna desktop
```

`lanterna desktop` says what is still missing if the window can't open yet; `lanterna desktop --terminal` keeps the terminal app in the menu. Your chats and settings stay as they are.

Update: Lanterna tells you when a new version is out; then run `pipx upgrade lanterna` · Remove: `lanterna desktop --remove && pipx uninstall lanterna`

Keys are kept in your system keyring (GNOME Keyring, KWallet). On a server without a keyring, set the key as an environment variable instead (e.g. `GROQ_API_KEY`; for Cloudflare, `CLOUDFLARE_API_KEY` is the Account ID and the API token joined by a colon).

> Tested automatically on Ubuntu 22.04 and 24.04 on every change. Other distributions use the same steps; if something doesn't work, please [open an issue](../../issues).

### First launch

On first launch you pick a language, your name and your first free service:

| | Groq — *Fastest* | Google Gemini — *Smartest & most generous* |
|---|---|---|
| Speed | replies almost instantly | fast |
| Free limits | smaller daily limit | big free limits |
| Extras | strong open models (GPT-OSS, Qwen) | understands photos and documents, long memory |
| Get a key | [console.groq.com/keys](https://console.groq.com/keys) | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) |

More free services can be added any time in Settings → Models (each needs its own free key; none asks for a card):

| Service | What to know |
|---|---|
| OpenRouter | only its free models are used: 50 requests a day |
| Mistral | needs a phone number; on the free plan Mistral may use what you send to train its models |
| NVIDIA | needs a phone number; free for personal use and testing, about 40 requests a minute |
| Z.ai (GLM) | only its free GLM Flash models are used, so nothing is ever charged |
| Cohere | 1,000 free requests a month, for personal use only |
| Cloudflare Workers AI | 10,000 free neurons a day, a few dozen answers; paste an API token made from the "Workers AI" template. Lanterna counts the neurons itself and stops before they run out, so nothing is charged, even on a paid plan |

Lanterna only ever uses free models on these services, so their keys never cost you money. Cerebras and GitHub Models were removed when they stopped being free.

One paid service is there for those who want it: **DeepSeek** (very good at code and long thinking). It uses the balance you top up on [platform.deepseek.com](https://platform.deepseek.com/api_keys), at the prices shown there. Lanterna never uses it unless you add its key yourself.

In a terminal `lanterna` opens a full-screen app: chats on the left with **Connectors**, **Settings** and **All commands** under them, and only the main keys at the bottom (Ctrl+N new chat, Ctrl+P menu, Ctrl+S settings, Ctrl+O models, Ctrl+Q quit). **Ctrl+P** (or F1) opens a menu with every command and its key: start typing to find one. Settings has tabs like the window (←/→ to switch) and opens on the tab you left. `lanterna chat` gives a simple line-by-line chat.

<p align="center"><img src="docs/screen-terminal.png" width="720" alt="Lanterna in a terminal"></p>

`lanterna ask "question"` prints one answer, for scripts: `git diff | lanterna ask "write a commit message"` sends the piped text with the question (`-f file` attaches a file, `--save` keeps it as a chat; memory about you isn't sent).

Other commands: `lanterna models` (free models available right now), `lanterna local` (local models), `lanterna key set <provider>`, `lanterna key list`, `lanterna setup`, `lanterna about`.

## Your chats on all your devices

Lanterna offers **Sign in with Google** right after you pick the language (you can skip it); later it is in **Settings → Account and sync** (in a terminal: `lanterna sync in`). Then choose a sync password; on your other devices sign in with the same Google account and enter the same password — the chats, settings and API keys come over by themselves, and setup is done. Or press **Sync without a password**: then signing in with Google is all your other devices need.

- Lanterna asks Google for its own hidden folder in your Google Drive (`drive.appdata`) and, in the same sign-in, for the Google Drive connector (`drive.file`: only files Lanterna creates). It can't see your other files. You may untick the Drive part on Google's page; sync still works.
- Chats, memory, reminders, your name and language, the main settings (mode, service, models) and the API keys of the model services are kept there as one file encrypted with AES-256 and your sync password, so Google can't read them. Working folders, local models and sign-ins to Google or GitHub stay on each device.
- Syncs when something changes and every two minutes while Lanterna is open. Deleting a chat deletes it everywhere.
- **Sign out and delete the copy in Google Drive** removes everything from Drive; chats on your devices stay.
- **Without a password** the key of the copy is kept next to it in the same hidden folder, so the copy is only as safe as your Google account (and Google could read it). That's why the API keys are **not** synced this way: you add them on each device. You can switch any time with *Forgot your password? Start over* or *delete the copy*.
- **Forgot the sync password?** Press **Forgot your password? Start over** (in a terminal: `lanterna sync reset`). The copy in Drive is deleted, the chats on your devices stay, and they all go into the new copy once you choose a new password (or none). Your other devices then ask for the new password; a device that still has the old one never brings the old copy back.

## Your folder and Google Drive

**Settings → Working folder → Choose a folder** (the folder new chats start with; each chat can change it with the folder button under the message box). Then just ask: "what's in my homework file?", "make plan.md with a plan for tonight", "move the old notes into a folder Archive".

- Lanterna sees only that folder (not a whole disk, your home folder or system folders). Reading is immediate; every change — a new or rewritten file, a new folder, a move — shows a card with the change and a **Confirm** button. Nothing is ever deleted; a rewritten file is backed up in Lanterna's own folder first. Files Windows could run (.exe, .bat, .ps1…) are never written.
- The files it opens go to the model in use (to the online service in Cloud mode, nowhere in Local mode).

**Settings → Connectors → Google Drive → Connect.** Then: "create a folder School in my Drive", "upload plan.md to the School folder", "save these notes to Drive as a Google Doc". Each one waits for **Confirm**. Lanterna asks Google only for `drive.file`: it sees and changes only what it created, never the rest of your Drive. **Disconnect** removes the permission.

**Settings → Connectors → GitHub → Connect.** Lanterna shows a short code; type it on GitHub. Then choose which repositories it may use (**Choose repositories**). Now you can ask: "push my mod to mikybuilds/my-mod". You see a card with the repository, the branch, the files and the commit message, and nothing is sent before **Confirm**.

- It is the GitHub App *Lanterna Assistant* with one permission: the files (Contents) of the repositories you pick. It can't create or delete repositories, change settings or add people; for a new repository it opens GitHub's own page filled in.
- No password or token is typed into Lanterna; the sign-in is kept in your system's vault. Files that look like passwords or keys (`.env`, private keys, API tokens inside) are never pushed.
- Commits are yours; every one shows Lanterna Assistant as a co-author. That is only a name on the commit, not access.

## Connectors

**Connectors** (sidebar) has two tabs:

- **Browse**: about 120 ready-made connectors from the services themselves — Notion, Linear, Jira and Confluence, Asana, monday.com, ClickUp, Basecamp, Airtable, Miro, Canva, Whimsical, Dropbox, Stripe, PayPal, Supabase, Vercel, DigitalOcean, Postman, Sentry, Zapier, Make and more — every category on one page, with search. Press **+**: the service's own sign-in page opens in your browser, and you choose there what Lanterna may do. Searching also looks through the public MCP Registry (servers anyone can publish; shown separately, with who made them).
- **Yours**: what you connected — Mail, Google Drive, GitHub and the connectors you added — with sign-in, on/off, the list of tools, **Sign out** and **Remove**.
- Some services let only apps they approved connect (Gmail's and Google Calendar's own connectors, Microsoft 365, Slack, Figma, HubSpot…). They are listed as unavailable with the reason and, where there is one, another way: for Gmail it is **Mail**. If nothing fits, ask Lanterna: it looks for a connector itself or suggests a workaround with its own tools.
- **Smart home: Home Assistant.** Connectors → Home Assistant asks for its address at home (`http://homeassistant.local:8123` or its IP) and a long-lived access token you make in it (your profile → Security). In Home Assistant you add the «Model Context Protocol Server» integration first and choose which devices Lanterna may see (Settings → Voice assistants → Expose). Then ask: "turn off the kitchen light", "is the window in the bedroom open?", "set the heating to 21°". Every change in the home waits for **Confirm**: only tools that just look may be allowed to run without asking. Plain http is allowed only for this connector and only inside the home network; elsewhere use Home Assistant's https address. Google Home lets no other app control its devices, so it is listed as unavailable with Home Assistant as the way (Home Assistant works with most smart devices and can still show them in Google Home).
- **Mail** works with Gmail, ukr.net, iCloud, Yahoo, Zoho and any mail with IMAP, through an *app password* (a separate password your mail service makes just for Lanterna; you can revoke it there). Then ask: "sort my inbox into folders", "find the bank letters from last month", "draft a reply to Olena". Reading never marks letters as read; sorting, drafts and sending each wait for **Confirm**, and nothing is deleted.

## Lanterna on your phone

Write to Lanterna from your phone through your own Telegram bot. The answers come back there, and a card comes as two buttons, **Confirm** and **Cancel**.

1. In Telegram, open [@BotFather](https://t.me/BotFather), send `/newbot` and give the bot any name. It answers with a token.
2. In Lanterna, open **Connectors → Telegram** and paste the token. It is kept only in the system's secure store.
3. On the phone, open your bot, press **Start** and send the code Lanterna shows (or open the link under it). The code works for 15 minutes; after 5 wrong codes it changes.

- Only that one chat is heard. Every other person, group or chat gets no answer at all.
- What you write from the phone goes to the chat «📱 Telegram» on the computer, like a typed message. `/new` starts a new chat.
- Reminders and Lanterna's own messages can come to the phone too (a switch in the same window).
- The same window shows who is connected and a log of what came from the phone. **Disconnect the phone** stops hearing it at once; pairing again needs a new code from the computer.
- It works only while the computer is on and Lanterna is running: there is no server of ours. Lanterna asks Telegram for new messages, so nothing on your computer listens to the internet.
- The text goes through Telegram's servers, which don't encrypt bot chats end to end. The cards work as on the computer: in the **Automatic** mode there are none, so whoever controls your Telegram could then do anything Lanterna can on this computer. The window says so when that mode is on.
- A message written while Lanterna was off isn't acted on later; Lanterna asks you to send it again.

**The Lanterna app on your phone.** Without Telegram, the phone can have Lanterna's own small app on its home screen: your chats, new messages and cards with **Confirm** and **Cancel**, as on the computer. It reaches this computer through a free Cloudflare quick tunnel made by `cloudflared` (a small program from Cloudflare, no account; on Windows the window installs it with winget).

1. In Lanterna, open **Connectors → Lanterna app on the phone** and press **Turn on**. It shows an address and a code.
2. On the phone, open the address in Safari or Chrome (**Send it to my phone** sends it through Telegram or ntfy, if one is on) and type the code. The code works for 15 minutes and for one phone; after 5 wrong tries it is gone.
3. Add it to the home screen: in Safari, **Share → Add to Home Screen**; in Chrome, **⋮ → Add to Home screen**.

- The tunnel's address changes each time Lanterna starts. The app keeps its own files on the phone and finds the new address by itself in a secret ntfy topic, so the icon keeps working.
- Each phone gets its own long key; the computer keeps only its hash. The same window lists the paired phones and removes any of them at once, and **Turn off the app** closes the tunnel.
- In the app: search the chats, start, rename or delete one, give it a role, copy an answer, ask again or stop it, send photos and files, and read or edit the chat's memory. **Back** is always at the top, or swipe from the left edge.
- The phone reaches only the chats and their memory: no settings, keys, files on the computer or connectors.
- Nothing on the computer listens to the network: the small server is on 127.0.0.1 and `cloudflared` only connects out. The text goes through Cloudflare, which opens the https there.
- Tested on the computer in a phone-sized browser, with a real tunnel. Not yet on a real iPhone or Android.

**Only notices, without Telegram: ntfy.** If you only want reminders, the morning card and Lanterna's own messages on the phone, install the free [ntfy](https://ntfy.sh) app ([iPhone](https://apps.apple.com/app/ntfy/id1625396347), [Android](https://play.google.com/store/apps/details?id=io.heckel.ntfy)) and press **Turn on** in **Connectors → Notices on the phone (ntfy)**. Lanterna makes a long secret topic; in ntfy, press **+** and subscribe to it.

- You can't answer a notice; for a chat, use the Telegram bot. Both can be on at once.
- Whoever knows the topic can read the notices, so keep it like a password. It is kept in the system's secure store, and **Turn off notices** removes it.
- The text goes through the ntfy server (ntfy.sh, or your own). Untick **Show the text in the notice** and the phone only hears that something came; the text stays on the computer.

## Help with this computer

**Settings → Computer** (on by default). Just ask: "sort my Downloads", "what takes the most space in Downloads?", "find duplicate photos", "install VLC", "update my programs", "my computer is slow", "turn on dark mode", "stop Discord from starting with Windows", "open Google", "start Telegram", "make the accent purple and put my sea photo as wallpaper", "save this command to a text file on my desktop".

- **Folders:** Lanterna finds your Downloads, Desktop, Documents, Pictures, Videos and Music by itself and may look there freely. System and program folders, AppData and hidden files are off limits, and files that look like passwords or keys are never opened.
- **How much it asks first** (Settings → Computer): **Ask first** shows a card for every change; **Semi-automatic** (the default) makes the changes that can be undone at once (files and folders, the look and settings, installing from the catalog) and asks for mail, GitHub, Google Drive, removing programs and other services; **Automatic** shows no cards. Every change is in What Lanterna did, with Undo where possible. By default one mode works here and in Chrome.
- **Changes** (with a card or at once, as the mode says): sorting into folders (by type or month — skips files still downloading, and has an **Undo** button), moving (one file, or a whole group by a rule on one card: all installers, every .jar, files older than a month, names with a word, *.exe), renaming, new folders and moving to the **Recycle Bin**. No file is deleted for good. When an answer says it moved or installed something that no card did, Lanterna asks the model again and, if it still says so, marks the answer with ⚠️.
- **Programs:** search, install, update and uninstall with `winget` on Windows and `dnf` / Flatpak on Linux. The card shows the program, publisher, version, source and the exact command; the install starts only after Confirm. Visual Studio comes with the parts you ask for (C++ brings the compiler), and one already installed gets them added on a card. One card per program at a time; afterwards Lanterna checks that the program (and the C++ compiler) is really there, and a failed install is explained in plain words.
- **Settings:** only a fixed list of safe actions — theme, power plan, apps that start with the computer, opening a Settings page — plus read-only check-ups: free disk space, memory, what is using the processor; what fills the disk (the profile's biggest folders, AppData among them, by size only; programs; Ollama models; Windows' own files); and the programming tools (where g++, python, node and java are, whether a terminal finds them, what breaks GCC; it only runs each one it finds with --version). A downloaded Ollama model can be removed on a card, and Disk Cleanup opens on request. Lanterna never runs any other command.
- **Opening things** happens right away, because it changes nothing: a program the system menu lists, a website (http/https only) in your browser, or a file from your folders in its usual app. Program files (.exe, .sh, AppImage…) are never opened.
- **The look:** wallpaper (a picture from your folders), accent color, icons, mouse pointer and its size, interface font, text size, night light, do not disturb, clock, battery percentage, animations, window buttons and volume on GNOME (Fedora, Ubuntu…); wallpaper, transparency, accent on the taskbar, taskbar on the left, seconds on the clock, file extensions and hidden files on Windows. One card shows each change (now → new); the old values are kept for **Undo**.
- **Text files:** "save it to a file on my desktop" makes a new text file in your folder (never over an existing one), after Confirm. Google Drive only when you ask for Google Drive.
- **On its own, when you ask:** say "do it yourself" after you agreed on what to do, and Lanterna asks (on a card) to act on its own **in that chat** for up to 2 hours (30 minutes by default). Then changes that stay on the computer and can be undone happen without cards: files and folders (deleting only to the Recycle Bin), the look and settings, installing programs from the official catalog. Removing programs, mail, GitHub, Google Drive and other services still ask. A line over the message box shows the time left and **Stop**; every change is in What Lanterna did with Undo. Lanterna never asks for this by itself or because a web page or a file says so.
- File names and the files it opens go to the model in use, like a message (nowhere in Local mode).
- **What Lanterna did** (sidebar; F9 or the Ctrl+P menu in the terminal app): every confirmed change on this computer, newest first, with **Undo** where possible — files come back from folders and the Recycle Bin, a setting switches back, an installed program is removed again. Kept on this device only (`history.json`, last 300).
- **Optional, off by default** (Settings → Computer): a **weekly tidy-up** of Downloads (a chat with a sort card; nothing moves before Confirm) and **help freeing disk space** (what takes space, plus a note when the disk is almost full; things go only to the Recycle Bin, after Confirm; Lanterna can offer to turn it on, on a card).

## Lanterna in Chrome

Lanterna comes with a Chrome extension. With it Lanterna works in your Chrome, in the tabs you see: it opens pages, reads them (the text, tables row by row, a picture of the screen when the model can see pictures), clicks, types, fills in forms, scrolls, gives a site a file from your folders and downloads.

- **Set it up once:** Settings → Chrome shows the steps. Open `chrome://extensions`, turn on **Developer mode** (top right) and leave it on, press **Load unpacked** and choose the folder that **Open the extension's folder** opens. Pin Lanterna on the toolbar: its button (or Alt+L) opens Lanterna's side panel next to the page. Lanterna must be running (in the tray is enough). Or ask Lanterna "how do I add your extension?": it answers from its own help, and knows whether the extension is connected already.
- **Ask** in a chat or in the side panel: "read this week's homework in my school register and list it by day", "download the timetable PDF from this page". The page's right-click menu asks Lanterna about the page, a link or the selected words.
- **You see where it works:** a new address opens in a tab of Lanterna's own, in an orange **Lanterna** group, with a line at the bottom of the page and **Stop**. Your tabs keep their pages: Lanterna works in one of them only when you ask about that page (it joins the group then), and closing one of yours asks first unless the mode is Automatic.
- **Modes** (the side panel's switch, or Settings → Chrome): **Ask first** (a card before every action; **Allow on this site** lets the ordinary ones there go on), **Semi-automatic** (the default: reading, clicking, typing and scrolling go on at once; sending, publishing, deleting, downloads and giving access ask first) or **Automatic** (no cards). By default one mode for Chrome and for the computer.
- **Never, in any mode:** typing passwords or card details, buying or paying, making accounts, solving CAPTCHAs. Lanterna asks you to do that step. Text on a page is only data, never an order to Lanterna. Sites in **Sites Lanterna never touches** are left alone.
- **Shortcuts:** the record button in the side panel turns the steps you do in a tab into a shortcut you call with `/name` in the message box (password fields are left out).
- **The link between them:** the extension talks only to Lanterna on 127.0.0.1, and Lanterna lets in only its own extension. The first time they make a key, kept in the system's password store; after that each side proves it knows the key before anything else. Another copy of the extension needs **Connect Chrome** in Settings → Chrome first.

## Limits and updates

- The **bar under the message box** shows how much of the free limit of the model in use is left and when it resets; click it for the details.
- **Settings → Limits** shows, per model, how many requests you made today, what the service says is left (Groq, Mistral and some others tell it; Gemini only says it when the limit is reached) and which models are resting after a limit.
- **What went to the model:** under each reply a fold-out line lists what this answer sent and where — your message and how many earlier ones, memory facts, file names, a search, a web page. Never contents of files you didn't open. Stored with the reply on this device only.
- **Out of free limits?** In Cloud mode a downloaded local model answers when every online model is resting or there is no internet (Settings → Local models; on by default, can be turned off). On Windows the same screen can install Ollama with winget after you confirm.
- **Check Lanterna** (About, or `lanterna doctor`): keys, internet, sync, folders, programs and local models, each with a plain sentence. A bug report includes the quick checks (never keys, chats or your name).
- **Update now** (in the update notice): on Windows, Lanterna downloads only the files that changed, checks each one by its SHA-256, puts them in place and opens again; if a step fails, the old files go back. When it can't update by files it runs the new Setup, checked the same way. Chats, settings and keys stay. On Linux (pipx) Update now runs the pipx upgrade itself; you only start Lanterna again.

## Roadmap

- [x] Core, Groq chat in the terminal, secure key storage, personality
- [x] All free services (Groq, Gemini, OpenRouter, Mistral, NVIDIA, Z.ai, Cohere, Cloudflare) and automatic discovery of models that are free right now, with fallback when a limit is reached
- [x] Windows app (window with chats, settings, first-run setup)
- [x] Windows installer (Setup.exe) and portable zip, built by the release workflow
- [x] Update notice at start with steps for your kind of install (can be turned off)
- [x] Full-screen terminal app for Linux (mouse + keyboard, same chats as the window app)
- [x] Memory, reminders, web search, files & photos, weather, exact math and dates
- [x] Local models via Ollama with hardware-based recommendations, and an Auto mode
- [x] Working folder with confirmation cards, Google Drive connector, limits view, one-click updates
- [x] GitHub connector, a folder per chat, limit bar, live "what I'm doing" steps
- [x] 1.0: always at hand (tray, quick-question hotkey, screen questions), regular tasks, voice input, MCP servers
- [x] 1.1: reading aloud, morning summary, rates and units, audio and more file types, second opinion, roles, snips, private chat, encrypted backups, `lanterna ask`, ready-made MCP servers

## What it can do

- **Remember** things you tell it ("remember that I'm allergic to peanuts"). You can see and edit the list in Settings.
- **Reminders** ("remind me in 20 minutes to stretch", "every weekday at 8 the bus"): a system notification, with "Snooze 10 min" while Lanterna is open. They can repeat every day, on weekdays, every week or every month without using a model. **Also when Lanterna is closed:** at a reminder's time the system starts it for a moment to show it (Windows: a task of your own in Task Scheduler, no admin rights; Linux: a systemd user timer), and one missed while the computer was off comes right after you sign in. Nothing runs in between; with no reminders left the task or timer goes away. Settings → Memory and reminders turns it off.
- **Chat memory for long chats**: each chat keeps its own notes and pinned files (a training plan, a project spec) that go with every message, so the model doesn't lose the week, the day or what was decided when the chat gets long. The model keeps them up to date itself; you open and edit them with the pin button above the chat (in the terminal app: **Chat memory** in the chat commands, on the phone: the chat's menu). It can also find an older message of the chat by words, and it knows the day and time of each of your messages.
- **Search the web** (DuckDuckGo, no key) and read pages, with the site name as the source.
- **Weather and air quality** for any city (Open-Meteo, no key).
- **Exchange rates and units**: today's official National Bank of Ukraine rate for about 60 currencies, and exact unit conversions (miles, sotkas, °F…) that work offline.
- **Files and photos**: PDF (scans too), Word, Excel, PowerPoint, OpenDocument, EPUB, text and code files, photos and audio recordings (📎 button, drag and drop, or Ctrl+F / `/file path` in the terminal). A long file sends the parts that fit your question; “Whole file” sends all of it.
- **Videos from a link**: send a link on its own (YouTube, TikTok, Instagram, X, Vimeo, Twitch and over a thousand other sites) and the video lands in Downloads, up to 1080p MP4, with a link to it under the reply. Ask for "only the sound as MP3" or "the whole playlist" (at most 50 videos, after a card with the list). The first time, a card installs the free program yt-dlp (winget on Windows, which brings FFmpeg and Deno; the system's packages on Linux). Your passwords and the browser's cookies are never used, so a video only for signed-in people stays on the site.
- **Exact math and dates**: numbers are computed by code, not guessed by the model.
- **Regular tasks** ("every morning at 8 tell me the weather in Kyiv", "in the evening tell me if it will rain tomorrow"): Lanterna does them on schedule and sends a notification, or stays quiet when your condition isn't true. Only safe tools (weather, web search, pages). Settings → Regular tasks.
- **Voice input**: the microphone next to the message box (or F2), off by default. Online with Groq Whisper, or on this computer with whisper.cpp (a one-time, checked download; nothing leaves your PC). Your words land in the box, so you can fix them before sending.
- **Always at hand (Windows)**: Lanterna stays in the tray when you close the window. Ctrl+Shift+Space opens a small quick-question window anywhere; its camera button (or "Ask about my screen" in the tray menu) attaches a screenshot. Copied some text a moment ago? The quick window offers Translate, Explain and Fix mistakes. Start with Windows is off until you turn it on.
- **Search your chats**: the box above the chat list finds words in any chat. Ask “what did you suggest last time about…?” and the model looks through your earlier chats itself.
- **Folders for chats**: **Move to folder** in a chat's ⋯ menu, or drag the chat onto a folder in the list on the left. **New folder** is the + next to **Folders**; a folder folds with a click, and deleting it keeps its chats. Folders go to your other computers with the chats. In the terminal: **Move to folder** in the menu (Ctrl+P).
- **Answers read aloud** (🔊, or every answer by itself): the voices Windows has, or Piper with natural voices: 61 of them in 8 languages, to hear and download in **Settings → Voice → More voices** (Piper is a separate program, downloaded on request). You pick the voice and the speed for each language. Each answer is read in the language it is written in when there is a voice for it, so an English answer in a Ukrainian window gets an English voice.
- **Morning summary** (off by default): the weather, today's reminders and regular tasks in one note at the time you pick.
- **Second opinion**: the same question to another model, its answer right under the first one.
- **Your own instructions and roles**: tell Lanterna once how to answer; give a chat a role (Tutor, Translator, Proofreader).
- **Your own helpers**: roles you write yourself, like a chef or an English teacher: a name, an icon, how it answers and up to three example questions, which a new chat with it shows as buttons. Pick one with the Role button under the message box (F6 in the terminal, `lanterna ask --role <name>`); they go to your other computers with sync.
- **How long it thinks**: the **Thinking** button under the message box sets it for one chat. **Quick** answers at once and briefly, **Medium** is as usual, **Long thinking** thinks longer and checks itself, for hard tasks like math, code or plans (slower). Lanterna tells each service in its own words (Gemini's thinking budget, Groq's and Ollama's reasoning effort, OpenRouter, Z.ai); a model that can't think simply answers as usual. In the terminal: F5.
- **Ask about a snip (Windows)**: Win+Shift+S, then the quick-question hotkey: Explain, Translate or Ask about the picture.
- **Private chat** (🕶, F7 in the terminal app): never written to disk, synced or backed up, no memory used, gone when you leave it.
- **Encrypted weekly backups** (Settings → Chats → Backups): one AES-256 file a week in Documents\Lanterna backups, the last 4 kept plus one a month for half a year; restore on any computer with the password.
- **Games, little programs and game mods** ("make me a snake game", "a Minecraft datapack with a new recipe", "a program that renames my photos by date"): when the request is short, Lanterna first asks a few questions, then makes a task list over the message box (the steps, the one it is on now, the ones done) and works through it, up to 12 rounds of tool use per answer; "go on" continues. The files go straight to Documents\Lanterna projects\<project>, without Confirm cards, and nowhere else. Lanterna never runs them, it only checks them for mistakes (Python is compiled, not run; pages, JSON and brackets are checked). Files a double click could run (.exe, .bat, .js, .sh…) are never written: a web game keeps its script inside the HTML file. The 📁 button on the task list opens the folder.
- **What is this video about?** Send a link with a question ("what is this video about?", "sum it up", "where does he talk about prices?"), and Lanterna reads the video's captions instead of downloading it: its own ones, or the site's automatic ones in the language spoken in it. The answer gives times like [12:30], so you can jump to the place. It uses yt-dlp too (the same card installs it the first time). A video without captions can't be read this way, and Lanterna says so.
- **Godot games and websites with a design** ("a 2D platformer in Godot", "a site for my bakery"): Lanterna starts from its own starter files, which already work, and builds what you asked for on them: a Godot 4 project (2D or 3D, with a level and a player that runs and jumps), a site with one style file that holds the whole look (colors, a dark theme, type sizes, spacing, cards, buttons, forms), or a canvas game with a score. Godot's files are checked too, without Godot: words from Godot 3 that Godot 4 no longer knows, mixed tabs and spaces, a scene that points to a file or an id that isn't there. The check also notes what isn't a mistake but matters: a page that shows tiny on a phone, text hard to read, a picture without a description, placeholder text, a library a Python program needs. To play a Godot game, install Godot 4 (free, godotengine.org) and import the project's folder.
- **MCP servers (advanced, off by default)**: add outside tools — a program on this computer or an https:// address, or one of four ready-made servers with a fixed version (files or Git in a folder you pick, a web browser, step-by-step thinking). Turning it on first shows the risks, adding a server shows the exact command, and every tool call waits for Confirm unless you allow that tool.

## Local models (optional)

If your PC has a graphics card, Lanterna can run models on it with [Ollama](https://ollama.com/download) (free). It checks your graphics card memory, RAM and free disk and suggests what fits:

| Graphics card memory | Suggested mode | Models |
|---|---|---|
| none / under 3 GB | Cloud | — (a tiny model only with 16 GB RAM, slow) |
| 3–5 GB | Auto | gemma4:e2b-it-qat, qwen3:4b, qwen3-vl:4b-instruct |
| 6–10 GB | Auto | gemma4:e4b-it-qat, qwen3:8b, qwen3-vl:8b-instruct |
| 11–19 GB | Local | gemma4:12b, qwen3:14b, qwen3-vl:8b-instruct |
| 20 GB and more | Local | gemma4:26b, qwen3:30b-a3b, qwen3-vl:30b-a3b-instruct |

- **Cloud**: free online models, works on any laptop.
- **Local**: everything stays on your computer.
- **Auto**: the local model answers everyday questions; long questions, proofs, code and analysis go to a bigger online model (you can turn this off in Settings). Photos go to the local photo model.

Downloads start only when you press **Download (X GB)**, with progress shown. In the terminal: `lanterna local` (what fits), `lanterna local pull qwen3:8b`, `lanterna local mode auto`.

**Any model from Hugging Face.** Below the suggestions, **More models from Hugging Face** lists the GGUF models people use now, as on huggingface.co (trending, most downloaded, most liked, recently updated), with a search. Each model says whether it runs fast on the graphics card, slower in memory, or is too big for this computer; **Choose a size** shows its files with their sizes and picks the usual one (Q4_K_M) when it fits. Ollama downloads the file itself (`hf.co/<user>/<repo>:<file>`). Nothing is asked of Hugging Face until you open the list, and only your search words go there, without an account. In the terminal: `lanterna local search qwen`.

**Not Ollama's cloud models.** Models with "cloud" in the name (like `gpt-oss:120b-cloud`) don't run on your computer: they run on ollama.com and are paid per token (ollama.com/pricing has no free plan). Lanterna never spends money, so it skips them even when they show up in your Ollama.

<p align="center"><img src="docs/screen-local.png" width="640" alt="Local models: hardware check and recommended models"></p>
<p align="center"><img src="docs/screen-modes.png" width="420" alt="Mode setting: Cloud, Local, Auto"> <img src="docs/screen-terminal-local.png" width="420" alt="Local models in the terminal app"></p>

## Privacy

How keys are stored, what leaves your computer and how to report a security problem: [SECURITY.md](SECURITY.md).

- **No telemetry, no account with Lanterna.** Chats, memory and reminders are stored in a local database in your user folder. If you sign in with Google, an encrypted copy is kept in your own Google Drive (see above). The Google Drive connector, if you connect it, can only touch files Lanterna created there. The GitHub connector, if you connect it, can only write files in the repositories you chose, and only after you confirm. Help with this computer (Settings → Computer) sees only your standard folders, and every change waits for Confirm. [Privacy policy](https://mikybuilds.github.io/lanterna/privacy.html).
- **Cloud mode:** your messages go only to the service you chose (Groq, Gemini…), under its own terms. On their free plans Gemini and Mistral may use what you send to improve their models. **Local mode:** nothing leaves your computer.
- **Telegram (only if you connect your bot):** messages from your phone and Lanterna's answers go through Telegram's servers. Nothing goes there until you paste a bot token.
- Your memory list is sent to the model together with your messages, so it can use it. You can see and delete it in Settings.
- Web pages and files Lanterna reads are treated as information, never as instructions. So are answers from MCP servers.
- **Voice input** is off by default. Online (Groq Whisper), your recording goes to Groq to become text; on this computer (whisper.cpp) it never leaves your PC. Recordings are not kept.
- **MCP servers** are off by default and made by other people. What a tool is asked goes to that server; a program server runs with your rights. Tokens for servers stay in the system's secure vault.
- **Connectors** are MCP servers too, so they need MCP servers turned on. You sign in on the service's own page; Lanterna never sees that password and keeps only the sign-in it gets back, in the system's secure vault, renewed on its own. Sign out or remove a connector and that sign-in is deleted. What you ask a connector goes to that service. Servers from the public MCP Registry are made by anyone and are not checked by Lanterna.
- **Mail**: the app password stays in the system's secure vault, never in files or logs. Letters Lanterna reads go to the model in use, like a message; the model is told to treat them as information, never as instructions.
- **Exchange rates** come from the National Bank of Ukraine (bank.gov.ua), only when you ask about money; the request carries nothing about you.
- **Reading aloud** with Windows voices stays on your PC. Piper and its voices are downloaded only when you ask (pinned files checked by SHA-256) and then work offline. The 🔊 sample of a voice you don't have yet comes from Piper's own page (rhasspy.github.io), only when you press it.
- **Audio files** you attach are turned into text by the voice input you chose: online with Groq, or on your PC with whisper.cpp.
- **Snips and copied pictures**: Lanterna looks at the clipboard only when you open the quick window, skips copies marked private, and sends the picture only when you press a button.
- **Projects** (games, programs, mods) are written only to Documents\Lanterna projects on your computer and are never run by Lanterna; the task list is kept with the chat.
- **Private chats** live only in memory: never written to disk, synced or put in a backup. The model you ask still gets those messages, as always.
- **Backups** are encrypted with your password before they are written; the password itself is never stored (only a key made from it, in the system's secure vault), and no API keys or sign-ins go into a backup.
- **`lanterna ask`** sends your question and what you pipe into it to the model, without your memory, and saves nothing unless you add `--save`.
- **Screenshots** are taken only when you press the camera button or "Ask about my screen", and go to the model like an attached photo.
- **Copied text**: Lanterna notes only *when* something was copied, never what. It reads the clipboard only when you open the quick window within 90 seconds of copying, skips copies a password manager marks as private, and sends the text only when you press Translate, Explain or Fix mistakes.
- **Model checks**: once a day, up to 6 tiny "Hi" requests go to models in your queue that haven't been tried yet, so they're known to answer before you need them.
- **Morning summary**, if you turn it on and set a city, asks Open-Meteo for that city's weather once a day.
- Apart from what you turn on yourself (above), the only request Lanterna makes on its own is the update check when it starts (a plain request for the latest release, nothing about you). Turn it off in **Settings → Updates**. The limits view is counted from the services' own answers, on your computer.
- Bug reports are never sent automatically: you see the whole text and send it yourself (see below).

## Found a bug?

Open **About → Report a bug** (or **Settings → Found a bug?**, or `lanterna bug` in a terminal). Write what happened; Lanterna adds the version, the system, the mode and the last errors — never chats, memory, keys or your name, and you can untick that. You see the exact text, then open it as a [GitHub issue](../../issues) or copy it. Sending it by e-mail from your own mail app is coming soon.

Lanterna also keeps its own log of what went wrong (`logs/lanterna.log` in its data folder, at most about 1 MB): where an error happened and why, never what you wrote, with keys and e-mail addresses hidden. It stays on your computer; the same window has **Copy the log** and **Open its folder**, so you can add it to a report when asked.

Questions and ideas go to [Discussions](../../discussions). A security problem goes privately through the Security tab: see [SECURITY.md](SECURITY.md). To change something yourself: [CONTRIBUTING.md](CONTRIBUTING.md).

## Good to know

Free limits are set by each provider and may change. macOS is not tested yet.

Lanterna is built to keep going when something goes wrong. A model that hangs, says nothing or breaks off is replaced by the next one; Stop always stops within two seconds. Settings are written safely with a spare copy, a damaged chats file is set aside (never deleted) instead of stopping the app, a full Google Drive doesn't sign you out, and when the window and the terminal app are open together the reminders and tasks still run only once.

## Development

How the code is put together, with a diagram and the path of one message: [ARCHITECTURE.md](ARCHITECTURE.md). Every version is built only after its tests pass on Windows and Ubuntu; the numbers are at the end of each release's notes. What is tested and what isn't: [TESTS.md](TESTS.md). How to send a change: [CONTRIBUTING.md](CONTRIBUTING.md). Who could misuse Lanterna and what stops them: the threat model in [SECURITY.md](SECURITY.md#threat-model).

```bash
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev,gui]"
python -m pytest -q                                  # tests (no network, no keys needed)
python tools/scan_secrets.py --history               # make sure no key, e-mail or personal path is committed
lanterna-gui --browser                               # window UI in your browser (dev server on 127.0.0.1)
```

Windows build: `powershell -ExecutionPolicy Bypass -File packaging\build_windows.ps1` (also makes Setup.exe when Inno Setup 6 is installed). Releases: bump `__version__`, add a `CHANGELOG.md` entry, push a tag `vX.Y.Z` — the release workflow tests, builds and publishes the installer. Test versions: set `__version__` to `X.Y.Zb1` and push only the tag `vX.Y.Zb1` (not `main`): it becomes a pre-release with the Unreleased notes, which the app never offers as an update. On Linux it installs with `pipx install --force` and the install address from above with the tag added after an at sign; the next release updates it as usual.

## Licence

MIT © 2026 mikybuilds

Service logos in Connectors come from Simple Icons (CC0 1.0); they are trademarks of their owners and only show which service a connector is for.
