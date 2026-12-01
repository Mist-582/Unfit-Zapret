# Unfit Zapret

Кроссплатформенный графический менеджер обхода DPI для **Windows** и **Linux** (на базе [zapret](https://github.com/bol-van/zapret) `winws` / `nfqws` и PyQt6).

## Возможности (v2.3.4)
- **Установщик Inno Setup + `--standalone`:** единый установщик `Unfit-Zapret-Setup.exe` для удобной установки в `C:\UnfitZapret` (с автоматической выгрузкой драйвера `WinDivert` при обновлении, удалении и выходе), корректная иконка и метаданные PE (`Unfit Zapret v2.3.4.0`), а также `Unfit-Zapret-win64.zip` для бесшовного автообновления с сохранением `zapret_config.json` и `*-user.txt`
- **Steam, Epic Games, Fortnite и Discord Media/Демка:** расширенный обход Steam, Epic Games / Fortnite (убраны блокирующие исключения, добавлены CDN/EOS/EAC-домены), исправлена загрузка картинок и вложений Discord (`cdn.discordapp.com/attachments/`, `media.discordapp.net`, `images-ext-*.discordapp.net`) и демонстрации экрана (`50000–65535` + TCP Media/CDN)
- **Расширенные списки доменов и Telegram:** полная база доменов Discord, Steam, Epic/Fortnite, игр, AI, GitHub/CDN и всех доменов Telegram + ретрансляторов локального WS-моста (`list-telegram.txt` + `list-general.txt`)
- **20 актуальных стратегий обхода DPI 2026 года:** 12 свежих пресетов (`ALT13 Sochi`, `ALT11 Sferum 664 + STUN2`, `EXP 480`, `Fake TLS Auto`, `ALT9 Ozon`, `ALT7 SNIExt+1`) и 8 кастомных стратегий `[Unfit AI-1..8]` против ML/ИИ-анализаторов ТСПУ
- **Двойной обход Telegram:** DPI-десинхронизация (`list-telegram.txt`, `ipset-telegram.txt`, порт `5222`) + улучшенный **Telegram WS-Мост** (`127.0.0.1:1443`, пре-пул WebSocket, обход блокировок по Cloudflare на порту 443/80 и кнопка самопроверки)
- **Встроенный DNS-AI (`dns-ai.ru`):** включение шифрованного DNS в один клик с проверкой доступности резолверов (нативный DoH на Windows 11, DNS-AI.exe на Windows 10, DoT на Linux) и исключением доменов Antigravity OAuth/API и IP DNS-AI от DPI-десинхронизации
- **Удобная установка:** ярлык на рабочем столе и автоматическая миграция настроек/пользовательских списков из старых версий (`C:\UnfitZapret`, `C:\ProgramData\UnfitZapret`)
- **Авто-Тюнинг** с параллельной проверкой YouTube, Discord и Telegram и подбором Fake SNI
- **Кроссплатформенный автозапуск:** Планировщик задач Windows (`SYSTEM`) и `systemd`-сервис Linux
- **Умные исключения** и автоматическое обновление прямо из интерфейса

## Поддерживаемые ОС и архитектуры

| Платформа | Архитектура | Файл в Releases | Движок |
| :--- | :--- | :--- | :--- |
| Windows 10/11 | `x86_64` (64-bit) / `ARM64` | `Unfit-Zapret-Setup.exe` / `Unfit-Zapret-win64.zip` | `winws.exe` + `WinDivert64` |
| Windows 10/11 | `x86` (32-bit) | `Unfit-Zapret-win-x86.zip` | `winws.exe` + `WinDivert32` |
| Linux | `x86_64` (`amd64`) | `Unfit-Zapret-linux-x86_64.tar.gz` | `nfqws` + `nftables`/`iptables` |
| Linux | `arm64` (`aarch64`, Raspberry Pi / серверы) | `Unfit-Zapret-linux-arm64.tar.gz` | `nfqws` + `nftables`/`iptables` |
| Linux | `armv7` (`armhf`, 32-bit ARM) | `Unfit-Zapret-linux-arm.tar.gz` | `nfqws` + `nftables`/`iptables` |
| Linux | `x86` (`i686`, 32-bit) | `Unfit-Zapret-linux-x86.tar.gz` | `nfqws` + `nftables`/`iptables` |

## Быстрый старт

### Windows (64-bit / ARM64)
1. Скачайте **`Unfit-Zapret-Setup.exe`** (установщик, рекомендуется) или portable-архив `Unfit-Zapret-win64.zip` из [Releases](https://github.com/Mist-582/Unfit-Zapret/releases/latest).
2. Запустите установщик от имени администратора — он установит программу в `C:\UnfitZapret`, настроит права и создаст ярлык на рабочем столе; дальнейшие обновления скачиваются и применяются автоматически из интерфейса.

### Если сработал Защитник Windows
Программа использует легитимный open-source драйвер перехвата пакетов `WinDivert64.sys` и утилиту `winws.exe` (как в оригинальном `zapret`). Если Защитник Windows по ошибке блокирует папку программы, откройте **Безопасность Windows → Защита от вирусов и угроз → Управление настройками → Исключения** (или нажмите кнопку **«Защитник Windows»** на вкладке «Логи и файлы») и добавьте папку установки (например, `C:\UnfitZapret`) вручную.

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
python -m nuitka --standalone --enable-plugin=pyqt6 --windows-console-mode=disable --windows-uac-admin --windows-icon-from-ico=app_icon.ico --company-name="Unfit" --product-name="Unfit Zapret" --file-description="Unfit Zapret DPI Bypass Manager" --file-version=2.3.4.0 --product-version=2.3.4.0 --copyright="Mist-582" --output-dir=..\_nuitka_out --output-filename=Unfit-Zapret.exe zapret_manager.py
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
