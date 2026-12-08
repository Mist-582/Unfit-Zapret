# Unfit Zapret

Кроссплатформенный графический менеджер обхода DPI для **Windows** и **Linux** (на базе [zapret2](https://github.com/bol-van/zapret2) `winws2` / `nfqws2` + Lua-движок и PyQt6).

## Возможности (v2.4.5)
- **Ядро zapret2 + свои Lua-протоколы + Flowseal 2.0.0:** переход на `winws2.exe` / `nfqws2`, 8 наших кастомных протоколов `[Unfit v2-1..8]` на базе `lua/unfit-protocols.lua` (Phantom QUIC Draft-29, Double QUIC v2+D29, Syndata, Ghost MD5) в начале списка + 15 стратегий Flowseal 2.0 (`ALT9 Hostfakesplit Ozon`, `ALT6`, `ALT8`, `ALT14`, `Fake TLS Auto ALT4`, `ALT11`, `ALT13`, `EXP`, ...), режим **YouTube WS** (`wssize-compensate.lua`, `wssize-retry.lua`) и `quic-upgrade.lua` (QUIC v2)
- **Антивирус и целостность файлов:** кнопка в один клик **«Добавить в исключения Защитника»** (`Add-MpPreference` для папки программы, `bin/` и `winws2.exe`/`winws.exe`) + проверка целостности 53 ключевых компонентов (движки, WinDivert, `.bin`-шаблоны, Lua, списки) и их автоматическое восстановление с GitHub или встроенного пакета, если антивирус удалил файлы
- **Фикс Dead by Daylight + Epic Games / Fortnite:** домены `deadbydaylight.com`, `bhvr.com`, `bhvrdbd.com`, `bhvronline.com` и EAC вынесены в `list-exclude.txt` (и `GAME_KEYWORDS` расширен для DbD/Fortnite/BattlEye), плюс на вкладке «Исключения» доступны диагностика серверов DbD (`BHVR Auth`, `CDN`, `EAC`, `AWS GameLift`) и hosts-фикс подбора рабочих CloudFront/Cloudflare IP
- **Фикс картинок Discord и превью YouTube (`hosts`):** встроенный переключатель в один клик на главной вкладке подбирает доступные IP для превью YouTube (`i.ytimg.com`, `i9.ytimg.com`, `s.ytimg.com`) и медиа Discord (`media.discordapp.net`, `images-ext-*.discordapp.net`) и прописывает их в `hosts`; Авто-Тюнинг также тестирует `DS Media` через рабочий Cloudflare IP, даже если фикс `hosts` ещё выключен
- **Epic Games / Fortnite в исключениях:** все домены Epic Games, Fortnite, Unreal Engine, EasyAntiCheat, Rocket League и Fall Guys вынесены в `list-exclude.txt`, чтобы онлайн-матчи (включая загрузку катки в Fortnite) грузились без сбоев
- **Исправлена проверка Telegram и Авто-Тюнинга:** на главной Telegram проверяется живым прокси-зондом `tg_proxy.probe_proxy()` (когда запущен локальный WS-Мост), а в Авто-Тюнинге вместо `t.me` проверяется **DS CDN** (`cdn.discordapp.com`), исключая ложные срабатывания
- **Установщик Inno Setup + `--standalone`:** единый установщик `Unfit-Zapret-Setup.exe` для удобной установки в `C:\UnfitZapret` (с автоматической выгрузкой `WinDivert` при обновлении, удалении и выходе) и `Unfit-Zapret-win64.zip` для бесшовного автообновления с сохранением `zapret_config.json` и `*-user.txt`
- **Двойной обход Telegram + DNS-AI:** DPI-десинхронизация + локальный Telegram WS-Мост (`127.0.0.1:1443`) + шифрованный DNS-AI (`dns-ai.ru`) в один клик

## Поддерживаемые ОС и архитектуры

| Платформа | Архитектура | Файл в Releases | Движок |
| :--- | :--- | :--- | :--- |
| Windows 10/11 | `x86_64` (64-bit) / `ARM64` | `Unfit-Zapret-Setup.exe` / `Unfit-Zapret-win64.zip` | `winws2.exe` + `WinDivert64` + Lua |
| Windows 10/11 | `x86` (32-bit) | `Unfit-Zapret-win-x86.zip` | `winws2.exe` + `WinDivert32` + Lua |
| Linux | `x86_64` (`amd64`) | `Unfit-Zapret-linux-x86_64.tar.gz` | `nfqws2` + `nftables`/`iptables` + Lua |
| Linux | `arm64` (`aarch64`, Raspberry Pi / серверы) | `Unfit-Zapret-linux-arm64.tar.gz` | `nfqws2` + `nftables`/`iptables` + Lua |
| Linux | `armv7` (`armhf`, 32-bit ARM) | `Unfit-Zapret-linux-arm.tar.gz` | `nfqws2` + `nftables`/`iptables` + Lua |
| Linux | `x86` (`i686`, 32-bit) | `Unfit-Zapret-linux-x86.tar.gz` | `nfqws2` + `nftables`/`iptables` + Lua |

## Быстрый старт

### Windows (64-bit / ARM64)
1. Скачайте **`Unfit-Zapret-Setup.exe`** (установщик, рекомендуется) или portable-архив `Unfit-Zapret-win64.zip` из [Releases](https://github.com/Mist-582/Unfit-Zapret/releases/latest).
2. Запустите установщик от имени администратора — он установит программу в `C:\UnfitZapret`, настроит права и создаст ярлык на рабочем столе; дальнейшие обновления скачиваются и применяются автоматически из интерфейса.

### Если сработал Защитник Windows
Программа использует легитимный open-source драйвер перехвата пакетов `WinDivert64.sys` и утилиту `winws2.exe` (как в оригинальном `zapret2`). На Главной и во вкладке «Логи и файлы» есть кнопки **«Добавить в исключения»** (для Windows Defender) и **«Проверить целостность» / «Восстановить файлы»** — они защищают папку от ложных срабатываний и автоматически скачивают удалённые антивирусом компоненты. При использовании стороннего антивируса нажмите **«Открыть Защитника»** или добавьте папку установки (например, `C:\UnfitZapret`) в исключения вручную.

### Windows (32-bit x86)
1. Скачайте и распакуйте `Unfit-Zapret-win-x86.zip` (требуется Python 3.10+ и `pip install PyQt6`).
2. Запустите `ЗАПУСК_МЕНЮ.bat` от имени администратора.

### Linux (`x86_64`, `arm64`, `armv7`, `x86`)
```bash
tar -xzf Unfit-Zapret-linux-x86_64.tar.gz   # выберите свою архитектуру
cd Unfit-Zapret-linux-x86_64
chmod +x start_linux.sh
./start_linux.sh
```
Для Linux нужны `nftables` (или `iptables`), `curl`, `python3` и `PyQt6` (`start_linux.sh` проверит и поможет поставить `PyQt6` при первом запуске).

## Сборка из исходников
```powershell
python -m nuitka --standalone --enable-plugin=pyqt6 --windows-console-mode=disable --windows-uac-admin --windows-icon-from-ico=app_icon.ico --company-name="Unfit" --product-name="Unfit Zapret" --file-description="Unfit Zapret DPI Bypass Manager" --file-version=2.4.5.0 --product-version=2.4.5.0 --copyright="Mist-582" --output-dir=..\_nuitka_out --output-filename=Unfit-Zapret.exe zapret_manager.py
python build_zip.py --all-platforms
```

## Удаление
1. Остановите обход и при необходимости отключите автозапуск и DNS-AI в интерфейсе программы.
2. Удалите папку с программой (например, `C:\UnfitZapret`) и ярлык `Unfit Zapret` с рабочего стола.

## Code Signing Policy
Free code signing provided by [SignPath.io](https://signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).

- **Authors / Committers & Reviewers:** [Mist-582](https://github.com/Mist-582)
- **Approvers:** [Mist-582](https://github.com/Mist-582)
- **Privacy Policy:** Unfit Zapret does not collect, store, or transmit personal user data or telemetry. Network requests are limited to user-visible features (checking GitHub releases, optional DNS-AI resolver lookup, optional local Telegram WS-Proxy, and user-initiated connectivity checks).

## Лицензия
Проект распространяется под лицензией [GNU General Public License v3.0](LICENSE).

## Ссылки
- GitHub: https://github.com/Mist-582
- Telegram: https://t.me/mist_582
- Канал: https://t.me/UnfitShop
- Discord: https://discord.gg/8RwY28XkY3
