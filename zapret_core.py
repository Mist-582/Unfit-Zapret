from __future__ import annotations

import base64
import ctypes
import http.client
import ipaddress
import json
import os
import platform
import random
import re
import shutil
import signal
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional
from xml.sax.saxutils import escape as xml_escape

IS_WINDOWS = sys.platform == "win32"
IS_LINUX = sys.platform.startswith("linux")

if IS_WINDOWS:
    import winreg
    from ctypes import wintypes
    CREATE_NO_WINDOW = 0x08000000
    DETACHED_PROCESS = 0x00000008
    CREATE_NEW_PROCESS_GROUP = 0x00000200
    CREATE_BREAKAWAY_FROM_JOB = 0x01000000
    BACKGROUND_FLAGS = CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP
else:
    CREATE_NO_WINDOW = 0
    DETACHED_PROCESS = 0
    CREATE_NEW_PROCESS_GROUP = 0
    CREATE_BREAKAWAY_FROM_JOB = 0
    BACKGROUND_FLAGS = 0

TASK_NAME = "ZapretUltraStable"
SYSTEMD_SERVICE = "unfit-zapret.service"
LINUX_NFQ_NUM = 200
LINUX_FWMARK = 0x40000000
LINUX_NFT_TABLE = "unfit_zapret"

APP_NAME = "Unfit Zapret"
APP_VERSION = "2.5.6"
GITHUB_OWNER = "Mist-582"
GITHUB_REPO = "Unfit-Zapret"
GITHUB_AVATAR_URL = f"https://avatars.githubusercontent.com/{GITHUB_OWNER}?s=128"

IP_DB_REMOTE_URLS = (
    f"https://raw.githubusercontent.com/{GITHUB_OWNER}/{GITHUB_REPO}/main/lists/unfit-ip-db.json",
    f"https://cdn.jsdelivr.net/gh/{GITHUB_OWNER}/{GITHUB_REPO}@main/lists/unfit-ip-db.json",
)

BUILTIN_IP_DB = {
    "schema_version": 1,
    "updated_at": "2026-12-17",
    "source": "builtin",
    "dns_servers": [
        {
            "id": "comss",
            "name": "Comss.one DNS",
            "category": "bypass",
            "tags": ["Обход", "Игры", "AI"],
            "ipv4": ["45.8.146.108", "45.8.146.110"],
            "ipv6": [],
            "doh_template": "https://dns.comss.one/dns-query",
            "doh_host": "dns.comss.one",
            "dot_host": "dns.comss.one",
            "priority": 10,
            "desc": "Обход + Игры + AI",
            "check_url": "https://www.comss.ru/page.php?id=7315",
            "site_url": "https://www.comss.ru/page.php?id=7315",
        },
        {
            "id": "xbox_dns",
            "name": "Xbox DNS",
            "category": "bypass",
            "tags": ["Игры", "Консоли", "AI"],
            "ipv4": ["111.88.96.54", "111.88.96.55"],
            "ipv6": [],
            "doh_template": "https://xbox-dns.ru/dns-query",
            "doh_host": "xbox-dns.ru",
            "dot_host": "xbox-dns.ru",
            "priority": 15,
            "desc": "Игры + Консоли + AI",
            "check_url": "https://xbox-dns.ru/test/",
            "site_url": "https://xbox-dns.ru/",
        },
        {
            "id": "dns_ai",
            "name": "DNS-AI",
            "category": "bypass",
            "tags": ["AI"],
            "ipv4": ["45.15.184.29", "46.29.165.153"],
            "ipv6": ["2a12:5940:d4ef::2", "2a00:b700:3::1:96"],
            "doh_template": "https://dns.dns-ai.ru/dns-query",
            "doh_host": "dns.dns-ai.ru",
            "dot_host": "dns.dns-ai.ru",
            "priority": 20,
            "desc": "AI без VPN",
            "check_url": "https://dns-ai.ru/ip",
            "site_url": "https://dns-ai.ru/#setup",
            "dynamic_manifests": [
                "https://raw.githubusercontent.com/confeden/DNS-AI/main/endpoints.json",
                "https://dns-ai.ru/endpoints.json",
            ],
        },
        {
            "id": "cloudflare",
            "name": "Cloudflare 1.1.1.1",
            "category": "fast",
            "tags": ["Discord", "Игры"],
            "ipv4": ["1.1.1.1", "1.0.0.1"],
            "ipv6": ["2606:4700:4700::1111", "2606:4700:4700::1001"],
            "doh_template": "https://cloudflare-dns.com/dns-query",
            "doh_host": "cloudflare-dns.com",
            "dot_host": "one.one.one.one",
            "priority": 25,
            "desc": "Быстрый (Discord / Игры)",
            "check_url": "https://1.1.1.1/help",
            "site_url": "https://1.1.1.1/",
        },
        {
            "id": "google",
            "name": "Google Public DNS",
            "category": "stable",
            "tags": ["YouTube", "Google"],
            "ipv4": ["8.8.8.8", "8.8.4.4"],
            "ipv6": ["2001:4860:4860::8888", "2001:4860:4860::8844"],
            "doh_template": "https://dns.google/dns-query",
            "doh_host": "dns.google",
            "dot_host": "dns.google",
            "priority": 30,
            "desc": "Стабильный (YouTube / Google)",
            "check_url": "https://dns.google/",
            "site_url": "https://developers.google.com/speed/public-dns",
        },
        {
            "id": "adguard",
            "name": "AdGuard DNS",
            "category": "adblock",
            "tags": ["Без рекламы", "DoH"],
            "ipv4": ["94.140.14.14", "94.140.15.15"],
            "ipv6": ["2a10:50c0::ad1:ff", "2a10:50c0::ad2:ff"],
            "doh_template": "https://dns.adguard-dns.com/dns-query",
            "doh_host": "dns.adguard-dns.com",
            "dot_host": "dns.adguard-dns.com",
            "priority": 35,
            "desc": "Без рекламы + DoH",
            "check_url": "https://adguard-dns.io/en/welcome.html",
            "site_url": "https://adguard-dns.io/",
        },
        {
            "id": "controld",
            "name": "Control D Free",
            "category": "unfiltered",
            "tags": ["Без фильтрации", "DoH"],
            "ipv4": ["76.76.2.0", "76.76.10.0"],
            "ipv6": ["2606:1a40::", "2606:1a40:1::"],
            "doh_template": "https://freedns.controld.com/p0",
            "doh_host": "freedns.controld.com",
            "dot_host": "p0.freedns.controld.com",
            "priority": 40,
            "desc": "Без фильтрации + DoH",
            "check_url": "https://controld.com/free-dns",
            "site_url": "https://controld.com/free-dns",
        },
        {
            "id": "nextdns",
            "name": "NextDNS",
            "category": "fast",
            "tags": ["DoH"],
            "ipv4": ["45.90.28.0", "45.90.30.0"],
            "ipv6": ["2a07:a8c0::", "2a07:a8c1::"],
            "doh_template": "https://dns.nextdns.io/dns-query",
            "doh_host": "dns.nextdns.io",
            "dot_host": "dns.nextdns.io",
            "priority": 45,
            "desc": "Быстрый DoH",
            "check_url": "https://test.nextdns.io/",
            "site_url": "https://nextdns.io/",
        },
        {
            "id": "quad9",
            "name": "Quad9 Security",
            "category": "security",
            "tags": ["Защита", "Приватность"],
            "ipv4": ["9.9.9.9", "149.112.112.112"],
            "ipv6": ["2620:fe::fe", "2620:fe::9"],
            "doh_template": "https://dns.quad9.net/dns-query",
            "doh_host": "dns.quad9.net",
            "dot_host": "dns.quad9.net",
            "priority": 50,
            "desc": "Защита + Приватность",
            "check_url": "https://on.quad9.net/",
            "site_url": "https://quad9.net/",
        },
        {
            "id": "opendns",
            "name": "Cisco OpenDNS",
            "category": "reserve",
            "tags": ["Резерв"],
            "ipv4": ["208.67.222.222", "208.67.220.220"],
            "ipv6": ["2620:119:35::35", "2620:119:53::53"],
            "doh_template": "https://doh.opendns.com/dns-query",
            "doh_host": "doh.opendns.com",
            "dot_host": "dns.opendns.com",
            "priority": 55,
            "desc": "Надёжный резерв",
            "check_url": "https://welcome.opendns.com/",
            "site_url": "https://www.opendns.com/",
        },
        {
            "id": "cleanbrowsing",
            "name": "CleanBrowsing",
            "category": "reserve",
            "tags": ["Резерв", "DoH"],
            "ipv4": ["185.228.168.9", "185.228.169.9"],
            "ipv6": ["2a0d:2a00:1::2", "2a0d:2a00:2::2"],
            "doh_template": "https://doh.cleanbrowsing.org/doh/security-filter/",
            "doh_host": "doh.cleanbrowsing.org",
            "dot_host": "security-filter-dns.cleanbrowsing.org",
            "priority": 60,
            "desc": "Резервный DoH",
            "check_url": "https://cleanbrowsing.org/",
            "site_url": "https://cleanbrowsing.org/",
        },
        {
            "id": "malw",
            "name": "Malw.link DNS",
            "category": "bypass",
            "tags": ["Сообщество", "AI", "Игры"],
            "ipv4": ["179.254.166.171", "164.5.224.81"],
            "ipv6": ["2a12:bec4:1bb0:27dd::2", "2a13:82c0:0:d::3"],
            "doh_template": "https://dns.malw.link/dns-query",
            "doh_host": "dns.malw.link",
            "dot_host": "dns.malw.link",
            "priority": 65,
            "desc": "Сообщество / AI / Игры",
            "check_url": "https://malw.link/dns/",
            "site_url": "https://malw.link/dns/",
        },
    ],
    "discord_media_ips": [
        "162.159.138.234", "162.159.137.234", "162.159.137.232", "162.159.135.234",
        "162.159.136.234", "162.159.136.232", "162.159.137.233", "162.159.138.233",
        "162.159.136.233", "162.159.135.232", "162.159.135.233", "162.159.138.232",
        "162.159.128.232", "162.159.128.233", "162.159.129.232", "162.159.129.233",
        "162.159.130.232", "162.159.130.233", "162.159.133.232", "162.159.133.233",
        "162.159.134.232", "162.159.134.233", "162.159.135.235", "162.159.136.235",
    ],
    "youtube_img_ips": [
        "74.125.205.100", "74.125.131.100", "209.85.233.100", "64.233.162.100",
        "64.233.165.100", "142.251.157.4", "142.251.156.13", "142.251.152.4",
        "173.194.222.100", "173.194.73.100", "142.251.1.100", "142.250.74.78",
        "142.250.150.100", "142.250.185.78", "142.251.32.78", "142.250.184.174",
    ],
    "dbd_cloudfront_ips": [
        "108.156.22.50", "52.84.50.9", "52.84.50.64", "3.167.2.113",
        "3.167.2.94", "13.32.28.24", "13.32.28.93", "18.165.61.50",
    ],
    "dbd_cloudflare_ips": [
        "162.159.138.232", "162.159.134.42", "172.64.155.141", "104.18.16.241",
        "104.18.2.180", "104.18.3.180", "162.159.135.42", "162.159.136.232",
    ],
    "stun_servers": [
        ["stun.cloudflare.com", 3478],
        ["stun.l.google.com", 19302],
        ["stun1.l.google.com", 19302],
        ["stun.nextcloud.com", 443],
        ["stun.sipgate.net", 3478],
    ],
}

DISCORD_VOICE_PROFILES = {
    "low_ping": {
        "name": "Низкий пинг (AutoTTL + Light Fake)",
        "desc": "Минимум задержки и джиттера: 2 лёгких фейка с ограничением TTL не долетают до Discord",
    },
    "balanced": {
        "name": "Сбалансированный (STUN2 + TTL-Fake)",
        "desc": "Стабильный коннект и низкий пинг на большинстве провайдеров",
    },
    "udplen_clean": {
        "name": "Чистый UDPLen (без фейков)",
        "desc": "Меняет длину только пакетов STUN/Discovery, не создавая лишнего трафика в голосе",
    },
    "zero_light": {
        "name": "Лёгкий Zero-Fake (1 пакет + TTL)",
        "desc": "Максимально щадящий профиль для слабого или нестабильного канала",
    },
    "anti_drop": {
        "name": "Анти-отвал WebRTC/DTLS",
        "desc": "Отдельно пробивает DTLS Handshake при «RTC Connecting» или зависании демки",
    },
    "badsum_fake": {
        "name": "BadSum Fake (битая контрольная сумма)",
        "desc": "Идеально для низкого пинга, если провайдер режет стандартный TTL-обход",
    },
    "classic": {
        "name": "Классический (ACTIVE_DISCORD ×6)",
        "desc": "Агрессивный классический профиль (если лёгкие профили не пробивают войс)",
    },
}

DNS_AI_TEMPLATE = "https://dns.dns-ai.ru/dns-query"
DNS_AI_TLS_HOST = "dns.dns-ai.ru"
DNS_AI_MANIFESTS = (
    "https://raw.githubusercontent.com/confeden/DNS-AI/main/endpoints.json",
    "https://dns-ai.ru/endpoints.json",
)
DNS_AI_BUILTIN_V4 = ("194.87.196.13", "45.151.102.219")
DNS_AI_BUILTIN_V6 = ("2a00:b700:5::3:62", "2a12:5940:d4ef::219")
DNS_AI_RETIRED = (
    "217.60.10.20", "94.232.43.149", "185.251.90.181", "2a0a:2b41:0:3840::53",
    "192.144.59.14", "2a0d:8480:0:67c::14", "186.246.49.127", "2a0a:2b41:0:500d::53",
)
DNS_AI_WIN_EXE_URL = "https://github.com/confeden/DNS-AI/releases/latest/download/DNS-AI.exe"


def detect_arch() -> str:
    m = platform.machine().lower()
    if m in ("amd64", "x86_64", "x64"):
        return "x86_64"
    if m in ("i386", "i486", "i586", "i686", "x86"):
        return "x86"
    if m in ("aarch64", "arm64", "armv8b", "armv8l"):
        return "arm64"
    if m.startswith("arm"):
        return "arm"
    return "x86_64"


def get_platform_label() -> str:
    os_name = "Windows" if IS_WINDOWS else ("Linux" if IS_LINUX else sys.platform)
    return f"{os_name} {detect_arch()}"


def _subproc_hidden_kwargs() -> dict:
    return {"creationflags": CREATE_NO_WINDOW} if IS_WINDOWS else {}


def get_embedded_assets_zip() -> Optional[Path]:
    src_dir = Path(__file__).resolve().parent
    if not is_compiled_binary() and (
        (src_dir / "bin" / "winws2.exe").exists() or (src_dir / "bin" / "winws.exe").exists()
    ):
        return None
    candidates = [
        src_dir / "embedded_assets.zip",
        Path(sys.executable).resolve().parent / "embedded_assets.zip",
    ]
    if sys.argv and sys.argv[0]:
        candidates.append(Path(sys.argv[0]).resolve().parent / "embedded_assets.zip")
    for c in candidates:
        try:
            if c.is_file():
                return c
        except OSError:
            pass
    return None


def is_compiled_binary() -> bool:
    if ("__compiled__" in globals()) or getattr(sys, "frozen", False):
        return True
    if IS_WINDOWS and sys.argv and sys.argv[0] and Path(sys.argv[0]).suffix.lower() == ".exe":
        return True
    return False


def is_onefile_binary() -> bool:
    if os.environ.get("NUITKA_ONEFILE_BINARY") or os.environ.get("NUITKA_ONEFILE_PARENT"):
        return True
    if not is_compiled_binary():
        return get_embedded_assets_zip() is not None
    exe_dir = get_real_executable().parent
    if (exe_dir / "PyQt6").is_dir() or any(exe_dir.glob("python3*.dll")):
        return False
    return get_embedded_assets_zip() is not None


def is_standalone_install() -> bool:
    return IS_WINDOWS and is_compiled_binary() and not is_onefile_binary()


def get_real_executable() -> Path:
    for env_key in ("NUITKA_ONEFILE_BINARY", "APPIMAGE"):
        val = os.environ.get(env_key)
        if val and Path(val).exists():
            return Path(val).resolve()
    parent_pid = os.environ.get("NUITKA_ONEFILE_PARENT")
    if parent_pid and parent_pid.isdigit():
        if IS_WINDOWS:
            try:
                kernel32 = ctypes.windll.kernel32
                h_proc = kernel32.OpenProcess(0x1000, False, int(parent_pid))
                if h_proc:
                    try:
                        buf = ctypes.create_unicode_buffer(4096)
                        size = wintypes.DWORD(4096)
                        if kernel32.QueryFullProcessImageNameW(h_proc, 0, buf, ctypes.byref(size)):
                            p = Path(buf.value)
                            if p.exists():
                                return p.resolve()
                    finally:
                        kernel32.CloseHandle(h_proc)
            except Exception:
                pass
        elif IS_LINUX:
            try:
                p = Path(f"/proc/{parent_pid}/exe").resolve()
                if p.exists():
                    return p
            except Exception:
                pass
    if is_compiled_binary() and sys.argv and sys.argv[0]:
        arg_path = Path(sys.argv[0])
        if arg_path.exists():
            return arg_path.resolve()
        found = shutil.which(sys.argv[0])
        if found:
            return Path(found).resolve()
        return arg_path.resolve()
    return Path(sys.executable).resolve()


def get_work_dir() -> Path:
    if IS_WINDOWS:
        if is_standalone_install():
            return get_real_executable().parent
        has_local_winws = (
            (Path(__file__).resolve().parent / "bin" / "winws2.exe").exists()
            or (Path(__file__).resolve().parent / "bin" / "winws.exe").exists()
        )
        if is_compiled_binary() or (get_embedded_assets_zip() is not None and not has_local_winws):
            sys_drive = os.environ.get("SystemDrive", "C:").rstrip("\\/")
            return Path(f"{sys_drive}\\") / "UnfitZapret"
        return Path(__file__).resolve().parent

    if is_compiled_binary():
        sudo_user = os.environ.get("SUDO_USER", "").strip()
        if sudo_user:
            try:
                import pwd
                return Path(pwd.getpwnam(sudo_user).pw_dir) / "UnfitZapret"
            except Exception:
                pass
        return Path.home() / "UnfitZapret"
    return Path(__file__).resolve().parent


WORK_DIR = get_work_dir()
BIN_DIR = WORK_DIR / "bin"
LUA_DIR = WORK_DIR / "lua"
LISTS_DIR = WORK_DIR / "lists"
IP_DB_FILE = LISTS_DIR / "unfit-ip-db.json"
CONFIG_FILE = WORK_DIR / "zapret_config.json"
AUTORUN_LOG_FILE = WORK_DIR / "autorun.log"
TG_PROXY_PID_FILE = WORK_DIR / "tg_proxy.pid"
DNS_AI_STATE_FILE = WORK_DIR / ".dns_ai_state.json"
DNS_STATE_FILE = WORK_DIR / ".dns_state.json"
if IS_WINDOWS:
    CURL_EXE = r"C:\Windows\System32\curl.exe" if os.path.exists(r"C:\Windows\System32\curl.exe") else "curl"
else:
    CURL_EXE = shutil.which("curl") or "curl"


def get_engine_binary() -> Path:
    if IS_WINDOWS:
        return BIN_DIR / "winws2.exe"
    arch_bin = BIN_DIR / f"nfqws2-linux-{detect_arch()}"
    if arch_bin.exists():
        return arch_bin
    plain = BIN_DIR / "nfqws2"
    if plain.exists():
        return plain
    sys_bin = shutil.which("nfqws2")
    return Path(sys_bin) if sys_bin else arch_bin


def get_engine_name() -> str:
    return "winws2.exe" if IS_WINDOWS else get_engine_binary().name


YOUTUBE_WS_MODES = {
    "ws-fixer-tcp": "WS Fixer v1.0.9 + Fast TCP (рекомендуемый, без QUIC)",
    "ws-fixer": "WS Fixer v1.0.9 (с QUIC)",
    "ws-disorder": "WS Disorder (Flowseal 2.0)",
    "ws-disorder2": "WS Disorder 2 (альтернатива)",
    "ws-fake": "WS Fake + Disorder (строгий ТСПУ)",
    "disabled": "Выключен",
}


STRATEGIES: list[dict[str, str]] = [
    {
        "name": "[Unfit v2-1] Phantom QUIC Draft-29 + Sochi MD5 + 7-Point Disorder",
        "desc": "Флагман Unfit v2: фейк Sochi MD5 + 7-точечная нарезка SNI + QUIC Draft-29 Phantom",
        "args": "--unfit-quic=phantom --payload=tls_client_hello --lua-desync=fake:blob=tls_sochi_park:tls_mod=rnd,dupsid,sni={fake_sni}:tcp_md5:tcp_seq=-10000:repeats=5 --lua-desync=multidisorder:pos=1,sniext+1,host+1,midsld-2,midsld,midsld+2,endhost-1:ip_id=zero --payload=http_req --lua-desync=fake:blob=tls_sochi_park:tcp_md5:tcp_seq=-10000:repeats=3 --lua-desync=multidisorder:pos=1,midsld",
    },
    {
        "name": "[Unfit v2-2] Double QUIC (v2 + D29) + Ghost TLS MD5",
        "desc": "Двойной QUIC (v2 + Draft-29) + Ghost TLS с tcp_md5, rndsni и padencap",
        "args": "--unfit-quic=double --payload=tls_client_hello --lua-desync=fake:blob=zero4:tcp_md5:tcp_seq=-10000:tcp_ack=-66000:repeats=6 --lua-desync=fake:blob=tls_sferum:tls_mod=rnd,rndsni,dupsid,padencap:tcp_md5:tcp_seq=-10000:tcp_ack=-66000:repeats=6 --lua-desync=multidisorder:pos=1,sniext+1,midsld --payload=http_req --lua-desync=fake:blob=tls_sferum:tcp_md5:tcp_seq=-10000:repeats=4 --lua-desync=multidisorder:pos=1,midsld",
    },
    {
        "name": "[Unfit v2-3] Whitelist 5ka + AutoTTL + Fakeddisorder",
        "desc": "AutoTTL (ip_autottl=2,2-12) + белый шаблон 5ka.ru + QUIC Phantom Draft-29",
        "args": "--unfit-quic=phantom --payload=tls_client_hello --lua-desync=fake:blob=tls_5ka:tls_mod=rnd,dupsid,sni={fake_sni}:ip_autottl=2,2-12:tcp_ts=-600000:repeats=6 --lua-desync=fakeddisorder:pos=midsld:pattern=tls_5ka:ip_autottl=2,2-12:tcp_ts=-600000 --payload=http_req --lua-desync=fake:blob=tls_5ka:ip_autottl=2,2-12:repeats=4",
    },
    {
        "name": "[Unfit v2-4] Deep Hostfakesplit + Midhost + QUIC Upgrade",
        "desc": "Подмена хоста с разрезанием в midsld и QUIC Upgrade до v2",
        "args": "--unfit-quic=upgrade --payload=tls_client_hello,http_req --lua-desync=fake:blob=tls_5ka:tcp_seq=-10000:repeats=4 --lua-desync=hostfakesplit:host={fake_sni}:midhost=midsld:disorder_after=endhost-1:tcp_seq=-10000",
    },
    {
        "name": "[Unfit v2-5] Anti-Stateful Sochi MD5 + Double QUIC",
        "desc": "Защита от stateful-ТСПУ: tcp_md5 + Sochi Park fakedsplit + Double QUIC",
        "args": "--unfit-quic=double --payload=tls_client_hello,http_req --lua-desync=fake:blob=tls_sochi_park:tls_mod=rnd,dupsid,sni={fake_sni}:tcp_md5:tcp_seq=-10000:repeats=6 --lua-desync=fakedsplit:pos=midsld:tcp_md5:tcp_seq=-10000",
    },
    {
        "name": "[Unfit v2-6] Syndata Sferum + Disorder + QUIC Upgrade",
        "desc": "Вброс Sferum payload в TCP SYN пакет + multidisorder ClientHello + QUIC v2",
        "args": "--unfit-quic=upgrade --payload=all --out-range=-s1 --lua-desync=syndata:blob=tls_sferum --out-range=-d5 --payload=tls_client_hello --lua-desync=multidisorder:pos=1,sniext+1,midsld --payload=http_req --lua-desync=multisplit:pos=1:seqovl=568:seqovl_pattern=tls_4pda",
    },
    {
        "name": "[Unfit v2-7] Stealth AWSSNI + Overlap 517 + Phantom QUIC",
        "desc": "Маскировка под AWS WAF + скрытое перекрытие 517 байт и tcp_md5",
        "args": "--unfit-quic=phantom --payload=tls_client_hello --lua-desync=fake:blob=tls_awswaf:tls_mod=rnd,dupsid,sni={fake_sni}:tcp_md5:tcp_seq=-10000:repeats=6 --lua-desync=multisplit:pos=1,sniext+1:seqovl=517:seqovl_pattern=tls_google:tcp_md5 --payload=http_req --lua-desync=fake:blob=tls_sferum:tcp_md5:repeats=4 --lua-desync=multisplit:pos=1",
    },
    {
        "name": "[Unfit v2-8] Triple-Fake Zero256 + SeqOvl 336 (Strict ISP)",
        "desc": "Тройной фейк (zero4 + zero256 + Sferum) с seqovl 336 и Double QUIC для жёстких сетей",
        "args": "--unfit-quic=double --payload=tls_client_hello --lua-desync=fake:blob=zero4:tcp_seq=-10000:repeats=6 --lua-desync=fake:blob=zero256:tcp_seq=-10000:repeats=4 --lua-desync=fake:blob=tls_sferum:tls_mod=rnd,dupsid,sni={fake_sni}:tcp_seq=-10000:repeats=6 --lua-desync=multidisorder:pos=10,midsld:seqovl=336:seqovl_pattern=tls_sferum --payload=http_req --lua-desync=fake:blob=tls_sferum:tcp_seq=-10000:repeats=6 --lua-desync=multidisorder:pos=1,midsld",
    },
    {
        "name": "[Unfit v2-9] Pure 7-Point Disorder + BadSum (Strict YT)",
        "desc": "Чистая 7-точечная нарезка SNI + фейк badsum (без tcp_md5, стабильна против 16KB-ТСПУ)",
        "args": "--unfit-quic=phantom --payload=tls_client_hello --lua-desync=fake:blob=tls_google:tls_mod=rnd,dupsid,sni={fake_sni}:badsum:repeats=4 --lua-desync=multidisorder:pos=1,sniext+1,host+1,midsld-2,midsld,midsld+2,endhost-1:ip_id=zero --payload=http_req --lua-desync=fake:blob=tls_sferum:badsum:repeats=3 --lua-desync=multidisorder:pos=1,midsld",
    },
    {
        "name": "[Unfit v2-10] AutoTTL-2 + Hostfakesplit Sferum + QUIC v2",
        "desc": "AutoTTL (-2) + подмена SNI на sferum/ozon с разрезанием midsld для жёстких провайдеров",
        "args": "--unfit-quic=upgrade --payload=tls_client_hello,http_req --lua-desync=fake:blob=tls_sferum:tls_mod=rnd,dupsid,sni={fake_sni}:ip_autottl=-2,2-12:repeats=5 --lua-desync=hostfakesplit:host={fake_sni}:midhost=midsld:ip_autottl=-2,2-12",
    },
    {
        "name": "[Unfit v2-11] Dec-2026 Zero-Fake 5-Point Disorder (Clean)",
        "desc": "Чистый split/disorder по 5 точкам с ip_id=zero без фейков (обходит детект фейковых пакетов)",
        "args": "--unfit-quic=phantom --payload=tls_client_hello --lua-desync=multidisorder:pos=1,sniext+1,sld+2,midsld,endhost-2:ip_id=zero --payload=http_req --lua-desync=multidisorder:pos=1,midsld:ip_id=zero",
    },
    {
        "name": "[Unfit v2-12] Dec-2026 WSSize Fixer + Disorder (Anti-16KB)",
        "desc": "Нативный wssize_fixer (zapret2 v1.0.9) без RST + 4-точечный multidisorder от 16KB-блокировки",
        "args": "--unfit-quic=udplen --payload=all --lua-desync=wssize_fixer:wsize=1:scale=6 --payload=tls_client_hello --lua-desync=multidisorder:pos=1,sld+2,midsld+2,endhost-3:ip_id=zero --payload=http_req --lua-desync=multidisorder:pos=1,midsld:ip_id=zero",
    },
    {
        "name": "[Unfit v2-13] Dec-2026 TTL-4 Fake + Hostfakesplit (Strict TSPU)",
        "desc": "Классический фейк с ip_ttl=4 + hostfakesplit с ip_id=zero (когда провайдер игнорирует tcp_md5)",
        "args": "--unfit-quic=upgrade --payload=tls_client_hello --lua-desync=fake:blob=tls_sferum:tls_mod=rnd,dupsid,sni={fake_sni}:ip_ttl=4:ip_id=zero:repeats=6 --lua-desync=hostfakesplit:host={fake_sni}:midhost=midsld:ip_id=zero:tcp_ts=-600000 --payload=http_req --lua-desync=fake:blob=tls_sferum:ip_ttl=4:repeats=4 --lua-desync=hostfakesplit:host={fake_sni}:tcp_ts=-600000",
    },
    {
        "name": "ALT9 Hostfakesplit Ozon (Flowseal 2.0)",
        "desc": "Hostfakesplit под ozon.ru с tcp_ts=-600000 и tcp_md5 (порт пресета ALT9 для zapret2)",
        "args": "--unfit-quic=dual_google --payload=tls_client_hello,http_req --lua-desync=hostfakesplit:host=ozon.ru:tcp_ts=-600000:tcp_md5:repeats=4",
        "yt_args": "--payload=tls_client_hello --lua-desync=hostfakesplit:host={fake_sni}:tcp_ts=-600000:ip_id=zero:repeats=4",
    },
    {
        "name": "ALT6 Multisplit 681 Google (Flowseal 2.0)",
        "desc": "Чистый multisplit pos=1,seqovl=681 под шаблон Google ClientHello без фейков",
        "args": "--payload=tls_client_hello,http_req --lua-desync=multisplit:pos=1:seqovl=681:seqovl_pattern=tls_google",
        "yt_args": "--payload=tls_client_hello --lua-desync=multisplit:pos=1:seqovl=681:seqovl_pattern=tls_google:ip_id=zero",
    },
    {
        "name": "ALT8 Fake Default TLS Badseq 2 (Flowseal 2.0)",
        "desc": "Лёгкий фейк fake_default_tls с tcp_seq=2, tcp_ack=-66000 и tcp_ts_up",
        "args": "--payload=tls_client_hello --lua-desync=fake:blob=fake_default_tls:tcp_seq=2:tcp_ack=-66000:tcp_ts_up:repeats=6 --payload=http_req --lua-desync=fake:blob=tls_sferum:tcp_seq=2:tcp_ack=-66000:tcp_ts_up:repeats=6",
    },
    {
        "name": "ALT14 Multidisorder STUN2 + Sochi (Flowseal 2.0)",
        "desc": "Лидер Flowseal 2.0: multidisorder (1,midsld) с фейками STUN2 + Sochi Park и QUIC udplen",
        "args": "--unfit-quic=udplen --payload=tls_client_hello,http_req --lua-desync=fake:blob=stun2:tcp_seq=-10000:tcp_ack=-66000:repeats=3 --lua-desync=fake:blob=tls_sochi_park:tcp_seq=-10000:tcp_ack=-66000:repeats=6 --lua-desync=multidisorder:pos=1,midsld",
        "yt_args": "--payload=tls_client_hello --lua-desync=fake:blob=zero4:tcp_seq=-10000:tcp_ack=-66000:ip_id=zero:repeats=11 --lua-desync=fake:blob=fake_default_tls:tls_mod=rnd,dupsid,sni={fake_sni}:tcp_seq=-10000:tcp_ack=-66000:ip_id=zero:repeats=7 --lua-desync=multidisorder:pos=1,sld+2,midsld+2,endhost-3:ip_id=zero",
    },
    {
        "name": "General Multisplit 568 4PDA (Flowseal 2.0)",
        "desc": "Базовый чистый multisplit 568 с 4PDA ClientHello без фейковых пакетов",
        "args": "--payload=tls_client_hello,http_req --lua-desync=multisplit:pos=1:seqovl=568:seqovl_pattern=tls_4pda",
        "yt_args": "--payload=tls_client_hello --lua-desync=multisplit:pos=1:seqovl=681:seqovl_pattern=tls_google:ip_id=zero",
    },
    {
        "name": "Fake TLS Auto ALT4 + QUIC Upgrade (Flowseal 2.0)",
        "desc": "QUIC Upgrade до v2 (0xd06b3343cf) + двойной нулевой фейк и multidisorder",
        "args": "--unfit-quic=upgrade --payload=tls_client_hello --lua-desync=fake:blob=zero4:tcp_seq=-10000:tcp_ack=-66000:repeats=11 --lua-desync=fake:blob=fake_default_tls:tls_mod=rnd,dupsid,sni={fake_sni}:tcp_seq=-10000:tcp_ack=-66000:repeats=11 --lua-desync=multidisorder:pos=1,midsld --payload=http_req --lua-desync=fake:blob=tls_sferum:tcp_seq=-10000:tcp_ack=-66000:repeats=11 --lua-desync=multidisorder:pos=1,midsld",
    },
    {
        "name": "ALT11 Sferum Overlap 664 + STUN2 (Flowseal 2.0)",
        "desc": "Overlap 664 под Sferum/STUN2 с tcp_ts=-600000 и двойным Google QUIC",
        "args": "--unfit-quic=dual_google --payload=tls_client_hello,http_req --lua-desync=fake:blob=stun2:tcp_ts=-600000:repeats=8 --lua-desync=fake:blob=tls_sferum:tcp_ts=-600000:repeats=8 --lua-desync=multisplit:pos=1:seqovl=664:seqovl_pattern=tls_sferum",
        "yt_args": "--payload=tls_client_hello --lua-desync=fake:blob=zero4:tcp_seq=-10000:tcp_ack=-66000:ip_id=zero:repeats=7 --lua-desync=fake:blob=fake_default_tls:tls_mod=rnd,dupsid,sni={fake_sni}:tcp_seq=-10000:tcp_ack=-66000:ip_id=zero:repeats=6 --lua-desync=multisplit:pos=sld,sld+3,endhost-1:seqovl=600:seqovl_pattern=tls_google3:ip_id=zero",
    },
    {
        "name": "ALT13 Sochi + Hostfakesplit (Flowseal 2.0)",
        "desc": "Подмена домена mail.ru через hostfakesplit + TLS Sochi/STUN2",
        "args": "--payload=tls_client_hello,http_req --lua-desync=fake:blob=tls_sochi_park:tcp_ts=-600000:repeats=5 --lua-desync=fake:blob=stun2:tcp_ts=-600000:repeats=5 --lua-desync=hostfakesplit:host=mail.ru:disorder_after=endhost-1:tcp_ts=-600000",
    },
    {
        "name": "ALT10 Multidisorder Zero4 + Sferum (Flowseal 2.0)",
        "desc": "QUIC Upgrade + zero4/Sferum multidisorder (1,midsld) под жёсткий ТСПУ",
        "args": "--unfit-quic=upgrade --payload=tls_client_hello,http_req --lua-desync=fake:blob=zero4:tcp_seq=-10000:tcp_ack=-66000:repeats=8 --lua-desync=fake:blob=tls_sferum:tls_mod=rnd,dupsid,sni={fake_sni}:tcp_seq=-10000:tcp_ack=-66000:repeats=6 --lua-desync=multidisorder:pos=1,midsld",
    },
    {
        "name": "ALT Fakedsplit TS-600K (Flowseal 2.0)",
        "desc": "Fakedsplit с фейками STUN2 + Google2 и смещением TCP timestamp",
        "args": "--unfit-quic=dual_google --payload=tls_client_hello --lua-desync=fake:blob=stun2:tcp_ts=-600000:repeats=6 --lua-desync=fake:blob=tls_google2:tcp_ts=-600000:repeats=6 --lua-desync=fakedsplit:tcp_ts=-600000:repeats=6 --payload=http_req --lua-desync=fake:blob=tls_sferum:tcp_ts=-600000:repeats=6 --lua-desync=fakedsplit:tcp_ts=-600000:repeats=6",
    },
    {
        "name": "ALT2 Multisplit 652 Google (Flowseal 2.0)",
        "desc": "Лёгкий multisplit pos=2,seqovl=652 под шаблон Google ClientHello",
        "args": "--payload=tls_client_hello,http_req --lua-desync=multisplit:pos=2:seqovl=652:seqovl_pattern=tls_google",
    },
    {
        "name": "ALT3 Hostfakesplit Custom SNI (Flowseal 2.0)",
        "desc": "Hostfakesplit с подменой на выбранный SNI и fake_default_tls",
        "args": "--payload=tls_client_hello --lua-desync=fake:blob=fake_default_tls:tls_mod=rnd,dupsid,sni={fake_sni}:tcp_ts=-600000 --lua-desync=hostfakesplit:host={fake_sni}:tcp_ts=-600000 --payload=http_req --lua-desync=fake:blob=tls_sferum:tcp_ts=-600000 --lua-desync=hostfakesplit:host={fake_sni}:tcp_ts=-600000",
    },
    {
        "name": "ALT4 Multisplit TS_UP 1000 (Flowseal 2.0)",
        "desc": "Агрессивная десинхронизация tcp_seq=1000/tcp_ack=-66000/tcp_ts_up + QUIC udplen",
        "args": "--unfit-quic=udplen --payload=tls_client_hello,http_req --lua-desync=fake:blob=stun2:tcp_seq=1000:tcp_ack=-66000:tcp_ts_up:repeats=6 --lua-desync=fake:blob=tls_google:tcp_seq=1000:tcp_ack=-66000:tcp_ts_up:repeats=6 --lua-desync=multisplit",
    },
    {
        "name": "Simple Fake Google + Sferum (Flowseal 2.0)",
        "desc": "Лёгкие фейк-пакеты Google/Sferum без нарезки (минимальная задержка в играх)",
        "args": "--payload=tls_client_hello --lua-desync=fake:blob=tls_google:tcp_ts=-600000:repeats=6 --payload=http_req --lua-desync=fake:blob=tls_sferum:tcp_ts=-600000:repeats=6",
    },
    {
        "name": "EXP Sferum + STUN2 SeqOvl 480 (Flowseal 2.0)",
        "desc": "Экспериментальный быстрый overlap 480 + Sferum и двойной QUIC для мобильных сетей",
        "args": "--unfit-quic=dual_google --payload=tls_client_hello,http_req --lua-desync=fake:blob=tls_sferum:tcp_ts=-600000:repeats=4 --lua-desync=multisplit:pos=1:seqovl=480:seqovl_pattern=stun2",
        "yt_args": "--payload=tls_client_hello --lua-desync=hostfakesplit:host={fake_sni}:tcp_ts=-600000:ip_id=zero",
    },
]

STRATEGY_STRINGS = [s["args"] for s in STRATEGIES]

POPULAR_SNIS = [
    "www.sferum.ru",
    "ozon.ru",
    "mail.ru",
    "ya.ru",
    "5ka.ru",
    "rutube.ru",
    "max.ru",
    "gosuslugi.ru",
    "vk.com",
    "yandex.ru",
    "www.google.com",
    "www.cloudflare.com",
    "www.apple.com",
    "random",
]

TEST_TARGETS = [
    ("ds", "Discord", "https://discord.com/api/v10/gateway"),
    ("yt", "YouTube", "https://www.youtube.com"),
    ("tg", "Telegram", "https://t.me"),
    ("tw", "X / Twitter", "https://x.com"),
]

REQUIRED_LIST_FILES = [
    "list-general.txt",
    "list-general-user.txt",
    "list-exclude.txt",
    "list-exclude-user.txt",
    "ipset-exclude.txt",
    "ipset-exclude-user.txt",
    "list-google.txt",
    "list-gemini.txt",
    "list-telegram.txt",
    "ipset-telegram.txt",
    "ipset-all.txt",
]

VPN_KEYWORDS = (
    "vpn", "wireguard", "wg", "openvpn", "nekoray", "sing-box", "v2ray", "clash",
    "amnezia", "outline", "shadowsocks", "tun2socks", "qv2ray", "v2rayn", "warp",
    "cloudflare-warp", "windscribe", "protonvpn", "nordvpn", "expressvpn", "mullvad",
    "hiddify", "throne", "bye",
)

GAME_KEYWORDS = (
    "steam", "epicgameslauncher", "riotclient", "origin", "uplay", "ubisoft",
    "gaijin", "warthunder", "cs2", "dota2", "valorant", "league of legends",
    "rust", "gta", "fivem", "battle.net", "ea desktop", "roblox", "minecraft",
    "deadbydaylight", "bhvr", "easyanticheat", "fortnite", "battleye",
    "helldivers", "apex", "pubg",
)


def is_admin() -> bool:
    if IS_WINDOWS:
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False
    return hasattr(os, "geteuid") and os.geteuid() == 0


def relaunch_as_admin() -> None:
    if IS_WINDOWS:
        if is_compiled_binary():
            exe_path = get_real_executable()
            extra_args = " ".join(f'"{a}"' for a in sys.argv[1:]) if len(sys.argv) > 1 else None
            ctypes.windll.shell32.ShellExecuteW(None, "runas", str(exe_path), extra_args, str(exe_path.parent), 1)
        else:
            script_path = (
                Path(sys.argv[0]).resolve()
                if (sys.argv and sys.argv[0] and Path(sys.argv[0]).exists())
                else (Path(__file__).resolve().parent / "zapret_manager.py").resolve()
            )
            py_exe = sys.executable
            pyw = Path(py_exe).with_name("pythonw.exe")
            if pyw.exists() and "--console" not in sys.argv:
                py_exe = str(pyw)
            args = f'"{script_path}"'
            if len(sys.argv) > 1:
                args += " " + " ".join(f'"{a}"' for a in sys.argv[1:])
            ctypes.windll.shell32.ShellExecuteW(None, "runas", py_exe, args, str(script_path.parent), 1)
        return

    extra_args = [a for a in sys.argv[1:] if a != "--elevated"]
    if is_compiled_binary():
        target_cmd = [str(get_real_executable()), *extra_args, "--elevated"]
    else:
        script = str((Path(__file__).resolve().parent / "zapret_manager.py").resolve())
        target_cmd = [sys.executable, script, *extra_args, "--elevated"]
    try:
        has_tty = bool(sys.stdin and sys.stdin.isatty())
        if not has_tty and shutil.which("pkexec") and (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
            env_pairs = [
                f"{k}={os.environ[k]}"
                for k in ("DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY", "DBUS_SESSION_BUS_ADDRESS", "XDG_RUNTIME_DIR", "QT_QPA_PLATFORM")
                if os.environ.get(k)
            ]
            os.execvp("pkexec", ["pkexec", "env", *env_pairs, *target_cmd] if env_pairs else ["pkexec", *target_cmd])
        elif shutil.which("sudo"):
            os.execvp("sudo", ["sudo", "-E", *target_cmd])
        elif shutil.which("pkexec"):
            os.execvp("pkexec", ["pkexec", *target_cmd])
    except Exception:
        pass


if IS_WINDOWS:
    _TH32CS_SNAPPROCESS = 0x00000002
    _INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value

    class _PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.c_size_t),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", ctypes.c_long),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", wintypes.WCHAR * 260),
        ]

    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
    _kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    _kernel32.Process32FirstW.argtypes = [wintypes.HANDLE, ctypes.POINTER(_PROCESSENTRY32W)]
    _kernel32.Process32FirstW.restype = wintypes.BOOL
    _kernel32.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(_PROCESSENTRY32W)]
    _kernel32.Process32NextW.restype = wintypes.BOOL
    _kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    _kernel32.CloseHandle.restype = wintypes.BOOL
else:
    _kernel32 = None


def iter_processes() -> dict[int, str]:
    pids: dict[int, str] = {}
    if IS_WINDOWS:
        snap = _kernel32.CreateToolhelp32Snapshot(_TH32CS_SNAPPROCESS, 0)
        if snap == _INVALID_HANDLE_VALUE or snap is None:
            return pids
        try:
            entry = _PROCESSENTRY32W()
            entry.dwSize = ctypes.sizeof(_PROCESSENTRY32W)
            if _kernel32.Process32FirstW(snap, ctypes.byref(entry)):
                while True:
                    pids[int(entry.th32ProcessID)] = entry.szExeFile.lower()
                    if not _kernel32.Process32NextW(snap, ctypes.byref(entry)):
                        break
        finally:
            _kernel32.CloseHandle(snap)
        return pids

    proc_dir = Path("/proc")
    if not proc_dir.is_dir():
        return pids
    for entry in proc_dir.iterdir():
        if not entry.name.isdigit():
            continue
        pid = int(entry.name)
        try:
            raw_cmd = (entry / "cmdline").read_bytes()
            if raw_cmd:
                exe = Path(raw_cmd.split(b"\x00", 1)[0].decode("utf-8", errors="ignore")).name.lower()
                if exe:
                    pids[pid] = exe
                    continue
            comm = (entry / "comm").read_text(encoding="utf-8", errors="ignore").strip().lower()
            if comm:
                pids[pid] = comm
        except OSError:
            continue
    return pids


def _is_engine_proc_name(name: str) -> bool:
    if IS_WINDOWS:
        return name in ("winws2.exe", "winws.exe")
    return name in ("nfqws2", "nfqws") or name.startswith(("nfqws2-linux-", "nfqws-linux-"))


def is_winws_running() -> bool:
    try:
        return any(_is_engine_proc_name(n) for n in iter_processes().values())
    except Exception:
        return False


def get_winws_pids() -> list[int]:
    try:
        return [pid for pid, name in iter_processes().items() if _is_engine_proc_name(name)]
    except Exception:
        return []


def detect_network_conflicts() -> list[str]:
    if not IS_WINDOWS:
        return []
    warnings: list[str] = []
    try:
        res_drv = subprocess.run(
            ["sc.exe", "query", "klim6"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=3,
            **_subproc_hidden_kwargs(),
        )
        if "RUNNING" in (res_drv.stdout or "").upper():
            warnings.append(
                "Активен драйвер Kaspersky NDIS Filter (klim6) — он может ломать пакеты winws2 даже после закрытия Kaspersky (помогает отключение проверки HTTPS или перезагрузка после удаления)."
            )
    except Exception:
        pass
    try:
        procs = set(iter_processes().values())
        vpn_hits = sorted(
            p for p in ("thronecore.exe", "sing-box.exe", "xray.exe", "v2ray.exe", "wireguard.exe", "openvpn.exe", "amneziawg.exe")
            if p in procs
        )
        if vpn_hits:
            warnings.append(
                f"Обнаружен активный VPN/туннель ({', '.join(vpn_hits)}): результаты тестов и работа обхода могут искажаться."
            )
    except Exception:
        pass
    return warnings


def cleanup_linux_firewall() -> None:
    if not IS_LINUX:
        return
    if shutil.which("nft"):
        try:
            subprocess.run(["nft", "delete", "table", "inet", LINUX_NFT_TABLE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        except Exception:
            pass
    for ipt in ("iptables", "ip6tables"):
        if not shutil.which(ipt):
            continue
        for proto, dports in (
            ("tcp", "80,443,2053,2083,2087,2096,5222,8443"),
            ("tcp", "80,443,2053,2083,2087,2096,8443"),
            ("udp", "443,19294:19344,50000:50100"),
            ("udp", "443,19294:19344,50000:50500"),
            ("udp", "443,19294:19344,50000:65535"),
            ("udp", "443,19294:19344,12"),
            ("udp", "443"),
        ):
            for _ in range(3):
                try:
                    res = subprocess.run(
                        [
                            ipt, "-t", "mangle", "-D", "POSTROUTING",
                            "-p", proto, "-m", "multiport", "--dports", dports,
                            "-m", "mark", "!", "--mark", f"{LINUX_FWMARK:#x}/{LINUX_FWMARK:#x}",
                            "-j", "NFQUEUE", "--queue-num", str(LINUX_NFQ_NUM), "--queue-bypass",
                        ],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=3,
                    )
                    if res.returncode != 0:
                        break
                except Exception:
                    break


def setup_linux_firewall(udp_ports: str) -> tuple[bool, str]:
    if not IS_LINUX:
        return True, ""
    cleanup_linux_firewall()

    nft_udp = udp_ports.replace(",", ", ")
    if shutil.which("nft"):
        script = (
            f"add table inet {LINUX_NFT_TABLE}\n"
            f"add chain inet {LINUX_NFT_TABLE} postrouting {{ type filter hook postrouting priority mangle; policy accept; }}\n"
            f"add rule inet {LINUX_NFT_TABLE} postrouting meta mark & {LINUX_FWMARK:#x} != 0 return\n"
            f"add rule inet {LINUX_NFT_TABLE} postrouting tcp dport {{ 80, 443, 2053, 2083, 2087, 2096, 5222, 8443 }} queue num {LINUX_NFQ_NUM} bypass\n"
            f"add rule inet {LINUX_NFT_TABLE} postrouting udp dport {{ {nft_udp} }} queue num {LINUX_NFQ_NUM} bypass\n"
        )
        try:
            res = subprocess.run(["nft", "-f", "-"], input=script, text=True, capture_output=True, timeout=5)
            if res.returncode == 0:
                return True, "nftables"
        except Exception:
            pass

    ipt_udp = udp_ports.replace("-", ":")
    ok_any = False
    last_err = ""
    for ipt in ("iptables", "ip6tables"):
        if not shutil.which(ipt):
            continue
        ok_family = True
        for proto, dports in (("tcp", "80,443,2053,2083,2087,2096,5222,8443"), ("udp", ipt_udp)):
            res = subprocess.run(
                [
                    ipt, "-t", "mangle", "-I", "POSTROUTING",
                    "-p", proto, "-m", "multiport", "--dports", dports,
                    "-m", "mark", "!", "--mark", f"{LINUX_FWMARK:#x}/{LINUX_FWMARK:#x}",
                    "-j", "NFQUEUE", "--queue-num", str(LINUX_NFQ_NUM), "--queue-bypass",
                ],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if res.returncode != 0:
                ok_family = False
                last_err = (res.stderr or res.stdout or "").strip()
        if ipt == "iptables" and ok_family:
            ok_any = True

    if ok_any:
        return True, "iptables"
    return False, last_err or "Не найден nftables (nft) или iptables для перехвата NFQUEUE"


def kill_winws(timeout: float = 3.0, unload_driver: bool = True) -> bool:
    if IS_WINDOWS:
        if is_winws_running():
            for svc in ("zapret", "winws", "winws2"):
                try:
                    subprocess.run(
                        ["sc.exe", "stop", svc],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        creationflags=CREATE_NO_WINDOW,
                        timeout=2,
                    )
                except Exception:
                    pass
            for img in ("winws2.exe", "winws.exe"):
                try:
                    subprocess.run(
                        ["taskkill", "/f", "/im", img],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        creationflags=CREATE_NO_WINDOW,
                        timeout=5,
                    )
                except Exception:
                    pass
            for pid in get_winws_pids():
                try:
                    subprocess.run(
                        ["taskkill", "/f", "/t", "/pid", str(pid)],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        creationflags=CREATE_NO_WINDOW,
                        timeout=3,
                    )
                except Exception:
                    pass
        else:
            if unload_driver:
                cleanup_windivert(delete_service=True)
            return True
    else:
        for pid in get_winws_pids():
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass
        if is_winws_running():
            time.sleep(0.3)
            for pid in get_winws_pids():
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass
        cleanup_linux_firewall()

    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if not is_winws_running():
            if IS_WINDOWS and unload_driver:
                cleanup_windivert(delete_service=True)
            return True
        time.sleep(0.1)
    stopped = not is_winws_running()
    if IS_WINDOWS and stopped and unload_driver:
        cleanup_windivert(delete_service=True)
    return stopped


def stop_bypass_for_autotune() -> tuple[bool, bool, str]:
    was_running = is_winws_running()
    kill_winws(timeout=4.0, unload_driver=True)
    if is_winws_running():
        kill_winws(timeout=2.5, unload_driver=True)
    if is_winws_running():
        return (
            False,
            was_running,
            "Не удалось остановить активный обход (winws2.exe / winws.exe). "
            "Запустите программу от имени Администратора или остановите обход вручную перед подбором.",
        )
    if was_running:
        time.sleep(0.6)
        return (
            True,
            True,
            "Активный обход полностью остановлен и WinDivert сброшен перед проверкой.",
        )
    if IS_WINDOWS:
        time.sleep(0.2)
    return True, False, ""


def cleanup_windivert(delete_service: bool = False) -> None:
    if not IS_WINDOWS:
        cleanup_linux_firewall()
        return
    for svc in ("WinDivert", "WinDivert14"):
        try:
            subprocess.run(
                ["sc.exe", "stop", svc],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=CREATE_NO_WINDOW,
                timeout=3,
            )
        except Exception:
            pass
    if delete_service:
        time.sleep(0.25)
        for svc in ("WinDivert", "WinDivert14"):
            try:
                subprocess.run(
                    ["sc.exe", "delete", svc],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=CREATE_NO_WINDOW,
                    timeout=3,
                )
            except Exception:
                pass


def ensure_tg_secret(cfg: dict) -> str:
    raw = str(cfg.get("tg_proxy_secret", "") or "").strip().lower()
    if raw.startswith("dd") and len(raw) == 34:
        raw = raw[2:]
    if len(raw) == 32 and all(c in "0123456789abcdef" for c in raw):
        cfg["tg_proxy_secret"] = raw
        return raw
    secret = os.urandom(16).hex()
    cfg["tg_proxy_secret"] = secret
    return secret


def default_config() -> dict:
    return {
        "strategy": STRATEGIES[0]["args"],
        "index": 1,
        "udp_mode": "narrow",
        "discord_strategy_index": 0,
        "discord_voice_profile": "low_ping",
        "discord_voice_repeats": 0,
        "discord_voice_ttl": 0,
        "discord_webrtc_all": False,
        "youtube_ws_mode": "ws-fixer-tcp",
        "fake_sni": "www.sferum.ru",
        "sni_migrated_v255": False,
        "minimize_to_tray": True,
        "tg_dpi_bypass": True,
        "tg_proxy_enabled": True,
        "tg_proxy_port": 1443,
        "tg_proxy_secret": "",
        "desktop_shortcut_created": False,
        "dns_enabled": False,
        "dns_mode": "auto",
        "dns_active_provider": "",
        "dns_auto_failover": False,
        "dns_failover_interval_sec": 60,
    }


def load_config() -> dict:
    cfg = default_config()
    migrated = False
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                if data.get("strategy"):
                    cfg["strategy"] = str(data["strategy"])
                if isinstance(data.get("index"), int):
                    cfg["index"] = data["index"]
                if data.get("udp_mode") in ("narrow", "extended", "wide", "disabled"):
                    cfg["udp_mode"] = data["udp_mode"]
                if isinstance(data.get("discord_strategy_index"), int) and 0 <= data["discord_strategy_index"] <= len(STRATEGIES):
                    cfg["discord_strategy_index"] = data["discord_strategy_index"]
                if data.get("discord_voice_profile") in DISCORD_VOICE_PROFILES:
                    cfg["discord_voice_profile"] = data["discord_voice_profile"]
                if isinstance(data.get("discord_voice_repeats"), int) and 0 <= data["discord_voice_repeats"] <= 10:
                    cfg["discord_voice_repeats"] = data["discord_voice_repeats"]
                if isinstance(data.get("discord_voice_ttl"), int) and (data["discord_voice_ttl"] in (-1, 0) or 2 <= data["discord_voice_ttl"] <= 20):
                    cfg["discord_voice_ttl"] = data["discord_voice_ttl"]
                if isinstance(data.get("discord_webrtc_all"), bool):
                    cfg["discord_webrtc_all"] = data["discord_webrtc_all"]
                if data.get("youtube_ws_mode") == "ws-gv-only":
                    cfg["youtube_ws_mode"] = "ws-fixer-tcp"
                    migrated = True
                elif data.get("youtube_ws_mode") in YOUTUBE_WS_MODES:
                    cfg["youtube_ws_mode"] = data["youtube_ws_mode"]
                if data.get("fake_sni"):
                    cfg["fake_sni"] = str(data["fake_sni"])
                if isinstance(data.get("sni_migrated_v255"), bool):
                    cfg["sni_migrated_v255"] = data["sni_migrated_v255"]
                if not data.get("sni_migrated_v255"):
                    if cfg.get("fake_sni") in ("www.google.com", "google.com"):
                        cfg["fake_sni"] = "www.sferum.ru"
                    cfg["sni_migrated_v255"] = True
                    migrated = True
                if isinstance(data.get("minimize_to_tray"), bool):
                    cfg["minimize_to_tray"] = data["minimize_to_tray"]
                if isinstance(data.get("tg_dpi_bypass"), bool):
                    cfg["tg_dpi_bypass"] = data["tg_dpi_bypass"]
                if isinstance(data.get("tg_proxy_enabled"), bool):
                    cfg["tg_proxy_enabled"] = data["tg_proxy_enabled"]
                if isinstance(data.get("tg_proxy_port"), int) and 1024 <= data["tg_proxy_port"] <= 65535:
                    cfg["tg_proxy_port"] = data["tg_proxy_port"]
                if data.get("tg_proxy_secret"):
                    raw_s = str(data.get("tg_proxy_secret")).strip().lower()
                    if raw_s.startswith("dd") and len(raw_s) == 34:
                        raw_s = raw_s[2:]
                    if len(raw_s) == 32 and all(c in "0123456789abcdef" for c in raw_s):
                        cfg["tg_proxy_secret"] = raw_s
                if isinstance(data.get("desktop_shortcut_created"), bool):
                    cfg["desktop_shortcut_created"] = data["desktop_shortcut_created"]
                if isinstance(data.get("dns_enabled"), bool):
                    cfg["dns_enabled"] = data["dns_enabled"]
                if isinstance(data.get("dns_mode"), str) and data["dns_mode"].strip():
                    cfg["dns_mode"] = data["dns_mode"].strip()
                if isinstance(data.get("dns_active_provider"), str):
                    cfg["dns_active_provider"] = data["dns_active_provider"].strip()
                if isinstance(data.get("dns_auto_failover"), bool):
                    cfg["dns_auto_failover"] = data["dns_auto_failover"]
                if isinstance(data.get("dns_failover_interval_sec"), int):
                    cfg["dns_failover_interval_sec"] = max(30, min(300, data["dns_failover_interval_sec"]))
        except Exception:
            pass
    # Авто-миграция конфига v1 (--dpi-desync=) на синтаксис zapret2 (--lua-desync=)
    cur_strat = cfg.get("strategy", "")
    if "--dpi-desync" in cur_strat or ("--lua-desync" not in cur_strat and cur_strat not in STRATEGY_STRINGS):
        idx = cfg.get("index", 1)
        if not isinstance(idx, int) or idx < 1 or idx > len(STRATEGIES):
            idx = 1
        cfg["index"] = idx
        cfg["strategy"] = STRATEGIES[idx - 1]["args"]
        migrated = True
    elif cfg.get("strategy") in STRATEGY_STRINGS:
        matched_idx = STRATEGY_STRINGS.index(cfg["strategy"]) + 1
        if cfg.get("index") != matched_idx:
            cfg["index"] = matched_idx
            migrated = True
    if migrated and CONFIG_FILE.exists():
        try:
            save_config(cfg)
        except OSError:
            pass
    return cfg


_CONFIG_LOCK = threading.Lock()


def save_config(config: dict) -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    with _CONFIG_LOCK:
        tmp_cfg = CONFIG_FILE.with_name(CONFIG_FILE.name + ".tmp")
        with open(tmp_cfg, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
        tmp_cfg.replace(CONFIG_FILE)


def update_config(updates: dict) -> dict:
    with _CONFIG_LOCK:
        cfg = load_config()
        cfg.update(updates)
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        tmp_cfg = CONFIG_FILE.with_name(CONFIG_FILE.name + ".tmp")
        with open(tmp_cfg, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=4, ensure_ascii=False)
        tmp_cfg.replace(CONFIG_FILE)
        return cfg


def _migrate_legacy_programdata() -> None:
    if not IS_WINDOWS or CONFIG_FILE.exists():
        return
    sys_drive = os.environ.get("SystemDrive", "C:").rstrip("\\/")
    candidates = [
        Path(f"{sys_drive}\\") / "UnfitZapret",
        Path(os.environ.get("ProgramData", r"C:\ProgramData")) / "UnfitZapret",
    ]
    for legacy_dir in candidates:
        if legacy_dir == WORK_DIR or not legacy_dir.is_dir():
            continue
        old_cfg = legacy_dir / "zapret_config.json"
        if not old_cfg.is_file():
            continue
        try:
            shutil.copy2(old_cfg, CONFIG_FILE)
            old_lists = legacy_dir / "lists"
            if old_lists.is_dir():
                for item in old_lists.iterdir():
                    if item.is_file() and item.name.endswith("-user.txt"):
                        dst = LISTS_DIR / item.name
                        if not dst.exists():
                            shutil.copy2(item, dst)
            return
        except OSError:
            pass


def _grant_work_dir_user_access() -> None:
    if not IS_WINDOWS or not WORK_DIR.exists():
        return
    marker = WORK_DIR / ".acl_ready"
    if marker.exists():
        return
    try:
        res = subprocess.run(
            ["icacls", str(WORK_DIR), "/grant", "*S-1-5-32-545:(OI)(CI)M", "/T", "/Q"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=CREATE_NO_WINDOW,
            timeout=8,
        )
        if res.returncode == 0:
            marker.write_text("1", encoding="utf-8")
    except Exception:
        pass


def ensure_files_exist() -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    LUA_DIR.mkdir(parents=True, exist_ok=True)
    LISTS_DIR.mkdir(parents=True, exist_ok=True)
    _migrate_legacy_programdata()

    emb_zip = get_embedded_assets_zip()
    if emb_zip is not None:
        marker_file = WORK_DIR / ".assets_version"
        current_marker = ""
        if marker_file.exists():
            try:
                current_marker = marker_file.read_text(encoding="utf-8").strip()
            except Exception:
                pass
        need_update = (current_marker != APP_VERSION)
        winws_busy = is_winws_running()

        try:
            with zipfile.ZipFile(emb_zip, "r") as zf:
                for member in zf.infolist():
                    if member.is_dir():
                        continue
                    rel = member.filename.replace("\\", "/").lstrip("/")
                    if rel.startswith("bin/"):
                        fname = rel[4:]
                        if not fname or "/" in fname or fname == "]":
                            continue
                        if IS_WINDOWS and fname.startswith("nfqws"):
                            continue
                        if IS_LINUX and fname.lower().endswith((".exe", ".dll", ".sys")):
                            continue
                        dst = BIN_DIR / fname
                        if not dst.exists() or (need_update and not winws_busy):
                            try:
                                dst.write_bytes(zf.read(member))
                                if IS_LINUX and fname.startswith("nfqws"):
                                    os.chmod(dst, 0o755)
                            except OSError:
                                pass
                    elif rel.startswith("lua/"):
                        fname = rel[4:]
                        if not fname or "/" in fname:
                            continue
                        dst = LUA_DIR / fname
                        if not dst.exists() or need_update:
                            try:
                                dst.write_bytes(zf.read(member))
                            except OSError:
                                pass
                    elif rel.startswith("lists/"):
                        fname = rel[6:]
                        if not fname or "/" in fname:
                            continue
                        dst = LISTS_DIR / fname
                        is_user_list = fname.endswith("-user.txt")
                        if not dst.exists() or (need_update and not is_user_list):
                            try:
                                dst.write_bytes(zf.read(member))
                            except OSError:
                                pass
                    elif rel == "app_icon.ico":
                        dst = WORK_DIR / "app_icon.ico"
                        if not dst.exists() or need_update:
                            try:
                                dst.write_bytes(zf.read(member))
                            except OSError:
                                pass
            if not winws_busy or not current_marker:
                try:
                    marker_file.write_text(APP_VERSION, encoding="utf-8")
                except OSError:
                    pass
        except Exception:
            pass

    if IS_LINUX and BIN_DIR.exists():
        # На Linux даём права на запуск бинарникам nfqws
        for p in BIN_DIR.iterdir():
            if p.is_file() and p.name.startswith("nfqws"):
                try:
                    os.chmod(p, 0o755)
                except OSError:
                    pass

    for filename in REQUIRED_LIST_FILES:
        file_path = LISTS_DIR / filename
        if not file_path.exists():
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(f"# Автоматически созданный файл: {filename}\n")
    _ensure_ip_db_file()
    _grant_work_dir_user_access()


def resolve_udp_ports(udp_mode: str) -> tuple[str, str]:
    if udp_mode == "wide":
        return "443,19294-19344,50000-65535", "19294-19344,50000-65535"
    if udp_mode == "extended":
        return "443,19294-19344,50000-50500", "19294-19344,50000-50500"
    if udp_mode == "narrow":
        return "443,19294-19344,50000-50100", "19294-19344,50000-50100"
    return "443", ""


def _parse_strategy_tokens(strategy_str: str, resolved_sni: str) -> tuple[str, list[str]]:
    resolved = strategy_str.replace("{fake_sni}", resolved_sni)
    quic_mode = "default"
    strat_parts: list[str] = []
    for tok in resolved.split():
        if tok.startswith("--unfit-quic="):
            quic_mode = tok.split("=", 1)[1].strip() or "default"
        else:
            strat_parts.append(tok)
    if not any(x.startswith("--payload=") for x in strat_parts):
        strat_parts = ["--payload=tls_client_hello,http_req", *strat_parts]
    return quic_mode, strat_parts


def _build_discord_voice_profiles(udp_mode: str, udp_voice_filter: str, config: dict) -> list[str]:
    if udp_mode == "disabled" or not udp_voice_filter:
        return []
    voice_profile = str(config.get("discord_voice_profile", "low_ping") or "low_ping")
    if voice_profile not in DISCORD_VOICE_PROFILES:
        voice_profile = "low_ping"
    try:
        rep_ovr = int(config.get("discord_voice_repeats", 0) or 0)
    except (TypeError, ValueError):
        rep_ovr = 0
    try:
        ttl_ovr = int(config.get("discord_voice_ttl", 0) or 0)
    except (TypeError, ValueError):
        ttl_ovr = 0
    webrtc_all = bool(config.get("discord_webrtc_all", False))

    def _ttl_suffix(default_ttl_parts: list[str]) -> list[str]:
        if ttl_ovr == -1:
            return []
        if 2 <= ttl_ovr <= 20:
            return [f"ip_ttl={ttl_ovr}"]
        return list(default_ttl_parts)

    def _rep_val(default_rep: int) -> int:
        return rep_ovr if 1 <= rep_ovr <= 10 else default_rep

    if voice_profile == "udplen_clean":
        voice_desync = [
            "--out-range=-n5",
            "--payload=discord_ip_discovery,stun",
            "--lua-desync=udplen:increment=32:min=20:max=1200:pattern=stun2",
        ]
    elif voice_profile == "zero_light":
        opts = [f"blob=zero256", f"repeats={_rep_val(1)}", *_ttl_suffix(["ip_autottl=-2,2-12", "ip_ttl=5"])]
        voice_desync = ["--out-range=-n3", "--payload=discord_ip_discovery,stun", "--lua-desync=fake:" + ":".join(opts)]
    elif voice_profile == "balanced":
        opts = ["blob=stun2", f"repeats={_rep_val(3)}", *_ttl_suffix(["ip_autottl=-2,2-12", "ip_ttl=6"])]
        voice_desync = ["--out-range=-n5", "--payload=discord_ip_discovery,stun", "--lua-desync=fake:" + ":".join(opts)]
    elif voice_profile == "anti_drop":
        opts = ["blob=stun2", f"repeats={_rep_val(3)}", *_ttl_suffix(["ip_ttl=5"])]
        voice_desync = ["--out-range=-n5", "--payload=discord_ip_discovery,stun", "--lua-desync=fake:" + ":".join(opts)]
    elif voice_profile == "badsum_fake":
        opts = ["blob=stun2", f"repeats={_rep_val(2)}", *_ttl_suffix([]), "badsum"]
        voice_desync = ["--out-range=-n4", "--payload=discord_ip_discovery,stun", "--lua-desync=fake:" + ":".join(opts)]
    elif voice_profile == "classic":
        opts = ["blob=ACTIVE_DISCORD", f"repeats={_rep_val(6)}", *_ttl_suffix([])]
        voice_desync = ["--out-range=-n5", "--payload=discord_ip_discovery,stun", "--lua-desync=fake:" + ":".join(opts)]
    else:
        opts = ["blob=ACTIVE_DISCORD", f"repeats={_rep_val(2)}", *_ttl_suffix(["ip_autottl=-2,2-12", "ip_ttl=5"])]
        voice_desync = ["--out-range=-n5", "--payload=discord_ip_discovery,stun", "--lua-desync=fake:" + ":".join(opts)]

    want_dtls = (voice_profile == "anti_drop" or udp_mode == "wide")
    l7_protos = "discord,stun,dtls" if want_dtls else "discord,stun"
    args = [
        "--name=DiscordVoice",
        f"--filter-udp={udp_voice_filter}",
        "--import=i",
    ]
    if not webrtc_all:
        args.append(f"--filter-l7={l7_protos}")
    args.extend(voice_desync)
    if want_dtls:
        dtls_opts = ["blob=stun2", f"repeats={_rep_val(2)}", *_ttl_suffix(["ip_ttl=5"])]
        args.extend([
            "--out-range=-n3",
            "--payload=dtls_client_hello",
            "--lua-desync=fake:" + ":".join(dtls_opts),
        ])
    if webrtc_all:
        w_opts = ["blob=ACTIVE_DISCORD", f"repeats={_rep_val(4)}", *_ttl_suffix(["ip_ttl=6"]), "payload=unknown"]
        args.extend([
            "--out-range=-n3",
            "--payload=unknown",
            "--lua-desync=fake:" + ":".join(w_opts),
        ])
    args.append("--new")
    return args


def _has_active_ipset_entries(path: Path) -> bool:
    if not path.is_file():
        return False
    try:
        for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = raw.strip()
            if s and not s.startswith("#") and s not in ("203.0.113.113/32", "203.0.113.113"):
                return True
    except OSError:
        pass
    return False


def _bin_asset(name: str, fallback: str = "") -> str:
    p = BIN_DIR / name
    if p.exists() or not fallback:
        return p.as_posix()
    fb = BIN_DIR / fallback
    return fb.as_posix() if fb.exists() else p.as_posix()


def _build_quic_desync_args(quic_mode: str, is_general: bool = True) -> list[str]:
    if quic_mode == "upgrade":
        return ["--lua-desync=fake:blob=quic_rutube:repeats=5", "--lua-desync=quic_upgrade"]
    if quic_mode == "phantom":
        return ["--lua-desync=fake:blob=quic_rutube:repeats=4", "--lua-desync=unfit_quic_phantom"]
    if quic_mode == "double":
        return ["--lua-desync=fake:blob=quic_google2:repeats=4", "--lua-desync=unfit_quic_double_upgrade"]
    if quic_mode == "udplen" and is_general:
        return [
            "--lua-desync=fake:blob=quic_google2:repeats=6",
            "--lua-desync=fake:blob=quic_google3:repeats=1",
            "--lua-desync=udplen:increment=32:min=1200:max=1300",
        ]
    if quic_mode == "dual_google" and is_general:
        return [
            "--lua-desync=fake:blob=quic_google2:repeats=4",
            "--lua-desync=fake:blob=quic_google3:repeats=1",
            "--lua-desync=send:repeats=1:dir=out",
        ]
    return ["--lua-desync=fake:blob=quic_google:repeats=6"]


def _build_youtube_strat_parts(strategy_str: str, resolved_sni: str) -> list[str]:
    for item in STRATEGIES:
        if item["args"] == strategy_str and item.get("yt_args"):
            _, yt_parts = _parse_strategy_tokens(item["yt_args"], resolved_sni)
            return yt_parts
    _, raw_parts = _parse_strategy_tokens(strategy_str, resolved_sni)
    out: list[str] = []
    for tok in raw_parts:
        if tok.startswith("--out-range="):
            continue
        if tok.startswith("--lua-desync="):
            spec = tok[len("--lua-desync="):]
            fn = spec.split(":", 1)[0]
            if fn not in ("wssize", "wssize_fixer", "syndata") and "ip_id=" not in spec:
                tok = f"{tok}:ip_id=zero"
        out.append(tok)
    return out


def _extract_gv_tls_desync(yt_strat_parts: list[str]) -> list[str]:
    in_tls = True
    out: list[str] = []
    for tok in yt_strat_parts:
        if tok.startswith("--payload="):
            parts = [p.strip() for p in tok[len("--payload="):].split(",")]
            in_tls = ("tls_client_hello" in parts) or ("all" in parts)
            continue
        if not in_tls:
            continue
        if tok.startswith("--lua-desync="):
            fn = tok[len("--lua-desync="):].split(":", 1)[0]
            if fn not in ("wssize", "wssize_fixer", "syndata", "drop"):
                out.append(tok)
    if not out:
        return [
            "--lua-desync=fake:blob=zero4:tcp_seq=-10000:tcp_ack=-66000:ip_id=zero:repeats=5",
            "--lua-desync=multidisorder:pos=1,sld+2,midsld+2,endhost-3:ip_id=zero",
        ]
    return out


def _build_youtube_ws_profile(ws_mode: str, yt_strat_parts: Optional[list[str]] = None) -> list[str]:
    if ws_mode == "disabled" or ws_mode not in YOUTUBE_WS_MODES:
        return []
    if ws_mode in ("ws-fixer-tcp", "ws-fixer"):
        gv_tail = _extract_gv_tls_desync(yt_strat_parts or [])
        args: list[str] = []
        if ws_mode == "ws-fixer-tcp":
            args.extend([
                "--name=GooglevideoNoQuic",
                "--filter-udp=443",
                "--hostlist-domains=googlevideo.com",
                "--payload=quic_initial",
                "--lua-desync=drop:dir=out",
                "--new",
            ])
        args.extend([
            "--name=GooglevideoWS",
            "--filter-tcp=443",
            "--hostlist-domains=googlevideo.com",
            "--payload=all",
            "--in-range=-s1",
            "--lua-desync=wssize_first_retry",
            "--in-range=x",
            "--lua-desync=wssize_fixer:wsize=1:scale=1",
            "--payload=tls_client_hello",
            *gv_tail,
            "--new",
        ])
        return args
    tail = {
        "ws-disorder": ["--lua-desync=multidisorder:pos=1,midsld-1:ip_id=zero"],
        "ws-disorder2": ["--lua-desync=multidisorder:pos=1,sld+2,midsld+2,endhost-3:ip_id=zero"],
        "ws-fake": [
            "--lua-desync=fake:blob=zero4:tcp_seq=-10000:tcp_ack=-66000:ip_id=zero:repeats=5",
            "--lua-desync=multidisorder:pos=1,midsld:ip_id=zero",
        ],
    }[ws_mode]
    return [
        "--name=GooglevideoWS",
        "--filter-tcp=443",
        "--hostlist-domains=googlevideo.com",
        "--payload=all",
        "--in-range=-s1",
        "--lua-desync=wssize_first_retry",
        "--lua-desync=wssize_compensate",
        "--in-range=x",
        "--lua-desync=wssize:wsize=1:scale=1",
        "--payload=tls_client_hello",
        *tail,
        "--new",
    ]


def get_winws_args(strategy_str: str, config: dict, log_cb: Optional[Callable[[str], None]] = None) -> list[str]:
    fake_sni = config.get("fake_sni", "www.sferum.ru")
    udp_mode = config.get("udp_mode", "narrow")
    tg_dpi_bypass = bool(config.get("tg_dpi_bypass", True))
    ws_mode = str(config.get("youtube_ws_mode", "ws-fixer-tcp") or "ws-fixer-tcp")
    if ws_mode not in YOUTUBE_WS_MODES:
        ws_mode = "ws-fixer-tcp"
    ws_active = ws_mode != "disabled"
    ws_needs_compensate_lua = ws_mode in ("ws-disorder", "ws-disorder2", "ws-fake")

    if fake_sni == "random":
        available = [s for s in POPULAR_SNIS if s != "random"]
        resolved_sni = random.choice(available)
        if log_cb:
            log_cb(f"[SNI] Выбран случайный отпечаток: {resolved_sni}")
    else:
        resolved_sni = fake_sni

    udp_ports, udp_voice_filter = resolve_udp_ports(udp_mode)
    quic_mode, strat_parts = _parse_strategy_tokens(strategy_str, resolved_sni)
    yt_strat_parts = _build_youtube_strat_parts(strategy_str, resolved_sni)
    try:
        ds_strat_idx = int(config.get("discord_strategy_index", 0) or 0)
    except (TypeError, ValueError):
        ds_strat_idx = 0
    if 1 <= ds_strat_idx <= len(STRATEGIES):
        _, discord_strat_parts = _parse_strategy_tokens(STRATEGIES[ds_strat_idx - 1]["args"], resolved_sni)
    else:
        discord_strat_parts = strat_parts

    uses_wssize_fixer = (
        ws_mode in ("ws-fixer-tcp", "ws-fixer")
        or any("wssize_fixer" in tok for tok in (*strat_parts, *discord_strat_parts, *yt_strat_parts))
    )

    engine_bin = str(get_engine_binary())
    if IS_WINDOWS:
        prefix = [
            engine_bin,
            "--wf-tcp-out=80,443,2053,2083,2087,2096,5222,8443",
            f"--wf-udp-out={udp_ports}",
        ]
        if ws_active or uses_wssize_fixer:
            prefix.append("--wf-tcp-empty=1")
    else:
        # Fwmark чтобы nfqws2 не зацикливал собственные пакеты в очереди
        prefix = [
            engine_bin,
            f"--qnum={LINUX_NFQ_NUM}",
            f"--fwmark={LINUX_FWMARK}",
            "--uid=0:0",
        ]

    lua_inits = [
        f"--lua-init=@{(LUA_DIR / 'blobs.lua').as_posix()}",
        f"--lua-init=@{(LUA_DIR / 'zapret-lib.lua').as_posix()}",
        f"--lua-init=@{(LUA_DIR / 'zapret-antidpi.lua').as_posix()}",
        f"--lua-init=@{(LUA_DIR / 'quic-upgrade.lua').as_posix()}",
        f"--lua-init=@{(LUA_DIR / 'unfit-protocols.lua').as_posix()}",
    ]
    if ws_needs_compensate_lua:
        lua_inits.append(f"--lua-init=@{(LUA_DIR / 'wssize-compensate.lua').as_posix()}")
    if ws_active:
        lua_inits.append(f"--lua-init=@{(LUA_DIR / 'wssize-retry.lua').as_posix()}")
    lua_inits.append("--lua-init=zero256=string.rep(string.char(0),256)")

    args = [
        *prefix,
        *(["--ipcache-hostname=1"] if ws_active else []),
        "--blob=zero4:0x00000000",
        *lua_inits,
        "--template=i",
        f"--ipset-exclude={(LISTS_DIR / 'ipset-exclude.txt').as_posix()}",
        f"--ipset-exclude={(LISTS_DIR / 'ipset-exclude-user.txt').as_posix()}",
        "--new",
        "--template=h",
        f"--hostlist-exclude={(LISTS_DIR / 'list-exclude.txt').as_posix()}",
        f"--hostlist-exclude={(LISTS_DIR / 'list-exclude-user.txt').as_posix()}",
        "--import=i",
        "--new",
        *_build_youtube_ws_profile(ws_mode, yt_strat_parts),
        "--name=DomainQuic",
        "--filter-udp=443",
        f"--hostlist={(LISTS_DIR / 'list-general.txt').as_posix()}",
        f"--hostlist={(LISTS_DIR / 'list-general-user.txt').as_posix()}",
        f"--hostlist={(LISTS_DIR / 'list-google.txt').as_posix()}",
        "--import=h",
        "--out-range=-n5",
        "--payload=quic_initial",
        *_build_quic_desync_args(quic_mode, is_general=True),
        "--new",
        *_build_discord_voice_profiles(udp_mode, udp_voice_filter, config),
    ]

    args.extend([
        "--name=DiscordMedia",
        "--filter-tcp=2053,2083,2087,2096,8443",
        "--hostlist-domains=discord.media,discord.gg,discord.com,discordapp.com,discordapp.net",
        "--import=h",
        "--out-range=-d5",
        *discord_strat_parts,
        "--new",
        "--name=DiscordCDN",
        "--filter-tcp=443",
        "--hostlist-domains=cdn.discordapp.com,media.discordapp.net,images-ext-1.discordapp.net,images-ext-2.discordapp.net,attachments.discordapp.net,discordcdn.com,discord.media,discord-attachments-uploads-prd.storage.googleapis.com",
        "--import=h",
        "--out-range=-d5",
        *discord_strat_parts,
        "--new",
        "--name=YoutubeGoogle",
        "--filter-tcp=443",
        f"--hostlist={(LISTS_DIR / 'list-google.txt').as_posix()}",
        f"--hostlist={(LISTS_DIR / 'list-gemini.txt').as_posix()}",
        "--import=i",
        *yt_strat_parts,
        "--new",
    ])

    if tg_dpi_bypass:
        args.extend([
            "--name=TelegramQuic",
            "--filter-udp=443",
            f"--hostlist={(LISTS_DIR / 'list-telegram.txt').as_posix()}",
            "--out-range=-n5",
            "--payload=quic_initial",
            "--lua-desync=fake:blob=quic_5ka:repeats=11",
            "--new",
            "--name=TelegramWeb",
            "--filter-tcp=80,443",
            f"--hostlist={(LISTS_DIR / 'list-telegram.txt').as_posix()}",
            "--out-range=-d5",
            *strat_parts,
            "--new",
            "--name=TelegramDC",
            "--filter-tcp=80,443,5222",
            f"--ipset={(LISTS_DIR / 'ipset-telegram.txt').as_posix()}",
            "--out-range=-n4",
            "--payload=tls_client_hello",
            "--lua-desync=fake:blob=tls_sferum:tcp_seq=-10000:repeats=6",
            "--lua-desync=multisplit:pos=1:seqovl=568:seqovl_pattern=tls_4pda",
            "--payload=unknown",
            "--lua-desync=fake:blob=tls_sferum:tcp_seq=-10000:repeats=6:payload=all",
            "--lua-desync=multisplit:pos=1:seqovl=568:seqovl_pattern=tls_4pda:payload=all",
            "--new",
        ])

    if 1 <= ds_strat_idx <= len(STRATEGIES):
        args.extend([
            "--name=DiscordGateway",
            "--filter-tcp=80,443",
            "--hostlist-domains=discord.com,discord.gg,discordapp.com,discordapp.net,discord.media,discord.co,discord.app,discordstatus.com,dis.gd,discord.design,discord.dev,discord.gift,discord.gifts,discord.new,discord.status,discord.store,discord-activities.com,discordactivities.com,discordapp.io,discordcdn.com,discordmerch.com,discordpartygames.com,discordsays.com,discordsez.com",
            "--import=h",
            "--out-range=-d5",
            *discord_strat_parts,
            "--new",
        ])

    args.extend([
        "--name=DomainTLS",
        "--filter-tcp=80,443",
        f"--hostlist={(LISTS_DIR / 'list-general.txt').as_posix()}",
        f"--hostlist={(LISTS_DIR / 'list-general-user.txt').as_posix()}",
        "--import=h",
        "--out-range=-d5",
        *strat_parts,
    ])

    if _has_active_ipset_entries(LISTS_DIR / "ipset-all.txt"):
        args.extend([
            "--new",
            "--name=IPQuic",
            "--filter-udp=443",
            f"--ipset={(LISTS_DIR / 'ipset-all.txt').as_posix()}",
            "--import=h",
            "--out-range=-n5",
            "--payload=quic_initial",
            "--lua-desync=fake:blob=quic_google:repeats=6",
            "--new",
            "--name=IPTLS",
            "--filter-tcp=80,443,8443",
            f"--ipset={(LISTS_DIR / 'ipset-all.txt').as_posix()}",
            "--import=h",
            "--out-range=-d5",
            *strat_parts,
        ])
    return args


def start_bypass_background(log_cb: Optional[Callable[[str], None]] = None) -> tuple[bool, str]:
    # Запуск без PIPE, при стартовом сбое чистим драйвер/правила и повторяем
    ensure_files_exist()
    cfg = load_config()
    strat = cfg.get("strategy", "") or STRATEGIES[0]["args"]
    engine_bin = get_engine_binary()
    engine_name = engine_bin.name
    if not engine_bin.exists():
        return False, f"{engine_name} не найден в {BIN_DIR}"

    kill_winws(unload_driver=False)
    udp_ports, _ = resolve_udp_ports(cfg.get("udp_mode", "narrow"))
    if IS_LINUX:
        fw_ok, fw_info = setup_linux_firewall(udp_ports)
        if not fw_ok:
            return False, f"Ошибка настройки фаервола (нужен root и nft/iptables): {fw_info}"

    cmd = get_winws_args(strat, cfg, log_cb=log_cb)
    proc_env = {**os.environ, "EXEDIR": str(WORK_DIR)}

    def _spawn(capture_err: bool = False) -> tuple[Optional[subprocess.Popen], str]:
        kwargs = dict(
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE if capture_err else subprocess.DEVNULL,
            cwd=str(BIN_DIR),
            env=proc_env,
            close_fds=True,
        )
        if not IS_WINDOWS:
            try:
                proc = subprocess.Popen(cmd, start_new_session=True, **kwargs)
                return proc, ""
            except PermissionError:
                return None, "Требуются права root для запуска nfqws и NFQUEUE"
            except Exception as e:
                return None, f"Ошибка запуска {engine_name}: {e}"

        for flags in (BACKGROUND_FLAGS | CREATE_BREAKAWAY_FROM_JOB, BACKGROUND_FLAGS):
            try:
                proc = subprocess.Popen(cmd, creationflags=flags, **kwargs)
                return proc, ""
            except FileNotFoundError:
                return None, f"{engine_name} не найден в {BIN_DIR}"
            except PermissionError:
                # Job object может запрещать breakaway
                if flags != BACKGROUND_FLAGS:
                    continue
                return None, "Требуются права Администратора для запуска WinDivert"
            except OSError as e:
                if flags != BACKGROUND_FLAGS and getattr(e, "winerror", None) == 5:
                    continue
                if "740" in str(e):
                    return None, "Требуются права Администратора для запуска WinDivert"
                return None, f"Ошибка запуска {engine_name}: {e}"
        return None, f"Не удалось запустить {engine_name}"

    proc, err_msg = _spawn(capture_err=False)
    if proc is None:
        if IS_LINUX:
            cleanup_linux_firewall()
        return False, err_msg

    for _ in range(6):
        time.sleep(0.2)
        if proc.poll() is not None:
            cleanup_windivert()
            if IS_LINUX:
                setup_linux_firewall(udp_ports)
            time.sleep(0.5)
            diag_proc, diag_err = _spawn(capture_err=True)
            if diag_proc is None:
                if IS_LINUX:
                    cleanup_linux_firewall()
                return False, diag_err
            time.sleep(1.0)
            if diag_proc.poll() is not None:
                err_out = ""
                try:
                    if diag_proc.stderr:
                        err_out = diag_proc.stderr.read().decode("utf-8", errors="ignore").strip()
                except Exception:
                    pass
                if IS_LINUX:
                    cleanup_linux_firewall()
                return False, f"{engine_name} завершился сразу после запуска{': ' + err_out[:200] if err_out else ''}"
            # Повтор без PIPE, чтобы буфер не забился
            kill_winws()
            if IS_LINUX:
                setup_linux_firewall(udp_ports)
            clean_proc, clean_err = _spawn(capture_err=False)
            if clean_proc is None:
                if IS_LINUX:
                    cleanup_linux_firewall()
                return False, clean_err
            time.sleep(0.8)
            if clean_proc.poll() is not None:
                if IS_LINUX:
                    cleanup_linux_firewall()
                return False, f"{engine_name} повторно завершился после запуска"
            return True, "Обход успешно запущен (после сброса фильтра)"

    return True, "Обход успешно запущен в фоне"


def check_url(
    url: str,
    timeout: int = 4,
    resolve_host_ip: Optional[tuple[str, str]] = None,
) -> tuple[bool, str]:
    try:
        cmd = [
            CURL_EXE,
            "-k",
            "-4",
            "-s",
            "--noproxy",
            "*",
        ]
        if resolve_host_ip and resolve_host_ip[0] and resolve_host_ip[1]:
            cmd.extend(["--resolve", f"{resolve_host_ip[0]}:443:{resolve_host_ip[1]}"])
        cmd.extend([
            "-o",
            os.devnull,
            "-w",
            "%{http_code}",
            "--max-time",
            str(timeout),
            "--connect-timeout",
            str(timeout),
            url,
        ])
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout + 2,
            **_subproc_hidden_kwargs(),
        )
        code = res.stdout.strip()
        ok = code in {"200", "204", "301", "302", "307", "308", "403", "404"}
        return ok, code if code and code != "000" else "TIMEOUT"
    except Exception as e:
        return False, str(e)


def check_discord_gateway(timeout: int = 4, resolve_ip: Optional[str] = None) -> tuple[bool, str]:
    host = "gateway.discord.gg"
    if resolve_ip:
        target_ip = resolve_ip
    else:
        try:
            infos = socket.getaddrinfo(host, 443, socket.AF_INET, socket.SOCK_STREAM)
            target_ip = infos[0][4][0] if infos else host
        except Exception:
            return False, "GW DNS"
    key = base64.b64encode(os.urandom(16)).decode("ascii")
    req = (
        f"GET /?v=10&encoding=json HTTP/1.1\r\n"
        f"Host: {host}\r\n"
        "Upgrade: websocket\r\n"
        "Connection: Upgrade\r\n"
        f"Sec-WebSocket-Key: {key}\r\n"
        "Sec-WebSocket-Version: 13\r\n\r\n"
    ).encode("ascii")
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((target_ip, 443), timeout=float(timeout)) as raw:
            with ctx.wrap_socket(raw, server_hostname=host) as ss:
                ss.settimeout(float(timeout))
                ss.sendall(req)
                head = ss.recv(256).decode("utf-8", errors="ignore")
        first = head.splitlines()[0] if head else ""
        if "101" in first:
            return True, "WSS 101"
        return False, (first[:24] if first else "GW ERR")
    except Exception:
        return False, "GW TIMEOUT"


def _check_discord_target(timeout: int = 4) -> tuple[bool, str]:
    with ThreadPoolExecutor(max_workers=2) as pool:
        f_api = pool.submit(check_url, "https://discord.com/api/v10/gateway", timeout)
        f_gw = pool.submit(check_discord_gateway, timeout)
        api_ok, api_code = f_api.result()
        gw_ok, gw_code = f_gw.result()
    if api_ok and gw_ok:
        return True, gw_code
    if api_ok and not gw_ok:
        return False, gw_code
    return False, api_code


def _check_telegram_target(timeout: int = 4) -> tuple[bool, str]:
    cfg = load_config()
    port = int(cfg.get("tg_proxy_port", 1443) or 1443)
    if cfg.get("tg_proxy_enabled", True) and is_tg_proxy_port_open(port):
        try:
            import tg_proxy
            ok, ms, msg = tg_proxy.probe_proxy(
                port=port,
                secret_hex=str(cfg.get("tg_proxy_secret", "") or ""),
                dc=2,
                timeout=max(float(timeout), 5.0),
            )
            if ok:
                return True, f"WS {ms}мс"
        except Exception:
            pass
    return check_url("https://t.me", timeout)


def check_sites_parallel(timeout: int = 4) -> dict[str, tuple[bool, str]]:
    results: dict[str, tuple[bool, str]] = {}
    with ThreadPoolExecutor(max_workers=len(TEST_TARGETS)) as pool:
        future_map = {}
        for key, _, url in TEST_TARGETS:
            if key == "tg":
                fut = pool.submit(_check_telegram_target, timeout)
            elif key == "ds":
                fut = pool.submit(_check_discord_target, timeout)
            else:
                fut = pool.submit(check_url, url, timeout)
            future_map[fut] = key
        for fut in as_completed(future_map):
            key = future_map[fut]
            try:
                results[key] = fut.result()
            except Exception as e:
                results[key] = (False, str(e))
    return results


def _run_powershell(script: str, timeout: int = 20) -> tuple[int, str, str]:
    full = (
        "$ErrorActionPreference = 'Stop'\n"
        "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8\n"
        "$OutputEncoding = [System.Text.Encoding]::UTF8\n"
        + script
    )
    encoded = base64.b64encode(full.encode("utf-16le")).decode("ascii")
    try:
        res = subprocess.run(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-EncodedCommand", encoded],
            capture_output=True,
            creationflags=CREATE_NO_WINDOW,
            stdin=subprocess.DEVNULL,
            timeout=timeout,
        )
        out = res.stdout.decode("utf-8", errors="ignore").strip()
        err = res.stderr.decode("utf-8", errors="ignore").strip()
        return res.returncode, out, err
    except Exception as e:
        return 1, "", str(e)


def get_installed_executable() -> Path:
    if is_standalone_install():
        return get_real_executable()
    if IS_WINDOWS and is_compiled_binary():
        return WORK_DIR / "Unfit-Zapret.exe"
    return get_real_executable()


def install_binary_to_work_dir() -> tuple[bool, Path, str]:
    real_exe = get_real_executable()
    if not (IS_WINDOWS and is_compiled_binary()):
        return True, real_exe, ""
    if is_standalone_install():
        return True, real_exe, ""
    target = get_installed_executable()
    if os.path.normcase(os.path.normpath(str(real_exe))) == os.path.normcase(os.path.normpath(str(target))):
        return True, target, ""
    if not real_exe.is_file():
        return False, target, ""
    try:
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        if target.is_file():
            st_src = real_exe.stat()
            st_dst = target.stat()
            if st_src.st_size == st_dst.st_size and abs(st_src.st_mtime - st_dst.st_mtime) < 2.0:
                return True, target, ""
        tmp = target.with_name("Unfit-Zapret.exe.tmp")
        shutil.copy2(real_exe, tmp)
        os.replace(tmp, target)
        return True, target, f"Программа скопирована в {target}"
    except OSError:
        return False, real_exe, ""


def get_desktop_dir() -> Path:
    if IS_WINDOWS:
        rc, out, _ = _run_powershell("Write-Output ([Environment]::GetFolderPath('Desktop'))", timeout=5)
        if rc == 0 and out:
            p = Path(out.splitlines()[-1].strip())
            if p.exists():
                return p
        return Path.home() / "Desktop"

    sudo_user = os.environ.get("SUDO_USER", "").strip()
    if sudo_user:
        try:
            import pwd
            home_dir = Path(pwd.getpwnam(sudo_user).pw_dir)
            d = home_dir / "Desktop"
            if d.is_dir():
                return d
            ru_d = home_dir / "Рабочий стол"
            if ru_d.is_dir():
                return ru_d
            return d
        except Exception:
            pass
    if shutil.which("xdg-user-dir"):
        try:
            res = subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True, timeout=3)
            if res.returncode == 0 and res.stdout.strip():
                return Path(res.stdout.strip())
        except Exception:
            pass
    return Path.home() / "Desktop"


def _ps_quote(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def get_public_desktop_dir() -> Optional[Path]:
    if not IS_WINDOWS:
        return None
    pub_env = os.environ.get("PUBLIC", "").strip()
    if pub_env:
        cand = Path(pub_env) / "Desktop"
        if cand.is_dir():
            return cand
    rc, out, _ = _run_powershell("Write-Output ([Environment]::GetFolderPath('CommonDesktopDirectory'))", timeout=5)
    if rc == 0 and out:
        p = Path(out.splitlines()[-1].strip())
        if p.exists():
            return p
    return None


def find_existing_desktop_shortcuts() -> list[Path]:
    found: list[Path] = []
    seen: set[str] = set()
    if IS_WINDOWS:
        dirs = [get_desktop_dir()]
        pub = get_public_desktop_dir()
        if pub is not None:
            dirs.append(pub)
        for d in dirs:
            lnk = d / "Unfit Zapret.lnk"
            if lnk.is_file():
                try:
                    key = str(lnk.resolve()).lower()
                except OSError:
                    key = str(lnk).lower()
                if key not in seen:
                    seen.add(key)
                    found.append(lnk)
    else:
        df = get_desktop_dir() / "Unfit-Zapret.desktop"
        if df.is_file():
            found.append(df)
    return found


def _is_inno_installed() -> bool:
    if not IS_WINDOWS:
        return False
    try:
        return any(WORK_DIR.glob("unins*.exe"))
    except OSError:
        return False


def create_desktop_shortcut(
    target_exe: Optional[Path] = None,
    desktop_dir: Optional[Path] = None,
) -> tuple[bool, str]:
    user_desk = get_desktop_dir()
    pub_desk = get_public_desktop_dir() if (IS_WINDOWS and desktop_dir is None) else None
    dedup_user_lnk: Optional[Path] = None
    if desktop_dir is not None:
        desk = desktop_dir
    elif (
        pub_desk is not None
        and (pub_desk / "Unfit Zapret.lnk").is_file()
        and str(pub_desk.resolve()).lower() != str(user_desk.resolve()).lower()
    ):
        desk = pub_desk
        dedup_user_lnk = user_desk / "Unfit Zapret.lnk"
    else:
        desk = user_desk
    desk.mkdir(parents=True, exist_ok=True)

    if IS_WINDOWS:
        if target_exe is not None:
            exe_path = Path(target_exe)
        elif is_compiled_binary():
            inst = get_installed_executable()
            exe_path = inst if inst.exists() else get_real_executable()
        else:
            py_exe = Path(sys.executable).resolve()
            pyw = py_exe.with_name("pythonw.exe")
            exe_path = pyw if pyw.exists() else py_exe

        lnk_path = desk / "Unfit Zapret.lnk"
        ico_candidate = WORK_DIR / "app_icon.ico"
        if not ico_candidate.is_file():
            ico_candidate = Path(__file__).resolve().parent / "app_icon.ico"
        icon_loc = str(ico_candidate) if ico_candidate.is_file() else f"{exe_path},0"
        args_str = "" if (is_compiled_binary() or target_exe is not None) else f'"{(Path(__file__).resolve().parent / "zapret_manager.py").resolve()}"'
        ps = (
            "$ws = New-Object -ComObject WScript.Shell\n"
            f"$sc = $ws.CreateShortcut({_ps_quote(str(lnk_path))})\n"
            f"$sc.TargetPath = {_ps_quote(str(exe_path))}\n"
            f"$sc.Arguments = {_ps_quote(args_str)}\n"
            f"$sc.WorkingDirectory = {_ps_quote(str(WORK_DIR))}\n"
            f"$sc.IconLocation = {_ps_quote(icon_loc)}\n"
            f"$sc.Description = {_ps_quote('Unfit Zapret — обход DPI, Telegram WS-Мост и DNS-AI')}\n"
            "$sc.Save()\n"
        )
        rc, _, err = _run_powershell(ps, timeout=10)
        if rc == 0 and lnk_path.is_file():
            if dedup_user_lnk is not None and dedup_user_lnk.is_file():
                try:
                    dedup_user_lnk.unlink()
                except OSError:
                    pass
            return True, f"Ярлык обновлён на рабочем столе: {lnk_path}" if dedup_user_lnk else f"Ярлык создан на рабочем столе: {lnk_path}"
        return False, f"Не удалось создать ярлык: {err or 'ошибка WScript.Shell'}"

    desktop_file = desk / "Unfit-Zapret.desktop"
    script_or_bin = (
        str(get_real_executable())
        if is_compiled_binary()
        else f"bash {Path(__file__).resolve().parent / 'start_linux.sh'}"
    )
    entry = (
        "[Desktop Entry]\n"
        "Type=Application\n"
        "Name=Unfit Zapret\n"
        "Comment=DPI bypass, Telegram WS-Proxy & DNS-AI\n"
        f"Exec={script_or_bin}\n"
        f"Path={WORK_DIR}\n"
        "Terminal=false\n"
        "Categories=Network;\n"
    )
    try:
        desktop_file.write_text(entry, encoding="utf-8")
        os.chmod(desktop_file, 0o755)
        sudo_user = os.environ.get("SUDO_USER", "").strip()
        if sudo_user:
            try:
                import pwd
                pw = pwd.getpwnam(sudo_user)
                os.chown(desktop_file, pw.pw_uid, pw.pw_gid)
            except Exception:
                pass
        return True, f"Ярлык создан на рабочем столе: {desktop_file}"
    except OSError as e:
        return False, f"Не удалось создать ярлык: {e}"


def ensure_installed_and_shortcut() -> list[str]:
    notes: list[str] = []
    if not (IS_WINDOWS and is_compiled_binary()):
        return notes
    ok_inst, target, msg_inst = install_binary_to_work_dir()
    if msg_inst:
        notes.append(msg_inst)

    user_lnk = get_desktop_dir() / "Unfit Zapret.lnk"
    pub = get_public_desktop_dir()
    if pub is not None:
        pub_lnk = pub / "Unfit Zapret.lnk"
        try:
            distinct_dirs = str(pub.resolve()).lower() != str(user_lnk.parent.resolve()).lower()
        except OSError:
            distinct_dirs = str(pub).lower() != str(user_lnk.parent).lower()
        if distinct_dirs and pub_lnk.is_file() and user_lnk.is_file():
            try:
                user_lnk.unlink()
                notes.append("Удалён дубликат ярлыка на рабочем столе.")
            except OSError:
                pass

    cfg = load_config()
    if not cfg.get("desktop_shortcut_created", False):
        if find_existing_desktop_shortcuts() or _is_inno_installed():
            update_config({"desktop_shortcut_created": True})
        else:
            ok_lnk, msg_lnk = create_desktop_shortcut(target if ok_inst else None)
            if ok_lnk:
                update_config({"desktop_shortcut_created": True})
            notes.append(msg_lnk)
    return notes


def get_self_launch_spec() -> tuple[str, str, str]:
    if is_compiled_binary():
        installed_exe = get_installed_executable()
        exe_path = installed_exe if (IS_WINDOWS and installed_exe.exists()) else get_real_executable()
        return str(exe_path), "--background", str(exe_path.parent)
    script_path = (
        Path(sys.argv[0]).resolve()
        if (sys.argv and sys.argv[0] and Path(sys.argv[0]).exists())
        else (Path(__file__).resolve().parent / "zapret_manager.py").resolve()
    )
    py_exe = Path(sys.executable).resolve()
    if IS_WINDOWS:
        pyw_exe = py_exe.with_name("pythonw.exe")
        chosen_py = str(pyw_exe if pyw_exe.exists() else py_exe)
        return chosen_py, f'"{script_path}" --background', str(script_path.parent)
    return str(py_exe), f'"{script_path}" --background', str(script_path.parent)


def _normalize_path_str(p: str) -> str:
    return os.path.normcase(os.path.normpath(p.strip().strip('"')))


def _linux_unit_path() -> Path:
    return Path(f"/etc/systemd/system/{SYSTEMD_SERVICE}")


def get_autorun_info() -> dict:
    expected_cmd, expected_args, expected_wd = get_self_launch_spec()
    if not IS_WINDOWS:
        unit_file = _linux_unit_path()
        if not unit_file.exists():
            return {"enabled": False, "path_matches": False, "command": "", "error": ""}
        exec_line = ""
        try:
            for line in unit_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("ExecStart="):
                    exec_line = line.split("=", 1)[1].strip()
                    break
        except OSError:
            pass
        enabled = False
        if shutil.which("systemctl"):
            try:
                res = subprocess.run(["systemctl", "is-enabled", SYSTEMD_SERVICE], capture_output=True, text=True, timeout=5)
                enabled = res.returncode == 0 and res.stdout.strip() in ("enabled", "static")
            except Exception:
                pass
        expected_full = f"{expected_cmd} {expected_args}".strip()
        path_matches = enabled and (expected_cmd in exec_line) and (expected_args in exec_line)
        return {
            "enabled": enabled,
            "path_matches": path_matches,
            "command": exec_line,
            "expected": expected_full,
            "error": "",
        }

    try:
        res = subprocess.run(
            ["schtasks", "/query", "/tn", TASK_NAME, "/xml"],
            capture_output=True,
            creationflags=CREATE_NO_WINDOW,
            timeout=5,
        )
    except Exception as e:
        return {"enabled": False, "path_matches": False, "command": "", "error": str(e)}

    if res.returncode != 0:
        err_bytes = res.stderr or res.stdout or b""
        err_text = err_bytes.decode("cp866", errors="ignore").strip()
        return {
            "enabled": False,
            "path_matches": False,
            "command": "",
            "error": "access_denied" if "denied" in err_text.lower() or "отказано" in err_text.lower() else "",
        }

    xml_bytes = res.stdout
    xml_text = ""
    for enc in ("utf-16", "utf-8-sig", "utf-8", "cp1251"):
        try:
            xml_text = xml_bytes.decode(enc)
            if "<Task" in xml_text:
                break
        except Exception:
            continue

    cmd_val = ""
    args_val = ""
    path_matches = False
    try:
        root = ET.fromstring(xml_text)
        ns = {"t": "http://schemas.microsoft.com/windows/2004/02/mit/task"}
        cmd_el = root.find(".//t:Exec/t:Command", ns)
        args_el = root.find(".//t:Exec/t:Arguments", ns)
        if cmd_el is not None and cmd_el.text:
            cmd_val = cmd_el.text.strip()
        if args_el is not None and args_el.text:
            args_val = args_el.text.strip()

        if cmd_val:
            cmd_norm = _normalize_path_str(cmd_val)
            exp_norm = _normalize_path_str(expected_cmd)
            path_matches = (cmd_norm == exp_norm) and ("--background" in args_val)
    except Exception:
        pass

    return {
        "enabled": True,
        "path_matches": path_matches,
        "command": f"{cmd_val} {args_val}".strip(),
        "expected": f"{expected_cmd} {expected_args}".strip(),
        "error": "",
    }


def _build_task_xml(command: str, arguments: str, working_dir: str) -> str:
    cmd_esc = xml_escape(command)
    args_esc = xml_escape(arguments)
    wd_esc = xml_escape(working_dir)
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.3" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Unfit Zapret - автоматический запуск обхода DPI при старте Windows и входе в систему</Description>
  </RegistrationInfo>
  <Triggers>
    <BootTrigger>
      <Enabled>true</Enabled>
      <Delay>PT10S</Delay>
    </BootTrigger>
    <LogonTrigger>
      <Enabled>true</Enabled>
      <Delay>PT3S</Delay>
    </LogonTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <UserId>S-1-5-18</UserId>
      <RunLevel>HighestAvailable</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>false</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <DisallowStartOnRemoteAppSession>false</DisallowStartOnRemoteAppSession>
    <UseUnifiedSchedulingEngine>true</UseUnifiedSchedulingEngine>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT0S</ExecutionTimeLimit>
    <Priority>7</Priority>
    <RestartOnFailure>
      <Interval>PT1M</Interval>
      <Count>3</Count>
    </RestartOnFailure>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{cmd_esc}</Command>
      <Arguments>{args_esc}</Arguments>
      <WorkingDirectory>{wd_esc}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"""


def enable_autorun() -> tuple[bool, str]:
    cmd, args, wd = get_self_launch_spec()
    if not IS_WINDOWS:
        if not shutil.which("systemctl"):
            return False, "systemd (systemctl) не найден в системе"
        stop_args = args.replace("--background", "--stop") if "--background" in args else f"{args} --stop".strip()
        unit_content = (
            "[Unit]\n"
            "Description=Unfit Zapret DPI Bypass\n"
            "After=network-online.target\n"
            "Wants=network-online.target\n\n"
            "[Service]\n"
            "Type=oneshot\n"
            "RemainAfterExit=yes\n"
            f"WorkingDirectory={wd}\n"
            f"ExecStart={cmd} {args}\n"
            f"ExecStop={cmd} {stop_args}\n\n"
            "[Install]\n"
            "WantedBy=multi-user.target\n"
        )
        try:
            _linux_unit_path().write_text(unit_content, encoding="utf-8")
            subprocess.run(["systemctl", "daemon-reload"], capture_output=True, timeout=10)
            res = subprocess.run(["systemctl", "enable", SYSTEMD_SERVICE], capture_output=True, text=True, timeout=10)
            if res.returncode == 0:
                return True, f"Автозапуск включён ({SYSTEMD_SERVICE})"
            return False, f"Ошибка systemctl enable: {(res.stderr or res.stdout).strip()}"
        except PermissionError:
            return False, "Нужны права root для настройки systemd-сервиса"
        except Exception as e:
            return False, f"Ошибка настройки systemd: {e}"

    xml_content = _build_task_xml(cmd, args, wd)

    old_bat = WORK_DIR / "autorun_helper.bat"
    if old_bat.exists():
        try:
            old_bat.unlink()
        except Exception:
            pass

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".xml", encoding="utf-16", delete=False) as tf:
            tf.write(xml_content)
            tmp_path = tf.name

        res = subprocess.run(
            ["schtasks", "/create", "/tn", TASK_NAME, "/xml", tmp_path, "/f"],
            capture_output=True,
            creationflags=CREATE_NO_WINDOW,
            timeout=10,
        )
        if res.returncode == 0:
            return True, "Автозапуск включён (Boot + Logon, с правами SYSTEM)"
        err = (res.stderr or res.stdout or b"").decode("cp866", errors="ignore").strip()
        return False, f"Ошибка Планировщика задач: {err or res.returncode}"
    except Exception as e:
        return False, f"Не удалось настроить автозапуск: {e}"
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except Exception:
                pass


def disable_autorun() -> tuple[bool, str]:
    if not IS_WINDOWS:
        try:
            if shutil.which("systemctl"):
                subprocess.run(["systemctl", "disable", SYSTEMD_SERVICE], capture_output=True, timeout=10)
            unit_file = _linux_unit_path()
            if unit_file.exists():
                unit_file.unlink()
            if shutil.which("systemctl"):
                subprocess.run(["systemctl", "daemon-reload"], capture_output=True, timeout=10)
            return True, "Автозапуск (systemd) отключён"
        except PermissionError:
            return False, "Нужны права root для отключения автозапуска"
        except Exception as e:
            return False, f"Ошибка отключения автозапуска: {e}"

    try:
        res = subprocess.run(
            ["schtasks", "/delete", "/tn", TASK_NAME, "/f"],
            capture_output=True,
            creationflags=CREATE_NO_WINDOW,
            timeout=10,
        )
        if res.returncode == 0:
            return True, "Автозапуск отключён"
        err = (res.stderr or res.stdout or b"").decode("cp866", errors="ignore").strip()
        return False, f"Ошибка удаления задачи: {err or res.returncode}"
    except Exception as e:
        return False, f"Ошибка отключения автозапуска: {e}"


def _write_autorun_log(message: str) -> None:
    try:
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        if AUTORUN_LOG_FILE.exists() and AUTORUN_LOG_FILE.stat().st_size > 102_400:
            AUTORUN_LOG_FILE.unlink()
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(AUTORUN_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {message}\n")
    except Exception:
        pass


def is_tg_proxy_port_open(port: int, host: str = "127.0.0.1") -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=0.3):
            return True
    except OSError:
        return False


def is_tg_proxy_detached_running() -> bool:
    if not TG_PROXY_PID_FILE.exists():
        return False
    try:
        pid = int(TG_PROXY_PID_FILE.read_text(encoding="utf-8").strip())
        return pid > 0 and pid in iter_processes()
    except Exception:
        return False


def stop_tg_proxy_detached() -> None:
    if TG_PROXY_PID_FILE.exists():
        try:
            pid = int(TG_PROXY_PID_FILE.read_text(encoding="utf-8").strip())
            if pid > 0 and pid in iter_processes():
                if IS_WINDOWS:
                    subprocess.run(
                        ["taskkill", "/f", "/t", "/pid", str(pid)],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        creationflags=CREATE_NO_WINDOW,
                        timeout=4,
                    )
                else:
                    try:
                        os.kill(pid, signal.SIGTERM)
                    except OSError:
                        pass
        except Exception:
            pass
        try:
            TG_PROXY_PID_FILE.unlink()
        except OSError:
            pass


def start_tg_proxy_detached(port: Optional[int] = None) -> tuple[bool, str]:
    ensure_files_exist()
    cfg = load_config()
    target_port = int(port or cfg.get("tg_proxy_port", 1443) or 1443)
    if is_tg_proxy_port_open(target_port):
        return True, f"Telegram WS-Мост уже работает на 127.0.0.1:{target_port}"

    if not cfg.get("tg_proxy_secret"):
        ensure_tg_secret(cfg)
        save_config(cfg)

    cmd_exe, _, wd = get_self_launch_spec()
    if is_compiled_binary():
        spawn_cmd = [cmd_exe, "--tg-proxy"]
    else:
        script = str((Path(__file__).resolve().parent / "zapret_manager.py").resolve())
        spawn_cmd = [cmd_exe, script, "--tg-proxy"]

    kwargs = dict(
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        cwd=wd,
        close_fds=True,
    )
    try:
        if IS_WINDOWS:
            proc = subprocess.Popen(spawn_cmd, creationflags=BACKGROUND_FLAGS, **kwargs)
        else:
            proc = subprocess.Popen(spawn_cmd, start_new_session=True, **kwargs)
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        TG_PROXY_PID_FILE.write_text(str(proc.pid), encoding="utf-8")
    except Exception as e:
        return False, f"Ошибка запуска TG-Моста: {e}"

    for _ in range(10):
        time.sleep(0.2)
        if is_tg_proxy_port_open(target_port):
            return True, f"Telegram WS-Мост запущен в фоне на 127.0.0.1:{target_port}"
    return proc.poll() is None, f"Telegram WS-Мост запущен (порт {target_port})"


def run_autorun_background() -> int:
    mutex = None
    lock_fd = None
    if IS_WINDOWS and _kernel32 is not None:
        # Мьютекс от параллельного запуска триггеров при старте
        mutex = _kernel32.CreateMutexW(None, False, "Global\\ZapretUltraStableAutoStart")
        last_err = ctypes.get_last_error()
        if last_err == 183:  # ERROR_ALREADY_EXISTS
            _write_autorun_log("Другой экземпляр --background уже запускает обход, выход.")
            if mutex:
                _kernel32.CloseHandle(mutex)
            return 0
    elif IS_LINUX:
        import fcntl
        lock_path = Path(tempfile.gettempdir()) / "unfit-zapret-autostart.lock"
        try:
            lock_fd = open(lock_path, "w")
            fcntl.flock(lock_fd.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            if lock_fd:
                lock_fd.close()
            return 0

    try:
        ensure_files_exist()
        cfg = load_config()
        if is_winws_running():
            _write_autorun_log(f"{get_engine_name()} уже запущен, повторный запуск не требуется.")
            if cfg.get("tg_proxy_enabled", True):
                tg_ok, tg_msg = start_tg_proxy_detached()
                _write_autorun_log(f"TG-Мост: ok={tg_ok}, msg={tg_msg}")
            return 0

        for attempt in range(1, 6):
            ok, msg = start_bypass_background(log_cb=_write_autorun_log)
            _write_autorun_log(f"Попытка {attempt}/5: ok={ok}, msg={msg}")
            if ok:
                if cfg.get("tg_proxy_enabled", True):
                    tg_ok, tg_msg = start_tg_proxy_detached()
                    _write_autorun_log(f"TG-Мост: ok={tg_ok}, msg={tg_msg}")
                return 0
            cleanup_windivert()
            time.sleep(3)

        _write_autorun_log("Не удалось запустить обход после 5 попыток.")
        return 1
    except Exception as e:
        _write_autorun_log(f"Исключение в --background: {type(e).__name__}: {e}")
        return 1
    finally:
        if mutex and _kernel32 is not None:
            _kernel32.CloseHandle(mutex)
        if lock_fd is not None:
            try:
                lock_fd.close()
            except Exception:
                pass


def _extract_exclude_ip(
    foreign_addr: str,
    pid: int,
    pids_to_name: dict[int, str],
) -> Optional[tuple[str, str, str, int]]:
    proc_name = pids_to_name.get(pid)
    if not proc_name:
        return None
    is_vpn = any(kw in proc_name for kw in VPN_KEYWORDS)
    is_game = any(kw in proc_name for kw in GAME_KEYWORDS)
    if not (is_vpn or is_game):
        return None

    ip_part = foreign_addr.rsplit(":", 1)[0].strip("[] ")
    try:
        ip_obj = ipaddress.ip_address(ip_part)
    except ValueError:
        return None

    if (
        ip_obj.is_private
        or ip_obj.is_loopback
        or ip_obj.is_link_local
        or ip_obj.is_multicast
        or ip_obj.is_unspecified
        or ip_obj.is_reserved
    ):
        return None

    prefix = 32 if ip_obj.version == 4 else 128
    category = "VPN" if is_vpn else "ИГРА"
    return (str(ip_obj), proc_name, category, prefix)


def _parse_linux_connections(pids_to_name: dict[int, str]) -> tuple[Optional[set[tuple[str, str, str, int]]], str]:
    ips_to_exclude: set[tuple[str, str, str, int]] = set()
    ss_bin = shutil.which("ss")
    if not ss_bin:
        return None, "Утилита ss не найдена"
    try:
        res = subprocess.run([ss_bin, "-tunp", "-H"], capture_output=True, text=True, timeout=10)
        for line in res.stdout.splitlines():
            tokens = line.split()
            if len(tokens) < 6:
                continue
            m_pid = re.search(r"pid=(\d+)", line)
            if not m_pid:
                continue
            item = _extract_exclude_ip(tokens[5], int(m_pid.group(1)), pids_to_name)
            if item:
                ips_to_exclude.add(item)
        return ips_to_exclude, ""
    except Exception as e:
        return None, f"Ошибка ss: {e}"


def scan_and_exclude_active_connections() -> dict:
    pids_to_name = iter_processes()
    if not pids_to_name:
        return {"ok": False, "error": "Не удалось получить список процессов", "added": [], "found_total": 0}

    ips_to_exclude: set[tuple[str, str, str, int]] = set()
    if IS_WINDOWS:
        try:
            res = subprocess.run(
                ["netstat", "-ano"],
                capture_output=True,
                creationflags=CREATE_NO_WINDOW,
                timeout=10,
            )
            output = res.stdout.decode("utf-8", errors="ignore")
            for line in output.splitlines():
                tokens = line.strip().split()
                if not tokens or tokens[0] not in ("TCP", "UDP"):
                    continue

                proto = tokens[0]
                if proto == "TCP" and len(tokens) >= 5:
                    foreign_addr, pid_str = tokens[2], tokens[4]
                elif proto == "UDP" and len(tokens) >= 4:
                    foreign_addr, pid_str = tokens[2], tokens[3]
                else:
                    continue

                if foreign_addr in ("*:*", "0.0.0.0:0", "[::]:", ""):
                    continue

                try:
                    pid = int(pid_str)
                except ValueError:
                    continue

                item = _extract_exclude_ip(foreign_addr, pid, pids_to_name)
                if item:
                    ips_to_exclude.add(item)
        except Exception as e:
            return {"ok": False, "error": f"Ошибка netstat: {e}", "added": [], "found_total": 0}
    else:
        parsed_ips, err = _parse_linux_connections(pids_to_name)
        if parsed_ips is None:
            return {"ok": False, "error": err, "added": [], "found_total": 0}
        ips_to_exclude = parsed_ips

    ensure_files_exist()
    exclude_file = LISTS_DIR / "ipset-exclude-user.txt"
    existing_ips: set[str] = set()
    if exclude_file.exists():
        try:
            with open(exclude_file, "r", encoding="utf-8") as f:
                for line in f:
                    clean = line.strip()
                    if clean and not clean.startswith("#"):
                        existing_ips.add(clean.split("/")[0].split("#")[0].strip())
        except Exception:
            pass

    added: list[tuple[str, str, str]] = []
    if ips_to_exclude:
        try:
            with open(exclude_file, "a", encoding="utf-8") as f:
                for ip_str, proc, category, prefix in sorted(ips_to_exclude):
                    if ip_str not in existing_ips:
                        f.write(f"{ip_str}/{prefix} # Авто-исключение: {category} ({proc})\n")
                        existing_ips.add(ip_str)
                        added.append((ip_str, category, proc))
        except Exception as e:
            return {"ok": False, "error": f"Не удалось записать {exclude_file}: {e}", "added": [], "found_total": len(ips_to_exclude)}

    restarted = False
    if added and is_winws_running():
        restarted, _ = start_bypass_background()

    return {
        "ok": True,
        "error": "",
        "added": added,
        "found_total": len(ips_to_exclude),
        "file": str(exclude_file),
        "restarted": restarted,
    }


class _PinnedGitHubHandler(urllib.request.HTTPSHandler):
    _HOSTS = {
        "raw.githubusercontent.com": "185.199.109.133",
        "release-assets.githubusercontent.com": "185.199.109.133",
    }

    def https_open(self, req):
        host = req.host.split(":")[0]
        pinned = self._HOSTS.get(host)
        if not pinned:
            return super().https_open(req)

        class _Conn(http.client.HTTPSConnection):
            def connect(self):
                self.sock = socket.create_connection((pinned, self.port or 443), self.timeout, self.source_address)
                if self._tunnel_host:
                    self._tunnel()
                self.sock = self._context.wrap_socket(self.sock, server_hostname=self._tunnel_host or self.host)

        try:
            return self.do_open(_Conn, req, context=self._context)
        except Exception:
            return super().https_open(req)


def _valid_ips(items: object, version: int, limit: int = 2) -> list[str]:
    out: list[str] = []
    if not isinstance(items, list):
        return out
    for raw in items:
        s = str(raw or "").strip()
        try:
            ip = ipaddress.ip_address(s)
            if ip.version == version and s not in out:
                out.append(s)
                if len(out) >= limit:
                    break
        except ValueError:
            continue
    return out


_IP_DB_CACHE_LOCK = threading.Lock()
_IP_DB_CACHE_MTIME: float = -1.0
_IP_DB_CACHE_DATA: Optional[dict] = None
_DYN_ENDPOINT_CACHE: dict[str, tuple[float, dict]] = {}


def _is_valid_ip_db(data: object) -> bool:
    if not isinstance(data, dict):
        return False
    return bool(data.get("dns_servers")) and bool(data.get("discord_media_ips")) and bool(data.get("youtube_img_ips"))


def _ensure_ip_db_file() -> None:
    try:
        LISTS_DIR.mkdir(parents=True, exist_ok=True)
        if IP_DB_FILE.is_file():
            try:
                cur = json.loads(IP_DB_FILE.read_text(encoding="utf-8"))
                if _is_valid_ip_db(cur):
                    return
            except Exception:
                pass
        IP_DB_FILE.write_text(json.dumps(BUILTIN_IP_DB, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def load_ip_db(force_reload: bool = False) -> dict:
    global _IP_DB_CACHE_MTIME, _IP_DB_CACHE_DATA
    with _IP_DB_CACHE_LOCK:
        mtime = -1.0
        try:
            if IP_DB_FILE.is_file():
                mtime = IP_DB_FILE.stat().st_mtime
        except OSError:
            mtime = -1.0
        if not force_reload and _IP_DB_CACHE_DATA is not None and mtime == _IP_DB_CACHE_MTIME:
            return _IP_DB_CACHE_DATA
        merged = {k: list(v) if isinstance(v, list) else v for k, v in BUILTIN_IP_DB.items()}
        if IP_DB_FILE.is_file():
            try:
                disk = json.loads(IP_DB_FILE.read_text(encoding="utf-8"))
                if isinstance(disk, dict):
                    for key in ("dns_servers", "discord_media_ips", "youtube_img_ips", "dbd_cloudfront_ips", "dbd_cloudflare_ips", "stun_servers"):
                        val = disk.get(key)
                        if isinstance(val, list) and val:
                            merged[key] = val
                    for meta_key in ("schema_version", "updated_at", "source"):
                        if disk.get(meta_key) is not None:
                            merged[meta_key] = disk[meta_key]
            except Exception:
                pass
        _IP_DB_CACHE_MTIME = mtime
        _IP_DB_CACHE_DATA = merged
        return merged


def sync_ip_db_from_github(timeout: float = 8.0) -> tuple[bool, str, dict]:
    LISTS_DIR.mkdir(parents=True, exist_ok=True)
    ctx = ssl.create_default_context()
    last_err = ""
    raw_bytes: Optional[bytes] = None
    for url in IP_DB_REMOTE_URLS:
        for use_pinned in (True, False):
            try:
                opener = urllib.request.build_opener(_PinnedGitHubHandler(context=ctx)) if (use_pinned and "raw.githubusercontent.com" in url) else urllib.request.build_opener()
                req = urllib.request.Request(url, headers={"User-Agent": f"Unfit-Zapret/{APP_VERSION}"})
                with opener.open(req, timeout=timeout) as resp:
                    candidate = resp.read()
                parsed = json.loads(candidate.decode("utf-8", errors="ignore"))
                if _is_valid_ip_db(parsed):
                    raw_bytes = candidate
                    break
            except Exception as e:
                last_err = str(e)
        if raw_bytes is not None:
            break

    if raw_bytes is None:
        tmp_dl = IP_DB_FILE.with_name(IP_DB_FILE.name + ".dl.tmp")
        for url in IP_DB_REMOTE_URLS:
            try:
                tmp_dl.unlink(missing_ok=True)
                res = subprocess.run(
                    [CURL_EXE, "-fL", "--silent", "--show-error", "--max-time", str(int(max(4, timeout))), "-o", str(tmp_dl), url],
                    capture_output=True,
                    creationflags=CREATE_NO_WINDOW if IS_WINDOWS else 0,
                    timeout=int(max(6, timeout + 3)),
                )
                if res.returncode == 0 and tmp_dl.is_file():
                    candidate = tmp_dl.read_bytes()
                    parsed = json.loads(candidate.decode("utf-8", errors="ignore"))
                    if _is_valid_ip_db(parsed):
                        raw_bytes = candidate
                        break
            except Exception as e:
                last_err = str(e)
            finally:
                tmp_dl.unlink(missing_ok=True)

    if raw_bytes is None:
        return False, f"Не удалось загрузить БД IP с GitHub: {last_err or 'нет доступа'}", load_ip_db()

    try:
        parsed_final = json.loads(raw_bytes.decode("utf-8"))
        tmp_write = IP_DB_FILE.with_name(IP_DB_FILE.name + ".tmp")
        tmp_write.write_text(json.dumps(parsed_final, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp_write.replace(IP_DB_FILE)
        db = load_ip_db(force_reload=True)
        return (
            True,
            f"БД IP обновлена с GitHub ({len(db.get('discord_media_ips', []))} Discord, "
            f"{len(db.get('youtube_img_ips', []))} YouTube, {len(db.get('dns_servers', []))} DNS)",
            db,
        )
    except Exception as e:
        return False, f"Ошибка сохранения БД IP: {e}", load_ip_db()


def get_dns_providers() -> list[dict]:
    db = load_ip_db()
    items = [dict(item) for item in (db.get("dns_servers") or []) if isinstance(item, dict) and item.get("id")]
    items.sort(key=lambda x: int(x.get("priority", 100)))
    return items


def get_dns_provider_by_id(provider_id: str) -> Optional[dict]:
    pid = str(provider_id or "").strip()
    for item in get_dns_providers():
        if item.get("id") == pid:
            return item
    return None


def fetch_dns_ai_endpoints(timeout: int = 8) -> dict:
    opener = urllib.request.build_opener(_PinnedGitHubHandler(context=ssl.create_default_context()))
    for url in DNS_AI_MANIFESTS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"Unfit-Zapret/{APP_VERSION}"})
            with opener.open(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="ignore"))
            v4 = _valid_ips(data.get("v4"), 4, limit=2)
            v6 = _valid_ips(data.get("v6"), 6, limit=2)
            retired = [str(x).strip() for x in (data.get("retired") or []) if str(x).strip()]
            if v4:
                return {"v4": v4, "v6": v6, "retired": retired, "source": url}
        except Exception:
            continue
    return {
        "v4": list(DNS_AI_BUILTIN_V4),
        "v6": list(DNS_AI_BUILTIN_V6),
        "retired": list(DNS_AI_RETIRED),
        "source": "builtin",
    }


def _resolve_provider_endpoints(provider: dict, allow_network: bool = True) -> tuple[list[str], list[str], list[str]]:
    v4 = [str(ip).strip() for ip in (provider.get("ipv4") or []) if str(ip).strip()]
    v6 = [str(ip).strip() for ip in (provider.get("ipv6") or []) if str(ip).strip()]
    retired: list[str] = []
    manifests = provider.get("dynamic_manifests") or []
    pid = str(provider.get("id") or "")
    if manifests and allow_network:
        now = time.monotonic()
        cached = _DYN_ENDPOINT_CACHE.get(pid)
        if cached and (now - cached[0]) < 600.0:
            ep = cached[1]
        elif pid == "dns_ai":
            ep = fetch_dns_ai_endpoints(timeout=4)
            _DYN_ENDPOINT_CACHE[pid] = (now, ep)
        else:
            ep = {"v4": v4, "v6": v6, "retired": []}
        if ep.get("v4"):
            v4 = list(ep["v4"])
        if ep.get("v6"):
            v6 = list(ep["v6"])
        retired = list(ep.get("retired") or [])
    return v4, v6, retired


def get_windows_build_number() -> int:
    if not IS_WINDOWS:
        return 0
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as k:
            val, _ = winreg.QueryValueEx(k, "CurrentBuildNumber")
            return int(str(val).strip())
    except Exception:
        return 0


def _load_dns_state_file() -> dict:
    merged = {
        "active_provider": "",
        "active_template": "",
        "active_v4": [],
        "active_v6": [],
        "all_applied_v4": [],
        "all_applied_v6": [],
        "retired": [],
    }
    for path in (DNS_AI_STATE_FILE, DNS_STATE_FILE):
        if path.is_file():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    for k in ("v4", "active_v4", "all_applied_v4"):
                        for ip in data.get(k) or []:
                            s = str(ip).strip()
                            if s and s not in merged["all_applied_v4"]:
                                merged["all_applied_v4"].append(s)
                    for k in ("v6", "active_v6", "all_applied_v6"):
                        for ip in data.get(k) or []:
                            s = str(ip).strip()
                            if s and s not in merged["all_applied_v6"]:
                                merged["all_applied_v6"].append(s)
                    for ip in data.get("retired") or []:
                        s = str(ip).strip()
                        if s and s not in merged["retired"]:
                            merged["retired"].append(s)
                    if path == DNS_STATE_FILE:
                        if data.get("active_provider"):
                            merged["active_provider"] = str(data["active_provider"])
                        if data.get("active_template"):
                            merged["active_template"] = str(data["active_template"])
                        if data.get("active_v4"):
                            merged["active_v4"] = [str(x) for x in data["active_v4"]]
                        if data.get("active_v6"):
                            merged["active_v6"] = [str(x) for x in data["active_v6"]]
            except Exception:
                pass
    return merged


def _save_dns_state_file(
    provider_id: str,
    template: str,
    v4: list[str],
    v6: list[str],
    retired: list[str],
) -> None:
    cur = _load_dns_state_file()
    for ip in v4:
        if ip not in cur["all_applied_v4"]:
            cur["all_applied_v4"].append(ip)
    for ip in v6:
        if ip not in cur["all_applied_v6"]:
            cur["all_applied_v6"].append(ip)
    for ip in retired:
        if ip not in cur["retired"]:
            cur["retired"].append(ip)
    cur["active_provider"] = provider_id
    cur["active_template"] = template
    cur["active_v4"] = list(v4)
    cur["active_v6"] = list(v6)
    try:
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        DNS_STATE_FILE.write_text(json.dumps(cur, ensure_ascii=False, indent=2), encoding="utf-8")
        if provider_id == "dns_ai":
            DNS_AI_STATE_FILE.write_text(
                json.dumps({"v4": v4, "v6": v6, "retired": retired}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
    except OSError:
        pass


def _collect_all_known_dns_ips() -> tuple[list[str], list[str]]:
    all_v4: list[str] = list(DNS_AI_BUILTIN_V4)
    all_v6: list[str] = list(DNS_AI_BUILTIN_V6)
    for prov in get_dns_providers():
        for ip in prov.get("ipv4") or []:
            s = str(ip).strip()
            if s and s not in all_v4:
                all_v4.append(s)
        for ip in prov.get("ipv6") or []:
            s = str(ip).strip()
            if s and s not in all_v6:
                all_v6.append(s)
    st = _load_dns_state_file()
    for ip in st["all_applied_v4"]:
        if ip not in all_v4:
            all_v4.append(ip)
    for ip in st["all_applied_v6"]:
        if ip not in all_v6:
            all_v6.append(ip)
    for raw in st["retired"] + list(DNS_AI_RETIRED):
        s = str(raw).strip()
        if not s:
            continue
        if ":" in s:
            if s not in all_v6:
                all_v6.append(s)
        elif s not in all_v4:
            all_v4.append(s)
    return all_v4, all_v6


def _build_dns_wire_query(domain: str) -> tuple[int, bytes]:
    txid = random.randint(1, 65534)
    header = struct.pack("!HHHHHH", txid, 0x0100, 1, 0, 0, 0)
    labels = bytearray()
    for part in domain.strip(".").split("."):
        b = part.encode("idna")[:63]
        labels.append(len(b))
        labels.extend(b)
    labels.append(0)
    question = bytes(labels) + struct.pack("!HH", 1, 1)
    return txid, header + question


def _skip_dns_name(buf: bytes, offset: int) -> int:
    n = len(buf)
    pos = offset
    jumps = 0
    while pos < n and jumps < 32:
        length = buf[pos]
        if length == 0:
            return pos + 1
        if (length & 0xC0) == 0xC0:
            if pos + 1 >= n:
                return n
            return pos + 2
        pos += 1 + length
        jumps += 1
    return n


def _is_poisoned_public_ipv4(ip_str: str) -> bool:
    try:
        addr = ipaddress.IPv4Address(ip_str)
        return (
            addr.is_unspecified
            or addr.is_loopback
            or addr.is_private
            or addr.is_link_local
            or addr.is_multicast
            or str(addr).startswith("100.64.")
        )
    except ValueError:
        return True


def _parse_dns_wire_a_records(data: bytes, expected_txid: Optional[int] = None) -> tuple[bool, list[str], str]:
    if not data or len(data) < 12:
        return False, [], "Короткий DNS-ответ"
    txid, flags, qdcount, ancount, _, _ = struct.unpack("!HHHHHH", data[:12])
    if expected_txid is not None and txid != expected_txid:
        return False, [], "Несовпадение DNS txid"
    if (flags & 0x8000) == 0:
        return False, [], "Пакет не является DNS-ответом"
    rcode = flags & 0x000F
    if rcode != 0:
        return False, [], f"DNS RCODE={rcode}"
    pos = 12
    for _ in range(qdcount):
        pos = _skip_dns_name(data, pos)
        pos += 4
        if pos > len(data):
            return False, [], "Битый вопрос DNS"
    ips: list[str] = []
    for _ in range(ancount):
        if pos >= len(data):
            break
        pos = _skip_dns_name(data, pos)
        if pos + 10 > len(data):
            break
        rtype, rclass, _, rdlen = struct.unpack("!HHIH", data[pos:pos + 10])
        pos += 10
        if pos + rdlen > len(data):
            break
        rdata = data[pos:pos + rdlen]
        pos += rdlen
        if rtype == 1 and rclass == 1 and rdlen == 4:
            ip_str = socket.inet_ntop(socket.AF_INET, rdata)
            if _is_poisoned_public_ipv4(ip_str):
                return False, [], f"Подмена DNS IP ({ip_str})"
            ips.append(ip_str)
    if not ips:
        return False, [], "Пустой DNS A-ответ"
    return True, ips, ""


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    def __init__(self, host: str, connect_ip: str, port: int = 443, timeout: float = 3.0, context: Optional[ssl.SSLContext] = None):
        self._connect_ip = connect_ip
        super().__init__(host, port=port, timeout=timeout, context=context)

    def connect(self):
        sock = socket.create_connection((self._connect_ip, self.port), self.timeout, self.source_address)
        self.sock = self._context.wrap_socket(sock, server_hostname=self.host)


def _probe_h2_alpn_fallback(ip: str, doh_host: str, timeout: float) -> tuple[bool, int, str]:
    ctx = ssl.create_default_context()
    ctx.set_alpn_protocols(["h2", "http/1.1"])
    t0 = time.monotonic()
    try:
        with socket.create_connection((ip, 443), timeout=timeout) as raw:
            raw.settimeout(timeout)
            with ctx.wrap_socket(raw, server_hostname=doh_host) as ss:
                proto = ss.selected_alpn_protocol()
                ms = int((time.monotonic() - t0) * 1000)
                if proto == "h2":
                    return True, ms, ""
                return False, 0, f"ALPN={proto or 'none'}"
    except Exception as e:
        return False, 0, str(e)


def _probe_single_doh_ip(ip: str, doh_template: str, doh_host: str, wire_q: bytes, txid: int, timeout: float) -> tuple[bool, int, list[str], str, bool]:
    started = time.monotonic()
    after_scheme = doh_template.split("://", 1)[1] if "://" in doh_template else doh_template
    path = "/" + after_scheme.split("/", 1)[1] if "/" in after_scheme else "/dns-query"
    ctx = ssl.create_default_context()
    http_status = 0
    err_msg = ""
    retry_h2 = False
    try:
        conn = _PinnedHTTPSConnection(doh_host, ip, port=443, timeout=timeout, context=ctx)
        conn.request(
            "POST",
            path,
            body=wire_q,
            headers={
                "Host": doh_host,
                "Content-Type": "application/dns-message",
                "Accept": "application/dns-message",
                "Connection": "close",
            },
        )
        resp = conn.getresponse()
        http_status = resp.status
        body = resp.read(2048)
        conn.close()
        if http_status == 200:
            ok, ans, err = _parse_dns_wire_a_records(body, expected_txid=txid)
            return ok, int((time.monotonic() - started) * 1000), ans, err, ok
    except (http.client.RemoteDisconnected, http.client.BadStatusLine) as e:
        err_msg = str(e)
        retry_h2 = True
    except Exception as e:
        err_msg = str(e)
        if http_status == 0:
            return False, 0, [], err_msg, False

    # Повтор через curl --http2 или ALPN h2-зонд для HTTP/2-only DoH серверов
    if retry_h2 or http_status in (400, 405, 415, 426, 505):
        try:
            started_c = time.monotonic()
            res = subprocess.run(
                [
                    CURL_EXE, "-4", "--http2", "--noproxy", "*",
                    "--resolve", f"{doh_host}:443:{ip}",
                    "-s", "--max-time", str(max(2, int(round(timeout)))),
                    "-H", "accept: application/dns-message",
                    "-H", "content-type: application/dns-message",
                    "--data-binary", "@-",
                    doh_template,
                ],
                input=wire_q,
                capture_output=True,
                creationflags=CREATE_NO_WINDOW if IS_WINDOWS else 0,
                timeout=max(3.0, timeout + 1.5),
            )
            if res.returncode == 0 and res.stdout:
                ok, ans, err = _parse_dns_wire_a_records(res.stdout, expected_txid=txid)
                return ok, int((time.monotonic() - started_c) * 1000), ans, err, ok
        except Exception:
            pass
        if retry_h2 or http_status in (400, 426, 505):
            ok_h2, ms_h2, err_h2 = _probe_h2_alpn_fallback(ip, doh_host, timeout=min(timeout, 2.5))
            if ok_h2:
                return True, max(ms_h2, int((time.monotonic() - started) * 1000)), [], "", False
            return False, 0, [], err_h2 or err_msg or f"HTTP {http_status}", False
    return False, 0, [], err_msg or f"HTTP {http_status}", False


def _probe_dot_handshake(ip: str, dot_host: str, timeout: float) -> bool:
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((ip, 853), timeout=timeout) as sock:
            sock.settimeout(timeout)
            with ctx.wrap_socket(sock, server_hostname=dot_host):
                return True
    except OSError:
        return False


def _probe_udp_dns_ip(ip: str, wire_q: bytes, txid: int, timeout: float = 2.5) -> tuple[bool, int, list[str], str]:
    t0 = time.monotonic()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.settimeout(timeout)
        sock.sendto(wire_q, (ip, 53))
        resp, _ = sock.recvfrom(2048)
        ok, ans, err = _parse_dns_wire_a_records(resp, expected_txid=txid)
        return ok, int((time.monotonic() - t0) * 1000), ans, err
    except Exception as e:
        return False, 0, [], str(e)
    finally:
        try:
            sock.close()
        except Exception:
            pass


def probe_dns_provider(provider: dict, test_domain: str = "discord.com", timeout: float = 3.0) -> dict:
    pid = str(provider.get("id") or "")
    name = str(provider.get("name") or pid)
    doh_template = str(provider.get("doh_template") or "")
    doh_host = str(provider.get("doh_host") or "")
    dot_host = str(provider.get("dot_host") or doh_host)
    priority = int(provider.get("priority", 100))

    v4, _, _ = _resolve_provider_endpoints(provider, allow_network=True)
    if not v4 and doh_host:
        try:
            v4 = [info[4][0] for info in socket.getaddrinfo(doh_host, 443, socket.AF_INET, socket.SOCK_STREAM)[:2]]
        except OSError:
            v4 = []

    txid, wire_q = _build_dns_wire_query(test_domain)
    working_v4: list[str] = []
    best_ms = 99999
    best_answers: list[str] = []
    best_wire = False
    last_err = "Нет IPv4 адресов"

    for ip in v4[:3]:
        ok, ms, ans, err, wire_ok = _probe_single_doh_ip(ip, doh_template, doh_host, wire_q, txid, timeout)
        if ok:
            working_v4.append(ip)
            if (wire_ok and not best_wire) or (wire_ok == best_wire and ms < best_ms):
                best_ms = ms
                best_answers = ans
                best_wire = wire_ok
        elif err:
            last_err = err

    doh_ok = len(working_v4) > 0
    dot_ok = doh_ok
    if IS_LINUX and working_v4:
        dot_ok = any(_probe_dot_handshake(ip, dot_host, timeout=min(timeout, 2.0)) for ip in working_v4[:2])

    ok_overall = doh_ok if IS_WINDOWS else (doh_ok and dot_ok)
    if doh_ok and not dot_ok:
        last_err = "DoT порт 853 недоступен"
    return {
        "id": pid,
        "name": name,
        "priority": priority,
        "ok": ok_overall,
        "wire_ok": best_wire,
        "doh_ok": doh_ok,
        "dot_ok": dot_ok,
        "latency_ms": best_ms if ok_overall else 0,
        "working_v4": working_v4 if working_v4 else v4[:2],
        "answers": best_answers,
        "error": "" if ok_overall else last_err,
        "provider": provider,
    }


def benchmark_all_dns_providers(timeout: float = 3.0, test_domain: str = "discord.com") -> list[dict]:
    providers = get_dns_providers()
    if not providers:
        return []
    results: list[dict] = []
    with ThreadPoolExecutor(max_workers=min(8, len(providers))) as pool:
        futs = [pool.submit(probe_dns_provider, p, test_domain, timeout) for p in providers]
        for fut in as_completed(futs):
            try:
                results.append(fut.result())
            except Exception:
                pass
    results.sort(
        key=lambda r: (
            0 if r["ok"] else 1,
            0 if r.get("wire_ok", True) else 1,
            (r["latency_ms"] + r["priority"] * 0.4) if r["ok"] else 999999,
        )
    )
    return results


def _ps_array_literal(items: list[str]) -> str:
    if not items:
        return "@()"
    return "@(" + ", ".join(_ps_quote(x) for x in items) + ")"


def _build_win11_enable_ps(template: str, v4: list[str], v6: list[str]) -> str:
    return (
        f"$Template = {_ps_quote(template)}\n"
        f"$V4 = {_ps_array_literal(v4)}\n"
        f"$V6 = {_ps_array_literal(v6)}\n"
        "$DohKey = 'HKLM:\\SYSTEM\\CurrentControlSet\\Services\\Dnscache\\InterfaceSpecificParameters'\n"
        "$SkipName = 'Hyper-V|VMware|VirtualBox|WSL|vEthernet|TAP|WireGuard|Wintun|Tailscale|ZeroTier|Amnezia|OpenVPN|Loopback|Virtual'\n"
        "$adapters = @(Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and -not $_.Virtual -and $_.Name -notmatch $SkipName -and $_.InterfaceDescription -notmatch $SkipName })\n"
        "if ($adapters.Count -eq 0) { throw 'Не найдено активных физических сетевых адаптеров' }\n"
        "foreach ($ip in $V4 + $V6) {\n"
        "    if (Get-DnsClientDohServerAddress -ServerAddress $ip -ErrorAction SilentlyContinue) {\n"
        "        Set-DnsClientDohServerAddress -ServerAddress $ip -DohTemplate $Template -AllowFallbackToUdp $false -AutoUpgrade $true | Out-Null\n"
        "    } else {\n"
        "        Add-DnsClientDohServerAddress -ServerAddress $ip -DohTemplate $Template -AllowFallbackToUdp $false -AutoUpgrade $true | Out-Null\n"
        "    }\n"
        "}\n"
        "$names = @()\n"
        "foreach ($a in $adapters) {\n"
        "    $hasV6 = $false\n"
        "    $b = Get-NetAdapterBinding -Name $a.Name -ComponentID ms_tcpip6 -ErrorAction SilentlyContinue\n"
        "    if ($b -and $b.Enabled) { $hasV6 = $true }\n"
        "    Set-DnsClientServerAddress -InterfaceIndex $a.ifIndex -ResetServerAddresses\n"
        "    $servers = if ($hasV6 -and $V6.Count -gt 0) { @($V4 + $V6) } else { @($V4) }\n"
        "    Set-DnsClientServerAddress -InterfaceIndex $a.ifIndex -ServerAddresses $servers\n"
        "    $sets = @(@{ Fam = 'Doh'; Ips = $V4 }, @{ Fam = 'Doh6'; Ips = $(if ($hasV6) { $V6 } else { @() }) })\n"
        "    foreach ($s in $sets) {\n"
        "        $k = Join-Path $DohKey (\"{0}\\DohInterfaceSettings\\{1}\" -f $a.InterfaceGuid, $s.Fam)\n"
        "        if (Test-Path $k) {\n"
        "            Get-ChildItem $k | Where-Object { $s.Ips -notcontains $_.PSChildName } | Remove-Item -Recurse -Force\n"
        "        }\n"
        "        foreach ($ip in $s.Ips) {\n"
        "            $ik = Join-Path $k $ip\n"
        "            if (-not (Test-Path $ik)) { New-Item -Path $ik -Force | Out-Null }\n"
        "            New-ItemProperty -Path $ik -Name 'DohFlags' -PropertyType QWord -Value 1 -Force | Out-Null\n"
        "        }\n"
        "    }\n"
        "    Set-DnsClientServerAddress -InterfaceIndex $a.ifIndex -ServerAddresses $servers\n"
        "    $names += $a.Name\n"
        "}\n"
        "Clear-DnsClientCache\n"
        "Write-Output ($names -join ', ')\n"
    )


def _build_win11_disable_ps(ours: list[str]) -> str:
    return (
        f"$Ours = {_ps_array_literal(ours)}\n"
        "$DohKey = 'HKLM:\\SYSTEM\\CurrentControlSet\\Services\\Dnscache\\InterfaceSpecificParameters'\n"
        "$SkipName = 'Hyper-V|VMware|VirtualBox|WSL|vEthernet|TAP|WireGuard|Wintun|Tailscale|ZeroTier|Amnezia|OpenVPN|Loopback|Virtual'\n"
        "$adapters = @(Get-NetAdapter | Where-Object { -not $_.Virtual -and $_.Name -notmatch $SkipName -and $_.InterfaceDescription -notmatch $SkipName })\n"
        "$names = @()\n"
        "foreach ($a in $adapters) {\n"
        "    $touched = $false\n"
        "    $curDns = @((Get-DnsClientServerAddress -InterfaceIndex $a.ifIndex -ErrorAction SilentlyContinue | Select-Object -ExpandProperty ServerAddresses))\n"
        "    $hasOurs = $false\n"
        "    foreach ($d in $curDns) { if ($Ours -contains $d) { $hasOurs = $true; break } }\n"
        "    if ($a.Status -eq 'Up' -or $hasOurs) {\n"
        "        Set-DnsClientServerAddress -InterfaceIndex $a.ifIndex -ResetServerAddresses\n"
        "        $touched = $true\n"
        "    }\n"
        "    foreach ($fam in 'Doh', 'Doh6') {\n"
        "        $k = Join-Path $DohKey (\"{0}\\DohInterfaceSettings\\{1}\" -f $a.InterfaceGuid, $fam)\n"
        "        foreach ($ip in $Ours) {\n"
        "            $ik = Join-Path $k $ip\n"
        "            if (Test-Path $ik) {\n"
        "                Remove-Item $ik -Recurse -Force\n"
        "                $touched = $true\n"
        "            }\n"
        "        }\n"
        "    }\n"
        "    if ($touched) { $names += $a.Name }\n"
        "}\n"
        "foreach ($ip in $Ours) {\n"
        "    if (Get-DnsClientDohServerAddress -ServerAddress $ip -ErrorAction SilentlyContinue) {\n"
        "        Remove-DnsClientDohServerAddress -ServerAddress $ip -ErrorAction SilentlyContinue\n"
        "    }\n"
        "}\n"
        "Clear-DnsClientCache\n"
        "Write-Output ($names -join ', ')\n"
    )


def _build_win10_enable_ps(v4: list[str], v6: list[str]) -> str:
    return (
        f"$V4 = {_ps_array_literal(v4)}\n"
        f"$V6 = {_ps_array_literal(v6)}\n"
        "$SkipName = 'Hyper-V|VMware|VirtualBox|WSL|vEthernet|TAP|WireGuard|Wintun|Tailscale|ZeroTier|Amnezia|OpenVPN|Loopback|Virtual'\n"
        "$adapters = @(Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and -not $_.Virtual -and $_.Name -notmatch $SkipName -and $_.InterfaceDescription -notmatch $SkipName })\n"
        "if ($adapters.Count -eq 0) { throw 'Не найдено активных физических сетевых адаптеров' }\n"
        "$names = @()\n"
        "foreach ($a in $adapters) {\n"
        "    $hasV6 = $false\n"
        "    $b = Get-NetAdapterBinding -Name $a.Name -ComponentID ms_tcpip6 -ErrorAction SilentlyContinue\n"
        "    if ($b -and $b.Enabled) { $hasV6 = $true }\n"
        "    Set-DnsClientServerAddress -InterfaceIndex $a.ifIndex -ResetServerAddresses\n"
        "    $servers = if ($hasV6 -and $V6.Count -gt 0) { @($V4 + $V6) } else { @($V4) }\n"
        "    Set-DnsClientServerAddress -InterfaceIndex $a.ifIndex -ServerAddresses $servers\n"
        "    $names += $a.Name\n"
        "}\n"
        "Clear-DnsClientCache\n"
        "Write-Output ($names -join ', ')\n"
    )


def _build_win10_disable_ps(ours: list[str]) -> str:
    return (
        f"$Ours = {_ps_array_literal(ours)}\n"
        "$SkipName = 'Hyper-V|VMware|VirtualBox|WSL|vEthernet|TAP|WireGuard|Wintun|Tailscale|ZeroTier|Amnezia|OpenVPN|Loopback|Virtual'\n"
        "$adapters = @(Get-NetAdapter | Where-Object { -not $_.Virtual -and $_.Name -notmatch $SkipName -and $_.InterfaceDescription -notmatch $SkipName })\n"
        "$names = @()\n"
        "foreach ($a in $adapters) {\n"
        "    $curDns = @((Get-DnsClientServerAddress -InterfaceIndex $a.ifIndex -ErrorAction SilentlyContinue | Select-Object -ExpandProperty ServerAddresses))\n"
        "    $hasOurs = $false\n"
        "    foreach ($d in $curDns) { if ($Ours -contains $d) { $hasOurs = $true; break } }\n"
        "    if ($a.Status -eq 'Up' -or $hasOurs) {\n"
        "        Set-DnsClientServerAddress -InterfaceIndex $a.ifIndex -ResetServerAddresses\n"
        "        $names += $a.Name\n"
        "    }\n"
        "}\n"
        "Clear-DnsClientCache\n"
        "Write-Output ($names -join ', ')\n"
    )


def _download_dns_ai_exe(dst: Path) -> tuple[bool, str]:
    opener = urllib.request.build_opener(_PinnedGitHubHandler(context=ssl.create_default_context()))
    try:
        req = urllib.request.Request(DNS_AI_WIN_EXE_URL, headers={"User-Agent": f"Unfit-Zapret/{APP_VERSION}"})
        with opener.open(req, timeout=60) as resp:
            data = resp.read()
        if len(data) < 200_000 or not data.startswith(b"MZ"):
            return False, "Скачанный DNS-AI.exe повреждён"
        dst.write_bytes(data)
        return True, ""
    except Exception as e:
        res = subprocess.run(
            [CURL_EXE, "-fL", "--silent", "--show-error", "--max-time", "60", "-o", str(dst), DNS_AI_WIN_EXE_URL],
            capture_output=True,
            creationflags=CREATE_NO_WINDOW if IS_WINDOWS else 0,
            timeout=65,
        )
        if res.returncode == 0 and dst.exists() and dst.stat().st_size >= 200_000:
            return True, ""
        return False, str(e)


def _detect_provider_for_ips(ips: list[str], state: dict) -> Optional[dict]:
    ip_set = set(ips)
    preferred = state.get("active_provider") or ""
    providers = get_dns_providers()
    if preferred:
        p_pref = get_dns_provider_by_id(preferred)
        pref_ips = set(p_pref.get("ipv4") or []) if p_pref else set()
        if state.get("active_v4"):
            pref_ips |= set(state["active_v4"])
        if p_pref and (pref_ips & ip_set):
            return p_pref
    for p in providers:
        if set(p.get("ipv4") or []) & ip_set:
            return p
    return None


DNS_OP_LOCK = threading.Lock()
_DNS_STATE_LOCK = threading.Lock()
_dns_generation = 0
DNS_FAILOVER_THRESHOLD = 3
DNS_FAILOVER_COOLDOWN_SEC = 300.0
DNS_PROVIDER_QUARANTINE_SEC = 900.0
_dns_watchdog_state = {
    "consec_failures": 0,
    "last_switch_ts": 0.0,
    "quarantine_until": {},
    "last_check_ts": 0.0,
    "last_status": "idle",
    "last_latency_ms": 0,
    "last_event": "",
}


def get_dns_watchdog_snapshot() -> dict:
    with _DNS_STATE_LOCK:
        return {
            "consec_failures": _dns_watchdog_state["consec_failures"],
            "last_switch_ts": _dns_watchdog_state["last_switch_ts"],
            "last_check_ts": _dns_watchdog_state["last_check_ts"],
            "last_status": _dns_watchdog_state["last_status"],
            "last_latency_ms": _dns_watchdog_state["last_latency_ms"],
            "last_event": _dns_watchdog_state["last_event"],
            "quarantined": [k for k, v in _dns_watchdog_state["quarantine_until"].items() if v > time.monotonic()],
        }


def cancel_dns_watchdog() -> None:
    global _dns_generation
    with DNS_OP_LOCK:
        _dns_generation += 1
    with _DNS_STATE_LOCK:
        _dns_watchdog_state["consec_failures"] = 0
        _dns_watchdog_state["last_status"] = "idle"
        _dns_watchdog_state["last_event"] = ""


def get_dns_status() -> dict:
    cfg = load_config()
    state = _load_dns_state_file()
    watchdog = get_dns_watchdog_snapshot()
    if IS_WINDOWS:
        build = get_windows_build_number()
        all_v4, _ = _collect_all_known_dns_ips()
        known_v4 = set(all_v4)
        matched_v4: list[str] = []
        if build >= 22000:
            base_key = r"SYSTEM\CurrentControlSet\Services\Dnscache\InterfaceSpecificParameters"
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base_key) as root_k:
                    cnt = winreg.QueryInfoKey(root_k)[0]
                    for i in range(cnt):
                        guid = winreg.EnumKey(root_k, i)
                        ns_tokens: list[str] = []
                        try:
                            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, rf"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\Interfaces\{guid}") as ik:
                                ns_val, _ = winreg.QueryValueEx(ik, "NameServer")
                                ns_tokens = [p.strip() for p in re.split(r"[\s,;]+", str(ns_val)) if p.strip()]
                        except OSError:
                            pass
                        for ip in ns_tokens:
                            if ip not in known_v4:
                                continue
                            try:
                                with winreg.OpenKey(root_k, rf"{guid}\DohInterfaceSettings\Doh\{ip}") as dk:
                                    flags, _ = winreg.QueryValueEx(dk, "DohFlags")
                                    if int(flags) & 1:
                                        matched_v4.append(ip)
                            except OSError:
                                continue
                        if matched_v4:
                            break
            except OSError:
                pass
            prov = _detect_provider_for_ips(matched_v4, state) if matched_v4 else None
            pid = prov["id"] if prov else (state.get("active_provider") if matched_v4 else "")
            pname = prov["name"] if prov else ("Сторонний/Custom DoH" if matched_v4 else "")
            tpl = (prov.get("doh_template") if prov else state.get("active_template")) or ""
            return {
                "enabled": bool(matched_v4),
                "provider_id": pid,
                "provider_name": pname,
                "mode": "Win11 DoH",
                "template": tpl,
                "build": build,
                "auto_failover": bool(cfg.get("dns_auto_failover", False)),
                "dns_mode": cfg.get("dns_mode", "auto"),
                "watchdog": watchdog,
            }

        # Windows 10: сначала проверяем IP на активном/любом интерфейсе, затем службу DNS-AI
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\Interfaces") as if_root:
                for i in range(winreg.QueryInfoKey(if_root)[0]):
                    guid = winreg.EnumKey(if_root, i)
                    try:
                        with winreg.OpenKey(if_root, guid) as ik:
                            ns_val, _ = winreg.QueryValueEx(ik, "NameServer")
                            toks = [p.strip() for p in re.split(r"[\s,;]+", str(ns_val)) if p.strip()]
                            hits = [t for t in toks if t in known_v4]
                            if hits:
                                matched_v4 = hits
                                break
                    except OSError:
                        continue
        except OSError:
            pass
        if matched_v4:
            prov = _detect_provider_for_ips(matched_v4, state)
            return {
                "enabled": True,
                "provider_id": prov["id"] if prov else cfg.get("dns_active_provider", ""),
                "provider_name": prov["name"] if prov else "DNS",
                "mode": "Win10 DNS",
                "template": (prov.get("doh_template") if prov else "") or "",
                "build": build,
                "auto_failover": bool(cfg.get("dns_auto_failover", False)),
                "dns_mode": cfg.get("dns_mode", "auto"),
                "watchdog": watchdog,
            }
        exe_pf = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "DNS-AI" / "DNS-AI.exe"
        svc_exists = False
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\DNS-AI"):
                svc_exists = True
        except OSError:
            pass
        if svc_exists and exe_pf.exists():
            return {
                "enabled": True,
                "provider_id": "dns_ai",
                "provider_name": "DNS-AI",
                "mode": "DNS-AI Client",
                "template": DNS_AI_TEMPLATE,
                "build": build,
                "auto_failover": bool(cfg.get("dns_auto_failover", False)),
                "dns_mode": cfg.get("dns_mode", "auto"),
                "watchdog": watchdog,
            }
        return {
            "enabled": False,
            "provider_id": "",
            "provider_name": "",
            "mode": "Win10 DNS",
            "template": "",
            "build": build,
            "auto_failover": bool(cfg.get("dns_auto_failover", False)),
            "dns_mode": cfg.get("dns_mode", "auto"),
            "watchdog": watchdog,
        }

    for dropin in (Path("/etc/systemd/resolved.conf.d/unfit-dns.conf"), Path("/etc/systemd/resolved.conf.d/dns-ai.conf")):
        if dropin.is_file():
            txt = dropin.read_text(encoding="utf-8", errors="ignore")
            m_pid = re.search(r"#\s*Unfit-DNS:\s*(\S+)", txt)
            pid = m_pid.group(1) if m_pid else ("dns_ai" if dropin.name == "dns-ai.conf" else "")
            prov = get_dns_provider_by_id(pid) if pid else None
            return {
                "enabled": True,
                "provider_id": pid,
                "provider_name": prov["name"] if prov else "systemd-resolved",
                "mode": "DoT (resolved)",
                "template": (prov.get("dot_host") if prov else DNS_AI_TLS_HOST) or "",
                "build": 0,
                "auto_failover": bool(cfg.get("dns_auto_failover", False)),
                "dns_mode": cfg.get("dns_mode", "auto"),
                "watchdog": watchdog,
            }
    return {
        "enabled": False,
        "provider_id": "",
        "provider_name": "",
        "mode": "DoT",
        "template": "",
        "build": 0,
        "auto_failover": bool(cfg.get("dns_auto_failover", False)),
        "dns_mode": cfg.get("dns_mode", "auto"),
        "watchdog": watchdog,
    }


def _apply_os_dns(provider: dict, v4: list[str], v6: list[str]) -> tuple[bool, str]:
    pid = str(provider.get("id") or "")
    pname = str(provider.get("name") or pid)
    doh_template = str(provider.get("doh_template") or "")
    dot_host = str(provider.get("dot_host") or provider.get("doh_host") or "")

    if IS_WINDOWS:
        if not is_admin():
            return False, "Нужны права Администратора для настройки DNS"
        build = get_windows_build_number()
        if build >= 22000:
            rc, out, err = _run_powershell(_build_win11_enable_ps(doh_template, v4, v6), timeout=30)
            if rc == 0:
                return True, f"DNS «{pname}» (Win11 DoH) включён для: {out or 'активных адаптеров'}"
            return False, f"Ошибка настройки Win11 DoH ({pname}): {err or out or rc}"

        if pid == "dns_ai":
            exe_pf = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "DNS-AI" / "DNS-AI.exe"
            exe_tmp = WORK_DIR / "DNS-AI-installer.exe"
            runner = exe_pf if exe_pf.is_file() else exe_tmp
            if not runner.is_file():
                ok_dl, err_dl = _download_dns_ai_exe(exe_tmp)
                if not ok_dl:
                    return False, f"Не удалось скачать DNS-AI.exe: {err_dl}"
                runner = exe_tmp
            try:
                res = subprocess.run(
                    [str(runner), "setup"],
                    capture_output=True,
                    creationflags=CREATE_NO_WINDOW,
                    stdin=subprocess.DEVNULL,
                    timeout=45,
                )
                if res.returncode == 0:
                    return True, "Клиент DNS-AI (Win10 DoH) установлен и запущен"
                msg = (res.stderr or res.stdout or b"").decode("utf-8", errors="ignore").strip()
                return False, f"DNS-AI setup завершился с кодом {res.returncode}: {msg}"
            except Exception as e:
                return False, f"Ошибка запуска DNS-AI.exe: {e}"

        else:
            exe_pf = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "DNS-AI" / "DNS-AI.exe"
            exe_tmp = WORK_DIR / "DNS-AI-installer.exe"
            runner = exe_pf if exe_pf.is_file() else exe_tmp
            if runner.is_file():
                try:
                    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\DNS-AI"):
                        subprocess.run([str(runner), "remove"], capture_output=True, creationflags=CREATE_NO_WINDOW, stdin=subprocess.DEVNULL, timeout=30)
                except OSError:
                    pass

        rc, out, err = _run_powershell(_build_win10_enable_ps(v4, v6), timeout=30)
        if rc == 0:
            return True, f"DNS «{pname}» (Win10 IP) включён для: {out or 'активных адаптеров'}"
        return False, f"Ошибка настройки Win10 DNS ({pname}): {err or out or rc}"

    if not is_admin():
        return False, "Требуются права root для настройки systemd-resolved"
    state_dir = Path("/etc/dns-ai")
    dropin = Path("/etc/systemd/resolved.conf.d/unfit-dns.conf")
    legacy_dropin = Path("/etc/systemd/resolved.conf.d/dns-ai.conf")
    resolv = Path("/etc/resolv.conf")
    try:
        state_dir.mkdir(parents=True, exist_ok=True)
        dropin.parent.mkdir(parents=True, exist_ok=True)
        legacy_dropin.unlink(missing_ok=True)
        has_v6 = False
        ip_bin = shutil.which("ip")
        if ip_bin:
            r6 = subprocess.run([ip_bin, "-6", "addr", "show", "scope", "global"], capture_output=True, text=True, timeout=3)
            has_v6 = bool(r6.stdout.strip())
        srv_ips = list(v4) + (list(v6) if has_v6 else [])
        srv_str = " ".join(f"{ip}#{dot_host}" for ip in srv_ips)
        dropin.write_text(f"# Unfit-DNS: {pid}\n[Resolve]\nDNS={srv_str}\nDNSOverTLS=yes\nDomains=~.\nFallbackDNS=\n", encoding="utf-8")

        if shutil.which("nmcli"):
            nm_res = subprocess.run(["nmcli", "-t", "-f", "UUID,TYPE,DEVICE", "connection", "show", "--active"], capture_output=True, text=True, timeout=5)
            saved_uuids = state_dir / "nm-connections"
            existing = set(saved_uuids.read_text(encoding="utf-8").splitlines()) if saved_uuids.exists() else set()
            for row in nm_res.stdout.splitlines():
                parts = row.split(":", 2)
                if len(parts) < 3:
                    continue
                uuid, ctype, dev = parts
                if any(bad in ctype for bad in ("loopback", "bridge", "tun", "wireguard", "vpn", "docker", "dummy")) or not ctype:
                    continue
                subprocess.run(["nmcli", "connection", "modify", uuid, "ipv4.ignore-auto-dns", "yes", "ipv6.ignore-auto-dns", "yes"], capture_output=True, timeout=5)
                if dev:
                    subprocess.run(["nmcli", "device", "reapply", dev], capture_output=True, timeout=5)
                existing.add(uuid)
            if existing:
                saved_uuids.write_text("\n".join(sorted(existing)) + "\n", encoding="utf-8")

        subprocess.run(["systemctl", "enable", "systemd-resolved"], capture_output=True, timeout=10)
        res_rs = subprocess.run(["systemctl", "restart", "systemd-resolved"], capture_output=True, text=True, timeout=15)
        if res_rs.returncode != 0:
            dropin.unlink(missing_ok=True)
            err_rs = (res_rs.stderr or res_rs.stdout or "").strip()
            return False, f"systemd-resolved не запущен: {err_rs or res_rs.returncode}"
        if not (resolv.is_symlink() and "systemd/resolve" in str(os.readlink(resolv))):
            if resolv.is_symlink() and not (state_dir / "resolv.conf.link").exists():
                (state_dir / "resolv.conf.link").write_text(os.readlink(resolv), encoding="utf-8")
            elif resolv.is_file() and not (state_dir / "resolv.conf.bak").exists():
                shutil.copy2(resolv, state_dir / "resolv.conf.bak")
            resolv.unlink(missing_ok=True)
            os.symlink("/run/systemd/resolve/stub-resolv.conf", resolv)
        return True, f"DNS «{pname}» (systemd-resolved DoT) включён"
    except Exception as e:
        return False, f"Ошибка настройки DNS на Linux: {e}"


def enable_dns(
    provider_id: str = "auto",
    auto_probe: bool = True,
    *,
    _from_watchdog: bool = False,
    _expected_gen: Optional[int] = None,
    _preserve_auto_mode: bool = False,
) -> tuple[bool, str, dict]:
    global _dns_generation
    ensure_files_exist()
    req_mode = str(provider_id or "auto").strip()
    now = time.monotonic()

    chosen_probe: Optional[dict] = None
    chosen_provider: Optional[dict] = None

    if req_mode == "auto":
        bench = benchmark_all_dns_providers(timeout=3.0)
        working = [r for r in bench if r["ok"]]
        if not working:
            return False, "Не удалось найти ни одного рабочего DNS-сервера. Проверьте интернет или обход DPI.", get_dns_status()
        with _DNS_STATE_LOCK:
            non_q = [r for r in working if _dns_watchdog_state["quarantine_until"].get(r["id"], 0.0) <= now]
        chosen_probe = non_q[0] if non_q else working[0]
        chosen_provider = chosen_probe["provider"]
    else:
        chosen_provider = get_dns_provider_by_id(req_mode)
        if chosen_provider is None:
            return False, f"Неизвестный DNS-профиль: {req_mode}", get_dns_status()
        if auto_probe:
            chosen_probe = probe_dns_provider(chosen_provider, timeout=3.0)
            if not chosen_probe["ok"]:
                return (
                    False,
                    f"DNS «{chosen_provider['name']}» сейчас недоступен ({chosen_probe['error']}) — системный DNS не изменён.",
                    get_dns_status(),
                )

    v4, v6, retired = _resolve_provider_endpoints(chosen_provider, allow_network=True)
    if chosen_probe and chosen_probe.get("working_v4"):
        v4 = list(chosen_probe["working_v4"][:2])
    if not v4:
        return False, f"У DNS «{chosen_provider['name']}» нет доступных IPv4 адресов", get_dns_status()

    with DNS_OP_LOCK:
        if _expected_gen is not None:
            cur_cfg_chk = load_config()
            if _expected_gen != _dns_generation or not cur_cfg_chk.get("dns_enabled") or not cur_cfg_chk.get("dns_auto_failover", False):
                return False, "aborted_stale", get_dns_status()
        if not _from_watchdog:
            _dns_generation += 1
        ok_apply, apply_msg = _apply_os_dns(chosen_provider, v4, v6)
        if not ok_apply:
            return False, apply_msg, get_dns_status()
        _save_dns_state_file(
            chosen_provider["id"],
            str(chosen_provider.get("doh_template") or ""),
            v4,
            v6,
            retired,
        )
        upd = {"dns_enabled": True, "dns_active_provider": chosen_provider["id"]}
        if not _from_watchdog and not _preserve_auto_mode:
            upd["dns_mode"] = req_mode
        update_config(upd)
        with _DNS_STATE_LOCK:
            _dns_watchdog_state["consec_failures"] = 0
            _dns_watchdog_state["last_check_ts"] = time.monotonic()
            _dns_watchdog_state["last_status"] = "ok"
            if not _from_watchdog:
                _dns_watchdog_state["last_event"] = ""
            if chosen_probe and chosen_probe.get("latency_ms"):
                _dns_watchdog_state["last_latency_ms"] = int(chosen_probe["latency_ms"])

    lat_note = f" ({chosen_probe['latency_ms']} мс)" if chosen_probe and chosen_probe.get("latency_ms") else ""
    return True, f"{apply_msg}{lat_note}", get_dns_status()


def disable_dns() -> tuple[bool, str]:
    global _dns_generation
    ours_v4, ours_v6 = _collect_all_known_dns_ips()
    ours = list(dict.fromkeys(ours_v4 + ours_v6))

    with DNS_OP_LOCK:
        _dns_generation += 1
        if IS_WINDOWS:
            if not is_admin():
                return False, "Нужны права Администратора для отключения DNS"
            build = get_windows_build_number()
            if build >= 22000:
                rc, out, err = _run_powershell(_build_win11_disable_ps(ours), timeout=30)
                if rc != 0:
                    return False, f"Ошибка отключения DNS: {err or out or rc}"
                msg = f"Системный DNS возвращён на DHCP ({out or 'сброшен'})"
            else:
                exe_pf = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "DNS-AI" / "DNS-AI.exe"
                exe_tmp = WORK_DIR / "DNS-AI-installer.exe"
                runner = exe_pf if exe_pf.is_file() else exe_tmp
                if runner.is_file():
                    try:
                        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\DNS-AI"):
                            subprocess.run([str(runner), "remove"], capture_output=True, creationflags=CREATE_NO_WINDOW, stdin=subprocess.DEVNULL, timeout=30)
                    except OSError:
                        pass
                rc, out, err = _run_powershell(_build_win10_disable_ps(ours), timeout=30)
                if rc != 0:
                    return False, f"Ошибка отключения Win10 DNS: {err or out or rc}"
                msg = f"Системный DNS возвращён на DHCP ({out or 'сброшен'})"
        else:
            if not is_admin():
                return False, "Требуются права root"
            state_dir = Path("/etc/dns-ai")
            resolv = Path("/etc/resolv.conf")
            try:
                Path("/etc/systemd/resolved.conf.d/unfit-dns.conf").unlink(missing_ok=True)
                Path("/etc/systemd/resolved.conf.d/dns-ai.conf").unlink(missing_ok=True)
                subprocess.run(["systemctl", "restart", "systemd-resolved"], capture_output=True, timeout=15)
                nm_file = state_dir / "nm-connections"
                if nm_file.exists() and shutil.which("nmcli"):
                    for uuid in nm_file.read_text(encoding="utf-8").splitlines():
                        uuid = uuid.strip()
                        if uuid:
                            subprocess.run(["nmcli", "connection", "modify", uuid, "ipv4.ignore-auto-dns", "no", "ipv6.ignore-auto-dns", "no"], capture_output=True, timeout=5)
                if (state_dir / "resolv.conf.link").exists():
                    resolv.unlink(missing_ok=True)
                    os.symlink((state_dir / "resolv.conf.link").read_text(encoding="utf-8").strip(), resolv)
                elif (state_dir / "resolv.conf.bak").exists():
                    resolv.unlink(missing_ok=True)
                    shutil.copy2(state_dir / "resolv.conf.bak", resolv)
                shutil.rmtree(state_dir, ignore_errors=True)
                msg = "Настройки шифрованного DNS удалены"
            except Exception as e:
                return False, f"Ошибка отключения DNS: {e}"

        update_config({"dns_enabled": False, "dns_active_provider": ""})
        with _DNS_STATE_LOCK:
            _dns_watchdog_state["consec_failures"] = 0
            _dns_watchdog_state["last_status"] = "disabled"
            _dns_watchdog_state["last_latency_ms"] = 0
            _dns_watchdog_state["last_event"] = ""
    return True, msg


def dns_watchdog_tick(
    probe_fn: Optional[Callable[[dict, str, float], dict]] = None,
    apply_fn: Optional[Callable[..., tuple[bool, str, dict]]] = None,
) -> dict:
    if not DNS_OP_LOCK.acquire(blocking=False):
        return {"action": "busy"}
    try:
        cfg = load_config()
        if not cfg.get("dns_enabled") or not cfg.get("dns_auto_failover", False):
            with _DNS_STATE_LOCK:
                _dns_watchdog_state["consec_failures"] = 0
                _dns_watchdog_state["last_status"] = "idle"
            return {"action": "noop", "reason": "disabled"}
        start_gen = _dns_generation
        active_id = str(cfg.get("dns_active_provider") or "").strip()
    finally:
        DNS_OP_LOCK.release()

    st_live: Optional[dict] = None
    if probe_fn is None and apply_fn is None:
        st_live = get_dns_status()
        if not st_live.get("enabled"):
            with _DNS_STATE_LOCK:
                _dns_watchdog_state["consec_failures"] = 0
                _dns_watchdog_state["last_status"] = "idle"
            return {"action": "noop", "reason": "os_dns_disabled"}

    if not active_id or active_id == "auto":
        if st_live is None:
            st_live = get_dns_status()
        active_id = st_live.get("provider_id") or ""
    active_prov = get_dns_provider_by_id(active_id) if active_id else None
    if active_prov is None:
        return {"action": "noop", "reason": "no_active_provider"}

    do_probe = probe_fn or (lambda p, dom="discord.com", t=4.5: probe_dns_provider(p, test_domain=dom, timeout=t))
    now = time.monotonic()

    r1 = do_probe(active_prov, "discord.com", 4.5)
    if r1.get("ok"):
        if _dns_generation != start_gen:
            return {"action": "aborted_stale"}
        lat_val = int(r1.get("latency_ms") or 0)
        with _DNS_STATE_LOCK:
            _dns_watchdog_state["last_check_ts"] = now
            _dns_watchdog_state["consec_failures"] = 0
            _dns_watchdog_state["last_status"] = "ok"
            _dns_watchdog_state["last_latency_ms"] = lat_val
        return {"action": "healthy", "provider_id": active_id, "latency_ms": lat_val}

    # Вторая контрольная проверка по другому домену (исключаем разовый сбой на discord.com)
    r2 = do_probe(active_prov, "cloudflare.com", 4.5)
    if r2.get("ok"):
        if _dns_generation != start_gen:
            return {"action": "aborted_stale"}
        lat_val = int(r2.get("latency_ms") or 0)
        with _DNS_STATE_LOCK:
            _dns_watchdog_state["last_check_ts"] = now
            _dns_watchdog_state["consec_failures"] = 0
            _dns_watchdog_state["last_status"] = "ok"
            _dns_watchdog_state["last_latency_ms"] = lat_val
        return {"action": "healthy", "provider_id": active_id, "latency_ms": lat_val}

    # На Windows 10 (обычный UDP/53 DNS) DoH может быть недоступен, пока сам 53-й порт работает исправно
    if probe_fn is None and IS_WINDOWS and get_windows_build_number() < 22000 and active_id != "dns_ai":
        v4_udp, _, _ = _resolve_provider_endpoints(active_prov, allow_network=False)
        txid_u, q_u = _build_dns_wire_query("discord.com")
        for ip_u in v4_udp[:2]:
            ok_u, ms_u, _, _ = _probe_udp_dns_ip(ip_u, q_u, txid_u, timeout=2.5)
            if ok_u:
                if _dns_generation != start_gen:
                    return {"action": "aborted_stale"}
                with _DNS_STATE_LOCK:
                    _dns_watchdog_state["last_check_ts"] = now
                    _dns_watchdog_state["consec_failures"] = 0
                    _dns_watchdog_state["last_status"] = "ok"
                    _dns_watchdog_state["last_latency_ms"] = int(ms_u)
                return {"action": "healthy", "provider_id": active_id, "latency_ms": int(ms_u)}

    # Оффлайн-защита: проверяем до 5 разнообразных резервных DNS
    all_provs = [p for p in get_dns_providers() if p.get("id") != active_id]
    sanity_ids = ("cloudflare", "google", "comss", "xbox_dns", "adguard", "controld", "nextdns")
    backups_to_check = [p for p in all_provs if p.get("id") in sanity_ids][:5]
    if not backups_to_check:
        backups_to_check = all_provs[:5]

    alive_backups: list[dict] = []
    if backups_to_check:
        with ThreadPoolExecutor(max_workers=len(backups_to_check)) as pool:
            futs = [pool.submit(do_probe, bp, "discord.com", 4.0) for bp in backups_to_check]
            for fut in as_completed(futs):
                try:
                    bres = fut.result()
                    if bres.get("ok"):
                        alive_backups.append(bres)
                except Exception:
                    pass

    if _dns_generation != start_gen:
        return {"action": "aborted_stale"}

    min_needed = 2 if len(backups_to_check) >= 2 else 1
    if len(alive_backups) < min_needed:
        with _DNS_STATE_LOCK:
            _dns_watchdog_state["last_check_ts"] = now
            _dns_watchdog_state["consec_failures"] = 0
            _dns_watchdog_state["last_status"] = "offline"
            _dns_watchdog_state["last_event"] = "Сеть недоступна — DNS не менялся"
        return {"action": "offline", "reason": "Сеть недоступна — DNS не менялся"}

    with _DNS_STATE_LOCK:
        _dns_watchdog_state["last_check_ts"] = now
        _dns_watchdog_state["consec_failures"] += 1
        fail_cnt = _dns_watchdog_state["consec_failures"]
        if fail_cnt < DNS_FAILOVER_THRESHOLD:
            _dns_watchdog_state["last_status"] = "warning"
            return {"action": "warning", "failures": fail_cnt, "recheck_sec": 15}
        last_sw = _dns_watchdog_state["last_switch_ts"]
        elapsed_sw = now - last_sw
        if last_sw > 0 and elapsed_sw < DNS_FAILOVER_COOLDOWN_SEC:
            wait_sec = int(max(1, DNS_FAILOVER_COOLDOWN_SEC - elapsed_sw))
            _dns_watchdog_state["last_status"] = "cooldown"
            return {"action": "cooldown", "wait_sec": wait_sec}

    # Полная проверка кандидатов
    bench_alive: list[dict] = list(alive_backups)
    checked_ids = {b["id"] for b in alive_backups}
    remaining = [p for p in all_provs if p.get("id") not in checked_ids]
    if remaining:
        with ThreadPoolExecutor(max_workers=min(6, len(remaining))) as pool:
            futs = [pool.submit(do_probe, rp, "discord.com", 4.0) for rp in remaining]
            for fut in as_completed(futs):
                try:
                    r_cand = fut.result()
                    if r_cand.get("ok"):
                        bench_alive.append(r_cand)
                except Exception:
                    pass

    if not bench_alive:
        return {"action": "offline", "reason": "Резервные DNS не ответили"}

    with _DNS_STATE_LOCK:
        non_q = [b for b in bench_alive if _dns_watchdog_state["quarantine_until"].get(b["id"], 0.0) <= now]
    pool_pick = non_q if non_q else bench_alive
    pool_pick.sort(
        key=lambda r: (
            0 if r.get("wire_ok", True) else 1,
            r.get("latency_ms", 9999) + int(r.get("priority", 50)) * 0.4,
        )
    )
    best = pool_pick[0]
    best_id = str(best["id"])

    with DNS_OP_LOCK:
        cur_cfg = load_config()
        if _dns_generation != start_gen or not cur_cfg.get("dns_enabled") or not cur_cfg.get("dns_auto_failover", False):
            return {"action": "aborted_stale"}

    do_apply = apply_fn or (lambda pid: enable_dns(pid, auto_probe=False, _from_watchdog=True, _expected_gen=start_gen))
    ok_sw, msg_sw, _ = do_apply(best_id)
    if not ok_sw:
        if msg_sw == "aborted_stale":
            return {"action": "aborted_stale"}
        with _DNS_STATE_LOCK:
            _dns_watchdog_state["last_event"] = msg_sw
        return {"action": "switch_failed", "error": msg_sw}

    with _DNS_STATE_LOCK:
        _dns_watchdog_state["quarantine_until"][active_id] = time.monotonic() + DNS_PROVIDER_QUARANTINE_SEC
        _dns_watchdog_state["last_switch_ts"] = time.monotonic()
        _dns_watchdog_state["consec_failures"] = 0
        _dns_watchdog_state["last_status"] = "switched"
        _dns_watchdog_state["last_latency_ms"] = int(best.get("latency_ms") or 0)
        _dns_watchdog_state["last_event"] = f"{active_prov['name']} -> {best['name']} ({best.get('latency_ms', 0)} мс)"
    return {
        "action": "switched",
        "old_id": active_id,
        "old_name": active_prov["name"],
        "new_id": best_id,
        "new_name": best["name"],
        "latency_ms": int(best.get("latency_ms") or 0),
        "msg": msg_sw,
    }


def get_dns_ai_status() -> dict:
    return get_dns_status()


def enable_dns_ai() -> tuple[bool, str]:
    ok, msg, _ = enable_dns("dns_ai")
    return ok, msg


def disable_dns_ai() -> tuple[bool, str]:
    return disable_dns()


def fetch_github_avatar(timeout: int = 4) -> Optional[bytes]:
    try:
        req = urllib.request.Request(
            GITHUB_AVATAR_URL,
            headers={"User-Agent": f"Unfit-Zapret/{APP_VERSION}"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                return resp.read()
    except Exception:
        pass
    return None


def _parse_version(ver: str) -> tuple[int, ...]:
    nums = re.findall(r"\d+", ver or "")
    return tuple(int(n) for n in nums) if nums else (0,)


def _fetch_json(url: str, timeout: int = 5) -> tuple[int, Optional[dict | list]]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": f"Unfit-Zapret/{APP_VERSION}",
            "Accept": "application/vnd.github+json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", errors="ignore"))
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception:
        return 0, None


def can_auto_update(asset_url: str) -> bool:
    if not (IS_WINDOWS and is_compiled_binary() and asset_url):
        return False
    low = asset_url.lower()
    if low.endswith(".zip") and "win-x86" not in low:
        return True
    return (not is_standalone_install()) and low.endswith(".exe") and "setup" not in low


def check_github_update(timeout: int = 5) -> dict:
    base_res = {
        "ok": False,
        "has_update": False,
        "current": APP_VERSION,
        "latest": APP_VERSION,
        "url": f"https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}/releases",
        "asset_url": "",
        "notes": "",
        "error": "",
    }

    candidate_repos = [f"{GITHUB_OWNER}/{GITHUB_REPO}"]
    code, data = _fetch_json(f"https://api.github.com/repos/{candidate_repos[0]}/releases/latest", timeout=timeout)

    if code == 404:
        rc, repos = _fetch_json(f"https://api.github.com/users/{GITHUB_OWNER}/repos?sort=updated&per_page=20", timeout=timeout)
        if rc == 200 and isinstance(repos, list):
            for r in repos:
                name = str(r.get("name", "")).lower()
                if "zapret" in name or "unfit" in name:
                    full = r.get("full_name")
                    if full and full not in candidate_repos:
                        code, data = _fetch_json(f"https://api.github.com/repos/{full}/releases/latest", timeout=timeout)
                        if code == 200:
                            break

    if code == 200 and isinstance(data, dict):
        tag = str(data.get("tag_name") or data.get("name") or "").strip()
        clean_latest = tag.lstrip("vV") or APP_VERSION
        has_upd = _parse_version(clean_latest) > _parse_version(APP_VERSION)
        arch = detect_arch()
        assets = data.get("assets") or []
        asset_url = ""
        if IS_WINDOWS:
            if arch == "x86":
                for asset in assets:
                    aname = str(asset.get("name", "")).lower()
                    if "win-x86" in aname:
                        asset_url = str(asset.get("browser_download_url") or "")
                        break
            else:
                for asset in assets:
                    aname = str(asset.get("name", "")).lower()
                    if "win64" in aname and aname.endswith(".zip"):
                        asset_url = str(asset.get("browser_download_url") or "")
                        break
                if not asset_url:
                    for asset in assets:
                        aname = str(asset.get("name", "")).lower()
                        if aname.endswith(".zip") and "win-x86" not in aname and "linux" not in aname:
                            asset_url = str(asset.get("browser_download_url") or "")
                            break
                if not asset_url:
                    for asset in assets:
                        aname = str(asset.get("name", "")).lower()
                        if aname.endswith(".exe") and "setup" not in aname:
                            asset_url = str(asset.get("browser_download_url") or "")
                            break
        else:
            target_tag = f"linux-{arch}"
            for asset in assets:
                aname = str(asset.get("name", "")).lower()
                if target_tag in aname:
                    asset_url = str(asset.get("browser_download_url") or "")
                    break
        base_res.update({
            "ok": True,
            "has_update": has_upd,
            "latest": clean_latest,
            "url": str(data.get("html_url") or base_res["url"]),
            "asset_url": asset_url,
            "notes": str(data.get("name") or tag),
        })
        return base_res

    if code == 404:
        base_res["ok"] = True
        base_res["error"] = "no_releases"
        return base_res

    base_res["error"] = f"HTTP {code}" if code else "Нет подключения к GitHub"
    return base_res


def _format_mb(n: int) -> str:
    return f"{n / (1024 * 1024):.1f} МБ"


def _format_speed(bps: float) -> str:
    if bps >= 1024 * 1024:
        return f"{bps / (1024 * 1024):.1f} МБ/с"
    return f"{bps / 1024:.0f} КБ/с"


def _format_progress(downloaded: int, total: int, elapsed: float) -> str:
    speed = _format_speed(downloaded / max(0.1, elapsed))
    if total > 0:
        pct = min(100, int(downloaded * 100 / total))
        return f"Скачивание: {_format_mb(downloaded)} / {_format_mb(total)} ({pct}%, {speed})"
    return f"Скачивание: {_format_mb(downloaded)} ({speed})"


def _validate_downloaded_exe(dst: Path, expected_size: int = 0) -> tuple[bool, str]:
    if not dst.exists():
        return False, "Файл обновления не сохранён"
    size = dst.stat().st_size
    if size < 1_000_000 or (expected_size > 0 and size != expected_size):
        dst.unlink(missing_ok=True)
        return False, "Скачанный файл неполный"
    try:
        with open(dst, "rb") as f:
            head = f.read(2)
    except OSError as e:
        dst.unlink(missing_ok=True)
        return False, f"Ошибка чтения файла: {e}"
    if head != b"MZ":
        dst.unlink(missing_ok=True)
        return False, "Скачанный файл повреждён"
    return True, ""


def _safe_zip_relpath(raw_name: str) -> Optional[str]:
    norm = raw_name.replace("\\", "/")
    if not norm or norm.startswith("/") or ":" in norm.split("/", 1)[0]:
        return None
    parts = [p for p in norm.split("/") if p]
    if not parts or any(p in (".", "..") for p in parts):
        return None
    return "/".join(parts)


def _strip_single_zip_root(entries: list[str]) -> str:
    if not entries:
        return ""
    first_parts = {e.split("/", 1)[0] for e in entries if "/" in e}
    if len(first_parts) != 1 or not all("/" in e for e in entries):
        return ""
    prefix = next(iter(first_parts)) + "/"
    low_set = {e.lower() for e in entries}
    if (prefix.lower() + "unfit-zapret.exe") in low_set:
        return prefix
    return ""


def _validate_downloaded_zip(dst: Path, expected_size: int = 0) -> tuple[bool, str]:
    if not dst.exists():
        return False, "Архив обновления не сохранён"
    size = dst.stat().st_size
    if size < 5_000_000 or (expected_size > 0 and size != expected_size):
        dst.unlink(missing_ok=True)
        return False, "Скачанный архив неполный"
    err_reason = ""
    try:
        with zipfile.ZipFile(dst, "r") as zf:
            file_rels: list[str] = []
            for info in zf.infolist():
                if info.is_dir():
                    continue
                rel = _safe_zip_relpath(info.filename)
                if rel is None:
                    err_reason = "Небезопасный путь внутри архива обновления"
                    break
                file_rels.append(rel)
            if not err_reason:
                prefix = _strip_single_zip_root(file_rels)
                low_stripped = {
                    (r[len(prefix):] if prefix and r.startswith(prefix) else r).lower()
                    for r in file_rels
                }
                if "unfit-zapret.exe" not in low_stripped or (
                    "bin/winws2.exe" not in low_stripped and "bin/winws.exe" not in low_stripped
                ):
                    err_reason = "В архиве отсутствуют обязательные файлы Unfit Zapret"
    except (zipfile.BadZipFile, OSError) as e:
        err_reason = f"Архив обновления повреждён: {e}"
    if err_reason:
        dst.unlink(missing_ok=True)
        return False, err_reason
    return True, ""


def _extract_standalone_update(zip_path: Path, stage_dir: Path) -> tuple[bool, str]:
    preserved_roots = {
        "zapret_config.json",
        "autorun.log",
        ".dns_ai_state.json",
        ".dns_state.json",
        "tg_proxy.pid",
        ".acl_ready",
    }
    try:
        shutil.rmtree(stage_dir, ignore_errors=True)
        stage_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path, "r") as zf:
            members: list[tuple[zipfile.ZipInfo, str]] = []
            for info in zf.infolist():
                if info.is_dir():
                    continue
                rel = _safe_zip_relpath(info.filename)
                if rel is None:
                    return False, "Небезопасный путь внутри архива обновления"
                members.append((info, rel))
            prefix = _strip_single_zip_root([rel for _, rel in members])
            for info, rel in members:
                trimmed = rel[len(prefix):] if (prefix and rel.startswith(prefix)) else rel
                low = trimmed.lower()
                if low in preserved_roots or (low.startswith("lists/") and low.endswith("-user.txt")):
                    continue
                out_path = stage_dir / trimmed
                out_path.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info, "r") as src, open(out_path, "wb") as dst:
                    shutil.copyfileobj(src, dst, length=65536)
        has_engine = (stage_dir / "bin" / "winws2.exe").is_file() or (stage_dir / "bin" / "winws.exe").is_file()
        if not (stage_dir / "Unfit-Zapret.exe").is_file() or not has_engine:
            shutil.rmtree(stage_dir, ignore_errors=True)
            return False, "После распаковки отсутствуют Unfit-Zapret.exe или движок winws"
        return True, ""
    except Exception as e:
        shutil.rmtree(stage_dir, ignore_errors=True)
        return False, f"Ошибка распаковки обновления: {e}"
    finally:
        zip_path.unlink(missing_ok=True)


def _download_update_urllib(
    asset_url: str,
    dst: Path,
    progress_cb: Optional[Callable[[int, int, str], None]],
    cancel_event: Optional[threading.Event],
    validator: Optional[Callable[[Path, int], tuple[bool, str]]] = None,
) -> tuple[bool, int, str]:
    req = urllib.request.Request(asset_url, headers={"User-Agent": f"Unfit-Zapret/{APP_VERSION}"})
    total_bytes = 0
    downloaded = 0
    started = time.monotonic()
    last_emit = 0.0
    window_start = started
    window_bytes = 0
    dst.unlink(missing_ok=True)

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw_len = (resp.headers.get("Content-Length") or "").strip()
            if raw_len.isdigit():
                total_bytes = int(raw_len)
            with open(dst, "wb") as out:
                while True:
                    if cancel_event is not None and cancel_event.is_set():
                        dst.unlink(missing_ok=True)
                        return False, total_bytes, "cancelled"
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    out.write(chunk)
                    clen = len(chunk)
                    downloaded += clen
                    window_bytes += clen
                    now = time.monotonic()
                    if now - started > 180.0:
                        dst.unlink(missing_ok=True)
                        return False, total_bytes, "Превышено время ожидания загрузки (180 сек)"
                    win_dt = now - window_start
                    if win_dt >= 20.0:
                        if window_bytes / win_dt < 4096.0:
                            dst.unlink(missing_ok=True)
                            return False, total_bytes, "Слишком низкая скорость загрузки (возможно замедление GitHub)"
                        window_start = now
                        window_bytes = 0
                    if progress_cb and (now - last_emit >= 0.2 or (total_bytes > 0 and downloaded >= total_bytes)):
                        last_emit = now
                        progress_cb(downloaded, total_bytes, _format_progress(downloaded, total_bytes, now - started))
    except Exception as e:
        dst.unlink(missing_ok=True)
        if cancel_event is not None and cancel_event.is_set():
            return False, total_bytes, "cancelled"
        return False, total_bytes, str(e)

    if cancel_event is not None and cancel_event.is_set():
        dst.unlink(missing_ok=True)
        return False, total_bytes, "cancelled"

    check_fn = validator or _validate_downloaded_exe
    ok, err = check_fn(dst, total_bytes)
    if not ok:
        return False, total_bytes, err
    if progress_cb:
        final_total = total_bytes or downloaded
        progress_cb(downloaded, final_total, _format_progress(downloaded, final_total, time.monotonic() - started))
    return True, total_bytes, ""


def _download_update_curl(
    asset_url: str,
    dst: Path,
    total_hint: int,
    progress_cb: Optional[Callable[[int, int, str], None]],
    cancel_event: Optional[threading.Event],
    validator: Optional[Callable[[Path, int], tuple[bool, str]]] = None,
) -> tuple[bool, str]:
    dst.unlink(missing_ok=True)
    cmd = [
        CURL_EXE,
        "-fL",
        "--silent",
        "--show-error",
        "--connect-timeout", "15",
        "--speed-limit", "4096",
        "--speed-time", "20",
        "--max-time", "180",
        "--retry", "1",
        "-A", f"Unfit-Zapret/{APP_VERSION}",
        "-o", str(dst),
        asset_url,
    ]
    started = time.monotonic()
    try:
        proc = subprocess.Popen(
            cmd,
            creationflags=CREATE_NO_WINDOW,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
    except Exception as e:
        dst.unlink(missing_ok=True)
        return False, f"curl не запущен: {e}"

    try:
        while proc.poll() is None:
            if cancel_event is not None and cancel_event.is_set():
                proc.kill()
                try:
                    proc.wait(timeout=3)
                except Exception:
                    pass
                dst.unlink(missing_ok=True)
                return False, "cancelled"
            if progress_cb and dst.exists():
                try:
                    cur_size = dst.stat().st_size
                except OSError:
                    cur_size = 0
                if cur_size > 0:
                    progress_cb(cur_size, total_hint, _format_progress(cur_size, total_hint, time.monotonic() - started))
            time.sleep(0.25)

        _, err_bytes = proc.communicate(timeout=5)
    except Exception as e:
        try:
            proc.kill()
        except Exception:
            pass
        dst.unlink(missing_ok=True)
        return False, f"Ошибка curl: {e}"

    if cancel_event is not None and cancel_event.is_set():
        dst.unlink(missing_ok=True)
        return False, "cancelled"

    if proc.returncode != 0:
        err_txt = ""
        if err_bytes:
            err_txt = err_bytes.decode("utf-8", errors="ignore").strip()
            if not err_txt:
                err_txt = err_bytes.decode("cp866", errors="ignore").strip()
        dst.unlink(missing_ok=True)
        return False, f"curl ({proc.returncode}): {err_txt or 'ошибка загрузки'}"

    check_fn = validator or _validate_downloaded_exe
    ok, err = check_fn(dst, total_hint)
    if not ok:
        return False, err
    size = dst.stat().st_size
    if progress_cb:
        final_total = total_hint or size
        progress_cb(size, final_total, _format_progress(size, final_total, time.monotonic() - started))
    return True, ""


def _escape_bat_val(val: str) -> str:
    return val.replace("%", "%%")


def _bat_pid_wait_lines(tag: str, pid: int, next_label: str, ping_cmd: str) -> list[str]:
    return [
        f"set /a wait_{tag}=0",
        f":wait_{tag}_loop",
        'set "ALIVE="',
        f'for /f "tokens=2 delims=," %%P in (\'%SystemRoot%\\System32\\tasklist.exe /nh /fo csv /fi "PID eq {pid}" 2^>nul\') do if "%%~P"=="{pid}" set "ALIVE=1"',
        f"if not defined ALIVE goto {next_label}",
        f"set /a wait_{tag}+=1",
        f"if %wait_{tag}% GEQ 30 goto {next_label}",
        ping_cmd,
        f"goto wait_{tag}_loop",
    ]


def _build_update_bat(new_exe: Path, target_exe: Path, child_pid: int, parent_pid: Optional[int]) -> str:
    log_path = _escape_bat_val(str(Path(tempfile.gettempdir()) / "unfit_zapret_update.log"))
    new_s = _escape_bat_val(str(new_exe))
    target_s = _escape_bat_val(str(target_exe))
    target_dir_s = _escape_bat_val(str(target_exe.parent))
    ping_cmd = r"%SystemRoot%\System32\ping.exe -n 2 127.0.0.1 >nul"

    lines = [
        "@echo off",
        "chcp 65001 >nul",
        "setlocal EnableExtensions",
        f'set "NEW_EXE={new_s}"',
        f'set "TARGET_EXE={target_s}"',
        f'set "TARGET_DIR={target_dir_s}"',
        f'set "LOG_FILE={log_path}"',
        'echo [%DATE% %TIME%] Updater started > "%LOG_FILE%"',
    ]

    has_parent = parent_pid is not None and parent_pid != child_pid
    lines.extend(_bat_pid_wait_lines("child", child_pid, "wait_parent_init" if has_parent else "after_wait", ping_cmd))
    if has_parent and parent_pid is not None:
        lines.append(":wait_parent_init")
        lines.extend(_bat_pid_wait_lines("parent", parent_pid, "after_wait", ping_cmd))

    lines.extend([
        ":after_wait",
        r"%SystemRoot%\System32\taskkill.exe /f /im winws2.exe >nul 2>&1",
        r"%SystemRoot%\System32\taskkill.exe /f /im winws.exe >nul 2>&1",
        r"%SystemRoot%\System32\sc.exe stop WinDivert >nul 2>&1",
        r"%SystemRoot%\System32\sc.exe stop WinDivert14 >nul 2>&1",
        r"%SystemRoot%\System32\sc.exe delete WinDivert >nul 2>&1",
        r"%SystemRoot%\System32\sc.exe delete WinDivert14 >nul 2>&1",
        ping_cmd,
        "set /a tries=0",
        ":replace_loop",
        'move /y "%NEW_EXE%" "%TARGET_EXE%" >nul 2>&1',
        'if not exist "%NEW_EXE%" if exist "%TARGET_EXE%" goto launch_new',
        'copy /y "%NEW_EXE%" "%TARGET_EXE%" >nul 2>&1',
        "if not errorlevel 1 (",
        '    del /f /q "%NEW_EXE%" >nul 2>&1',
        "    goto launch_new",
        ")",
        "set /a tries+=1",
        "if %tries% GEQ 30 goto replace_fail",
        ping_cmd,
        "goto replace_loop",
        ":launch_new",
        'echo [%DATE% %TIME%] Replaced OK >> "%LOG_FILE%"',
        'cd /d "%TARGET_DIR%"',
        'start "" "%TARGET_EXE%"',
        ping_cmd,
        '(goto) 2>nul & del /f /q "%~f0" >nul 2>&1',
        ":replace_fail",
        'echo [%DATE% %TIME%] Replace failed after 30 attempts >> "%LOG_FILE%"',
        'if exist "%TARGET_EXE%" start "" "%TARGET_EXE%"',
        '(goto) 2>nul & del /f /q "%~f0" >nul 2>&1',
    ])
    return "\r\n".join(lines) + "\r\n"


def _build_standalone_update_bat(
    stage_dir: Path,
    target_dir: Path,
    target_exe: Path,
    child_pid: int,
    resume_bypass: bool,
    parent_pid: Optional[int] = None,
) -> str:
    log_path = _escape_bat_val(str(Path(tempfile.gettempdir()) / "unfit_zapret_update.log"))
    stage_s = _escape_bat_val(str(stage_dir))
    dir_s = _escape_bat_val(str(target_dir))
    exe_s = _escape_bat_val(str(target_exe))
    ping_cmd = r"%SystemRoot%\System32\ping.exe -n 2 127.0.0.1 >nul"
    launch_args = " --resume-bypass" if resume_bypass else ""

    lines = [
        "@echo off",
        "chcp 65001 >nul",
        "setlocal EnableExtensions",
        f'set "STAGE_DIR={stage_s}"',
        f'set "TARGET_DIR={dir_s}"',
        f'set "TARGET_EXE={exe_s}"',
        f'set "LOG_FILE={log_path}"',
        'echo [%DATE% %TIME%] Standalone updater started > "%LOG_FILE%"',
    ]
    has_parent = parent_pid is not None and parent_pid != child_pid
    lines.extend(_bat_pid_wait_lines("child", child_pid, "wait_parent_init" if has_parent else "after_wait", ping_cmd))
    if has_parent and parent_pid is not None:
        lines.append(":wait_parent_init")
        lines.extend(_bat_pid_wait_lines("parent", parent_pid, "after_wait", ping_cmd))
    lines.extend([
        ":after_wait",
        r"%SystemRoot%\System32\taskkill.exe /f /im winws2.exe >nul 2>&1",
        r"%SystemRoot%\System32\taskkill.exe /f /im winws.exe >nul 2>&1",
        r"%SystemRoot%\System32\sc.exe stop WinDivert >nul 2>&1",
        r"%SystemRoot%\System32\sc.exe stop WinDivert14 >nul 2>&1",
        r"%SystemRoot%\System32\sc.exe delete WinDivert >nul 2>&1",
        r"%SystemRoot%\System32\sc.exe delete WinDivert14 >nul 2>&1",
        ping_cmd,
        "set /a tries=0",
        ":replace_loop",
        r'%SystemRoot%\System32\robocopy.exe "%STAGE_DIR%" "%TARGET_DIR%" /E /IS /IT /R:5 /W:1 /NFL /NDL /NJH /NJS /NP >nul 2>&1',
        "if not errorlevel 8 goto launch_new",
        "set /a tries+=1",
        "if %tries% GEQ 15 goto replace_fail",
        ping_cmd,
        "goto replace_loop",
        ":launch_new",
        'rmdir /s /q "%STAGE_DIR%" >nul 2>&1',
        'echo [%DATE% %TIME%] Standalone replaced OK >> "%LOG_FILE%"',
        'cd /d "%TARGET_DIR%"',
        f'start "" "%TARGET_EXE%"{launch_args}',
        ping_cmd,
        '(goto) 2>nul & del /f /q "%~f0" >nul 2>&1',
        ":replace_fail",
        'rmdir /s /q "%STAGE_DIR%" >nul 2>&1',
        'echo [%DATE% %TIME%] Standalone replace failed after 15 attempts >> "%LOG_FILE%"',
        'cd /d "%TARGET_DIR%"',
        f'if exist "%TARGET_EXE%" start "" "%TARGET_EXE%"{launch_args}',
        '(goto) 2>nul & del /f /q "%~f0" >nul 2>&1',
    ])
    return "\r\n".join(lines) + "\r\n"


def _download_with_fallback(
    asset_url: str,
    dst: Path,
    progress_cb: Optional[Callable[[int, int, str], None]],
    cancel_event: Optional[threading.Event],
    validator: Callable[[Path, int], tuple[bool, str]],
) -> tuple[bool, str]:
    ok, total_hint, err_msg = _download_update_urllib(asset_url, dst, progress_cb, cancel_event, validator=validator)
    if ok:
        return True, ""
    if err_msg == "cancelled":
        return False, "Скачивание отменено"
    if progress_cb:
        progress_cb(0, total_hint, "Повтор через системный curl...")
    ok_curl, err_curl = _download_update_curl(asset_url, dst, total_hint, progress_cb, cancel_event, validator=validator)
    if ok_curl:
        return True, ""
    dst.unlink(missing_ok=True)
    if err_curl == "cancelled":
        return False, "Скачивание отменено"
    last_err = err_curl or err_msg
    return False, f"Ошибка скачивания: {last_err}. Попробуйте включить обход или скачать вручную."


def download_and_apply_update(
    asset_url: str,
    progress_cb: Optional[Callable[[int, int, str], None]] = None,
    cancel_event: Optional[threading.Event] = None,
) -> tuple[bool, str]:
    if not IS_WINDOWS:
        return False, "На Linux обновитесь через архив со страницы релиза"
    if not is_compiled_binary():
        return False, "Автообновление доступно только в скомпилированном приложении"
    if not can_auto_update(asset_url):
        return False, "В релизе нет подходящего пакета обновления для текущей установки"

    target_exe = get_real_executable()
    probe_file = target_exe.with_name(f".unfit_upd_probe_{os.getpid()}.tmp")
    try:
        probe_file.write_bytes(b"ok")
        probe_file.unlink(missing_ok=True)
    except OSError as e:
        return False, f"Нет прав на запись в папку {target_exe.parent}: {e}"

    raw_parent = (os.environ.get("NUITKA_ONEFILE_PARENT") or "").strip()
    parent_pid = int(raw_parent) if raw_parent.isdigit() and int(raw_parent) != os.getpid() else None

    bat_path = Path(tempfile.gettempdir()) / "unfit_zapret_update.bat"
    if asset_url.lower().endswith(".zip"):
        zip_dst = target_exe.with_name("_update_pkg.zip")
        stage_dir = target_exe.with_name("_update_stage")
        zip_dst.unlink(missing_ok=True)
        shutil.rmtree(stage_dir, ignore_errors=True)
        ok_dl, dl_err = _download_with_fallback(asset_url, zip_dst, progress_cb, cancel_event, _validate_downloaded_zip)
        if not ok_dl:
            return False, dl_err
        if progress_cb:
            progress_cb(0, 0, "Распаковка обновления...")
        ok_ext, ext_err = _extract_standalone_update(zip_dst, stage_dir)
        if not ok_ext:
            return False, ext_err
        was_running = is_winws_running()
        kill_winws(timeout=2.0)
        stop_tg_proxy_detached()
        bat_content = _build_standalone_update_bat(
            stage_dir,
            target_exe.parent,
            target_exe,
            os.getpid(),
            was_running,
            parent_pid=parent_pid,
        )
        done_msg = "Обновление распаковано! Выполняется замена файлов и автоперезапуск..."
    else:
        new_exe = target_exe.with_name(target_exe.name + ".new")
        new_exe.unlink(missing_ok=True)
        ok_dl, dl_err = _download_with_fallback(asset_url, new_exe, progress_cb, cancel_event, _validate_downloaded_exe)
        if not ok_dl:
            return False, dl_err
        bat_content = _build_update_bat(new_exe, target_exe, os.getpid(), parent_pid)
        done_msg = "Обновление скачано! Выполняется замена и автоперезапуск..."

    try:
        bat_path.write_text(bat_content, encoding="utf-8")
        subprocess.Popen(
            ["cmd.exe", "/c", str(bat_path)],
            creationflags=CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
        )
        return True, done_msg
    except Exception as e:
        return False, f"Не удалось запустить обновление: {e}"


DISCORD_HOSTS_START = "# >>> Unfit-Zapret Discord Media Fix >>>"
DISCORD_HOSTS_END = "# <<< Unfit-Zapret Discord Media Fix <<<"
DISCORD_HOSTS_DOMAINS = (
    "media.discordapp.net",
    "images-ext-1.discordapp.net",
    "images-ext-2.discordapp.net",
    "cdn.discordapp.com",
    "attachments.discordapp.net",
    "discord.com",
    "ptb.discord.com",
    "canary.discord.com",
    "updates.discord.com",
    "gateway.discord.gg",
    "gateway-us-east1-b.discord.gg",
    "gateway-us-east1-c.discord.gg",
    "gateway-us-east1-d.discord.gg",
    "remote-auth-gateway.discord.gg",
)
DISCORD_HOSTS_CANDIDATE_IPS = (
    "162.159.138.232",
    "162.159.137.232",
    "162.159.135.232",
    "162.159.136.232",
    "162.159.128.233",
    "162.159.133.233",
    "162.159.134.233",
    "162.159.135.233",
)
YOUTUBE_HOSTS_DOMAINS = (
    "i.ytimg.com",
    "i1.ytimg.com",
    "i2.ytimg.com",
    "i3.ytimg.com",
    "i4.ytimg.com",
    "i9.ytimg.com",
    "s.ytimg.com",
    "ytimg.com",
    "ytimg.l.google.com",
)
YOUTUBE_HOSTS_CANDIDATE_IPS = (
    "142.251.152.4",
    "142.251.157.4",
    "142.251.156.13",
    "209.85.233.100",
    "173.194.222.100",
    "64.233.162.100",
    "74.125.131.100",
    "74.125.205.100",
)


def get_system_hosts_path() -> Path:
    if IS_WINDOWS:
        sys_root = Path(os.environ.get("SystemRoot", r"C:\Windows"))
        return sys_root / "System32" / "drivers" / "etc" / "hosts"
    return Path("/etc/hosts")


def _strip_hosts_block(text: str, start_marker: str, end_marker: str) -> str:
    out_lines: list[str] = []
    inside = False
    for raw in text.splitlines():
        stripped = raw.strip()
        if stripped == start_marker:
            inside = True
            continue
        if stripped == end_marker:
            inside = False
            continue
        if not inside:
            out_lines.append(raw)
    while out_lines and not out_lines[-1].strip():
        out_lines.pop()
    return ("\n".join(out_lines) + "\n") if out_lines else ""


def _strip_discord_hosts_block(text: str) -> str:
    return _strip_hosts_block(text, DISCORD_HOSTS_START, DISCORD_HOSTS_END)


def _read_hosts_block_entries(hosts_path: Path, start_marker: str, end_marker: str) -> tuple[bool, list[tuple[str, str]]]:
    entries: list[tuple[str, str]] = []
    enabled = False
    try:
        if hosts_path.is_file():
            txt = hosts_path.read_text(encoding="utf-8", errors="ignore")
            inside = False
            for raw in txt.splitlines():
                s = raw.strip()
                if s == start_marker:
                    inside = True
                    enabled = True
                    continue
                if s == end_marker:
                    inside = False
                    continue
                if inside and s and not s.startswith("#"):
                    parts = s.split()
                    if len(parts) >= 2:
                        entries.append((parts[0], parts[1].lower()))
    except OSError:
        pass
    return enabled, entries


def _write_hosts_block(hosts_path: Path, start_marker: str, end_marker: str, block_lines: list[str]) -> tuple[bool, str]:
    try:
        existing = hosts_path.read_text(encoding="utf-8", errors="ignore") if hosts_path.is_file() else ""
        cleaned = _strip_hosts_block(existing, start_marker, end_marker)
        sep = "\n" if cleaned else ""
        new_text = cleaned + sep + "\n".join(block_lines) + "\n"
        hosts_path.parent.mkdir(parents=True, exist_ok=True)
        hosts_path.write_text(new_text, encoding="utf-8")
        return True, ""
    except PermissionError:
        return False, "Нужны права Администратора для записи в файл hosts"
    except OSError as e:
        return False, f"Ошибка записи hosts: {e}"


def _remove_hosts_block(hosts_path: Path, start_marker: str, end_marker: str) -> tuple[bool, str]:
    try:
        if hosts_path.is_file():
            existing = hosts_path.read_text(encoding="utf-8", errors="ignore")
            cleaned = _strip_hosts_block(existing, start_marker, end_marker)
            if cleaned != existing:
                hosts_path.write_text(cleaned, encoding="utf-8")
        return True, ""
    except PermissionError:
        return False, "Нужны права Администратора для изменения файла hosts"
    except OSError as e:
        return False, f"Ошибка очистки hosts: {e}"


def _flush_dns_cache() -> None:
    try:
        if IS_WINDOWS:
            subprocess.run(
                ["ipconfig", "/flushdns"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=CREATE_NO_WINDOW,
                timeout=5,
            )
        elif shutil.which("resolvectl"):
            subprocess.run(
                ["resolvectl", "flush-caches"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5,
            )
    except Exception:
        pass


def _probe_tls_ips_ranked(pool_ips: list[str], sni_host: str, timeout: float = 2.0) -> list[tuple[int, str]]:
    ctx = ssl.create_default_context()

    def _probe_tls(ip: str) -> Optional[tuple[int, str]]:
        started = time.monotonic()
        try:
            with socket.create_connection((ip, 443), timeout=timeout) as sock:
                sock.settimeout(timeout)
                with ctx.wrap_socket(sock, server_hostname=sni_host):
                    return (int((time.monotonic() - started) * 1000), ip)
        except Exception:
            return None

    hits: list[tuple[int, str]] = []
    batch = pool_ips[:28]
    if not batch:
        return hits
    with ThreadPoolExecutor(max_workers=min(12, len(batch))) as pool:
        futs = [pool.submit(_probe_tls, ip) for ip in batch]
        for fut in as_completed(futs):
            res = fut.result()
            if res is not None:
                hits.append(res)
    hits.sort(key=lambda item: item[0])
    return hits


def probe_discord_hosts_ips(timeout: float = 2.0, max_ips: int = 4) -> list[str]:
    db_ips = [str(ip) for ip in (load_ip_db().get("discord_media_ips") or []) if ip]
    pool_ips = db_ips or list(DISCORD_HOSTS_CANDIDATE_IPS)
    hits = _probe_tls_ips_ranked(pool_ips, "media.discordapp.net", timeout=timeout)
    chosen = [ip for _, ip in hits[:max_ips]]
    return chosen if chosen else list(pool_ips[:max_ips])


def probe_youtube_hosts_ips(timeout: float = 2.0, max_ips: int = 2) -> list[str]:
    pool_ips: list[str] = []
    for ref_host in ("www.youtube.com", "yt3.ggpht.com"):
        try:
            for info in socket.getaddrinfo(ref_host, 443, socket.AF_INET, socket.SOCK_STREAM):
                ip = info[4][0]
                if ip not in pool_ips:
                    pool_ips.append(ip)
                    if len(pool_ips) >= 4:
                        break
        except OSError:
            pass
    db_ips = [str(ip) for ip in (load_ip_db().get("youtube_img_ips") or []) if ip]
    for ip in (db_ips or list(YOUTUBE_HOSTS_CANDIDATE_IPS)):
        if ip not in pool_ips:
            pool_ips.append(ip)

    hits = _probe_tls_ips_ranked(pool_ips, "i.ytimg.com", timeout=timeout)
    chosen = [ip for _, ip in hits[:max_ips]]
    fb = db_ips or list(YOUTUBE_HOSTS_CANDIDATE_IPS)
    return chosen if chosen else list(fb[:max_ips])


def verify_ip_db_health(timeout: float = 2.0) -> dict:
    db = load_ip_db()
    pools = [
        ("discord", "media.discordapp.net", db.get("discord_media_ips") or []),
        ("youtube", "i.ytimg.com", db.get("youtube_img_ips") or []),
        ("dbd_cf", "deadbydaylight.com", db.get("dbd_cloudfront_ips") or []),
        ("dbd_edge", "bhvr.com", db.get("dbd_cloudflare_ips") or []),
    ]
    out: dict = {}
    for key, sni, ips in pools:
        clean = [str(x) for x in ips if x]
        ranked = _probe_tls_ips_ranked(clean, sni, timeout=timeout)
        out[key] = {"alive": len(ranked), "total": len(clean), "top": ranked[:5]}
    return out


def get_discord_hosts_status(hosts_path: Optional[Path] = None) -> dict:
    hp = hosts_path or get_system_hosts_path()
    ips: list[str] = []
    discord_ips: list[str] = []
    youtube_ips: list[str] = []
    yt_set = set(YOUTUBE_HOSTS_DOMAINS)
    ds_set = set(DISCORD_HOSTS_DOMAINS)
    enabled, entries = _read_hosts_block_entries(hp, DISCORD_HOSTS_START, DISCORD_HOSTS_END)
    has_gateway = any(dom == "gateway.discord.gg" for _, dom in entries)
    for ip, dom in entries:
        if ip not in ips:
            ips.append(ip)
        if dom in yt_set and ip not in youtube_ips:
            youtube_ips.append(ip)
        elif dom in ds_set and ip not in discord_ips:
            discord_ips.append(ip)
    return {
        "enabled": enabled,
        "ips": ips,
        "discord_ips": discord_ips,
        "youtube_ips": youtube_ips,
        "has_youtube": bool(youtube_ips),
        "has_gateway": has_gateway,
        "path": str(hp),
    }


def _build_discord_hosts_block_lines(ds_ips: list[str], yt_ips: list[str]) -> list[str]:
    block_lines = [DISCORD_HOSTS_START]
    for ip in ds_ips:
        for dom in DISCORD_HOSTS_DOMAINS:
            block_lines.append(f"{ip} {dom}")
    for ip in yt_ips:
        for dom in YOUTUBE_HOSTS_DOMAINS:
            block_lines.append(f"{ip} {dom}")
    block_lines.append(DISCORD_HOSTS_END)
    return block_lines


def enable_discord_hosts_fix(auto_probe: bool = True, hosts_path: Optional[Path] = None) -> tuple[bool, str]:
    hp = hosts_path or get_system_hosts_path()
    ds_ips = probe_discord_hosts_ips() if auto_probe else list(DISCORD_HOSTS_CANDIDATE_IPS[:4])
    yt_ips = probe_youtube_hosts_ips() if auto_probe else list(YOUTUBE_HOSTS_CANDIDATE_IPS[:2])

    block_lines = _build_discord_hosts_block_lines(ds_ips, yt_ips)

    ok, err = _write_hosts_block(hp, DISCORD_HOSTS_START, DISCORD_HOSTS_END, block_lines)
    if not ok:
        return False, err

    _flush_dns_cache()
    return True, f"Фикс картинок включён через hosts (Discord: {', '.join(ds_ips)}; YouTube: {', '.join(yt_ips)})"


def upgrade_discord_hosts_if_needed(hosts_path: Optional[Path] = None) -> tuple[bool, str]:
    hp = hosts_path or get_system_hosts_path()
    st = get_discord_hosts_status(hp)
    if not st["enabled"] or (st.get("has_gateway") and st.get("has_youtube")):
        return False, ""
    ds_ips = list(st["discord_ips"][:4]) if st["discord_ips"] else list(DISCORD_HOSTS_CANDIDATE_IPS[:4])
    yt_ips = list(st["youtube_ips"][:2]) if st["youtube_ips"] else list(YOUTUBE_HOSTS_CANDIDATE_IPS[:2])
    block_lines = _build_discord_hosts_block_lines(ds_ips, yt_ips)
    ok, err = _write_hosts_block(hp, DISCORD_HOSTS_START, DISCORD_HOSTS_END, block_lines)
    if not ok:
        return False, err
    _flush_dns_cache()
    return True, "Фикс hosts автоматически обновлён: добавлен gateway.discord.gg"


def disable_discord_hosts_fix(hosts_path: Optional[Path] = None) -> tuple[bool, str]:
    hp = hosts_path or get_system_hosts_path()
    ok, err = _remove_hosts_block(hp, DISCORD_HOSTS_START, DISCORD_HOSTS_END)
    if not ok:
        return False, err

    _flush_dns_cache()
    return True, "Фикс картинок Discord и YouTube отключён, записи из hosts удалены"


DBD_HOSTS_START = "# >>> Unfit-Zapret Dead by Daylight Fix >>>"
DBD_HOSTS_END = "# <<< Unfit-Zapret Dead by Daylight Fix <<<"
DBD_CLOUDFRONT_DOMAINS = (
    "deadbydaylight.com",
    "account.bhvr.com",
    "cdn.live.bhvrdbd.com",
    "cdn.deadbydaylight.com",
)
DBD_CLOUDFLARE_DOMAINS = (
    "bhvr.com",
    "easyanticheat.net",
    "easy.ac",
)
DBD_CLOUDFRONT_CANDIDATE_IPS = (
    "3.167.2.113",
    "3.167.2.94",
    "13.32.28.24",
    "52.84.50.9",
    "18.165.61.50",
)
DBD_CLOUDFLARE_CANDIDATE_IPS = (
    "162.159.134.42",
    "172.64.155.141",
    "104.18.2.180",
    "104.18.16.241",
    "162.159.138.232",
)


def _probe_domain_cdn_ips(
    candidates: list[str] | tuple[str, ...],
    sni_host: str,
    timeout: float = 2.0,
    max_ips: int = 2,
) -> list[str]:
    pool_ips: list[str] = []
    try:
        for info in socket.getaddrinfo(sni_host, 443, socket.AF_INET, socket.SOCK_STREAM):
            ip = info[4][0]
            if ip not in pool_ips:
                pool_ips.append(ip)
    except OSError:
        pass
    for ip in candidates:
        if ip not in pool_ips:
            pool_ips.append(ip)
    hits = _probe_tls_ips_ranked(pool_ips, sni_host, timeout=timeout)
    chosen = [ip for _, ip in hits[:max_ips]]
    return chosen if chosen else list(candidates[:max_ips])


def probe_dbd_hosts_ips(timeout: float = 2.0) -> tuple[list[str], list[str]]:
    db = load_ip_db()
    cf_pool = db.get("dbd_cloudfront_ips") or DBD_CLOUDFRONT_CANDIDATE_IPS
    edge_pool = db.get("dbd_cloudflare_ips") or DBD_CLOUDFLARE_CANDIDATE_IPS
    cf_front = _probe_domain_cdn_ips(cf_pool, "deadbydaylight.com", timeout=timeout, max_ips=2)
    cf_edge = _probe_domain_cdn_ips(edge_pool, "bhvr.com", timeout=timeout, max_ips=1)
    return cf_front, cf_edge


def diagnose_discord_voice(samples: int = 8, timeout: float = 1.5) -> dict:
    db = load_ip_db()
    stun_list = db.get("stun_servers") or BUILTIN_IP_DB["stun_servers"]
    stun_host = ""
    stun_port = 0
    stun_ip = ""
    rtts: list[int] = []
    sent = max(4, samples)

    for entry in stun_list:
        if not isinstance(entry, (list, tuple)) or len(entry) < 2:
            continue
        host, port = str(entry[0]), int(entry[1])
        try:
            ip = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_DGRAM)[0][4][0]
        except OSError:
            continue
        probe_rtts: list[int] = []
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(timeout)
        try:
            for i in range(sent):
                tid = os.urandom(12)
                pkt = struct.pack("!HHI", 0x0001, 0, 0x2112A442) + tid
                t0 = time.monotonic()
                try:
                    sock.sendto(pkt, (ip, port))
                    data, _ = sock.recvfrom(512)
                    if len(data) >= 20 and data[0:2] == b"\x01\x01" and data[8:20] == tid:
                        probe_rtts.append(int((time.monotonic() - t0) * 1000))
                except OSError:
                    pass
                if i + 1 < sent:
                    time.sleep(0.06)
        finally:
            sock.close()
        if probe_rtts:
            stun_host, stun_port, stun_ip = host, port, ip
            rtts = probe_rtts
            break

    loss_pct = round(100.0 * (sent - len(rtts)) / sent, 1) if sent > 0 else 100.0
    avg_ms = int(round(sum(rtts) / len(rtts))) if rtts else 0
    min_ms = min(rtts) if rtts else 0
    max_ms = max(rtts) if rtts else 0
    diffs = [abs(rtts[i] - rtts[i - 1]) for i in range(1, len(rtts))]
    jitter_ms = int(round(sum(diffs) / len(diffs))) if diffs else 0

    with ThreadPoolExecutor(max_workers=3) as pool:
        f_gw = pool.submit(check_url, "https://discord.com/api/v10/gateway", 4)
        f_cdn = pool.submit(check_url, "https://cdn.discordapp.com", 4)
        f_med = pool.submit(check_url, "https://media.discordapp.net", 4)
        gw_ok, gw_code = f_gw.result()
        cdn_ok, cdn_code = f_cdn.result()
        med_ok, med_code = f_med.result()

    if not rtts:
        verdict = (
            "UDP STUN не отвечает — проверьте фаервол, интернет или смените профиль Discord Voice на "
            "«Анти-отвал WebRTC/DTLS» / «BadSum Fake» и диапазон WIDE."
        )
    elif loss_pct > 0 or jitter_ms >= 25 or avg_ms >= 150:
        verdict = (
            f"Обнаружен скачок задержки/потери UDP (потери {loss_pct}%, джиттер {jitter_ms} мс, ср. {avg_ms} мс). "
            "Выберите профиль «Низкий пинг (AutoTTL + Light Fake)» или «Чистый UDPLen», убедитесь что "
            "«Усиленный WebRTC payload=all» выключен, и задайте отдельную стратегию Discord в Настройках."
        )
    elif not gw_ok:
        verdict = (
            "UDP STUN стабилен, но Discord Gateway (TCP) не отвечает — задайте отдельную «Стратегию только для Discord» "
            "в Настройках (без изменения стратегии YouTube)."
        )
    else:
        verdict = (
            f"UDP STUN и Discord TCP работают стабильно (потери {loss_pct}%, пинг {avg_ms} мс, джиттер {jitter_ms} мс). "
            "Если пинг прыгает в конкретной комнате — смените регион канала (Rotterdam / Frankfurt) "
            "или переключите профиль голоса на «BadSum Fake»."
        )

    return {
        "stun_ok": bool(rtts),
        "stun_server": f"{stun_host}:{stun_port} ({stun_ip})" if stun_ip else "недоступен",
        "sent": sent,
        "recv": len(rtts),
        "loss_pct": loss_pct,
        "avg_ms": avg_ms,
        "min_ms": min_ms,
        "max_ms": max_ms,
        "jitter_ms": jitter_ms,
        "gateway": (gw_ok, gw_code),
        "cdn": (cdn_ok, cdn_code),
        "media": (med_ok, med_code),
        "verdict": verdict,
    }


def get_dbd_hosts_status(hosts_path: Optional[Path] = None) -> dict:
    hp = hosts_path or get_system_hosts_path()
    cf_front_set = set(DBD_CLOUDFRONT_DOMAINS)
    cf_edge_set = set(DBD_CLOUDFLARE_DOMAINS)
    cloudfront_ips: list[str] = []
    cloudflare_ips: list[str] = []
    enabled, entries = _read_hosts_block_entries(hp, DBD_HOSTS_START, DBD_HOSTS_END)
    for ip, dom in entries:
        if dom in cf_front_set and ip not in cloudfront_ips:
            cloudfront_ips.append(ip)
        elif dom in cf_edge_set and ip not in cloudflare_ips:
            cloudflare_ips.append(ip)
    return {
        "enabled": enabled,
        "cloudfront_ips": cloudfront_ips,
        "cloudflare_ips": cloudflare_ips,
        "path": str(hp),
    }


def enable_dbd_hosts_fix(auto_probe: bool = True, hosts_path: Optional[Path] = None) -> tuple[bool, str]:
    hp = hosts_path or get_system_hosts_path()
    if auto_probe:
        front_ips, edge_ips = probe_dbd_hosts_ips()
    else:
        front_ips = list(DBD_CLOUDFRONT_CANDIDATE_IPS[:2])
        edge_ips = list(DBD_CLOUDFLARE_CANDIDATE_IPS[:1])

    block_lines = [DBD_HOSTS_START]
    for ip in front_ips:
        for dom in DBD_CLOUDFRONT_DOMAINS:
            block_lines.append(f"{ip} {dom}")
    for ip in edge_ips:
        for dom in DBD_CLOUDFLARE_DOMAINS:
            block_lines.append(f"{ip} {dom}")
    block_lines.append(DBD_HOSTS_END)

    ok, err = _write_hosts_block(hp, DBD_HOSTS_START, DBD_HOSTS_END, block_lines)
    if not ok:
        return False, err

    _flush_dns_cache()
    return True, f"Фикс DbD (Auth/CDN hosts) включён (CloudFront: {', '.join(front_ips)}; Cloudflare: {', '.join(edge_ips)})"


def disable_dbd_hosts_fix(hosts_path: Optional[Path] = None) -> tuple[bool, str]:
    hp = hosts_path or get_system_hosts_path()
    ok, err = _remove_hosts_block(hp, DBD_HOSTS_START, DBD_HOSTS_END)
    if not ok:
        return False, err

    _flush_dns_cache()
    return True, "Фикс DbD (hosts) отключён, записи из hosts удалены"


DBD_DIAG_ENDPOINTS = (
    ("Auth / Web", "deadbydaylight.com", "https://deadbydaylight.com"),
    ("BHVR Account", "account.bhvr.com", "https://account.bhvr.com"),
    ("BHVR Site", "bhvr.com", "https://bhvr.com"),
    ("DbD Backend", "brill.live.bhvrdbd.com", "https://brill.live.bhvrdbd.com"),
    ("DbD Steam API", "steam.live.bhvrdbd.com", "https://steam.live.bhvrdbd.com"),
    ("DbD CDN", "cdn.live.bhvrdbd.com", "https://cdn.live.bhvrdbd.com"),
    ("EasyAntiCheat", "modules-cdn.eac-prod.on.epicgames.com", "https://modules-cdn.eac-prod.on.epicgames.com"),
    ("GameLift EU", "gamelift.eu-central-1.amazonaws.com", "https://gamelift.eu-central-1.amazonaws.com"),
)


def diagnose_dbd_connectivity(timeout: int = 4) -> dict:
    checks: list[dict] = []
    with ThreadPoolExecutor(max_workers=min(8, len(DBD_DIAG_ENDPOINTS))) as pool:
        futs = {pool.submit(check_url, url, timeout): (label, host) for label, host, url in DBD_DIAG_ENDPOINTS}
        for fut in as_completed(futs):
            label, host = futs[fut]
            try:
                ok, info = fut.result()
            except Exception as e:
                ok, info = False, str(e)
            checks.append({"label": label, "host": host, "ok": ok, "info": info})
    order = {host: idx for idx, (_, host, _) in enumerate(DBD_DIAG_ENDPOINTS)}
    checks.sort(key=lambda item: order.get(item["host"], 99))

    cdn_blocked = [c for c in checks if c["host"] in ("deadbydaylight.com", "account.bhvr.com", "bhvr.com", "cdn.live.bhvrdbd.com") and not c["ok"]]
    match_blocked = [c for c in checks if c["host"] in ("brill.live.bhvrdbd.com", "steam.live.bhvrdbd.com", "gamelift.eu-central-1.amazonaws.com") and not c["ok"]]
    ok_count = sum(1 for c in checks if c["ok"])

    if not cdn_blocked and not match_blocked:
        verdict = (
            "Все узлы DbD, BHVR, EAC и AWS GameLift отвечают. Домены DbD/EAC добавлены в list-exclude.txt, "
            "поэтому Zapret не мешает авторизации и загрузке матчей."
        )
    elif cdn_blocked and not match_blocked:
        verdict = (
            "Провайдер блокирует/ограничивает CDN/Auth-узлы DbD. Попробуйте включить «Фикс DbD (hosts CDN/Auth)» "
            "или выберите другую стратегию DPI."
        )
    elif match_blocked:
        verdict = (
            "Заблокированы прямые AWS/GameLift IP игровых серверов провайдером (жёсткий IP-бан). "
            "DPI-обход (winws2) и hosts не меняют маршрут к IP игровых серверов - для таких матчей нужен VPN/WARP "
            "(например Unfit VPN VLESS)."
        )
    else:
        verdict = "Частичный доступ к серверам DbD."

    return {
        "checks": checks,
        "ok_count": ok_count,
        "total": len(checks),
        "cdn_blocked": bool(cdn_blocked),
        "match_blocked": bool(match_blocked),
        "verdict": verdict,
    }


def _ps_single_quote(value: str) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def get_defender_exclusion_targets() -> dict:
    paths: list[str] = []
    for candidate in (WORK_DIR, BIN_DIR, get_real_executable().parent):
        try:
            s = str(candidate.resolve())
        except Exception:
            s = str(candidate)
        if s and s not in paths:
            paths.append(s)
    procs = ["Unfit-Zapret.exe", "winws2.exe", "winws.exe"]
    return {"paths": paths, "processes": procs}


def get_defender_exclusion_status() -> dict:
    if not IS_WINDOWS:
        return {"supported": False, "ok": False, "excluded": False, "missing_paths": [], "error": "Только для Windows"}
    targets = get_defender_exclusion_targets()
    ps = (
        "$st = $null; $pref = $null\n"
        "try { $st = Get-MpComputerStatus | Select-Object AntivirusEnabled,RealTimeProtectionEnabled,IsTamperProtected } catch {}\n"
        "try { $pref = Get-MpPreference | Select-Object ExclusionPath,ExclusionProcess } catch {}\n"
        "@{ status = $st; pref = $pref } | ConvertTo-Json -Compress -Depth 4"
    )
    rc, out, err = _run_powershell(ps, timeout=12)
    if rc != 0 or not out:
        return {
            "supported": True,
            "ok": False,
            "excluded": False,
            "need_admin": not is_admin(),
            "missing_paths": targets["paths"],
            "error": err or "Защитник Windows недоступен или отключён другим антивирусом",
        }
    try:
        data = json.loads(out)
    except Exception:
        return {
            "supported": True,
            "ok": False,
            "excluded": False,
            "need_admin": not is_admin(),
            "missing_paths": targets["paths"],
            "error": "Не удалось прочитать настройки Защитника Windows",
        }
    st = data.get("status") or {}
    pref = data.get("pref") or {}
    raw_paths = pref.get("ExclusionPath") or []
    if isinstance(raw_paths, str):
        raw_paths = [raw_paths]
    raw_procs = pref.get("ExclusionProcess") or []
    if isinstance(raw_procs, str):
        raw_procs = [raw_procs]

    admin_locked = any("administrator" in str(x).lower() or "администратор" in str(x).lower() for x in raw_paths)
    norm_existing = {str(p).rstrip("\\/").lower() for p in raw_paths if p}
    work_norm = str(WORK_DIR.resolve()).rstrip("\\/").lower()
    missing = [p for p in targets["paths"] if p.rstrip("\\/").lower() not in norm_existing]
    excluded = (not admin_locked) and (len(missing) == 0 or work_norm in norm_existing)
    return {
        "supported": True,
        "ok": True,
        "excluded": excluded,
        "need_admin": admin_locked,
        "missing_paths": missing,
        "rt_enabled": bool(st.get("RealTimeProtectionEnabled", False)),
        "av_enabled": bool(st.get("AntivirusEnabled", False)),
        "tamper": bool(st.get("IsTamperProtected", False)),
        "error": "",
    }


def _apply_defender_exclusions(remove: bool = False) -> tuple[bool, str]:
    action_noun = "удаления" if remove else "добавления"
    if not IS_WINDOWS:
        return False, "Исключения Защитника Windows доступны только на Windows"
    if not is_admin():
        return False, f"Требуются права Администратора для {action_noun} исключений Защитника Windows"

    targets = get_defender_exclusion_targets()
    path_arr = "@(" + ", ".join(_ps_single_quote(p) for p in targets["paths"]) + ")"
    proc_arr = "@(" + ", ".join(_ps_single_quote(p) for p in targets["processes"]) + ")"
    cmdlet = "Remove-MpPreference" if remove else "Add-MpPreference"
    ps = (
        f"{cmdlet} -ExclusionPath {path_arr}\n"
        f"{cmdlet} -ExclusionProcess {proc_arr}\n"
        "Write-Output 'OK'"
    )
    rc, out, err = _run_powershell(ps, timeout=20)
    if rc != 0:
        detail = err or out or "неизвестная ошибка"
        return False, (
            f"Не удалось выполнить {cmdlet}: {detail}\n\n"
            "Возможно активен сторонний антивирус или политика безопасности. "
            "Откройте Защитник Windows и измените исключения вручную."
        )

    verify = get_defender_exclusion_status()
    if not remove and verify.get("ok") and not verify.get("need_admin") and not verify.get("excluded"):
        missing = ", ".join(verify.get("missing_paths") or [])
        return False, (
            f"Команда выполнена, но Защитник не подтвердил исключение ({missing}). "
            "Проверьте настройки вручную в Защитнике Windows."
        )
    if remove:
        return True, (
            "Исключения Защитника Windows для Unfit Zapret удалены:\n"
            + "\n".join(targets["paths"])
            + "\nПроцессы: "
            + ", ".join(targets["processes"])
        )
    return True, (
        "Папка программы и движок добавлены в исключения Защитника Windows:\n"
        + "\n".join(targets["paths"])
        + "\nПроцессы: "
        + ", ".join(targets["processes"])
    )


def add_defender_exclusions() -> tuple[bool, str]:
    return _apply_defender_exclusions(remove=False)


def remove_defender_exclusions() -> tuple[bool, str]:
    return _apply_defender_exclusions(remove=True)


FALLBACK_BLOB_FILES = (
    "ACTIVE_DISCORD_UDP.bin",
    "ACTIVE_GAME_UDP.bin",
    "quic_initial_4pda_to.bin",
    "quic_initial_5ka_ru.bin",
    "quic_initial_lemana_pro.bin",
    "quic_initial_rutube_ru.bin",
    "quic_initial_steam_chat_com.bin",
    "quic_initial_steamcommunity_com.bin",
    "quic_initial_steamstatic_com.bin",
    "quic_initial_tencent_com.bin",
    "quic_initial_www_google_com.bin",
    "quic_initial_www_google_com_2.bin",
    "quic_initial_www_google_com_3.bin",
    "stun.bin",
    "stun2.bin",
    "tls_clienthello_4pda_to.bin",
    "tls_clienthello_5ka_ru.bin",
    "tls_clienthello_awswaf_com.bin",
    "tls_clienthello_max_ru.bin",
    "tls_clienthello_sochi_park.bin",
    "tls_clienthello_steam_chat_com.bin",
    "tls_clienthello_steamstatic_com.bin",
    "tls_clienthello_teamspeak_com.bin",
    "tls_clienthello_www_google_com.bin",
    "tls_clienthello_www_google_com_2.bin",
    "tls_clienthello_www_google_com_3.bin",
    "tls_clienthello_www_sferum_ru.bin",
)

REQUIRED_LUA_FILES = (
    "blobs.lua",
    "quic-upgrade.lua",
    "unfit-protocols.lua",
    "wssize-compensate.lua",
    "wssize-retry.lua",
    "zapret-antidpi.lua",
    "zapret-auto.lua",
    "zapret-lib.lua",
    "zapret-obfs.lua",
)


def get_required_blob_files() -> list[str]:
    blobs_path = LUA_DIR / "blobs.lua"
    if blobs_path.is_file():
        try:
            txt = blobs_path.read_text(encoding="utf-8", errors="ignore")
            parsed = re.findall(r'=\s*"([^"]+\.bin)"', txt)
            if parsed:
                seen: list[str] = []
                for name in parsed:
                    if name not in seen:
                        seen.append(name)
                return seen
        except OSError:
            pass
    return list(FALLBACK_BLOB_FILES)


def get_integrity_manifest() -> list[tuple[str, Path, bool]]:
    manifest: list[tuple[str, Path, bool]] = []
    if IS_WINDOWS:
        is_x86 = (detect_arch() == "x86")
        drv = "WinDivert32.sys" if is_x86 else "WinDivert64.sys"
        req_bins = ("winws2.exe", "WinDivert.dll", drv, "cygwin1.dll") if is_x86 else ("winws2.exe", "winws.exe", "WinDivert.dll", drv, "cygwin1.dll")
        for fname in req_bins:
            manifest.append((f"bin/{fname}", BIN_DIR / fname, False))
    else:
        eng = get_engine_binary()
        manifest.append((f"bin/{eng.name}", eng, False))
        legacy_linux = BIN_DIR / f"nfqws-linux-{detect_arch()}"
        if legacy_linux.is_file() and legacy_linux != eng:
            manifest.append((f"bin/{legacy_linux.name}", legacy_linux, False))

    for blob in get_required_blob_files():
        manifest.append((f"bin/{blob}", BIN_DIR / blob, False))
    for lua_name in REQUIRED_LUA_FILES:
        manifest.append((f"lua/{lua_name}", LUA_DIR / lua_name, False))
    for list_name in REQUIRED_LIST_FILES:
        allow_empty = list_name.endswith("-user.txt")
        manifest.append((f"lists/{list_name}", LISTS_DIR / list_name, allow_empty))
    manifest.append(("lists/unfit-ip-db.json", IP_DB_FILE, False))
    manifest.append(("app_icon.ico", WORK_DIR / "app_icon.ico", False))
    return manifest


def _is_valid_asset_file(path: Path, allow_empty: bool = False) -> tuple[bool, str]:
    if not path.is_file():
        return False, "missing"
    try:
        size = path.stat().st_size
    except OSError:
        return False, "corrupted"
    if size == 0 and not allow_empty:
        return False, "corrupted"
    if path.suffix.lower() in (".exe", ".dll", ".sys"):
        try:
            with open(path, "rb") as f:
                if f.read(2) != b"MZ":
                    return False, "corrupted"
        except OSError:
            return False, "corrupted"
    elif path.suffix.lower() == ".json":
        try:
            parsed = json.loads(path.read_text(encoding="utf-8"))
            if not _is_valid_ip_db(parsed):
                return False, "corrupted"
        except Exception:
            return False, "corrupted"
    return True, "ok"


def check_files_integrity() -> dict:
    manifest = get_integrity_manifest()
    missing: list[str] = []
    corrupted: list[str] = []
    present = 0
    for rel, full_path, allow_empty in manifest:
        ok, status = _is_valid_asset_file(full_path, allow_empty=allow_empty)
        if ok:
            present += 1
        elif status == "missing":
            missing.append(rel)
        else:
            corrupted.append(rel)
    return {
        "ok": (len(missing) == 0 and len(corrupted) == 0),
        "total": len(manifest),
        "present": present,
        "missing": missing,
        "corrupted": corrupted,
    }


def _validate_repaired_asset(path: Path, expected_len: int) -> tuple[bool, str]:
    ok, status = _is_valid_asset_file(path, allow_empty=False)
    if not ok:
        path.unlink(missing_ok=True)
        return False, f"Файл повреждён ({status})"
    if expected_len > 0 and path.stat().st_size < expected_len:
        path.unlink(missing_ok=True)
        return False, "Файл скачан не полностью"
    return True, ""


def repair_missing_files(
    progress_cb: Optional[Callable[[int, int, str], None]] = None,
) -> tuple[bool, str, dict]:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    LUA_DIR.mkdir(parents=True, exist_ok=True)
    LISTS_DIR.mkdir(parents=True, exist_ok=True)

    before = check_files_integrity()
    to_fix = before["missing"] + before["corrupted"]
    if not to_fix:
        return True, f"Все файлы целы ({before['present']}/{before['total']}). Повреждений не найдено.", before

    manifest_map = {rel: (full_path, allow_empty) for rel, full_path, allow_empty in get_integrity_manifest()}
    need_stop = any(rel.startswith("bin/") and (rel.endswith((".exe", ".dll", ".sys")) or "nfqws" in rel) for rel in to_fix)
    if need_stop and is_winws_running():
        kill_winws(timeout=2.0)
        cleanup_windivert()

    emb_zip = get_embedded_assets_zip()
    zf: Optional[zipfile.ZipFile] = None
    if emb_zip is not None and emb_zip.is_file():
        try:
            zf = zipfile.ZipFile(emb_zip, "r")
        except Exception:
            zf = None

    restored: list[str] = []
    failed: list[str] = []
    raw_base = f"https://raw.githubusercontent.com/{GITHUB_OWNER}/{GITHUB_REPO}/main/"

    try:
        total = len(to_fix)
        for idx, rel in enumerate(to_fix, 1):
            dst, allow_empty = manifest_map[rel]
            dst.parent.mkdir(parents=True, exist_ok=True)
            if progress_cb:
                progress_cb(idx, total, f"Восстановление {rel} ({idx}/{total})...")
            done_one = False
            if zf is not None:
                try:
                    data = zf.read(rel)
                    dst.write_bytes(data)
                    ok_val, _ = _is_valid_asset_file(dst, allow_empty=allow_empty)
                    if ok_val:
                        done_one = True
                except Exception:
                    done_one = False
            if not done_one:
                tmp_dst = dst.with_name(dst.name + ".repair.tmp")
                tmp_dst.unlink(missing_ok=True)
                ok_dl, _ = _download_with_fallback(
                    raw_base + rel,
                    tmp_dst,
                    None,
                    None,
                    _validate_repaired_asset,
                )
                if ok_dl and tmp_dst.is_file():
                    try:
                        tmp_dst.replace(dst)
                        done_one = True
                    except OSError:
                        try:
                            shutil.copy2(tmp_dst, dst)
                            tmp_dst.unlink(missing_ok=True)
                            done_one = True
                        except OSError:
                            pass
                tmp_dst.unlink(missing_ok=True)
            if done_one:
                if IS_LINUX and rel.startswith("bin/") and ("nfqws" in dst.name):
                    try:
                        os.chmod(dst, 0o755)
                    except OSError:
                        pass
                restored.append(rel)
            else:
                failed.append(rel)
    finally:
        if zf is not None:
            try:
                zf.close()
            except Exception:
                pass

    after = check_files_integrity()
    if failed:
        return (
            False,
            f"Восстановлено: {len(restored)}, не удалось восстановить: {len(failed)} ({', '.join(failed[:5])}). "
            "Если файлы удаляет антивирус, сначала добавьте папку в исключения Защитника.",
            after,
        )
    return True, f"Восстановлено файлов: {len(restored)}. Целостность: {after['present']}/{after['total']} OK.", after

