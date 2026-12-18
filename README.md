# Unfit Zapret

Кроссплатформенный графический менеджер обхода DPI для **Windows** и **Linux** (на базе [zapret2](https://github.com/bol-van/zapret2) `winws2` / `nfqws2` + Lua-движок и PyQt6).

## Возможности (v2.5.6)
- **Исправление v2.5.6 (Чистый Авто-Тюнинг без искажений):** Авто-Тюнинг теперь гарантированно отключает активный обход (включая службы и дочерние процессы) и сбрасывает драйвер WinDivert перед стартом, блокирует ручной и фоновый перезапуск обхода на время подбора и прерывает тест при неудачной остановке, исключая ложные результаты
- **Исправления v2.5.5 (`zapret2 v1.0.9`, YouTube WS Fixer + Fast TCP и Discord Gateway):** ядро обновлено до `bol-van/zapret2 v1.0.9` (`winws2.exe`, `nfqws2`, `WinDivert`, Lua-скрипты), добавлен режим **WS Fixer v1.0.9 + Fast TCP (`ws-fixer-tcp`)** (сбрасывает зарезанный QUIC на `googlevideo.com`, комбинирует `wssize_first_retry`, нативный `wssize_fixer:wsize=1:scale=1` и TLS-фейки активной стратегии для быстрого старта видео без падения скорости), профиль `YoutubeGoogle` использует `--import=i` и `:ip_id=zero`, все 13 стратегий `[Unfit v2-1..13]` перенесены в начало списка (`#1–#13`, добавлены `#11–#13` против декабрьских правил ТСПУ), реализовано автообновление `hosts` с `gateway.discord.gg`, авто-миграция устаревшего `Fake SNI = www.google.com` на `www.sferum.ru` и добавлены поддомены `gateway-us-east1-*.discord.gg` / `youtube.googleapis.com`
- **Исправления v2.5.4 (YouTube `wssize_first_retry`, Discord Gateway WSS и Fake SNI):** убран `wssize_first_retry` с `YoutubeGoogle` (устранена ошибка `WinError 10054` на `www.youtube.com`, при этом `GooglevideoWS` сохранился для `googlevideo.com`), добавлены `gateway.discord.gg` и PTB/Canary домены в hosts-фикс Discord, добавлена реальная проверка WebSocket `wss://gateway.discord.gg` (`101 Switching Protocols`) в Авто-Тюнинге и на Главной, а Авто-Тюнинг теперь тестирует фактический `Fake SNI` из настроек
- **Исправления v2.5.3 (YouTube WS, `^google.com` и диагностика конфликтов):** точное исключение `^google.com` в `list-exclude.txt` (разблокирована работа обхода для `*.l.google.com` и `youtube.com`), применение `wssize` (`ws-disorder`/`ws-disorder2`/`ws-fake`) также и к `YoutubeGoogle` (обход жёсткого 16KB-ТСПУ), добавлен `list-google.txt` в QUIC, две новые стратегии `#24–#25` для строгого ТСПУ, повтор запуска при занятом WinDivert в Авто-Тюнинге и предупреждение о конфликтах драйвера Kaspersky `klim6` / активных VPN
- **Исправление v2.5.2 (Ярлык на рабочем столе):** устранён дубль ярлыка «Unfit Zapret» после установщика Inno Setup (учитывается ярлык в Общем рабочем столе `Public\Desktop`, старый дубликат автоматически удаляется при запуске или обновлении)
- **Исправления v2.5.1 (Светлая тема Windows и Умный DNS):** принудительная тёмная палитра и кастомная отрисовка чекбоксов/диалогов (исправлен невидимый текст в уведомлениях и незаметные галочки на ПК со светлой темой Windows), безопасное авто-переключение DNS (выключено по умолчанию, остановка таймеров и отмена активного тика при снятии галочки, защита от ложных срабатываний и блокировка случайной прокрутки выпадающих списков колёсиком)
- **Умный DNS + авто-выбор + авто-переключение:** база из 12 DoH/DoT DNS (`Comss.one`, `Xbox DNS`, `DNS-AI`, `Cloudflare`, `Google`, `AdGuard`, `Control D`, `NextDNS`, `Quad9`, `OpenDNS`, `CleanBrowsing`, `Malw.link`), тест реальной скорости резолвинга по TLS/HTTP2 с проверкой от подмены, авто-выбор самого быстрого рабочего DNS и фоновое авто-переключение при бане провайдером (с оффлайн-защитой, карантином и гистерезисом)
- **Личная БД незаблокированных IP с автосинхронизацией (`lists/unfit-ip-db.json`):** расширенные проверенные пулы IP для картинок Discord (`28` IP), превью YouTube (`24` IP), Dead by Daylight CloudFront/Cloudflare (`22` IP) и STUN-серверов, автоматическая синхронизация с GitHub и проверка работоспособности по TLS SNI
- **Расширенное управление Discord Voice и отдельная стратегия Discord:** 7 профилей голоса (`Низкий пинг AutoTTL + Light Fake`, `Сбалансированный`, `Чистый UDPLen`, `Лёгкий Zero-Fake`, `Анти-отвал WebRTC/DTLS`, `BadSum Fake`, `Классический`), диапазон `EXTENDED` (`50000–50500`), ручная настройка `repeats` / `ip_ttl`, отдельная TCP-стратегия только для Discord без влияния на YouTube и живой тест пинга/джиттера по UDP STUN
- **Ядро zapret2 + свои Lua-протоколы + Flowseal 2.0.0:** переход на `winws2.exe` / `nfqws2`, 8 наших кастомных протоколов `[Unfit v2-1..8]` на базе `lua/unfit-protocols.lua` в начале списка + 15 стратегий Flowseal 2.0, режим **YouTube WS** (`wssize-compensate.lua`, `wssize-retry.lua`) и `quic-upgrade.lua` (QUIC v2)
- **Антивирус и целостность файлов:** первая карточка функций на Главной — переключатель в 1 клик **«Добавить в исключения» / «Убрать из исключений»** для Защитника Windows (`Add-MpPreference` / `Remove-MpPreference`) + проверка целостности 53 ключевых компонентов (движки, WinDivert, `.bin`-шаблоны, Lua, списки) и их автоматическое восстановление с GitHub или встроенного пакета
- **Фикс Dead by Daylight + Epic Games / Fortnite:** домены `deadbydaylight.com`, `bhvr.com`, `bhvrdbd.com`, `bhvronline.com` и EAC вынесены в `list-exclude.txt` (и `GAME_KEYWORDS` расширен для DbD/Fortnite/BattlEye), плюс на **Главной** добавлена панель Dead by Daylight (`Проверить DbD` и переключатель `Включить DbD hosts`)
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
python -m nuitka --standalone --enable-plugin=pyqt6 --windows-console-mode=disable --windows-uac-admin --windows-icon-from-ico=app_icon.ico --company-name="Unfit" --product-name="Unfit Zapret" --file-description="Unfit Zapret DPI Bypass Manager" --file-version=2.5.6.0 --product-version=2.5.6.0 --copyright="Mist-582" --output-dir=..\_nuitka_out --output-filename=Unfit-Zapret.exe zapret_manager.py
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
