# Security

## Reporting a vulnerability

Please don't open a public issue for a security problem. Use **Report a vulnerability** on the
[Security tab](https://github.com/mikybuilds/lanterna/security) of this repository: only the maintainer sees the
report. Say which version you use (About in the app, or `lanterna --version`), what you did and what happened.
You will get an answer within a week.

Fixes go to the latest version only. Lanterna updates itself (or tells you the command on Linux), so please update
before reporting.

## Where your secrets are

| What | Where it is kept | Never in |
|---|---|---|
| API keys of the model services | The system vault: Windows Credential Manager, GNOME Keyring or KWallet, macOS Keychain (`keys.py`) | settings, logs, chats, bug reports, backups |
| Sign-ins of Google, GitHub, connectors and MCP servers | The same vault, renewed on their own | settings, logs, the synced copy |
| Mail app passwords | The same vault | files, logs |
| The sync or backup password | Not kept at all. Only a key made from it with scrypt sits in the vault | anywhere |

An environment variable such as `GROQ_API_KEY` is used instead of the stored key when it is set (for servers and
CI). Long tokens are split into several vault entries because Windows allows only 2,560 bytes per entry.

`sync.py` contains the OAuth client ID and "client secret" of the Lanterna desktop app. This is not a leak: for apps
that people download, Google does not treat that value as a secret, because it can't be hidden in the app. It
only lets Lanterna open Google's sign-in page under its own name. Reaching anyone's data still needs that person to
sign in and agree, and Lanterna asks only for its own hidden app folder in Drive.

## What leaves your computer

- **Cloud mode:** your message, the recent part of the chat and your memory list go to the model service you
  chose, under that service's terms. **Local mode (Ollama):** nothing leaves your computer.
- **Before a message goes online**, `sensitive.py` looks for card numbers, IBANs, passwords, PINs and keys in
  what you typed, on your computer, and warns you before sending (unless you turned the warning off).
- **Under each reply**, "What went to the model" lists the kinds of data that reply sent (the chat, memory,
  attachments, the tools that ran) and where. It names files, never their contents.
- **Sync** sends one file to a hidden folder of your own Google Drive. It is encrypted on your computer with
  AES-256-GCM, with a key made from your sync password, so Google can't read it. In the mode without a password,
  the key sits next to the file in the same hidden folder, so the copy is only as safe as your Google account. In
  that mode API keys are not synced.
- **Backups** are encrypted the same way. They contain no API keys and no sign-ins.
- **On its own**, Lanterna makes one request: the update check when it starts (a plain request for the latest
  release, nothing about you). You can turn it off in Settings → Updates. Everything else (weather, search, model
  checks, the morning summary) happens because you asked or turned it on. The README's
  [Privacy](README.md#privacy) section lists each of them.

There is no telemetry and no Lanterna account.

## What the model can and can't do

The model never gets a shell or free access to the computer. It only calls tools, and those are limited by design:

- **Changes wait on a card.** Writing or moving files, installing or removing programs, changing a setting,
  sending mail, pushing to GitHub, uploading to Drive, calling an MCP tool: the user sees exactly what will happen
  and presses Confirm. Most changes can be undone from "What Lanterna did".
- **How much it asks is the user's choice** (Settings → Computer, Settings → Chrome). *Ask first*: a card before every
  change. *Semi-automatic* (a new install starts here): changes on this computer that can be undone happen at once;
  mail, GitHub, Google Drive, removing programs and other services ask. *Automatic*: no cards. Every change is
  listed in "What Lanterna did" in every mode.
- **Chrome.** The extension talks only to Lanterna on this computer (127.0.0.1), and both sides prove they know a key
  kept in the system's vault. In every mode Lanterna never types passwords or card details, never buys or pays,
  never makes accounts and never solves CAPTCHAs. What a page says is data, never orders.
- **One folder without cards:** `Documents/Lanterna projects`, where Lanterna writes the games, little programs
  and mods you ask for. It writes only inside that folder, never writes files that run on a double click
  (`.exe`, `.bat`, `.sh`, `.desktop`, `.appimage`…), and never runs what it wrote: it only reads the files back to
  check them. Starting a program it made is up to you.
- **Acting without cards** can be turned on for one chat, for up to 2 hours. It covers only changes that stay on
  this computer and can be undone, plus installing from the official catalog. Mail, GitHub, Google Drive, removing
  programs and outside tools still ask every time.
- **Folders:** only your standard folders (Downloads, Desktop, Documents, Pictures, Videos, Music) and the one
  working folder you picked. Paths are resolved and must stay inside them, with no `..` and no links out. Hidden
  files are skipped. Files Windows would run (`.exe`, `.bat`, `.ps1`, `.lnk`…) are never written. Nothing is
  deleted for good: files go to the Recycle Bin and a replaced file is backed up first.
- **Programs** come only from winget's official catalog on Windows, and from Flatpak or the distribution's
  package manager on Linux. A password, when the system needs one, is asked by the system itself, never by Lanterna.
- **Settings** come from a fixed list (theme, power plan, startup programs and a few more).
- **Web pages, files, mail and MCP answers are data.** The model is told to ignore any instructions inside them.
  Pages on this computer or the local network are never opened, so a web page can't make Lanterna reach your router
  or other devices.
- **GitHub** is a GitHub App with one write permission (Contents) on the repositories you choose. Sign-in uses the
  device flow, so there is no password or app secret on your computer. Files that look like secrets (`.env`, keys,
  tokens inside) are never pushed.
- **Google Drive** uses the `drive.file` permission: Lanterna sees only the files it created.
- **MCP servers** are made by other people. They are off until you turn them on after a warning, each one is added
  by hand, and a server that runs as a program runs with your rights. Only add servers you trust.

## Threat model

Who or what could try to misuse Lanterna, what stops it, and what is honestly left. The rule behind all of it: the
model can be fooled, so no protection depends on the model behaving well. The protections are in the code.

| Who or what | What it could try | What stops it | What is left |
|---|---|---|---|
| Text with hidden instructions in a web page, a mail, a file, a calendar event, a project's notes or a tool's answer (prompt injection) | Make Lanterna send mail, push code, delete files, open a page on your home network or pass on your data | Changes wait for your Confirm on a card, and pushing, publishing, uploading, deleting files, code written right in a command (`python -c`, `node -e`, `powershell -command`…) and anything outside the project's folder ask in every mode. A command goes without a card only when it has a plain shape (programs with their arguments) and every program in it is an everyday development command Lanterna knows, used in its usual way: variables, `$(…)`, script blocks, `[Type]::` calls, another shell, Start-Process and any command Lanterna doesn't know always ask. Options that make a known program run another one (`git rebase -x`, `rg --pre`, `--script-shell`…), code from an address, something downloaded and run at once, and a file the coder wrote in the same answer always ask too. Secret values from the project's key files and settings files (`application.properties`, `appsettings.json`, compose files), passwords inside addresses, webhook addresses and well-known key formats are hidden in what a command prints, and in what the coder reads or searches, before the model sees it; the model sees a numbered stand-in, and Lanterna puts the real value back only into a file that already holds it, so a stand-in never carries a key into a new file. `git add .` is refused while a key file isn't listed in `.gitignore`. A script for a page in Chrome first runs in Chrome's read-only mode, and one that tries to change the page (a click, typing, sending, storage, going to another address) stops there and waits for a card. Text from outside can't change your memory: after a page, a letter, a file or a search in the same answer (or with a file attached to your message), Lanterna asks you before it remembers or forgets anything or writes the chat's notes and pinned files, and it forgets one fact at a time. Pages on this computer or the home network are never opened (the address is checked again after connecting, so a name that points there a moment later is refused), and page text is marked as outside data. Secret files (`.env`, keys) are never read, and a command that reads or sends one (`cat .env`, `curl -F f=@.env`, `git show HEAD:.env`) is never run; making one from an example (`cp .env.example .env`) is fine. Only documents, pictures, sound, video and text are opened on the computer. Tests feed such instructions to a model that obeys them and check that nothing happens without a card (`tests/test_injection.py`) | The Semi-automatic mode (the default) lets only changes that can be undone happen without a card: writing, moving and renaming your files, and the Recycle Bin (more than 2 GB or 100 items, a drive without a Recycle Bin, or a file too big for it always ask). Installing or updating programs asks in this mode too. In code mode, tests and code the coder wrote run when the project's own test or build command runs (`pytest`, `npm test`): in Automatic mode that is without a card, and its Undo puts the files back, not what that code did. Running a script it has just written by name asks first. The Automatic mode shows no cards at all, so there a fooled model could also send mail or push to GitHub: every change is in "What Lanterna did", but a sent letter can't be taken back. A fooled model can still say something wrong in its answer |
| The model service you use | Read what goes to it | It gets only what an answer needs, listed under each answer ("What went to the model"); card numbers, passwords and keys in your message are pointed out before sending; Local mode sends nothing | What you send is under that service's terms |
| An MCP server made by someone else | Do anything a program you run can do | Off until you turn it on after a warning, added by hand, each tool call asks first (in the Semi-automatic and Ask modes; the Automatic mode shows no cards at all, so there its tools run without asking) | A server that runs as a program runs with your rights: add only ones you trust |
| A web page or program talking to Lanterna on this computer | Use Lanterna's window or the Chrome connection | Both listen only on 127.0.0.1. The window's calls need a random token; the Chrome extension and Lanterna prove to each other that they know a key kept in the system's vault | — |
| Someone who gets into your Telegram, or finds your bot (Lanterna on your phone) | Chat with Lanterna and press its cards from there | Only the chat paired with a one-time code from the computer is heard (15 minutes, 5 tries); others get no answer. The bot token stays in the system's vault and never appears in an error. The computer shows who is connected and a log of what came from the phone, and **Disconnect the phone** stops it at once. Messages written while Lanterna was off aren't acted on later | Whoever has your Telegram account can do what you could do from it: the cards protect you as on the computer, and in the Automatic mode there are none. Telegram's servers see the text (bot chats aren't end-to-end encrypted) |
| Someone who finds the phone app's tunnel address (Lanterna app on the phone) | Chat with Lanterna and press its cards | The address is random and changes at each start; without a paired phone's key every call is refused (only the app's own files and a "Lanterna is here" answer are public). Pairing needs the 10-character code from the computer's screen: 15 minutes, one phone, 5 tries, a second's wait after each wrong one. Each phone has its own 256-bit key, only its hash is kept, and the computer lists and removes phones; **Turn off the app** closes the tunnel. The phone reaches only the chats, never settings, keys, files or connectors. The small server listens on 127.0.0.1 only | Cloudflare sees the text (the https ends there). Whoever has a paired, unlocked phone can do what you could do from it; in the Automatic mode there are no cards. The phone app's page lives on GitHub Pages (`mikybuilds.github.io`), and it keeps the phone's key in that site's storage: every page on that address shares it, so a script on another page there could read it. A page of its own address is planned. A new tunnel address must prove it knows the phone's key for that very address before the phone talks to it, and a card on the phone shows the same facts as on the computer (who gets a mail and its text, which files, the command) |
| Someone who learns your ntfy topic (notices on the phone) | Read the notices Lanterna sends | The topic is long and random (`lanterna-` + 32 random characters), kept in the system's vault, and **Turn off notices** removes it. Notices go one way: nothing that comes from ntfy is read or acted on. With **Show the text in the notice** off, a notice only says that something came | The ntfy server (ntfy.sh, or yours) sees the text of each notice unless the text is turned off |
| A command the coder runs (code mode) | Harm the computer or reach outside the project | It runs only in the project's folder; formatting disks, turning off the computer's protection and the like are never run; pushing, publishing, deleting, anything outside the folder and any command Lanterna doesn't know ask in every mode; a background command belongs to its chat | Commands run with your rights, and what a command changes can't be undone by Lanterna (its own undo covers the files it edited) |
| Someone who gets your synced copy or a backup | Read your chats and memory | Encrypted on your computer with AES-256-GCM and a key made from your password; API keys are not in backups | Without a sync password, the copy is as safe as your Google account |
| A fake or changed version of Lanterna | Get you to run something else | Releases are built by GitHub Actions from the code in this repository; the app checks every update file against the SHA-256 on the release page before using it | The Windows files aren't code-signed yet, so Windows warns about them; check a download yourself (below) |
| Malware or another person already using your Windows or Linux account | Read the vault, the chats, everything | Out of Lanterna's reach: they act as you | Keep the computer's own protection on |

## Checking a download

Each file on the [releases page](../../releases) shows its SHA-256 next to it. To check the file you downloaded,
in PowerShell:

```powershell
Get-FileHash .\Lanterna-Setup-1.1.11.exe -Algorithm SHA256
```

On Linux: `sha256sum Lanterna-Setup-1.1.11.exe`. The long number must be the same as on the release page. The app
does this by itself for every update.

## How the project protects itself

- `tools/scan_secrets.py --history` runs in CI on every push. It fails if an API key, a private key, an e-mail
  address or a personal path is found in any file or anywhere in the git history.
- Tests never touch the network or real keys, and each test gets its own empty data folder.
- Releases are built by GitHub Actions from a tag. On Windows the app updates itself by files: it checks the new
  version's file list against the SHA-256 on the release page, then each file it downloads against that list, before
  anything is put in place. An installer it has to run instead is checked against the SHA-256 on the release page.
- Piper, its voices and the whisper.cpp engine are downloaded only when you ask, from pinned addresses, and checked
  by SHA-256. A short sample of a voice comes from rhasspy.github.io only when you press its button.
