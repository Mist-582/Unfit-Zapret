from __future__ import annotations

import math
import os
import random
import sys
from pathlib import Path

# Автозапуск без загрузки PyQt6
if "--background" in sys.argv[1:]:
    import zapret_core
    if not zapret_core.is_admin():
        zapret_core.relaunch_as_admin()
        sys.exit(0)
    sys.exit(zapret_core.run_autorun_background())

if "--stop" in sys.argv[1:]:
    import zapret_core
    if zapret_core.IS_LINUX and not zapret_core.is_admin():
        zapret_core.relaunch_as_admin()
        sys.exit(0)
    zapret_core.kill_winws()
    zapret_core.stop_tg_proxy_detached()
    sys.exit(0)

if "--tg-proxy" in sys.argv[1:]:
    import tg_proxy
    sys.exit(tg_proxy.run_standalone_from_config())

import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from PyQt6.QtCore import (
    QEvent,
    QObject,
    QPointF,
    QRectF,
    Qt,
    QTimer,
    QUrl,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QConicalGradient,
    QCursor,
    QDesktopServices,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPalette,
    QPen,
    QPixmap,
    QPolygonF,
    QRadialGradient,
)
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QProxyStyle,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QScrollBar,
    QSpinBox,
    QStackedWidget,
    QStyle,
    QSystemTrayIcon,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import zapret_core as core
from tg_proxy import TgProxyService, probe_proxy


APP_TITLE = f"{core.APP_NAME} v{core.APP_VERSION}"
SINGLE_INSTANCE_KEY = "ZapretUltraStable_SingleInstance_v2"


def make_round_avatar(raw_bytes: bytes, size: int = 52) -> QPixmap | None:
    src = QPixmap()
    if not src.loadFromData(raw_bytes):
        return None
    scaled = src.scaled(
        size,
        size,
        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation,
    )
    out = QPixmap(size, size)
    out.fill(Qt.GlobalColor.transparent)
    p = QPainter(out)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    clip = QPainterPath()
    clip.addEllipse(QRectF(2.0, 2.0, size - 4.0, size - 4.0))
    p.setClipPath(clip)
    x_off = (size - scaled.width()) // 2
    y_off = (size - scaled.height()) // 2
    p.drawPixmap(x_off, y_off, scaled)

    p.setClipping(False)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(QColor("#FF1E42"), 2.0))
    p.drawEllipse(QRectF(1.5, 1.5, size - 3.0, size - 3.0))
    p.end()
    return out


def create_demon_crest_icon(active: bool = False, size: int = 128) -> QIcon:
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)

    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    s = float(size)
    cx, cy = s * 0.5, s * 0.5

    bg_grad = QRadialGradient(cx, cy, s * 0.48)
    if active:
        bg_grad.setColorAt(0.0, QColor("#2D0716"))
        bg_grad.setColorAt(0.7, QColor("#16081C"))
        bg_grad.setColorAt(1.0, QColor("#09050D"))
    else:
        bg_grad.setColorAt(0.0, QColor("#1D0E29"))
        bg_grad.setColorAt(0.75, QColor("#110917"))
        bg_grad.setColorAt(1.0, QColor("#08050C"))

    p.setBrush(bg_grad)
    ring_color = QColor("#FF1E42" if active else "#9333EA")
    p.setPen(QPen(ring_color, max(2.0, s * 0.045)))
    p.drawEllipse(QRectF(s * 0.06, s * 0.06, s * 0.88, s * 0.88))

    inner_pen = QPen(QColor("#FBBF24" if active else "#7E22CE"), max(1.2, s * 0.02))
    p.setPen(inner_pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawEllipse(QRectF(s * 0.14, s * 0.14, s * 0.72, s * 0.72))

    tick_pen = QPen(QColor("#FF4D6D" if active else "#A855F7"), max(1.2, s * 0.025))
    tick_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(tick_pen)
    for k in range(8):
        ang = math.radians(k * 45.0)
        x1 = cx + math.cos(ang) * (s * 0.36)
        y1 = cy + math.sin(ang) * (s * 0.36)
        x2 = cx + math.cos(ang) * (s * 0.43)
        y2 = cy + math.sin(ang) * (s * 0.43)
        p.drawLine(QPointF(x1, y1), QPointF(x2, y2))

    crest = QPainterPath()
    crest.moveTo(s * 0.25, s * 0.27)
    crest.lineTo(s * 0.38, s * 0.37)
    crest.lineTo(s * 0.50, s * 0.20)
    crest.lineTo(s * 0.62, s * 0.37)
    crest.lineTo(s * 0.75, s * 0.27)
    crest.lineTo(s * 0.69, s * 0.61)
    crest.quadTo(s * 0.50, s * 0.83, s * 0.50, s * 0.83)
    crest.quadTo(s * 0.50, s * 0.83, s * 0.31, s * 0.61)
    crest.closeSubpath()

    crest_grad = QLinearGradient(s * 0.25, s * 0.20, s * 0.75, s * 0.82)
    if active:
        crest_grad.setColorAt(0.0, QColor("#FF1E42"))
        crest_grad.setColorAt(0.55, QColor("#B91C1C"))
        crest_grad.setColorAt(1.0, QColor("#7C3AED"))
    else:
        crest_grad.setColorAt(0.0, QColor("#A855F7"))
        crest_grad.setColorAt(0.55, QColor("#581C87"))
        crest_grad.setColorAt(1.0, QColor("#9F1239"))

    p.setBrush(crest_grad)
    p.setPen(QPen(QColor("#FDE68A" if active else "#E9D5FF"), max(1.4, s * 0.025)))
    p.drawPath(crest)

    eye_outer = QPainterPath()
    eye_outer.moveTo(s * 0.34, s * 0.53)
    eye_outer.quadTo(s * 0.50, s * 0.41, s * 0.66, s * 0.53)
    eye_outer.quadTo(s * 0.50, s * 0.65, s * 0.34, s * 0.53)
    eye_outer.closeSubpath()
    p.setBrush(QColor("#0B0610"))
    p.setPen(QPen(QColor("#FBBF24" if active else "#C084FC"), max(1.2, s * 0.02)))
    p.drawPath(eye_outer)

    iris_grad = QRadialGradient(cx, s * 0.53, s * 0.08)
    iris_grad.setColorAt(0.0, QColor("#FEF08A" if active else "#F472B6"))
    iris_grad.setColorAt(0.5, QColor("#FF1E42"))
    iris_grad.setColorAt(1.0, QColor("#7F1D1D"))
    p.setBrush(iris_grad)
    p.setPen(Qt.PenStyle.NoPen)
    p.drawEllipse(QPointF(cx, s * 0.53), s * 0.075, s * 0.075)

    p.setBrush(QColor("#09040C"))
    p.drawEllipse(QPointF(cx, s * 0.53), s * 0.022, s * 0.058)

    p.end()
    return QIcon(pm)


def create_demon_cursors() -> dict[str, QCursor]:
    pm_arrow = QPixmap(32, 32)
    pm_arrow.fill(Qt.GlobalColor.transparent)
    pa = QPainter(pm_arrow)
    pa.setRenderHint(QPainter.RenderHint.Antialiasing)

    blade = QPolygonF([
        QPointF(3.0, 2.0),
        QPointF(21.0, 14.0),
        QPointF(13.5, 16.0),
        QPointF(17.5, 25.5),
        QPointF(14.5, 27.0),
        QPointF(10.0, 17.5),
        QPointF(4.5, 23.0),
    ])
    grad_b = QLinearGradient(3, 2, 20, 26)
    grad_b.setColorAt(0.0, QColor("#FF2A4B"))
    grad_b.setColorAt(0.5, QColor("#4C0519"))
    grad_b.setColorAt(1.0, QColor("#1E0B2B"))
    pa.setBrush(grad_b)
    pa.setPen(QPen(QColor("#FFE4E6"), 1.3))
    pa.drawPolygon(blade)

    pa.setPen(QPen(QColor("#FBBF24"), 1.2))
    pa.drawLine(QPointF(4.5, 4.0), QPointF(12.2, 14.5))
    pa.end()

    pm_ptr = QPixmap(32, 32)
    pm_ptr.fill(Qt.GlobalColor.transparent)
    pp = QPainter(pm_ptr)
    pp.setRenderHint(QPainter.RenderHint.Antialiasing)

    glow = QRadialGradient(5.0, 4.0, 9.0)
    glow.setColorAt(0.0, QColor(255, 42, 75, 190))
    glow.setColorAt(0.6, QColor(147, 51, 234, 90))
    glow.setColorAt(1.0, QColor(0, 0, 0, 0))
    pp.setBrush(glow)
    pp.setPen(Qt.PenStyle.NoPen)
    pp.drawEllipse(QPointF(5.0, 4.0), 9.0, 9.0)

    ptr_poly = QPolygonF([
        QPointF(4.0, 3.0),
        QPointF(22.0, 13.0),
        QPointF(14.0, 16.5),
        QPointF(19.0, 26.0),
        QPointF(15.5, 28.0),
        QPointF(10.5, 18.5),
        QPointF(5.0, 24.0),
    ])
    grad_p = QLinearGradient(4, 3, 22, 27)
    grad_p.setColorAt(0.0, QColor("#FDE047"))
    grad_p.setColorAt(0.45, QColor("#FF1E42"))
    grad_p.setColorAt(1.0, QColor("#9333EA"))
    pp.setBrush(grad_p)
    pp.setPen(QPen(QColor("#FFFBEB"), 1.4))
    pp.drawPolygon(ptr_poly)
    pp.end()

    pm_ibeam = QPixmap(24, 28)
    pm_ibeam.fill(Qt.GlobalColor.transparent)
    pi = QPainter(pm_ibeam)
    pi.setRenderHint(QPainter.RenderHint.Antialiasing)
    pi.setPen(QPen(QColor("#140814"), 3.6))
    pi.drawLine(12, 4, 12, 24)
    pi.drawLine(8, 4, 16, 4)
    pi.drawLine(8, 24, 16, 24)
    pi.setPen(QPen(QColor("#FF3355"), 1.8))
    pi.drawLine(12, 4, 12, 24)
    pi.setPen(QPen(QColor("#FBBF24"), 1.8))
    pi.drawLine(8, 4, 16, 4)
    pi.drawLine(8, 24, 16, 24)
    pi.end()

    return {
        "arrow": QCursor(pm_arrow, 3, 2),
        "pointer": QCursor(pm_ptr, 4, 3),
        "ibeam": QCursor(pm_ibeam, 12, 14),
    }


class DemonAuraWidget(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("RootWidget")
        self._phase = 0.0
        self._active_mode = False

        rng = random.Random(42)
        self._particles = [
            {
                "x": rng.random(),
                "y": rng.random(),
                "vy": 0.0012 + rng.random() * 0.0022,
                "vx": (rng.random() - 0.5) * 0.0008,
                "r": 1.3 + rng.random() * 2.4,
                "kind": rng.choice(["crimson", "crimson", "violet", "gold"]),
                "offset": rng.random() * 6.28,
            }
            for _ in range(26)
        ]

        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._tick)
        self._anim_timer.start(36)

    def set_active_mode(self, active: bool):
        if self._active_mode != active:
            self._active_mode = active
            self.update()

    def set_paused(self, paused: bool):
        if paused:
            self._anim_timer.stop()
        elif not self._anim_timer.isActive():
            self._anim_timer.start(36)

    def _tick(self):
        speed = 0.028 if self._active_mode else 0.014
        self._phase = (self._phase + speed) % (math.pi * 200)
        for pt in self._particles:
            pt["y"] -= pt["vy"] * (1.45 if self._active_mode else 0.85)
            pt["x"] += pt["vx"] + math.sin(self._phase + pt["offset"]) * 0.00035
            if pt["y"] < -0.05:
                pt["y"] = 1.05
            if pt["x"] < -0.05:
                pt["x"] = 1.05
            elif pt["x"] > 1.05:
                pt["x"] = -0.05
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = float(self.width()), float(self.height())

        base_grad = QLinearGradient(0, 0, w, h)
        base_grad.setColorAt(0.0, QColor("#08060D"))
        base_grad.setColorAt(0.55, QColor("#0E0816"))
        base_grad.setColorAt(1.0, QColor("#120713"))
        p.fillRect(self.rect(), base_grad)

        pulse1 = 0.5 + 0.5 * math.sin(self._phase * 0.9)
        pulse2 = 0.5 + 0.5 * math.cos(self._phase * 0.7)

        crimson_alpha = int((48 if self._active_mode else 26) + pulse1 * (28 if self._active_mode else 14))
        violet_alpha = int((38 if self._active_mode else 28) + pulse2 * 22)

        g1 = QRadialGradient(w * (0.78 + 0.04 * math.sin(self._phase * 0.4)), h * 0.22, max(w, h) * 0.55)
        g1.setColorAt(0.0, QColor(220, 20, 60, crimson_alpha))
        g1.setColorAt(0.55, QColor(120, 10, 45, crimson_alpha // 3))
        g1.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.fillRect(self.rect(), g1)

        g2 = QRadialGradient(w * 0.28, h * (0.82 + 0.03 * math.cos(self._phase * 0.5)), max(w, h) * 0.52)
        g2.setColorAt(0.0, QColor(124, 58, 237, violet_alpha))
        g2.setColorAt(0.6, QColor(76, 29, 149, violet_alpha // 3))
        g2.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.fillRect(self.rect(), g2)

        cx, cy = w * 0.74, h * 0.62
        radius = min(w, h) * 0.36
        circle_alpha = int((32 if self._active_mode else 16) + pulse1 * 14)

        p.save()
        p.translate(cx, cy)
        p.rotate(math.degrees(self._phase * 0.25))

        ring_col = QColor(255, 30, 66, circle_alpha) if self._active_mode else QColor(147, 51, 234, circle_alpha)
        gold_col = QColor(251, 191, 36, int(circle_alpha * 0.75))

        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(ring_col, 1.4))
        p.drawEllipse(QPointF(0, 0), radius, radius)
        p.drawEllipse(QPointF(0, 0), radius * 0.84, radius * 0.84)

        for i in range(16):
            ang = math.radians(i * 22.5)
            p.drawLine(
                QPointF(math.cos(ang) * radius * 0.84, math.sin(ang) * radius * 0.84),
                QPointF(math.cos(ang) * radius, math.sin(ang) * radius),
            )

        p.rotate(math.degrees(-self._phase * 0.55))
        p.setPen(QPen(gold_col, 1.1))
        for offset_deg in (0.0, 60.0):
            tri = QPolygonF([
                QPointF(
                    math.cos(math.radians(offset_deg + k * 120.0)) * radius * 0.80,
                    math.sin(math.radians(offset_deg + k * 120.0)) * radius * 0.80,
                )
                for k in range(3)
            ])
            p.drawPolygon(tri)
        p.restore()

        for pt in self._particles:
            px, py = pt["x"] * w, pt["y"] * h
            twinkle = 0.45 + 0.55 * math.sin(self._phase * 2.2 + pt["offset"])
            alpha = int((140 if self._active_mode else 80) * twinkle)
            if pt["kind"] == "crimson":
                col = QColor(255, 42, 75, alpha)
            elif pt["kind"] == "gold":
                col = QColor(251, 191, 36, alpha)
            else:
                col = QColor(168, 85, 247, alpha)
            p.setBrush(col)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(px, py), pt["r"], pt["r"])

        p.end()


# threading.Thread + QObject сигналы (для Nuitka)
class SimpleWorker(QObject):
    finished_res = pyqtSignal(object)

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs

    def start(self):
        t = threading.Thread(target=self._run, daemon=True)
        t.start()

    def _run(self):
        try:
            res = self.fn(*self.args, **self.kwargs)
            self.finished_res.emit((True, res))
        except Exception as e:
            self.finished_res.emit((False, str(e)))


class UpdateWorker(QObject):
    progress = pyqtSignal(int, int, str)
    finished_res = pyqtSignal(bool, str)

    def __init__(self, asset_url: str):
        super().__init__()
        self.asset_url = asset_url
        self.cancel_event = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def cancel(self):
        self.cancel_event.set()

    def _run(self):
        try:
            ok, msg = core.download_and_apply_update(
                self.asset_url,
                progress_cb=self.progress.emit,
                cancel_event=self.cancel_event,
            )
            self.finished_res.emit(bool(ok), str(msg))
        except Exception as e:
            self.finished_res.emit(False, str(e))


class UpdateChoiceDialog(QDialog):
    def __init__(self, latest_ver: str, current_ver: str, can_auto_update: bool, parent: QWidget | None = None):
        super().__init__(parent)
        self.choice = "decline"
        self.setWindowTitle("Доступно обновление")
        self.setModal(True)
        self.setMinimumWidth(460)
        self.setStyleSheet(
            "QDialog { background-color: #12091B; border: 1px solid #3D1C44; border-radius: 12px; }"
            "QLabel { background: transparent; }"
        )

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 22, 24, 22)
        root.setSpacing(12)

        badge = QLabel("ДОСТУПНО ОБНОВЛЕНИЕ")
        badge.setStyleSheet("color: #FBBF24; font-size: 11px; font-weight: 800; letter-spacing: 0.8px;")
        root.addWidget(badge)

        ver_txt = f"v{latest_ver}" if latest_ver else "Новая версия"
        title = QLabel(f"Unfit Zapret {ver_txt}")
        title.setStyleSheet("color: #FFF5F7; font-size: 20px; font-weight: 800;")
        root.addWidget(title)

        sub = QLabel(f"Установлена версия: v{current_ver}")
        sub.setStyleSheet("color: #A79AB8; font-size: 12px; font-weight: 600;")
        root.addWidget(sub)

        desc_txt = (
            "Автообновление скачает пакет с GitHub, обновит файлы программы с сохранением "
            "ваших настроек (zapret_config.json) и пользовательских списков (*-user.txt), "
            "после чего автоматически перезапустит приложение."
            if can_auto_update
            else "Для текущей платформы или запуска из исходников выберите «Перейти на GitHub», "
            "чтобы скачать свежий пакет релиза вручную."
        )
        desc = QLabel(desc_txt)
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #E2D9F0; font-size: 13px; line-height: 1.4;")
        root.addWidget(desc)

        root.addSpacing(4)

        if can_auto_update:
            btn_install = QPushButton("Установить обновление", objectName="PrimaryStart")
            btn_install.setMinimumHeight(42)
            btn_install.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_install.clicked.connect(lambda: self._pick("install"))
            root.addWidget(btn_install)
            btn_install.setDefault(True)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(10)

        btn_gh = QPushButton("Перейти на GitHub", objectName="PrimaryStart" if not can_auto_update else "SecondaryBtn")
        btn_gh.setMinimumHeight(38)
        btn_gh.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_gh.clicked.connect(lambda: self._pick("github"))
        if not can_auto_update:
            btn_gh.setDefault(True)

        btn_decline = QPushButton("Отказаться", objectName="SecondaryBtn")
        btn_decline.setMinimumHeight(38)
        btn_decline.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_decline.clicked.connect(lambda: self._pick("decline"))

        bottom_row.addWidget(btn_gh, 1)
        bottom_row.addWidget(btn_decline, 1)
        root.addLayout(bottom_row)

    def _pick(self, choice: str):
        self.choice = choice
        self.accept() if choice != "decline" else self.reject()


class AutoTuneWorker(QObject):
    step_started = pyqtSignal(int, int, str)
    step_result = pyqtSignal(int, bool, bool, bool, str)
    finished_all = pyqtSignal(list, bool)
    log_msg = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._stop_requested = False
        self._thread: threading.Thread | None = None

    def isRunning(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def request_stop(self):
        self._stop_requested = True

    def _run(self):
        results = []
        aborted_by_error = False
        try:
            core.ensure_files_exist()
            ok_stop, _, stop_msg = core.stop_bypass_for_autotune()
            if stop_msg:
                self.log_msg.emit(f"[Тюнер] {stop_msg}" if ok_stop else f"[ОШИБКА] {stop_msg}")
            if not ok_stop:
                aborted_by_error = True
                return
            for cw in core.detect_network_conflicts():
                self.log_msg.emit(f"[ВНИМАНИЕ] {cw}")

            engine_bin = core.get_engine_binary()
            engine_name = engine_bin.name
            if not engine_bin.exists():
                self.log_msg.emit(f"[ОШИБКА] {engine_name} не найден в {core.BIN_DIR}")
                aborted_by_error = True
                return

            if core.IS_LINUX:
                fw_ok, fw_err = core.setup_linux_firewall("443,19294-19344,50000-50100")
                if not fw_ok:
                    self.log_msg.emit(f"[ОШИБКА] {fw_err}")
                    aborted_by_error = True
                    return

            hosts_st = core.get_discord_hosts_status()
            if hosts_st["enabled"] and not hosts_st.get("has_gateway"):
                self.log_msg.emit(
                    "[ВНИМАНИЕ] В hosts нет gateway.discord.gg — нажмите «Обновить IP» на Главной (или перезапустите приложение)."
                )
            media_probe_ip = None
            if not hosts_st["enabled"]:
                cands = core.probe_discord_hosts_ips(timeout=1.5, max_ips=1)
                if cands:
                    media_probe_ip = cands[0]
                    self.log_msg.emit(
                        f"[Тюнер] Фикс hosts отключён: DS Media проверяется через доступный Cloudflare IP ({media_probe_ip})"
                    )

            cur_cfg = core.load_config()
            if not cur_cfg.get("dns_enabled", False):
                self.log_msg.emit(
                    "[Подсказка] Умный DNS сейчас выключен — если YouTube/Discord не пробивает, включите «Умный DNS» (DoH) на Главной."
                )
            ws_mode = str(cur_cfg.get("youtube_ws_mode", "ws-fixer-tcp") or "ws-fixer-tcp")
            user_sni = str(cur_cfg.get("fake_sni", "www.sferum.ru") or "www.sferum.ru")
            if user_sni in ("www.google.com", "google.com"):
                self.log_msg.emit(
                    f"[ВНИМАНИЕ] В настройках выбран Fake SNI «{user_sni}» — на российских провайдерах лучше работает www.sferum.ru или ozon.ru (Настройки -> Fake TLS SNI)."
                )
            test_cfg = {
                "fake_sni": user_sni,
                "udp_mode": "narrow",
                "discord_strategy_index": 0,
                "youtube_ws_mode": ws_mode,
                "tg_dpi_bypass": True,
            }
            proc_env = {**os.environ, "EXEDIR": str(core.WORK_DIR)}
            total = len(core.STRATEGIES)

            for idx, item in enumerate(core.STRATEGIES, 1):
                if self._stop_requested:
                    break

                strat = item["args"]
                self.step_started.emit(idx, total, item["name"])
                self.log_msg.emit(f"[Тюнер {idx}/{total}] Тестируем: {item['name']}...")

                if core.is_winws_running():
                    core.kill_winws(timeout=2.0, unload_driver=False)
                    time.sleep(0.2)
                if core.is_winws_running():
                    self.log_msg.emit("[ОШИБКА] Сторонний процесс winws не остановился — подбор прерван, чтобы не искажать результаты.")
                    aborted_by_error = True
                    break

                cmd = core.get_winws_args(strat, test_cfg)
                popen_kw = (
                    {"creationflags": core.CREATE_NO_WINDOW}
                    if core.IS_WINDOWS
                    else {"start_new_session": True}
                )
                proc = None
                aborted = False
                spawn_err = None
                for attempt in range(2):
                    proc = None
                    spawn_err = None
                    try:
                        proc = subprocess.Popen(
                            cmd,
                            stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.PIPE,
                            cwd=str(core.BIN_DIR),
                            env=proc_env,
                            **popen_kw,
                        )
                    except Exception as e:
                        spawn_err = e
                        break

                    for _ in range(11):
                        if self._stop_requested:
                            aborted = True
                            break
                        if proc.poll() is not None:
                            break
                        time.sleep(0.2)

                    if aborted or proc.poll() is None:
                        break
                    if attempt == 0:
                        core.cleanup_windivert()
                        if core.IS_LINUX:
                            core.setup_linux_firewall("443,19294-19344,50000-50100")
                        time.sleep(0.5)

                if spawn_err is not None:
                    self.log_msg.emit(f"  [Ошибка запуска] {spawn_err}")
                    results.append({"index": idx, "strategy": strat, "yt": False, "ds": False, "cdn": False, "note": "Ошибка запуска"})
                    self.step_result.emit(idx, False, False, False, "Ошибка запуска")
                    continue

                if aborted:
                    try:
                        if proc is not None:
                            proc.kill()
                            proc.wait(timeout=2)
                    except Exception:
                        pass
                    core.kill_winws()
                    break

                if proc is None or proc.poll() is not None:
                    err_txt = ""
                    try:
                        if proc is not None and proc.stderr:
                            err_txt = proc.stderr.read().decode("utf-8", errors="ignore").strip()
                    except Exception:
                        pass
                    note = "Упал"
                    self.log_msg.emit(f"  [{engine_name} упал] {err_txt[:100] if err_txt else 'без текста ошибки'}")
                    results.append({"index": idx, "strategy": strat, "yt": False, "ds": False, "cdn": False, "note": note})
                    self.step_result.emit(idx, False, False, False, note)
                    core.cleanup_windivert()
                    if core.IS_LINUX:
                        core.setup_linux_firewall("443,19294-19344,50000-50100")
                    time.sleep(0.3)
                    continue

                with ThreadPoolExecutor(max_workers=4) as pool:
                    f_yt = pool.submit(core.check_url, "https://www.youtube.com", 6)
                    f_ds = pool.submit(core.check_url, "https://discord.com/api/v10/gateway", 4)
                    f_gw = pool.submit(core.check_discord_gateway, 4)
                    media_resolve = ("media.discordapp.net", media_probe_ip) if media_probe_ip else None
                    f_cdn = pool.submit(core.check_url, "https://media.discordapp.net", 4, media_resolve)
                    yt_ok, yt_code = f_yt.result()
                    api_ok, ds_code = f_ds.result()
                    gw_ok, gw_code = f_gw.result()
                    cdn_ok, cdn_code = f_cdn.result()
                ds_ok = api_ok and gw_ok
                ds_log = f"API {ds_code} / GW {gw_code}"

                try:
                    proc.kill()
                    proc.wait(timeout=2)
                except Exception:
                    pass
                core.kill_winws(timeout=2.0, unload_driver=False)
                time.sleep(0.25)
                if core.IS_LINUX and idx < total and not self._stop_requested:
                    core.setup_linux_firewall("443,19294-19344,50000-50100")

                ok_cnt = int(yt_ok) + int(ds_ok) + int(cdn_ok)
                if ok_cnt == 3:
                    note = "Идеально"
                elif yt_ok and ds_ok:
                    note = "Отлично"
                elif ok_cnt == 2:
                    note = "Хорошо"
                elif ok_cnt == 1:
                    note = "Частично"
                else:
                    note = "Не пробило"

                self.log_msg.emit(
                    f"  -> YouTube: {'OK' if yt_ok else 'FAIL'} ({yt_code}) | Discord: {'OK' if ds_ok else 'FAIL'} ({ds_log}) | DS Media: {'OK' if cdn_ok else 'FAIL'} ({cdn_code})"
                )
                results.append({"index": idx, "strategy": strat, "yt": yt_ok, "ds": ds_ok, "cdn": cdn_ok, "note": note})
                self.step_result.emit(idx, yt_ok, ds_ok, cdn_ok, note)
        except Exception as e:
            aborted_by_error = True
            self.log_msg.emit(f"[ОШИБКА] Сбой авто-тюнинга: {e}")
        finally:
            try:
                core.kill_winws(timeout=2.5, unload_driver=True)
            except Exception:
                pass
            self.finished_all.emit(results, self._stop_requested or aborted_by_error)


class SmoothScrollArea(QScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._target = 0
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._step)
        vbar = self.verticalScrollBar()
        vbar.setSingleStep(24)
        vbar.sliderPressed.connect(self._cancel_anim)
        vbar.actionTriggered.connect(self._on_action)

    def _cancel_anim(self):
        if self._timer.isActive():
            self._timer.stop()
        self._target = self.verticalScrollBar().value()

    def _on_action(self, action: int):
        self._cancel_anim()

    def wheelEvent(self, event):
        vbar = self.verticalScrollBar()
        if vbar.maximum() <= vbar.minimum():
            super().wheelEvent(event)
            return
        px = event.pixelDelta().y()
        delta = px if px != 0 else round(event.angleDelta().y() * 0.65)
        if delta == 0:
            super().wheelEvent(event)
            return
        base = self._target if self._timer.isActive() else vbar.value()
        self._target = max(vbar.minimum(), min(vbar.maximum(), base - delta))
        if not self._timer.isActive():
            self._timer.start()
        event.accept()

    def _step(self):
        vbar = self.verticalScrollBar()
        cur = vbar.value()
        diff = self._target - cur
        if abs(diff) <= 1:
            vbar.setValue(self._target)
            self._timer.stop()
            return
        step = diff * 0.28
        nxt = cur + (math.ceil(step) if step > 0 else math.floor(step))
        if nxt == cur:
            nxt = cur + (1 if diff > 0 else -1)
        vbar.setValue(nxt)


def _build_dark_palette() -> QPalette:
    pal = QPalette()
    roles = {
        QPalette.ColorRole.Window: "#100918",
        QPalette.ColorRole.WindowText: "#F3EEFA",
        QPalette.ColorRole.Base: "#0D0814",
        QPalette.ColorRole.AlternateBase: "#170E24",
        QPalette.ColorRole.ToolTipBase: "#1A0F29",
        QPalette.ColorRole.ToolTipText: "#F8F5FF",
        QPalette.ColorRole.PlaceholderText: "#8B7C9E",
        QPalette.ColorRole.Text: "#F3EEFA",
        QPalette.ColorRole.Button: "#1E132C",
        QPalette.ColorRole.ButtonText: "#F3EEFA",
        QPalette.ColorRole.BrightText: "#FFFFFF",
        QPalette.ColorRole.Link: "#F472B6",
        QPalette.ColorRole.Highlight: "#BE123C",
        QPalette.ColorRole.HighlightedText: "#FFFFFF",
    }
    for role, hx in roles.items():
        pal.setColor(role, QColor(hx))
    for role in (QPalette.ColorRole.WindowText, QPalette.ColorRole.Text, QPalette.ColorRole.ButtonText):
        pal.setColor(QPalette.ColorGroup.Disabled, role, QColor("#6B5B7B"))
    return pal


class DemonDarkStyle(QProxyStyle):
    def __init__(self):
        super().__init__("Fusion")

    def pixelMetric(self, metric, option=None, widget=None):
        if metric in (
            QStyle.PixelMetric.PM_IndicatorWidth,
            QStyle.PixelMetric.PM_IndicatorHeight,
            QStyle.PixelMetric.PM_ExclusiveIndicatorWidth,
            QStyle.PixelMetric.PM_ExclusiveIndicatorHeight,
        ):
            return 17
        return super().pixelMetric(metric, option, widget)

    def drawPrimitive(self, element, option, painter, widget=None):
        if element == QStyle.PrimitiveElement.PE_IndicatorCheckBox:
            r = QRectF(option.rect).adjusted(1.5, 1.5, -1.5, -1.5)
            enabled = bool(option.state & QStyle.StateFlag.State_Enabled)
            checked = bool(option.state & QStyle.StateFlag.State_On)
            hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            if checked:
                fill = QColor("#E11D48" if enabled else "#5B2135")
                border = QColor("#FB7185" if enabled else "#7F4B5D")
            else:
                fill = QColor("#120A1E" if enabled else "#181022")
                border = QColor("#FF1E42" if (hovered and enabled) else ("#6D3B82" if enabled else "#3A2745"))
            painter.setBrush(fill)
            painter.setPen(QPen(border, 1.5))
            painter.drawRoundedRect(r, 4.0, 4.0)
            if checked:
                ck = QPen(QColor("#FFFFFF" if enabled else "#D1C4D9"), 2.1)
                ck.setCapStyle(Qt.PenCapStyle.RoundCap)
                ck.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
                painter.setPen(ck)
                painter.drawPolyline(
                    QPolygonF([
                        QPointF(r.left() + r.width() * 0.22, r.top() + r.height() * 0.52),
                        QPointF(r.left() + r.width() * 0.44, r.top() + r.height() * 0.74),
                        QPointF(r.left() + r.width() * 0.80, r.top() + r.height() * 0.28),
                    ])
                )
            painter.restore()
            return
        if element == QStyle.PrimitiveElement.PE_IndicatorRadioButton:
            r = QRectF(option.rect).adjusted(1.5, 1.5, -1.5, -1.5)
            enabled = bool(option.state & QStyle.StateFlag.State_Enabled)
            checked = bool(option.state & QStyle.StateFlag.State_On)
            hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            if checked:
                fill = QColor("#2D0B1D" if enabled else "#1F1224")
                border = QColor("#FB7185" if enabled else "#6B4258")
            else:
                fill = QColor("#120A1E" if enabled else "#181022")
                border = QColor("#FF1E42" if (hovered and enabled) else ("#6D3B82" if enabled else "#3A2745"))
            painter.setBrush(fill)
            painter.setPen(QPen(border, 1.5))
            painter.drawEllipse(r)
            if checked:
                painter.setBrush(QColor("#FBBF24" if enabled else "#A88B4A"))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawEllipse(r.adjusted(4.0, 4.0, -4.0, -4.0))
            painter.restore()
            return
        super().drawPrimitive(element, option, painter, widget)


class _NoWheelFilter(QObject):
    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Wheel:
            if isinstance(obj, QComboBox) and not obj.view().isVisible():
                event.ignore()
                return True
            if isinstance(obj, QSpinBox) and not obj.hasFocus():
                event.ignore()
                return True
        return super().eventFilter(obj, event)


APP_STYLESHEET = """
QMainWindow {
    background-color: #08060D;
    color: #F3EEFA;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}

QWidget {
    color: #F3EEFA;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}

QDialog, QMessageBox {
    background-color: #12091B;
    color: #F3EEFA;
}

QMessageBox QLabel {
    color: #F3EEFA;
    background-color: transparent;
    font-size: 13px;
}

QToolTip {
    background-color: #1A0F29;
    color: #F8F5FF;
    border: 1px solid #7C3AED;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 12px;
}

QPushButton {
    background-color: #241536;
    color: #F8F5FF;
    border: 1px solid #5B2A6B;
    border-radius: 8px;
    padding: 7px 16px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #3A1944;
    border-color: #FF1E42;
    color: #FFFFFF;
}
QPushButton:pressed {
    background-color: #9F1239;
    border-color: #FB7185;
    color: #FFFFFF;
}
QPushButton:disabled {
    background-color: #1A1024;
    border-color: #2E1A3B;
    color: #6B5B7B;
}

QMessageBox QPushButton, QDialogButtonBox QPushButton {
    min-width: 82px;
    padding: 7px 18px;
}
QMessageBox QPushButton:default, QDialogButtonBox QPushButton:default {
    background-color: #7C3AED;
    border-color: #A855F7;
    color: #FFFFFF;
}

QScrollArea, QScrollArea > QWidget > QWidget {
    background-color: transparent;
}

QFrame#Sidebar {
    background-color: rgba(13, 8, 20, 225);
    border-right: 1px solid #321636;
}

QLabel#BrandTitle {
    color: #FFF1F2;
    font-size: 17px;
    font-weight: 800;
    letter-spacing: 1.5px;
}

QLabel#BrandSub {
    color: #F43F5E;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.1px;
}

QPushButton#NavBtn {
    background-color: transparent;
    color: #A79AB8;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 10px 14px;
    text-align: left;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#NavBtn:hover {
    background-color: rgba(255, 30, 66, 26);
    color: #FFE4E6;
    border: 1px solid rgba(255, 30, 66, 55);
}

QPushButton#NavBtn:checked {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(220, 20, 60, 75), stop:1 rgba(124, 58, 237, 45));
    color: #FFFFFF;
    border: 1px solid #FF1E42;
    border-left: 4px solid #FBBF24;
}

QFrame#Card {
    background-color: rgba(18, 12, 27, 212);
    border: 1px solid #35193D;
    border-radius: 14px;
}

QFrame#StatusBannerActive {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(127, 17, 46, 220), stop:0.6 rgba(46, 16, 66, 215), stop:1 rgba(20, 12, 32, 215));
    border: 1.5px solid #FF1E42;
    border-radius: 14px;
}

QFrame#StatusBannerStopped {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(25, 14, 34, 215), stop:1 rgba(16, 11, 24, 215));
    border: 1px solid #3F2147;
    border-radius: 14px;
}

QFrame#MiniCard {
    background-color: rgba(24, 15, 36, 205);
    border: 1px solid #3A1D44;
    border-radius: 10px;
}

QLabel#PageTitle {
    color: #FFF5F7;
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 0.3px;
}

QLabel#PageSub {
    color: #A79AB8;
    font-size: 12px;
}

QLabel#SectionTitle {
    color: #FDE68A;
    font-size: 14px;
    font-weight: 700;
}

QLabel#Muted {
    color: #A79AB8;
    font-size: 12px;
}

QPushButton#PrimaryStart {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #E11D48, stop:1 #9333EA);
    color: #FFFFFF;
    border: 1px solid #FB7185;
    border-radius: 10px;
    padding: 10px 18px;
    font-size: 13px;
    font-weight: 700;
}
QPushButton#PrimaryStart:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #FF1E42, stop:1 #A855F7);
    border-color: #FBBF24;
}
QPushButton#PrimaryStart:disabled {
    background-color: #2A162B;
    border-color: #3D203F;
    color: #7D6D8A;
}

QPushButton#DangerStop {
    background-color: #2B0D16;
    color: #FDA4AF;
    border: 1px solid #E11D48;
    border-radius: 10px;
    padding: 10px 18px;
    font-size: 13px;
    font-weight: 700;
}
QPushButton#DangerStop:hover {
    background-color: #9F1239;
    color: #FFFFFF;
    border-color: #FB7185;
}
QPushButton#DangerStop:disabled {
    background-color: #1E1019;
    border-color: #381A2A;
    color: #6E5668;
}

QPushButton#AccentBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7C3AED, stop:1 #C026D3);
    color: #FFFFFF;
    border: 1px solid #A855F7;
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 13px;
    font-weight: 700;
}
QPushButton#AccentBtn:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8B5CF6, stop:1 #E11D48);
    border-color: #FBBF24;
}
QPushButton#AccentBtn:disabled {
    background-color: #261638;
    border-color: #3A2254;
    color: #7D6D8A;
}

QPushButton#SecondaryBtn {
    background-color: rgba(30, 19, 44, 220);
    color: #F3EEFA;
    border: 1px solid #4A2557;
    border-radius: 10px;
    padding: 9px 16px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton#SecondaryBtn:hover {
    background-color: rgba(58, 25, 68, 235);
    border-color: #FF1E42;
    color: #FFFFFF;
}
QPushButton#SecondaryBtn:disabled {
    color: #6B5B7B;
    border-color: #2B1734;
}

QComboBox, QLineEdit, QSpinBox {
    background-color: rgba(12, 8, 19, 230);
    color: #F8F5FF;
    border: 1px solid #43204E;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px;
}
QComboBox:focus, QLineEdit:focus, QSpinBox:focus {
    border-color: #FF1E42;
}
QComboBox::drop-down {
    border: none;
    width: 26px;
}
QComboBox QAbstractItemView {
    background-color: #130B1D;
    color: #F8F5FF;
    border: 1px solid #FF1E42;
    selection-background-color: #9F1239;
    padding: 4px;
}

QRadioButton, QCheckBox {
    color: #EFE8F8;
    spacing: 8px;
    font-size: 13px;
}

QTableWidget {
    background-color: rgba(13, 8, 20, 220);
    alternate-background-color: rgba(22, 13, 33, 220);
    color: #F3EEFA;
    border: 1px solid #3A1C42;
    border-radius: 10px;
    gridline-color: #271330;
    selection-background-color: rgba(225, 29, 72, 110);
    selection-color: #FFFFFF;
}
QHeaderView::section {
    background-color: #190F26;
    color: #FDE68A;
    border: none;
    border-bottom: 1px solid #4A1E4E;
    padding: 8px 10px;
    font-weight: 700;
    font-size: 12px;
}

QProgressBar {
    background-color: #0D0814;
    border: 1px solid #3D1C44;
    border-radius: 7px;
    text-align: center;
    color: #FFFBEB;
    font-size: 11px;
    font-weight: 700;
    height: 18px;
}
QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #FF1E42, stop:0.55 #9333EA, stop:1 #FBBF24);
    border-radius: 6px;
}

QPlainTextEdit {
    background-color: rgba(10, 6, 15, 230);
    color: #E2D9F0;
    border: 1px solid #3A1C42;
    border-radius: 10px;
    padding: 10px;
    font-family: 'Consolas', 'Cascadia Mono', monospace;
    font-size: 12px;
}

QScrollBar:vertical {
    background: rgba(11, 7, 18, 180);
    width: 12px;
    margin: 2px 1px 2px 1px;
    border: none;
    border-radius: 6px;
}
QScrollBar::handle:vertical {
    background: #6B2173;
    min-height: 36px;
    border-radius: 5px;
    margin: 1px;
}
QScrollBar::handle:vertical:hover {
    background: #E11D48;
}
QScrollBar::handle:vertical:pressed {
    background: #FF1E42;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
    border: none;
    background: none;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: transparent;
    border: none;
}

QScrollBar:horizontal {
    background: rgba(11, 7, 18, 180);
    height: 12px;
    margin: 1px 2px 1px 2px;
    border: none;
    border-radius: 6px;
}
QScrollBar::handle:horizontal {
    background: #6B2173;
    min-width: 36px;
    border-radius: 5px;
    margin: 1px;
}
QScrollBar::handle:horizontal:hover {
    background: #E11D48;
}
QScrollBar::handle:horizontal:pressed {
    background: #FF1E42;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
    border: none;
    background: none;
}
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: transparent;
    border: none;
}

QMenu {
    background-color: #140B1F;
    color: #F3EEFA;
    border: 1px solid #FF1E42;
    padding: 4px;
}
QMenu::item:selected {
    background-color: #9F1239;
    color: #FFFFFF;
}
"""


class MainWindow(QMainWindow):
    def __init__(self, ipc_server: QLocalServer | None = None):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(1120, 740)
        self.setMinimumSize(980, 640)

        self._ipc_server = ipc_server
        self._active_workers: list[SimpleWorker] = []
        self._tune_worker: AutoTuneWorker | None = None
        self._autotune_active: bool = False
        self._update_worker: UpdateWorker | None = None
        self._latest_version: str = ""
        self._is_running: bool = False
        self._tray_notified_once: bool = False
        self._force_quit: bool = False
        self._dns_watchdog_busy: bool = False
        self._dns_user_busy: bool = False
        self._cfg_cache: dict = {}
        self.tg_proxy = TgProxyService()

        self.cursors = create_demon_cursors()
        self.icon_idle = create_demon_crest_icon(active=False, size=96)
        self.icon_active = create_demon_crest_icon(active=True, size=96)
        self.setWindowIcon(self.icon_idle)

        core.ensure_files_exist()
        core.stop_tg_proxy_detached()
        install_notes = core.ensure_installed_and_shortcut()
        cfg_init = core.load_config()
        if not cfg_init.get("tg_proxy_secret"):
            core.ensure_tg_secret(cfg_init)
            core.save_config(cfg_init)

        self._no_wheel_filter = _NoWheelFilter(self)
        self._build_ui()
        self._apply_theme_cursors(self)
        self._setup_tray()
        self._setup_timers()

        for note in install_notes:
            self.append_log(note)

        if cfg_init.get("tg_proxy_enabled", True):
            self._ensure_tg_proxy_started(cfg_init)

        self.append_log(f"Unfit Zapret v{core.APP_VERSION} запущен. Рабочая папка: {core.WORK_DIR}")
        self.refresh_all_state()
        self._auto_repair_autorun_if_needed()
        self._start_startup_network_tasks()

    def showEvent(self, event):
        super().showEvent(event)
        self.root_canvas.set_paused(False)

    def hideEvent(self, event):
        self.root_canvas.set_paused(True)
        super().hideEvent(event)

    def _apply_theme_cursors(self, widget: QWidget):
        self.setCursor(self.cursors["arrow"])
        for btn in widget.findChildren(QPushButton):
            btn.setCursor(self.cursors["pointer"])
        for rb in widget.findChildren(QRadioButton):
            rb.setCursor(self.cursors["pointer"])
        for cb in widget.findChildren(QCheckBox):
            cb.setCursor(self.cursors["pointer"])
        for cmb in widget.findChildren(QComboBox):
            cmb.setCursor(self.cursors["pointer"])
            cmb.installEventFilter(self._no_wheel_filter)
            if cmb.view():
                cmb.view().setCursor(self.cursors["pointer"])
        for sb in widget.findChildren(QSpinBox):
            sb.setCursor(self.cursors["pointer"])
            sb.installEventFilter(self._no_wheel_filter)
        for le in widget.findChildren(QLineEdit):
            le.setCursor(self.cursors["ibeam"])
        for te in widget.findChildren(QPlainTextEdit):
            te.viewport().setCursor(self.cursors["ibeam"])
        for tbl in widget.findChildren(QTableWidget):
            tbl.viewport().setCursor(self.cursors["pointer"])
        for bar in widget.findChildren(QScrollBar):
            bar.setCursor(self.cursors["pointer"])

    def _build_ui(self):
        self.root_canvas = DemonAuraWidget()
        self.setCentralWidget(self.root_canvas)
        main_layout = QHBoxLayout(self.root_canvas)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QFrame(objectName="Sidebar")
        sidebar.setFixedWidth(216)
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(14, 18, 14, 16)
        sb_layout.setSpacing(6)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)
        self.brand_icon_lbl = QLabel()
        self.brand_icon_lbl.setPixmap(self.icon_idle.pixmap(42, 42))
        brand_text = QVBoxLayout()
        brand_text.setSpacing(0)
        brand_text.addWidget(QLabel("UNFIT ZAPRET", objectName="BrandTitle"))
        brand_text.addWidget(QLabel(f"DEMON LORD • v{core.APP_VERSION}", objectName="BrandSub"))
        brand_row.addWidget(self.brand_icon_lbl)
        brand_row.addLayout(brand_text)
        brand_row.addStretch()
        sb_layout.addLayout(brand_row)
        sb_layout.addSpacing(16)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        nav_items = [
            ("  Главная", 0),
            ("  Авто-Тюнинг", 1),
            ("  Настройки", 2),
            ("  Исключения", 3),
            ("  Логи и файлы", 4),
            ("  Об авторе", 5),
        ]
        self.nav_buttons: list[QPushButton] = []
        for label, idx in nav_items:
            btn = QPushButton(label, objectName="NavBtn")
            btn.setCheckable(True)
            if idx == 0:
                btn.setChecked(True)
            self.nav_group.addButton(btn, idx)
            sb_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        self.nav_group.idClicked.connect(self._switch_page)
        sb_layout.addWidget(btn_spacer := QWidget())
        btn_spacer.hide()
        sb_layout.addStretch()

        self.btn_sb_update = QPushButton("Обновление!", objectName="PrimaryStart")
        self.btn_sb_update.setVisible(False)
        self.btn_sb_update.clicked.connect(self._on_sidebar_update_clicked)
        sb_layout.addWidget(self.btn_sb_update)

        sb_status_card = QFrame(objectName="MiniCard")
        sb_st_lay = QVBoxLayout(sb_status_card)
        sb_st_lay.setContentsMargins(12, 10, 12, 10)
        sb_st_lay.setSpacing(6)

        self.sb_status_lbl = QLabel("● Печать снята")
        self.sb_status_lbl.setStyleSheet("color: #FB7185; font-weight: 700; font-size: 12px;")
        self.sb_autorun_lbl = QLabel("Автостарт: -")
        self.sb_autorun_lbl.setStyleSheet("color: #A79AB8; font-size: 11px;")
        self.sb_strat_lbl = QLabel("Стратегия: -")
        self.sb_strat_lbl.setStyleSheet("color: #A79AB8; font-size: 11px;")

        sb_st_lay.addWidget(self.sb_status_lbl)
        sb_st_lay.addWidget(self.sb_autorun_lbl)
        sb_st_lay.addWidget(self.sb_strat_lbl)
        sb_layout.addWidget(sb_status_card)

        main_layout.addWidget(sidebar)

        self.pages = QStackedWidget()
        self.pages.addWidget(self._build_dashboard_page())
        self.pages.addWidget(self._build_autotune_page())
        self.pages.addWidget(self._build_settings_page())
        self.pages.addWidget(self._build_exclusions_page())
        self.pages.addWidget(self._build_logs_page())
        self.pages.addWidget(self._build_about_page())
        main_layout.addWidget(self.pages, 1)

    def _switch_page(self, idx: int):
        self.pages.setCurrentIndex(idx)
        if idx == 2:
            self._load_settings_into_ui()
        elif idx == 3:
            self._load_exclusion_editor()
        elif idx == 4:
            self._refresh_diagnostics()

    def _build_dashboard_page(self) -> QWidget:
        scroll = SmoothScrollArea()
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(18, 20, 14, 20)
        lay.setSpacing(14)

        header = QVBoxLayout()
        header.setSpacing(2)
        dash_title = QLabel("Цитадель обхода - Unfit Edition", objectName="PageTitle")
        dash_title.setWordWrap(True)
        header.addWidget(dash_title)
        sub_lbl = QLabel(f"Папка: {core.WORK_DIR}  •  Платформа: {core.get_platform_label()}", objectName="PageSub")
        sub_lbl.setWordWrap(True)
        header.addWidget(sub_lbl)
        lay.addLayout(header)

        self.status_banner = QFrame(objectName="StatusBannerStopped")
        banner_lay = QHBoxLayout(self.status_banner)
        banner_lay.setContentsMargins(16, 16, 16, 16)
        banner_lay.setSpacing(12)

        left_info = QVBoxLayout()
        left_info.setSpacing(4)
        self.dash_status_title = QLabel("ОБХОД ОСТАНОВЛЕН")
        self.dash_status_title.setStyleSheet("color: #FB7185; font-size: 17px; font-weight: 800;")
        self.dash_status_title.setWordWrap(True)
        self.dash_status_desc = QLabel("Нажмите «Активировать обход», чтобы пробудить DPI-защиту.")
        self.dash_status_desc.setStyleSheet("color: #E2D9F0; font-size: 12px;")
        self.dash_status_desc.setWordWrap(True)
        left_info.addWidget(self.dash_status_title)
        left_info.addWidget(self.dash_status_desc)
        banner_lay.addLayout(left_info, 1)

        btn_col = QHBoxLayout()
        btn_col.setSpacing(8)
        self.btn_toggle_bypass = QPushButton("Активировать обход", objectName="PrimaryStart")
        self.btn_toggle_bypass.clicked.connect(self._on_toggle_bypass)

        self.btn_restart_bypass = QPushButton("Перезапустить", objectName="SecondaryBtn")
        self.btn_restart_bypass.clicked.connect(self._on_restart_bypass)

        btn_col.addWidget(self.btn_toggle_bypass)
        btn_col.addWidget(self.btn_restart_bypass)
        banner_lay.addLayout(btn_col)
        lay.addWidget(self.status_banner)

        mid_row = QHBoxLayout()
        mid_row.setSpacing(14)

        cfg_card = QFrame(objectName="Card")
        cfg_lay = QVBoxLayout(cfg_card)
        cfg_lay.setContentsMargins(18, 16, 18, 16)
        cfg_lay.setSpacing(8)
        cfg_lay.addWidget(QLabel("Магический профиль", objectName="SectionTitle"))
        self.dash_cfg_strat = QLabel("Стратегия: -")
        self.dash_cfg_udp = QLabel("Режим UDP: -")
        self.dash_cfg_ws = QLabel("YouTube WS: -")
        self.dash_cfg_sni = QLabel("Fake SNI: -")
        for lbl in (self.dash_cfg_strat, self.dash_cfg_udp, self.dash_cfg_ws, self.dash_cfg_sni):
            lbl.setStyleSheet("color: #E2D9F0; font-size: 12px;")
            lbl.setWordWrap(True)
            cfg_lay.addWidget(lbl)
        cfg_lay.addStretch()
        btn_go_settings = QPushButton("Изменить параметры", objectName="SecondaryBtn")
        btn_go_settings.clicked.connect(lambda: self._select_nav(2))
        cfg_lay.addWidget(btn_go_settings)
        mid_row.addWidget(cfg_card, 1)

        auto_card = QFrame(objectName="Card")
        auto_lay = QVBoxLayout(auto_card)
        auto_lay.setContentsMargins(18, 16, 18, 16)
        auto_lay.setSpacing(8)
        auto_lay.addWidget(QLabel("Автозапуск с Windows" if core.IS_WINDOWS else "Автозапуск (systemd)", objectName="SectionTitle"))
        self.dash_autorun_status = QLabel("Проверка...")
        self.dash_autorun_status.setStyleSheet("font-size: 13px; font-weight: 700;")
        self.dash_autorun_hint = QLabel(
            "Запускает обход автоматически при включении и входе в систему (включая Fast Startup), от имени SYSTEM без окон UAC."
            if core.IS_WINDOWS
            else "Регистрирует systemd-сервис unfit-zapret.service для автоматического запуска при старте Linux."
        )
        self.dash_autorun_hint.setStyleSheet("color: #A79AB8; font-size: 11px;")
        self.dash_autorun_hint.setWordWrap(True)
        auto_lay.addWidget(self.dash_autorun_status)
        auto_lay.addWidget(self.dash_autorun_hint)
        auto_lay.addStretch()

        auto_btns = QHBoxLayout()
        auto_btns.setSpacing(8)
        self.btn_toggle_autorun = QPushButton("Включить автозапуск", objectName="AccentBtn")
        self.btn_toggle_autorun.clicked.connect(self._on_toggle_autorun)
        auto_btns.addWidget(self.btn_toggle_autorun)
        auto_lay.addLayout(auto_btns)
        mid_row.addWidget(auto_card, 1)

        lay.addLayout(mid_row)

        sec_card = QFrame(objectName="Card")
        sec_lay = QVBoxLayout(sec_card)
        sec_lay.setContentsMargins(18, 14, 18, 14)
        sec_lay.setSpacing(8)
        sec_top = QHBoxLayout()
        sec_top.setSpacing(10)
        sec_lbl = QLabel("Антивирус и целостность файлов", objectName="SectionTitle")
        sec_lbl.setWordWrap(True)
        sec_top.addWidget(sec_lbl, 1)
        self.dash_integrity_status = QLabel("● Проверка...")
        self.dash_integrity_status.setStyleSheet("color: #A79AB8; font-size: 12px; font-weight: 700;")
        sec_top.addWidget(self.dash_integrity_status)
        sec_lay.addLayout(sec_top)

        sec_sub = QLabel(
            "Защищает папку и WinDivert/winws2 от удаления Защитником Windows и восстанавливает недостающие файлы",
            objectName="Muted",
        )
        sec_sub.setWordWrap(True)
        sec_lay.addWidget(sec_sub)

        sec_btns = QHBoxLayout()
        sec_btns.setSpacing(6)
        if core.IS_WINDOWS:
            self.btn_dash_defender_add = QPushButton("Добавить в исключения", objectName="AccentBtn")
            self.btn_dash_defender_add.clicked.connect(self._on_toggle_defender_exclusions)
            sec_btns.addWidget(self.btn_dash_defender_add)
        self.btn_dash_check_integrity = QPushButton("Проверить целостность", objectName="SecondaryBtn")
        self.btn_dash_check_integrity.clicked.connect(self._on_check_integrity)
        self.btn_dash_repair_files = QPushButton("Восстановить файлы", objectName="SecondaryBtn")
        self.btn_dash_repair_files.clicked.connect(self._on_repair_files)
        sec_btns.addWidget(self.btn_dash_check_integrity)
        sec_btns.addWidget(self.btn_dash_repair_files)
        sec_btns.addStretch(1)
        sec_lay.addLayout(sec_btns)
        lay.addWidget(sec_card)

        dns_card = QFrame(objectName="Card")
        dns_lay = QVBoxLayout(dns_card)
        dns_lay.setContentsMargins(18, 14, 18, 14)
        dns_lay.setSpacing(8)
        dns_top = QHBoxLayout()
        dns_top.setSpacing(10)
        dns_sec_lbl = QLabel("Умный DNS • Выбор, авто-выбор и авто-переключение", objectName="SectionTitle")
        dns_sec_lbl.setWordWrap(True)
        dns_top.addWidget(dns_sec_lbl, 1)
        self.dash_dns_ai_status = QLabel("● Отключён")
        self.dash_dns_ai_status.setStyleSheet("color: #A79AB8; font-size: 12px; font-weight: 700;")
        dns_top.addWidget(self.dash_dns_ai_status)
        dns_lay.addLayout(dns_top)

        self.dash_dns_sub = QLabel(
            "Подбирает самый быстрый рабочий DoH DNS (Comss, Xbox-DNS, Cloudflare, Google и др.) и сам переключает при бане",
            objectName="Muted",
        )
        self.dash_dns_sub.setWordWrap(True)
        dns_lay.addWidget(self.dash_dns_sub)

        dns_sel_row = QHBoxLayout()
        dns_sel_row.setSpacing(8)
        self.combo_dns_provider = QComboBox()
        self.combo_dns_provider.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.combo_dns_provider.setMinimumContentsLength(22)
        self._populate_dns_provider_combo()
        self.combo_dns_provider.currentIndexChanged.connect(self._on_dns_provider_combo_changed)
        dns_sel_row.addWidget(self.combo_dns_provider, 1)

        self.chk_dns_failover = QCheckBox("Авто-переключение при бане")
        self.chk_dns_failover.toggled.connect(self._on_dns_failover_toggled)
        dns_sel_row.addWidget(self.chk_dns_failover)
        dns_lay.addLayout(dns_sel_row)

        dns_btns = QHBoxLayout()
        dns_btns.setSpacing(6)
        self.btn_dns_ai_toggle = QPushButton("Включить", objectName="AccentBtn")
        self.btn_dns_ai_toggle.clicked.connect(self._on_toggle_dns_ai)
        self.btn_dns_auto_pick = QPushButton("Авто-выбор (Тест)", objectName="SecondaryBtn")
        self.btn_dns_auto_pick.clicked.connect(self._on_auto_pick_dns)
        self.btn_dns_db_sync = QPushButton("Обновить БД IP", objectName="SecondaryBtn")
        self.btn_dns_db_sync.clicked.connect(self._on_sync_ip_db)
        btn_dns_copy = QPushButton("DoH URL", objectName="SecondaryBtn")
        btn_dns_copy.clicked.connect(self._on_copy_dns_ai_doh)
        dns_btns.addWidget(self.btn_dns_ai_toggle)
        dns_btns.addWidget(self.btn_dns_auto_pick)
        dns_btns.addWidget(self.btn_dns_db_sync)
        dns_btns.addWidget(btn_dns_copy)
        dns_btns.addStretch(1)
        dns_lay.addLayout(dns_btns)
        lay.addWidget(dns_card)

        voice_card = QFrame(objectName="Card")
        voice_lay = QVBoxLayout(voice_card)
        voice_lay.setContentsMargins(18, 14, 18, 14)
        voice_lay.setSpacing(8)
        voice_top = QHBoxLayout()
        voice_top.setSpacing(10)
        voice_lbl = QLabel("Discord Voice • Управление пингом и стабильностью", objectName="SectionTitle")
        voice_lbl.setWordWrap(True)
        voice_top.addWidget(voice_lbl, 1)
        self.dash_voice_status = QLabel("● Загрузка...")
        self.dash_voice_status.setStyleSheet("color: #A79AB8; font-size: 12px; font-weight: 700;")
        voice_top.addWidget(self.dash_voice_status)
        voice_lay.addLayout(voice_top)

        voice_sub = QLabel(
            "Если в Discord прыгает пинг или «RTC Connecting» — смените профиль UDP-голоса, сделайте тест джиттера "
            "или выберите отдельную стратегию для Discord в Настройках.",
            objectName="Muted",
        )
        voice_sub.setWordWrap(True)
        voice_lay.addWidget(voice_sub)

        voice_row = QHBoxLayout()
        voice_row.setSpacing(6)
        self.combo_dash_voice_profile = QComboBox()
        self.combo_dash_voice_profile.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.combo_dash_voice_profile.setMinimumContentsLength(20)
        for vkey, vinfo in core.DISCORD_VOICE_PROFILES.items():
            self.combo_dash_voice_profile.addItem(vinfo["name"], vkey)
        voice_row.addWidget(self.combo_dash_voice_profile, 1)
        self.btn_dash_voice_apply = QPushButton("Применить", objectName="AccentBtn")
        self.btn_dash_voice_apply.clicked.connect(self._on_apply_dash_voice)
        self.btn_dash_voice_test = QPushButton("Тест пинга/джиттера", objectName="SecondaryBtn")
        self.btn_dash_voice_test.clicked.connect(self._on_test_discord_voice)
        btn_dash_voice_settings = QPushButton("Тонкая настройка", objectName="SecondaryBtn")
        btn_dash_voice_settings.clicked.connect(lambda: self._select_nav(2))
        voice_row.addWidget(self.btn_dash_voice_apply)
        voice_row.addWidget(self.btn_dash_voice_test)
        voice_row.addWidget(btn_dash_voice_settings)
        voice_lay.addLayout(voice_row)
        lay.addWidget(voice_card)

        tg_card = QFrame(objectName="Card")
        tg_lay = QVBoxLayout(tg_card)
        tg_lay.setContentsMargins(18, 14, 18, 14)
        tg_lay.setSpacing(8)
        tg_top = QHBoxLayout()
        tg_top.setSpacing(10)
        tg_sec_lbl = QLabel("Telegram WS-Мост (MTProto Proxy)", objectName="SectionTitle")
        tg_sec_lbl.setWordWrap(True)
        tg_top.addWidget(tg_sec_lbl, 1)
        self.dash_tg_status = QLabel("● Остановлен")
        self.dash_tg_status.setStyleSheet("color: #FB7185; font-size: 12px; font-weight: 700;")
        tg_top.addWidget(self.dash_tg_status)
        tg_lay.addLayout(tg_top)

        self.dash_tg_stats = QLabel("Трафик: WS 0 | CF 0 | ↑ 0 B | ↓ 0 B")
        self.dash_tg_stats.setObjectName("Muted")
        self.dash_tg_stats.setWordWrap(True)
        tg_lay.addWidget(self.dash_tg_stats)

        tg_btns = QHBoxLayout()
        tg_btns.setSpacing(6)
        self.btn_tg_toggle = QPushButton("Запустить", objectName="AccentBtn")
        self.btn_tg_toggle.clicked.connect(self._on_toggle_tg_proxy)
        self.btn_tg_open = QPushButton("Открыть Telegram", objectName="PrimaryStart")
        self.btn_tg_open.clicked.connect(self._on_open_tg_link)
        self.btn_tg_copy = QPushButton("Копировать", objectName="SecondaryBtn")
        self.btn_tg_copy.clicked.connect(self._on_copy_tg_link)
        self.btn_tg_test = QPushButton("Тест", objectName="SecondaryBtn")
        self.btn_tg_test.clicked.connect(self._on_test_tg_proxy)
        tg_btns.addWidget(self.btn_tg_toggle)
        tg_btns.addWidget(self.btn_tg_open)
        tg_btns.addWidget(self.btn_tg_copy)
        tg_btns.addWidget(self.btn_tg_test)
        tg_btns.addStretch(1)
        tg_lay.addLayout(tg_btns)
        lay.addWidget(tg_card)

        ds_hosts_card = QFrame(objectName="Card")
        ds_hosts_lay = QVBoxLayout(ds_hosts_card)
        ds_hosts_lay.setContentsMargins(18, 14, 18, 14)
        ds_hosts_lay.setSpacing(8)
        ds_hosts_top = QHBoxLayout()
        ds_hosts_top.setSpacing(10)
        ds_hosts_lbl = QLabel("Фикс картинок (Discord + YouTube hosts)", objectName="SectionTitle")
        ds_hosts_lbl.setWordWrap(True)
        ds_hosts_top.addWidget(ds_hosts_lbl, 1)
        self.dash_ds_hosts_status = QLabel("● Отключён")
        self.dash_ds_hosts_status.setStyleSheet("color: #A79AB8; font-size: 12px; font-weight: 700;")
        ds_hosts_top.addWidget(self.dash_ds_hosts_status)
        ds_hosts_lay.addLayout(ds_hosts_top)

        self.dash_ds_hosts_sub = QLabel(
            "Обходит IP-бан провайдера на превью YouTube (i.ytimg.com) и картинки Discord (media.discordapp.net) через личную БД IP",
            objectName="Muted",
        )
        self.dash_ds_hosts_sub.setWordWrap(True)
        ds_hosts_lay.addWidget(self.dash_ds_hosts_sub)

        ds_hosts_btns = QHBoxLayout()
        ds_hosts_btns.setSpacing(6)
        self.btn_ds_hosts_toggle = QPushButton("Включить", objectName="AccentBtn")
        self.btn_ds_hosts_toggle.clicked.connect(self._on_toggle_discord_hosts)
        self.btn_ds_hosts_refresh = QPushButton("Обновить IP", objectName="SecondaryBtn")
        self.btn_ds_hosts_refresh.clicked.connect(self._on_refresh_discord_hosts)
        ds_hosts_btns.addWidget(self.btn_ds_hosts_toggle)
        ds_hosts_btns.addWidget(self.btn_ds_hosts_refresh)
        ds_hosts_btns.addStretch(1)
        ds_hosts_lay.addLayout(ds_hosts_btns)
        lay.addWidget(ds_hosts_card)

        dbd_card = QFrame(objectName="Card")
        dbd_lay = QVBoxLayout(dbd_card)
        dbd_lay.setContentsMargins(18, 14, 18, 14)
        dbd_lay.setSpacing(8)
        dbd_top = QHBoxLayout()
        dbd_top.setSpacing(10)
        dbd_lbl = QLabel("Dead by Daylight • Исключения и hosts-фикс", objectName="SectionTitle")
        dbd_lbl.setWordWrap(True)
        dbd_top.addWidget(dbd_lbl, 1)
        self.dbd_hosts_status_lbl = QLabel("● Загрузка...")
        self.dbd_hosts_status_lbl.setStyleSheet("color: #A79AB8; font-size: 12px; font-weight: 700;")
        dbd_top.addWidget(self.dbd_hosts_status_lbl)
        dbd_lay.addLayout(dbd_top)

        dbd_sub = QLabel(
            "Домены DbD/BHVR и EAC добавлены в list-exclude.txt, чтобы Zapret не ломал авторизацию и лобби. "
            "При блокировке CDN/CloudFront провайдером включите DbD hosts или запустите проверку серверов.",
            objectName="Muted",
        )
        dbd_sub.setWordWrap(True)
        dbd_lay.addWidget(dbd_sub)

        dbd_btns = QHBoxLayout()
        dbd_btns.setSpacing(6)
        self.btn_dbd_hosts_toggle = QPushButton("Включить DbD hosts", objectName="AccentBtn")
        self.btn_dbd_hosts_toggle.clicked.connect(self._on_toggle_dbd_hosts)
        self.btn_dbd_diag = QPushButton("Проверить DbD", objectName="SecondaryBtn")
        self.btn_dbd_diag.clicked.connect(self._on_diagnose_dbd)
        dbd_btns.addWidget(self.btn_dbd_hosts_toggle)
        dbd_btns.addWidget(self.btn_dbd_diag)
        dbd_btns.addStretch(1)
        dbd_lay.addLayout(dbd_btns)
        lay.addWidget(dbd_card)

        test_card = QFrame(objectName="Card")
        test_lay = QVBoxLayout(test_card)
        test_lay.setContentsMargins(18, 16, 18, 16)
        test_lay.setSpacing(12)

        test_top = QHBoxLayout()
        test_title_col = QVBoxLayout()
        test_title_col.setSpacing(2)
        test_title_col.addWidget(QLabel("Проверка доступности сайтов", objectName="SectionTitle"))
        self.test_summary_lbl = QLabel("Параллельная проверка Discord, YouTube, Telegram и X за ~4 сек")
        self.test_summary_lbl.setObjectName("Muted")
        self.test_summary_lbl.setWordWrap(True)
        test_title_col.addWidget(self.test_summary_lbl)
        test_top.addLayout(test_title_col, 1)

        self.btn_run_tests = QPushButton("Проверить сайты", objectName="AccentBtn")
        self.btn_run_tests.clicked.connect(self._on_run_site_tests)
        test_top.addWidget(self.btn_run_tests)
        test_lay.addLayout(test_top)

        sites_grid = QGridLayout()
        sites_grid.setSpacing(10)
        self.site_badges: dict[str, tuple[QLabel, QLabel]] = {}
        for col_idx, (key, title, _) in enumerate(core.TEST_TARGETS):
            mc = QFrame(objectName="MiniCard")
            mc_lay = QVBoxLayout(mc)
            mc_lay.setContentsMargins(12, 10, 12, 10)
            mc_lay.setSpacing(4)
            t_lbl = QLabel(title)
            t_lbl.setStyleSheet("color: #FFF5F7; font-weight: 700; font-size: 13px;")
            s_lbl = QLabel("Ожидание")
            s_lbl.setStyleSheet("color: #8E7DA3; font-size: 12px; font-weight: 600;")
            mc_lay.addWidget(t_lbl)
            mc_lay.addWidget(s_lbl)
            sites_grid.addWidget(mc, 0, col_idx)
            self.site_badges[key] = (t_lbl, s_lbl)

        test_lay.addLayout(sites_grid)
        lay.addWidget(test_card)
        lay.addStretch()
        scroll.setWidget(page)
        return scroll

    def _build_autotune_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(14)

        header = QHBoxLayout()
        h_text = QVBoxLayout()
        h_text.setSpacing(2)
        h_text.addWidget(QLabel("Авто-Тюнинг стратегий", objectName="PageTitle"))
        tune_sub = QLabel(
            f"Автоматический перебор всех {len(core.STRATEGIES)} стратегий 2026 года (YouTube, Discord, Telegram)",
            objectName="PageSub",
        )
        tune_sub.setWordWrap(True)
        h_text.addWidget(tune_sub)
        header.addLayout(h_text, 1)

        self.btn_tune_start = QPushButton("Начать подбор", objectName="AccentBtn")
        self.btn_tune_start.clicked.connect(self._on_start_autotune)

        self.btn_tune_stop = QPushButton("Стоп", objectName="DangerStop")
        self.btn_tune_stop.setEnabled(False)
        self.btn_tune_stop.clicked.connect(self._on_stop_autotune)

        header.addWidget(self.btn_tune_start)
        header.addWidget(self.btn_tune_stop)
        lay.addLayout(header)

        prog_card = QFrame(objectName="Card")
        prog_lay = QVBoxLayout(prog_card)
        prog_lay.setContentsMargins(16, 12, 16, 12)
        prog_lay.setSpacing(8)
        self.tune_status_lbl = QLabel("Нажмите «Начать подбор», чтобы проверить все стратегии.")
        self.tune_status_lbl.setStyleSheet("color: #E2D9F0; font-size: 12px;")
        self.tune_status_lbl.setWordWrap(True)
        self.tune_progress = QProgressBar()
        self.tune_progress.setRange(0, len(core.STRATEGIES))
        self.tune_progress.setValue(0)
        prog_lay.addWidget(self.tune_status_lbl)
        prog_lay.addWidget(self.tune_progress)
        lay.addWidget(prog_card)

        self.tune_table = QTableWidget(len(core.STRATEGIES), 6)
        self.tune_table.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.tune_table.setHorizontalHeaderLabels(["#", "Стратегия", "YouTube", "Discord", "DS Media", "Результат"])
        self.tune_table.setAlternatingRowColors(True)
        self.tune_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tune_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tune_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tune_table.verticalHeader().setVisible(False)
        hdr = self.tune_table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)

        for i, item in enumerate(core.STRATEGIES):
            num_item = QTableWidgetItem(f"#{i + 1}")
            num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tune_table.setItem(i, 0, num_item)
            self.tune_table.setItem(i, 1, QTableWidgetItem(f"{item['name']} - {item['desc']}"))
            for col in (2, 3, 4, 5):
                cell = QTableWidgetItem("-")
                cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.tune_table.setItem(i, col, cell)

        self.tune_table.itemDoubleClicked.connect(lambda _: self._on_apply_selected_tune())
        lay.addWidget(self.tune_table, 1)

        bottom_row = QHBoxLayout()
        hint = QLabel("Подсказка: выберите любую строку и нажмите «Применить выбранную» (или двойной клик).")
        hint.setObjectName("Muted")
        hint.setWordWrap(True)
        bottom_row.addWidget(hint, 1)
        self.btn_tune_apply = QPushButton("Применить выбранную и запустить", objectName="PrimaryStart")
        self.btn_tune_apply.clicked.connect(self._on_apply_selected_tune)
        bottom_row.addWidget(self.btn_tune_apply)
        lay.addLayout(bottom_row)

        return page

    def _build_settings_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(18, 20, 14, 20)
        lay.setSpacing(14)

        lay.addWidget(QLabel("Настройка параметров", objectName="PageTitle"))
        set_sub = QLabel("Выберите стратегию DPI-обхода, порты UDP и маскировку TLS SNI", objectName="PageSub")
        set_sub.setWordWrap(True)
        lay.addWidget(set_sub)

        scroll = SmoothScrollArea()
        scroll_content = QWidget()
        scroll_lay = QVBoxLayout(scroll_content)
        scroll_lay.setContentsMargins(0, 0, 12, 0)
        scroll_lay.setSpacing(14)

        s_card = QFrame(objectName="Card")
        s_lay = QVBoxLayout(s_card)
        s_lay.setContentsMargins(18, 16, 18, 16)
        s_lay.setSpacing(10)
        s_lay.addWidget(QLabel("1. Стратегия обхода DPI", objectName="SectionTitle"))
        self.combo_strategy = QComboBox()
        self.combo_strategy.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.combo_strategy.setMinimumContentsLength(24)
        for i, item in enumerate(core.STRATEGIES, 1):
            self.combo_strategy.addItem(f"#{i}  {item['name']} - {item['desc']}", i)
        s_lay.addWidget(self.combo_strategy)
        scroll_lay.addWidget(s_card)

        u_card = QFrame(objectName="Card")
        u_lay = QVBoxLayout(u_card)
        u_lay.setContentsMargins(18, 16, 18, 16)
        u_lay.setSpacing(8)
        u_lay.addWidget(QLabel("2. Discord: Войс, пинг и отдельная стратегия", objectName="SectionTitle"))

        u_lay.addWidget(QLabel("Отдельная стратегия для Discord (TCP / Gateway / CDN):", objectName="Muted"))
        self.combo_discord_strategy = QComboBox()
        self.combo_discord_strategy.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.combo_discord_strategy.setMinimumContentsLength(24)
        self.combo_discord_strategy.addItem("Как основная стратегия", 0)
        for i, item in enumerate(core.STRATEGIES, 1):
            self.combo_discord_strategy.addItem(f"#{i}  {item['name']} - {item['desc']}", i)
        u_lay.addWidget(self.combo_discord_strategy)

        u_lay.addWidget(QLabel("Профиль Discord Voice (UDP / STUN / DTLS):", objectName="Muted"))
        self.combo_discord_voice_profile = QComboBox()
        self.combo_discord_voice_profile.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.combo_discord_voice_profile.setMinimumContentsLength(24)
        for vkey, vinfo in core.DISCORD_VOICE_PROFILES.items():
            self.combo_discord_voice_profile.addItem(f"{vinfo['name']} — {vinfo['desc']}", vkey)
        u_lay.addWidget(self.combo_discord_voice_profile)

        u_lay.addWidget(QLabel("Диапазон UDP-портов:", objectName="Muted"))
        self.udp_group = QButtonGroup(self)
        self.rb_udp_narrow = QRadioButton("NARROW (19294–19344, 50000–50100) — лучший пинг, безопасен для игр")
        self.rb_udp_extended = QRadioButton("EXTENDED (19294–19344, 50000–50500) — если NARROW не пробивает войс")
        self.rb_udp_wide = QRadioButton("WIDE (50000–65535 + DTLS) — усиленный для стримов и демок")
        self.rb_udp_disabled = QRadioButton("DISABLED — полностью отключить UDP-обход голоса")
        for rb in (self.rb_udp_narrow, self.rb_udp_extended, self.rb_udp_wide, self.rb_udp_disabled):
            self.udp_group.addButton(rb)
            u_lay.addWidget(rb)

        fine_row = QHBoxLayout()
        fine_row.setSpacing(10)
        fine_row.addWidget(QLabel("Повторы фейков (repeats):"))
        self.combo_voice_repeats = QComboBox()
        self.combo_voice_repeats.addItem("Авто (из профиля)", 0)
        for r_val in range(1, 11):
            self.combo_voice_repeats.addItem(str(r_val), r_val)
        fine_row.addWidget(self.combo_voice_repeats)

        fine_row.addWidget(QLabel("Ограничение TTL фейка:"))
        self.combo_voice_ttl = QComboBox()
        self.combo_voice_ttl.addItem("Авто (AutoTTL/профиль)", 0)
        self.combo_voice_ttl.addItem("Отключить TTL (-1)", -1)
        for t_val in range(2, 21):
            self.combo_voice_ttl.addItem(f"ip_ttl={t_val}", t_val)
        fine_row.addWidget(self.combo_voice_ttl)
        fine_row.addStretch()
        u_lay.addLayout(fine_row)

        we_row = QHBoxLayout()
        we_row.setSpacing(10)
        self.chk_discord_webrtc_all = QCheckBox("Усиленный WebRTC payload=all (включать только при отвале стрима/демки)")
        we_row.addWidget(self.chk_discord_webrtc_all, 1)
        self.btn_settings_voice_test = QPushButton("Тест пинга войса", objectName="SecondaryBtn")
        self.btn_settings_voice_test.clicked.connect(self._on_test_discord_voice)
        we_row.addWidget(self.btn_settings_voice_test)
        u_lay.addLayout(we_row)
        scroll_lay.addWidget(u_card)

        ws_card = QFrame(objectName="Card")
        ws_lay = QVBoxLayout(ws_card)
        ws_lay.setContentsMargins(18, 16, 18, 16)
        ws_lay.setSpacing(10)
        ws_lay.addWidget(QLabel("YouTube WS (Flowseal 2.0 Window Scaling)", objectName="SectionTitle"))
        self.combo_yt_ws = QComboBox()
        for ws_key, ws_label in core.YOUTUBE_WS_MODES.items():
            self.combo_yt_ws.addItem(ws_label, ws_key)
        ws_lay.addWidget(self.combo_yt_ws)
        scroll_lay.addWidget(ws_card)

        sni_card = QFrame(objectName="Card")
        sni_lay = QVBoxLayout(sni_card)
        sni_lay.setContentsMargins(18, 16, 18, 16)
        sni_lay.setSpacing(10)
        sni_lay.addWidget(QLabel("3. Fake TLS SNI (цифровой отпечаток)", objectName="SectionTitle"))
        sni_row = QHBoxLayout()
        sni_row.setSpacing(10)
        self.combo_sni = QComboBox()
        self.combo_sni.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.combo_sni.setMinimumContentsLength(18)
        for sni in core.POPULAR_SNIS:
            label = "random (случайный при запуске)" if sni == "random" else sni
            self.combo_sni.addItem(label, sni)
        self.combo_sni.addItem("Свой домен вручную...", "__custom__")
        self.combo_sni.currentIndexChanged.connect(self._on_sni_combo_changed)
        self.edit_custom_sni = QLineEdit()
        self.edit_custom_sni.setPlaceholderText("Например: example.com")
        self.edit_custom_sni.setVisible(False)
        sni_row.addWidget(self.combo_sni, 1)
        sni_row.addWidget(self.edit_custom_sni, 1)
        sni_lay.addLayout(sni_row)
        scroll_lay.addWidget(sni_card)

        ui_card = QFrame(objectName="Card")
        ui_lay = QVBoxLayout(ui_card)
        ui_lay.setContentsMargins(18, 16, 18, 16)
        ui_lay.setSpacing(8)
        ui_lay.addWidget(QLabel("4. Поведение окна", objectName="SectionTitle"))
        self.chk_minimize_tray = QCheckBox("Сворачивать в трей при закрытии окна")
        ui_lay.addWidget(self.chk_minimize_tray)
        scroll_lay.addWidget(ui_card)

        tg_set_card = QFrame(objectName="Card")
        tg_set_lay = QVBoxLayout(tg_set_card)
        tg_set_lay.setContentsMargins(18, 16, 18, 16)
        tg_set_lay.setSpacing(8)
        tg_set_lay.addWidget(QLabel("5. Обход Telegram (DPI + WS-Мост)", objectName="SectionTitle"))
        self.chk_tg_dpi = QCheckBox("DPI-обход Telegram (Web, звонки и подсети DC)")
        self.chk_tg_proxy = QCheckBox("Автозапуск Telegram WS-Моста (127.0.0.1)")
        port_row = QHBoxLayout()
        port_row.setSpacing(10)
        port_row.addWidget(QLabel("Локальный порт WS-Моста:"))
        self.spin_tg_port = QSpinBox()
        self.spin_tg_port.setRange(1024, 65535)
        self.spin_tg_port.setFixedWidth(120)
        port_row.addWidget(self.spin_tg_port)
        port_row.addStretch()
        tg_set_lay.addWidget(self.chk_tg_dpi)
        tg_set_lay.addWidget(self.chk_tg_proxy)
        tg_set_lay.addLayout(port_row)
        scroll_lay.addWidget(tg_set_card)

        scroll_lay.addStretch()
        scroll.setWidget(scroll_content)
        lay.addWidget(scroll, 1)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.btn_save_settings = QPushButton("Сохранить и применить", objectName="PrimaryStart")
        self.btn_save_settings.clicked.connect(self._on_save_settings)
        btn_row.addWidget(self.btn_save_settings)
        lay.addLayout(btn_row)

        return page

    def _build_exclusions_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(14)

        lay.addWidget(QLabel("Исключения VPN, игр и доменов", objectName="PageTitle"))
        exc_sub = QLabel(
            "Автоматический поиск IP запущенных VPN/игр и быстрое редактирование пользовательских списков",
            objectName="PageSub",
        )
        exc_sub.setWordWrap(True)
        lay.addWidget(exc_sub)

        scan_card = QFrame(objectName="Card")
        scan_lay = QHBoxLayout(scan_card)
        scan_lay.setContentsMargins(18, 14, 18, 14)
        scan_lay.setSpacing(12)
        sc_text = QVBoxLayout()
        sc_text.setSpacing(2)
        sc_text.addWidget(QLabel("Сканер активных подключений", objectName="SectionTitle"))
        self.scan_result_lbl = QLabel("Запустите VPN или игру и нажмите «Сканировать», чтобы добавить их IP в исключения.")
        self.scan_result_lbl.setObjectName("Muted")
        self.scan_result_lbl.setWordWrap(True)
        sc_text.addWidget(self.scan_result_lbl)
        scan_lay.addLayout(sc_text, 1)

        self.btn_scan_vpn = QPushButton("Сканировать VPN и игры", objectName="AccentBtn")
        self.btn_scan_vpn.clicked.connect(self._on_scan_exclusions)
        scan_lay.addWidget(self.btn_scan_vpn)
        lay.addWidget(scan_card)

        ed_card = QFrame(objectName="Card")
        ed_lay = QVBoxLayout(ed_card)
        ed_lay.setContentsMargins(18, 14, 18, 14)
        ed_lay.setSpacing(10)

        top_ed = QHBoxLayout()
        top_ed.addWidget(QLabel("Редактор списка:", objectName="SectionTitle"))
        self.combo_list_file = QComboBox()
        self.combo_list_file.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.combo_list_file.setMinimumContentsLength(22)
        self.combo_list_file.addItem("ipset-exclude-user.txt (Исключённые IP)", "ipset-exclude-user.txt")
        self.combo_list_file.addItem("list-exclude-user.txt (Исключённые домены)", "list-exclude-user.txt")
        self.combo_list_file.addItem("list-general-user.txt (Дополнительные домены для обхода)", "list-general-user.txt")
        self.combo_list_file.addItem("list-telegram.txt (Домены Telegram)", "list-telegram.txt")
        self.combo_list_file.addItem("ipset-telegram.txt (Подсети Telegram)", "ipset-telegram.txt")
        self.combo_list_file.currentIndexChanged.connect(self._load_exclusion_editor)
        top_ed.addWidget(self.combo_list_file, 1)

        btn_reload_list = QPushButton("Обновить", objectName="SecondaryBtn")
        btn_reload_list.clicked.connect(self._load_exclusion_editor)
        top_ed.addWidget(btn_reload_list)
        ed_lay.addLayout(top_ed)

        self.list_editor = QPlainTextEdit()
        ed_lay.addWidget(self.list_editor, 1)

        bot_ed = QHBoxLayout()
        bot_ed.addStretch()
        btn_save_list = QPushButton("Сохранить список", objectName="PrimaryStart")
        btn_save_list.clicked.connect(self._on_save_list_file)
        bot_ed.addWidget(btn_save_list)
        ed_lay.addLayout(bot_ed)

        lay.addWidget(ed_card, 1)
        return page

    def _build_logs_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(14)

        top = QHBoxLayout()
        t_col = QVBoxLayout()
        t_col.setSpacing(2)
        t_col.addWidget(QLabel("Журнал и диагностика", objectName="PageTitle"))
        logs_sub = QLabel("Состояние компонентов bin/ и логи автозапуска", objectName="PageSub")
        logs_sub.setWordWrap(True)
        t_col.addWidget(logs_sub)
        top.addLayout(t_col, 1)

        btn_mk_shortcut = QPushButton("Ярлык на рабочий стол", objectName="SecondaryBtn")
        btn_mk_shortcut.clicked.connect(self._on_create_shortcut)
        btn_open_dir = QPushButton("Открыть папку", objectName="SecondaryBtn")
        btn_open_dir.clicked.connect(self._on_open_work_dir)
        btn_clear_log = QPushButton("Очистить журнал", objectName="SecondaryBtn")
        btn_clear_log.clicked.connect(lambda: self.log_view.clear())
        top.addWidget(btn_mk_shortcut)
        top.addWidget(btn_open_dir)
        if core.IS_WINDOWS:
            self.btn_logs_defender_add = QPushButton("В исключения Защитника", objectName="AccentBtn")
            self.btn_logs_defender_add.setToolTip("Автоматически добавить или убрать папку программы, bin/ и exe-файлы из исключений Защитника Windows")
            self.btn_logs_defender_add.clicked.connect(self._on_toggle_defender_exclusions)
            top.addWidget(self.btn_logs_defender_add)
            btn_defender = QPushButton("Открыть Защитника", objectName="SecondaryBtn")
            btn_defender.setToolTip("Открыть настройки Безопасности Windows вручную")
            btn_defender.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("windowsdefender://threatsettings")))
            top.addWidget(btn_defender)
        self.btn_logs_check_integrity = QPushButton("Проверить файлы", objectName="SecondaryBtn")
        self.btn_logs_check_integrity.clicked.connect(self._on_check_integrity)
        self.btn_logs_repair_files = QPushButton("Восстановить файлы", objectName="SecondaryBtn")
        self.btn_logs_repair_files.clicked.connect(self._on_repair_files)
        top.addWidget(self.btn_logs_check_integrity)
        top.addWidget(self.btn_logs_repair_files)
        top.addWidget(btn_clear_log)
        lay.addLayout(top)

        diag_card = QFrame(objectName="Card")
        diag_lay = QVBoxLayout(diag_card)
        diag_lay.setContentsMargins(16, 12, 16, 12)
        diag_lay.setSpacing(6)
        self.diag_label = QLabel("Проверка файлов...")
        self.diag_label.setStyleSheet("color: #E2D9F0; font-size: 12px;")
        self.diag_label.setWordWrap(True)
        diag_lay.addWidget(self.diag_label)
        lay.addWidget(diag_card)

        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        lay.addWidget(self.log_view, 1)
        return page

    def _build_about_page(self) -> QWidget:
        scroll = SmoothScrollArea()
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(18, 20, 14, 20)
        lay.setSpacing(14)

        about_title = QLabel("Об авторе и проекте", objectName="PageTitle")
        about_title.setWordWrap(True)
        lay.addWidget(about_title)
        about_sub = QLabel("Полезные ссылки, обновления и резервный VPN-сервис", objectName="PageSub")
        about_sub.setWordWrap(True)
        lay.addWidget(about_sub)

        dev_card = QFrame(objectName="Card")
        dev_lay = QVBoxLayout(dev_card)
        dev_lay.setContentsMargins(18, 16, 18, 16)
        dev_lay.setSpacing(14)

        dev_head = QHBoxLayout()
        dev_head.setSpacing(14)
        self.author_avatar_lbl = QLabel()
        self.author_avatar_lbl.setFixedSize(54, 54)
        self.author_avatar_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.author_avatar_lbl.setPixmap(self.icon_active.pixmap(52, 52))
        dev_head.addWidget(self.author_avatar_lbl)

        dev_info = QVBoxLayout()
        dev_info.setSpacing(2)
        dev_name = QLabel(f"Mist-582  •  Unfit Zapret v{core.APP_VERSION}")
        dev_name.setStyleSheet("color: #FFF5F7; font-size: 16px; font-weight: 800;")
        dev_name.setWordWrap(True)
        dev_desc = QLabel("Разработка и поддержка Unfit Zapret. Обновления, новости и помощь - в наших каналах.")
        dev_desc.setObjectName("Muted")
        dev_desc.setWordWrap(True)
        dev_info.addWidget(dev_name)
        dev_info.addWidget(dev_desc)
        dev_head.addLayout(dev_info, 1)
        dev_lay.addLayout(dev_head)

        upd_box = QVBoxLayout()
        upd_box.setSpacing(8)
        self.lbl_update_status = QLabel(f"Текущая версия: v{core.APP_VERSION}")
        self.lbl_update_status.setObjectName("Muted")
        self.lbl_update_status.setWordWrap(True)
        upd_box.addWidget(self.lbl_update_status)

        upd_btns = QHBoxLayout()
        upd_btns.setSpacing(10)
        self.btn_open_release = QPushButton("Установить обновление", objectName="PrimaryStart")
        self.btn_open_release.setVisible(False)
        self.btn_open_release.clicked.connect(self._on_open_update_release)
        self.btn_open_github_page = QPushButton("Перейти на GitHub", objectName="SecondaryBtn")
        self.btn_open_github_page.setVisible(False)
        self.btn_open_github_page.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(self._latest_release_url)))
        self.btn_check_update = QPushButton("Проверить обновления", objectName="SecondaryBtn")
        self.btn_check_update.clicked.connect(lambda: self._on_check_updates(silent=False))
        upd_btns.addWidget(self.btn_open_release)
        upd_btns.addWidget(self.btn_open_github_page)
        upd_btns.addWidget(self.btn_check_update)
        upd_btns.addStretch()
        upd_box.addLayout(upd_btns)
        dev_lay.addLayout(upd_box)

        links_grid = QGridLayout()
        links_grid.setSpacing(10)
        links = [
            ("GitHub • Mist-582", "https://github.com/Mist-582", "SecondaryBtn"),
            ("Канал • @UnfitShop", "https://t.me/UnfitShop", "SecondaryBtn"),
            ("Discord сервер", "https://discord.gg/8RwY28XkY3", "SecondaryBtn"),
            ("Telegram • @mist_582", "https://t.me/mist_582", "SecondaryBtn"),
        ]
        for idx, (text, url, obj_name) in enumerate(links):
            btn = QPushButton(text, objectName=obj_name)
            btn.clicked.connect(lambda _, u=url: QDesktopServices.openUrl(QUrl(u)))
            links_grid.addWidget(btn, idx // 2, idx % 2)
        dev_lay.addLayout(links_grid)
        lay.addWidget(dev_card)

        vpn_card = QFrame(objectName="Card")
        vpn_lay = QVBoxLayout(vpn_card)
        vpn_lay.setContentsMargins(18, 16, 18, 16)
        vpn_lay.setSpacing(12)

        vpn_top = QHBoxLayout()
        vpn_title = QLabel("Unfit VPN  •  Протокол VLESS")
        vpn_title.setStyleSheet("color: #FDE68A; font-size: 15px; font-weight: 800;")
        vpn_title.setWordWrap(True)
        vpn_badge = QLabel("Резервный обход")
        vpn_badge.setStyleSheet(
            "background-color: rgba(225, 29, 72, 65); color: #FFE4E6; "
            "border: 1px solid #FF1E42; border-radius: 6px; padding: 3px 9px; font-size: 11px; font-weight: 700;"
        )
        vpn_top.addWidget(vpn_title)
        vpn_top.addStretch()
        vpn_top.addWidget(vpn_badge)
        vpn_lay.addLayout(vpn_top)

        vpn_sub = QLabel(
            "Если провайдер включает жёсткие белые списки или нужна защита на телефоне - "
            "попробуйте Unfit VPN на базе VLESS без падения скорости."
        )
        vpn_sub.setObjectName("Muted")
        vpn_sub.setWordWrap(True)
        vpn_lay.addWidget(vpn_sub)

        tiers_row = QHBoxLayout()
        tiers_row.setSpacing(12)

        free_box = QFrame(objectName="MiniCard")
        free_lay = QVBoxLayout(free_box)
        free_lay.setContentsMargins(14, 12, 14, 12)
        free_lay.setSpacing(6)
        free_hdr = QLabel("Бесплатно навсегда")
        free_hdr.setStyleSheet("color: #34D399; font-size: 13px; font-weight: 700;")
        free_hdr.setWordWrap(True)
        free_items = QLabel("• Личный ключ VLESS\n• Безлимитный трафик\n• Стабильная скорость")
        free_items.setStyleSheet("color: #E2D9F0; font-size: 12px; line-height: 1.4;")
        free_items.setWordWrap(True)
        free_lay.addWidget(free_hdr)
        free_lay.addWidget(free_items)
        free_lay.addStretch()
        tiers_row.addWidget(free_box, 1)

        prem_box = QFrame(objectName="MiniCard")
        prem_lay = QVBoxLayout(prem_box)
        prem_lay.setContentsMargins(14, 12, 14, 12)
        prem_lay.setSpacing(6)
        prem_hdr = QLabel("Premium - 100 ₽/мес · 800 ₽/год")
        prem_hdr.setStyleSheet("color: #FBBF24; font-size: 13px; font-weight: 700;")
        prem_hdr.setWordWrap(True)
        prem_items = QLabel("• Полный обход белых списков\n• 30+ серверов в разных странах\n• Турбо-скорость для 4K и игр")
        prem_items.setStyleSheet("color: #E2D9F0; font-size: 12px; line-height: 1.4;")
        prem_items.setWordWrap(True)
        prem_lay.addWidget(prem_hdr)
        prem_lay.addWidget(prem_items)
        prem_lay.addStretch()
        tiers_row.addWidget(prem_box, 1)

        vpn_lay.addLayout(tiers_row)

        vpn_btns = QHBoxLayout()
        vpn_btns.setSpacing(10)
        btn_vpn_bot = QPushButton("Ключ в @UnfitShopVPN_BOT", objectName="PrimaryStart")
        btn_vpn_bot.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://t.me/UnfitShopVPN_BOT")))
        btn_vpn_chan = QPushButton("Канал VPN", objectName="AccentBtn")
        btn_vpn_chan.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://t.me/unfitvpn")))
        vpn_btns.addWidget(btn_vpn_bot, 1)
        vpn_btns.addWidget(btn_vpn_chan)
        vpn_lay.addLayout(vpn_btns)

        lay.addWidget(vpn_card)
        lay.addStretch()
        scroll.setWidget(page)
        return scroll

    def _setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self.icon_idle, self)
        self.tray_icon.setToolTip(APP_TITLE)
        self.tray_icon.activated.connect(self._on_tray_activated)

        menu = QMenu()
        act_show = menu.addAction("Открыть окно")
        act_show.triggered.connect(self.show_and_focus)
        menu.addSeparator()
        self.tray_act_toggle = menu.addAction("Активировать обход")
        self.tray_act_toggle.triggered.connect(self._on_toggle_bypass)
        act_restart = menu.addAction("Перезапустить обход")
        act_restart.triggered.connect(self._on_restart_bypass)
        act_tg_connect = menu.addAction("Подключить прокси в Telegram")
        act_tg_connect.triggered.connect(self._on_open_tg_link)
        menu.addSeparator()
        act_exit_only = menu.addAction("Выйти (оставить обход работать)")
        act_exit_only.triggered.connect(self._quit_app_keep_bypass)
        act_stop_exit = menu.addAction("Остановить обход и выйти")
        act_stop_exit.triggered.connect(self._quit_app_stop_bypass)

        self.tray_icon.setContextMenu(menu)
        self.tray_icon.show()

    def _setup_timers(self):
        self.status_timer = QTimer(self)
        self.status_timer.timeout.connect(self._poll_winws_status)
        self.status_timer.start(2000)

        cfg = core.load_config()
        self._cfg_cache = cfg
        self.dns_watchdog_timer = QTimer(self)
        self.dns_watchdog_timer.timeout.connect(self._on_dns_watchdog_tick)
        self._dns_recheck_timer = QTimer(self)
        self._dns_recheck_timer.setSingleShot(True)
        self._dns_recheck_timer.timeout.connect(self._on_dns_watchdog_tick)
        self._update_dns_watchdog_timer(cfg)

    def _update_dns_watchdog_timer(self, cfg: Optional[dict] = None):
        if not hasattr(self, "dns_watchdog_timer"):
            return
        cur = cfg or core.load_config()
        if not cur.get("dns_enabled") or not cur.get("dns_auto_failover", False):
            self.dns_watchdog_timer.stop()
            if hasattr(self, "_dns_recheck_timer"):
                self._dns_recheck_timer.stop()
            return
        sec = max(30, min(300, int(cur.get("dns_failover_interval_sec", 60) or 60)))
        if self.dns_watchdog_timer.interval() != sec * 1000 or not self.dns_watchdog_timer.isActive():
            self.dns_watchdog_timer.start(sec * 1000)

    def _select_nav(self, idx: int):
        self.nav_buttons[idx].setChecked(True)
        self._switch_page(idx)

    def append_log(self, msg: str):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_view.appendPlainText(f"[{ts}] {msg}")

    def _poll_winws_status(self):
        if self._autotune_active:
            self._apply_autotune_visuals()
        else:
            running = core.is_winws_running()
            if running != self._is_running:
                self._is_running = running
                self._apply_running_visuals(running)
        self._refresh_tg_ui(self._cfg_cache or None)

    @staticmethod
    def _format_bytes(n: int) -> str:
        val = float(n)
        for unit in ("B", "KB", "MB", "GB"):
            if abs(val) < 1024:
                return f"{val:.0f} {unit}" if unit == "B" else f"{val:.1f} {unit}"
            val /= 1024
        return f"{val:.1f} TB"

    def _ensure_tg_proxy_started(self, cfg: dict) -> tuple[bool, str]:
        port = int(cfg.get("tg_proxy_port", 1443) or 1443)
        secret = core.ensure_tg_secret(cfg)
        if self.tg_proxy.is_running() and self.tg_proxy._port == port and self.tg_proxy._secret_hex == secret:
            return True, f"Telegram WS-Мост уже работает на 127.0.0.1:{port}"
        core.stop_tg_proxy_detached()
        return self.tg_proxy.start("127.0.0.1", port, secret)

    def _refresh_tg_ui(self, cfg_override: Optional[dict] = None):
        cfg = cfg_override if isinstance(cfg_override, dict) else core.load_config()
        port = int(cfg.get("tg_proxy_port", 1443) or 1443)
        st = self.tg_proxy.get_stats()
        in_proc = st["running"]
        ext_up = (not in_proc) and core.is_tg_proxy_detached_running()
        active = in_proc or ext_up
        if active:
            mode_note = f"127.0.0.1:{st['port'] if in_proc else port}"
            self.dash_tg_status.setText(f"● Активен ({mode_note})")
            self.dash_tg_status.setStyleSheet("color: #34D399; font-size: 12px; font-weight: 700;")
            self.btn_tg_toggle.setText("Остановить")
            want_obj = "DangerStop"
            if in_proc:
                self.dash_tg_stats.setText(
                    f"Трафик: WS {st['ws']} | CF {st['cf']} | TCP {st['tcp']} | "
                    f"↑ {self._format_bytes(st['bytes_up'])} | ↓ {self._format_bytes(st['bytes_down'])}"
                )
            else:
                self.dash_tg_stats.setText("Запущен в фоне (служба автозапуска)")
        else:
            self.dash_tg_status.setText("● Остановлен")
            self.dash_tg_status.setStyleSheet("color: #FB7185; font-size: 12px; font-weight: 700;")
            self.btn_tg_toggle.setText("Запустить")
            want_obj = "AccentBtn"
            err = st.get("last_error") or "Локальный MTProto-мост через WebSocket (без сторонних VPN)"
            self.dash_tg_stats.setText(err)
        if self.btn_tg_toggle.objectName() != want_obj:
            self.btn_tg_toggle.setObjectName(want_obj)
            self.btn_tg_toggle.style().unpolish(self.btn_tg_toggle)
            self.btn_tg_toggle.style().polish(self.btn_tg_toggle)

    def _on_toggle_tg_proxy(self):
        cfg = core.load_config()
        if self.tg_proxy.is_running() or core.is_tg_proxy_detached_running():
            self.tg_proxy.stop()
            core.stop_tg_proxy_detached()
            self.append_log("Telegram WS-Мост остановлен.")
        else:
            if not cfg.get("tg_proxy_secret"):
                core.ensure_tg_secret(cfg)
                core.save_config(cfg)
            ok, msg = self._ensure_tg_proxy_started(cfg)
            self.append_log(msg)
            if not ok:
                QMessageBox.warning(self, "Telegram WS-Мост", msg)
        self._refresh_tg_ui()

    def _on_open_tg_link(self):
        cfg = core.load_config()
        if not cfg.get("tg_proxy_secret"):
            core.ensure_tg_secret(cfg)
            core.save_config(cfg)
        ok, msg = self._ensure_tg_proxy_started(cfg)
        if not ok:
            QMessageBox.warning(self, "Telegram WS-Мост", msg)
            return
        self._refresh_tg_ui()
        link = self.tg_proxy.get_tg_link()
        if link:
            opened = QDesktopServices.openUrl(QUrl(link))
            if opened:
                self.append_log("Открыта ссылка подключения прокси в Telegram Desktop.")
            else:
                cb = QApplication.clipboard()
                if cb is not None:
                    cb.setText(link)
                self.append_log("Протокол tg:// не открылся; ссылка скопирована в буфер обмена.")
                QMessageBox.information(self, "Telegram WS-Мост", f"Ссылка скопирована (вставьте в Telegram):\n{link}")

    def _on_copy_tg_link(self):
        cfg = core.load_config()
        old_secret = cfg.get("tg_proxy_secret", "")
        secret = core.ensure_tg_secret(cfg)
        if old_secret != secret:
            core.save_config(cfg)
        port = int(cfg.get("tg_proxy_port", 1443) or 1443)
        link = f"tg://proxy?server=127.0.0.1&port={port}&secret=dd{secret}"
        cb = QApplication.clipboard()
        if cb is not None:
            cb.setText(link)
        self.append_log("Ссылка MTProto-прокси скопирована в буфер обмена.")
        QMessageBox.information(self, "Telegram WS-Мост", f"Ссылка скопирована:\n{link}")

    def _on_test_tg_proxy(self):
        cfg = core.load_config()
        if not cfg.get("tg_proxy_secret"):
            core.ensure_tg_secret(cfg)
            core.save_config(cfg)
        if not self.tg_proxy.is_running() and not core.is_tg_proxy_detached_running():
            ok, msg = self._ensure_tg_proxy_started(cfg)
            if not ok:
                QMessageBox.warning(self, "Тест Telegram WS-Моста", msg)
                self._refresh_tg_ui()
                return
        port = int(cfg.get("tg_proxy_port", 1443) or 1443)
        secret = cfg.get("tg_proxy_secret", "")
        self.btn_tg_test.setEnabled(False)
        self.btn_tg_test.setText("Проверка...")
        self.dash_tg_stats.setText("Проверка соединения Telegram WS-Моста (DC2)...")
        self.append_log("Запущена самопроверка Telegram WS-Моста (DC2)...")
        self._run_bg(probe_proxy, self._after_test_tg_proxy, "127.0.0.1", port, secret)

    def _after_test_tg_proxy(self, res):
        self.btn_tg_test.setEnabled(True)
        self.btn_tg_test.setText("Тест")
        ok_call, payload = res
        if not ok_call:
            msg = f"Ошибка теста TG-Моста: {payload}"
            self.append_log(msg)
            self.dash_tg_stats.setText(f"✕ {msg}")
            QMessageBox.warning(self, "Тест Telegram WS-Моста", msg)
            return
        ok, _, msg = payload
        self.append_log(f"[TG-Мост тест] {msg}")
        self.dash_tg_stats.setText(f"{'✓' if ok else '✕'} {msg}")
        if ok:
            QMessageBox.information(self, "Тест Telegram WS-Моста", msg)
        else:
            QMessageBox.warning(self, "Тест Telegram WS-Моста", msg)

    def _populate_dns_provider_combo(self):
        cur_data = self.combo_dns_provider.currentData() if hasattr(self, "combo_dns_provider") and self.combo_dns_provider.count() else None
        self.combo_dns_provider.blockSignals(True)
        self.combo_dns_provider.clear()
        self.combo_dns_provider.addItem("Авто-выбор (самый быстрый рабочий)", "auto")
        for prov in core.get_dns_providers():
            self.combo_dns_provider.addItem(f"{prov['name']}  •  {prov.get('desc', '')}", prov["id"])
        target = cur_data or core.load_config().get("dns_mode", "auto")
        idx = self.combo_dns_provider.findData(target)
        self.combo_dns_provider.setCurrentIndex(idx if idx >= 0 else 0)
        self.combo_dns_provider.blockSignals(False)

    def _set_dns_controls_enabled(self, enabled: bool):
        for attr in ("btn_dns_ai_toggle", "btn_dns_auto_pick", "btn_dns_db_sync", "combo_dns_provider"):
            w = getattr(self, attr, None)
            if w is not None:
                w.setEnabled(enabled)

    def _refresh_dns_ai_ui(self):
        cfg = core.load_config()
        self._cfg_cache = cfg
        st = core.get_dns_status()
        wd = st.get("watchdog") or {}
        if hasattr(self, "chk_dns_failover"):
            self.chk_dns_failover.blockSignals(True)
            self.chk_dns_failover.setChecked(bool(cfg.get("dns_auto_failover", False)))
            self.chk_dns_failover.blockSignals(False)
        if hasattr(self, "combo_dns_provider"):
            want_mode = cfg.get("dns_mode", "auto")
            idx = self.combo_dns_provider.findData(want_mode)
            if idx >= 0 and self.combo_dns_provider.currentIndex() != idx:
                self.combo_dns_provider.blockSignals(True)
                self.combo_dns_provider.setCurrentIndex(idx)
                self.combo_dns_provider.blockSignals(False)

        if st["enabled"]:
            pname = st.get("provider_name") or "DNS"
            lat = int(wd.get("last_latency_ms") or 0)
            lat_txt = f" • {lat} мс" if lat > 0 else ""
            wd_status = wd.get("last_status")
            if wd_status == "offline":
                self.dash_dns_ai_status.setText(f"● {pname} (оффлайн)")
                self.dash_dns_ai_status.setStyleSheet("color: #FBBF24; font-size: 12px; font-weight: 700;")
            elif wd_status == "warning":
                self.dash_dns_ai_status.setText(f"● {pname} (перепроверка...)")
                self.dash_dns_ai_status.setStyleSheet("color: #FBBF24; font-size: 12px; font-weight: 700;")
            else:
                self.dash_dns_ai_status.setText(f"● {pname} ({st['mode']}{lat_txt})")
                self.dash_dns_ai_status.setStyleSheet("color: #34D399; font-size: 12px; font-weight: 700;")
            self.btn_dns_ai_toggle.setText("Отключить")
            want_obj = "DangerStop"
            prov = core.get_dns_provider_by_id(st.get("provider_id") or "")
            ev = wd.get("last_event") or ""
            desc_base = f"{prov['name']}: {prov.get('desc', '')} ({st.get('template', '')})" if prov else f"Активный DNS: {st.get('template', st['mode'])}"
            if ev:
                desc_base += f" | Событие: {ev}"
            self.dash_dns_sub.setText(desc_base)
        else:
            self.dash_dns_ai_status.setText("● Отключён")
            self.dash_dns_ai_status.setStyleSheet("color: #A79AB8; font-size: 12px; font-weight: 700;")
            self.btn_dns_ai_toggle.setText("Включить")
            want_obj = "AccentBtn"
            self.dash_dns_sub.setText(
                f"В базе {len(core.get_dns_providers())} DNS-профилей • авто-выбор самого быстрого и защита от сбоев при бане"
            )
        if self.btn_dns_ai_toggle.objectName() != want_obj:
            self.btn_dns_ai_toggle.setObjectName(want_obj)
            self.btn_dns_ai_toggle.style().unpolish(self.btn_dns_ai_toggle)
            self.btn_dns_ai_toggle.style().polish(self.btn_dns_ai_toggle)

    def _on_dns_failover_toggled(self, checked: bool):
        cfg = core.update_config({"dns_auto_failover": bool(checked)})
        self._cfg_cache = cfg
        if not checked:
            self.dns_watchdog_timer.stop()
            self._dns_recheck_timer.stop()
            core.cancel_dns_watchdog()
            self._refresh_dns_ai_ui()
        else:
            self._update_dns_watchdog_timer(cfg)
        self.append_log(f"Авто-переключение DNS при бане: {'ВКЛ' if checked else 'ВЫКЛ'}")

    def _on_dns_provider_combo_changed(self):
        mode = str(self.combo_dns_provider.currentData() or "auto")
        cfg = core.load_config()
        if cfg.get("dns_mode") == mode:
            return
        self._dns_recheck_timer.stop()
        if core.get_dns_status().get("enabled") or cfg.get("dns_enabled"):
            self._dns_user_busy = True
            self._set_dns_controls_enabled(False)
            self.btn_dns_ai_toggle.setText("Переключение...")
            self.append_log(f"Переключение DNS на режим «{mode}»...")
            self._run_bg(core.enable_dns, self._after_toggle_dns_ai, mode, True)
        else:
            self._cfg_cache = core.update_config({"dns_mode": mode})

    def _on_toggle_dns_ai(self):
        self._dns_recheck_timer.stop()
        st = core.get_dns_status()
        self._dns_user_busy = True
        self._set_dns_controls_enabled(False)
        self.btn_dns_ai_toggle.setText("Настройка...")
        if st["enabled"]:
            self.append_log("Отключение шифрованного DNS и возврат системного DHCP...")
            self._run_bg(core.disable_dns, self._after_toggle_dns_ai)
        else:
            mode = str(self.combo_dns_provider.currentData() or "auto")
            self.append_log(f"Включение Умного DNS (режим: {mode})...")
            self._run_bg(core.enable_dns, self._after_toggle_dns_ai, mode, True)

    def _after_toggle_dns_ai(self, res):
        self._dns_user_busy = False
        self._set_dns_controls_enabled(True)
        self._refresh_dns_ai_ui()
        self._update_dns_watchdog_timer()
        ok_call, payload = res
        if ok_call:
            if isinstance(payload, tuple) and len(payload) >= 2:
                ok, msg = payload[0], payload[1]
            else:
                ok, msg = False, str(payload)
            self.append_log(msg)
            if ok:
                QMessageBox.information(self, "Умный DNS", msg)
            else:
                QMessageBox.warning(self, "Умный DNS", msg)
        else:
            self.append_log(f"Ошибка DNS: {payload}")
            QMessageBox.warning(self, "Умный DNS", str(payload))

    def _on_auto_pick_dns(self):
        self._dns_user_busy = True
        self._set_dns_controls_enabled(False)
        self.dash_dns_ai_status.setText("● Тест всех DNS...")
        self.append_log("Запущен тест скорости и доступности всех DoH DNS-серверов...")
        self._run_bg(self._auto_pick_dns_worker, self._after_auto_pick_dns)

    def _auto_pick_dns_worker(self) -> dict:
        bench = core.benchmark_all_dns_providers(timeout=3.0)
        cfg = core.load_config()
        applied = None
        if cfg.get("dns_enabled") or core.get_dns_status().get("enabled"):
            working = [r for r in bench if r["ok"]]
            if working:
                best_id = working[0]["id"]
                preserve_auto = (cfg.get("dns_mode", "auto") == "auto")
                ok, msg, _ = core.enable_dns(best_id, auto_probe=False, _preserve_auto_mode=preserve_auto)
                applied = (ok, msg, working[0])
        return {"bench": bench, "applied": applied}

    def _after_auto_pick_dns(self, res):
        self._dns_user_busy = False
        self._set_dns_controls_enabled(True)
        ok_call, payload = res
        if not ok_call or not isinstance(payload, dict):
            self._refresh_dns_ai_ui()
            self.append_log(f"Ошибка теста DNS: {payload}")
            QMessageBox.warning(self, "Авто-выбор DNS", str(payload))
            return
        bench = payload.get("bench") or []
        lines = []
        for r in bench:
            if r["ok"]:
                line = f"[OK {r['latency_ms']} мс] {r['name']} ({r['id']})"
            else:
                line = f"[FAIL] {r['name']} — {r['error']}"
            lines.append(line)
            self.append_log("  " + line)
        applied = payload.get("applied")
        if applied:
            self.append_log(applied[1])
            lines.append(f"\nПрименён лучший: {applied[1]}")
        else:
            working = [r for r in bench if r["ok"]]
            if working:
                lines.append(f"\nЛучший DNS сейчас: {working[0]['name']} ({working[0]['latency_ms']} мс). Нажмите «Включить».")
        self._refresh_dns_ai_ui()
        self._update_dns_watchdog_timer()
        QMessageBox.information(self, "Результаты теста DNS", "\n".join(lines[:14]))

    def _on_sync_ip_db(self):
        self._set_dns_controls_enabled(False)
        self.append_log("Обновление личной базы IP и DNS с GitHub...")
        self._run_bg(self._sync_and_verify_ip_db_worker, self._after_sync_ip_db)

    def _sync_and_verify_ip_db_worker(self) -> tuple[bool, str, dict]:
        ok, msg, _ = core.sync_ip_db_from_github(timeout=8.0)
        health = core.verify_ip_db_health(timeout=2.0)
        return ok, msg, health

    def _after_sync_ip_db(self, res):
        self._set_dns_controls_enabled(True)
        self._populate_dns_provider_combo()
        self._refresh_dns_ai_ui()
        self._refresh_discord_hosts_ui()
        ok_call, payload = res
        if not ok_call:
            self.append_log(f"Ошибка обновления БД IP: {payload}")
            QMessageBox.warning(self, "База IP и DNS", str(payload))
            return
        ok, msg, health = payload
        self.append_log(msg)
        summary = [msg, ""]
        label_map = {"discord": "Discord Media", "youtube": "YouTube ytimg", "dbd_cf": "DbD CloudFront", "dbd_edge": "DbD Cloudflare"}
        for k, title in label_map.items():
            h = health.get(k) or {}
            top = ", ".join(f"{ip} ({ms}мс)" for ip, ms in (h.get("top") or [])[:2])
            summary.append(f"{title}: живо {h.get('alive', 0)}/{h.get('total', 0)} | {top or 'нет ответа'}")
        txt = "\n".join(summary)
        if ok:
            QMessageBox.information(self, "База IP и DNS", txt)
        else:
            QMessageBox.warning(self, "База IP и DNS (локальная проверка)", txt)

    def _on_dns_watchdog_tick(self):
        if self._dns_watchdog_busy or self._dns_user_busy:
            return
        cfg = core.load_config()
        if not cfg.get("dns_enabled") or not cfg.get("dns_auto_failover", False):
            self._update_dns_watchdog_timer(cfg)
            return
        self._dns_watchdog_busy = True
        self._run_bg(core.dns_watchdog_tick, self._after_dns_watchdog_tick)

    def _after_dns_watchdog_tick(self, res):
        self._dns_watchdog_busy = False
        if self._dns_user_busy:
            return
        ok_call, info = res
        if not ok_call or not isinstance(info, dict):
            return
        act = info.get("action")
        if act == "warning":
            recheck_ms = int(info.get("recheck_sec", 8)) * 1000
            self._dns_recheck_timer.start(recheck_ms)
        elif act == "switched":
            msg = f"Авто-переключение DNS: {info.get('old_name')} -> {info.get('new_name')} ({info.get('latency_ms')} мс)"
            self.append_log(msg)
            if self.tray_icon.isVisible():
                self.tray_icon.showMessage("Умный DNS", msg, QSystemTrayIcon.MessageIcon.Information, 4000)
        elif act == "switch_failed":
            self.append_log(f"[DNS Watchdog] Сбой переключения: {info.get('error')}")
        if not self._dns_user_busy:
            self._refresh_dns_ai_ui()

    def _on_copy_dns_ai_doh(self):
        st = core.get_dns_status()
        sel_id = str(self.combo_dns_provider.currentData() or "auto") if hasattr(self, "combo_dns_provider") else "auto"
        prov = core.get_dns_provider_by_id(sel_id) if sel_id != "auto" else None
        tpl = st.get("template") or (prov.get("doh_template") if prov else core.DNS_AI_TEMPLATE)
        cb = QApplication.clipboard()
        if cb is not None:
            cb.setText(tpl)
        self.append_log(f"DoH-адрес скопирован: {tpl}")
        QMessageBox.information(self, "Умный DNS", f"Адрес DoH скопирован в буфер:\n{tpl}")

    def _refresh_voice_ui(self):
        if not hasattr(self, "dash_voice_status"):
            return
        cfg = core.load_config()
        vkey = cfg.get("discord_voice_profile", "low_ping")
        vinfo = core.DISCORD_VOICE_PROFILES.get(vkey, {})
        vname = vinfo.get("name", vkey).split("(")[0].strip()
        udp = str(cfg.get("udp_mode", "narrow")).upper()
        ds_idx = int(cfg.get("discord_strategy_index", 0) or 0)
        ds_note = f"Своя TCP #{ds_idx}" if ds_idx > 0 else "Общая TCP"
        self.dash_voice_status.setText(f"● {vname} • {udp} • {ds_note}")
        color = "#A79AB8" if udp == "DISABLED" else "#34D399"
        self.dash_voice_status.setStyleSheet(f"color: {color}; font-size: 12px; font-weight: 700;")
        if hasattr(self, "combo_dash_voice_profile"):
            pos = self.combo_dash_voice_profile.findData(vkey)
            if pos >= 0 and self.combo_dash_voice_profile.currentIndex() != pos:
                self.combo_dash_voice_profile.blockSignals(True)
                self.combo_dash_voice_profile.setCurrentIndex(pos)
                self.combo_dash_voice_profile.blockSignals(False)

    def _on_apply_dash_voice(self):
        vkey = str(self.combo_dash_voice_profile.currentData() or "low_ping")
        cfg = core.update_config({"discord_voice_profile": vkey})
        self._cfg_cache = cfg
        vname = core.DISCORD_VOICE_PROFILES.get(vkey, {}).get("name", vkey)
        self.append_log(f"Установлен профиль Discord Voice: {vname}")
        if (not self._autotune_active) and core.is_winws_running():
            self.btn_dash_voice_apply.setEnabled(False)
            self._run_bg(core.start_bypass_background, self._after_apply_dash_voice)
        else:
            self.refresh_all_state()
            QMessageBox.information(self, "Discord Voice", f"Профиль «{vname}» сохранён.")

    def _after_apply_dash_voice(self, res):
        self.btn_dash_voice_apply.setEnabled(True)
        ok_call, payload = res
        if ok_call:
            ok, msg = payload
            self.append_log(msg)
            if not ok:
                QMessageBox.warning(self, "Ошибка запуска", msg)
        else:
            QMessageBox.warning(self, "Ошибка запуска", str(payload))
        self.refresh_all_state()

    def _on_test_discord_voice(self):
        for attr in ("btn_dash_voice_test", "btn_settings_voice_test"):
            b = getattr(self, attr, None)
            if b is not None:
                b.setEnabled(False)
        if hasattr(self, "dash_voice_status"):
            self.dash_voice_status.setText("● Замер пинга/джиттера UDP...")
        self.append_log("Запущена диагностика Discord Voice (UDP STUN джиттер/потери + Gateway/CDN)...")
        self._run_bg(core.diagnose_discord_voice, self._after_test_discord_voice)

    def _after_test_discord_voice(self, res):
        for attr in ("btn_dash_voice_test", "btn_settings_voice_test"):
            b = getattr(self, attr, None)
            if b is not None:
                b.setEnabled(True)
        self._refresh_voice_ui()
        ok_call, info = res
        if not ok_call or not isinstance(info, dict):
            self.append_log(f"Ошибка теста Discord Voice: {info}")
            QMessageBox.warning(self, "Диагностика Discord Voice", str(info))
            return
        gw_ok, gw_c = info["gateway"]
        cdn_ok, cdn_c = info["cdn"]
        med_ok, med_c = info["media"]
        report = (
            f"STUN UDP ({info['stun_server']}): {info['recv']}/{info['sent']} пакетов, "
            f"потери {info['loss_pct']}%, пинг {info['avg_ms']} мс (min {info['min_ms']} / max {info['max_ms']}), "
            f"джиттер {info['jitter_ms']} мс\n"
            f"Gateway TCP: {'OK' if gw_ok else 'FAIL'} ({gw_c})  |  "
            f"CDN: {'OK' if cdn_ok else 'FAIL'} ({cdn_c})  |  "
            f"Media: {'OK' if med_ok else 'FAIL'} ({med_c})\n\n"
            f"{info['verdict']}"
        )
        self.append_log(f"[Discord Voice тест] потери={info['loss_pct']}%, avg={info['avg_ms']}мс, джиттер={info['jitter_ms']}мс")
        if info["stun_ok"] and gw_ok and info["loss_pct"] == 0:
            QMessageBox.information(self, "Диагностика Discord Voice", report)
        else:
            QMessageBox.warning(self, "Диагностика Discord Voice", report)

    def _refresh_discord_hosts_ui(self):
        st = core.get_discord_hosts_status()
        if hasattr(self, "dash_ds_hosts_sub"):
            db = core.load_ip_db()
            self.dash_ds_hosts_sub.setText(
                f"Обходит IP-бан провайдера на превью YouTube и картинки Discord через hosts "
                f"(личная БД: {len(db.get('discord_media_ips', []))} DS / {len(db.get('youtube_img_ips', []))} YT IP)"
            )
        if st["enabled"]:
            if st.get("has_youtube") and st.get("has_gateway"):
                self.dash_ds_hosts_status.setText(f"● Активен (DS+GW {len(st['discord_ips'])} + YT {len(st['youtube_ips'])} IP)")
                self.dash_ds_hosts_status.setStyleSheet("color: #34D399; font-size: 12px; font-weight: 700;")
            elif not st.get("has_gateway"):
                self.dash_ds_hosts_status.setText("● Обновите IP (нет gateway.discord.gg)")
                self.dash_ds_hosts_status.setStyleSheet("color: #FBBF24; font-size: 12px; font-weight: 700;")
            else:
                self.dash_ds_hosts_status.setText(f"● Обновите IP (только DS {len(st['discord_ips'])} IP)")
                self.dash_ds_hosts_status.setStyleSheet("color: #FBBF24; font-size: 12px; font-weight: 700;")
            self.btn_ds_hosts_toggle.setText("Отключить")
            want_obj = "DangerStop"
        else:
            self.dash_ds_hosts_status.setText("● Отключён")
            self.dash_ds_hosts_status.setStyleSheet("color: #A79AB8; font-size: 12px; font-weight: 700;")
            self.btn_ds_hosts_toggle.setText("Включить")
            want_obj = "AccentBtn"
        if self.btn_ds_hosts_toggle.objectName() != want_obj:
            self.btn_ds_hosts_toggle.setObjectName(want_obj)
            self.btn_ds_hosts_toggle.style().unpolish(self.btn_ds_hosts_toggle)
            self.btn_ds_hosts_toggle.style().polish(self.btn_ds_hosts_toggle)

    def _on_toggle_discord_hosts(self):
        st = core.get_discord_hosts_status()
        self.btn_ds_hosts_toggle.setEnabled(False)
        self.btn_ds_hosts_refresh.setEnabled(False)
        self.btn_ds_hosts_toggle.setText("Применение...")
        if st["enabled"]:
            self.append_log("Удаление записей Discord и YouTube из файла hosts...")
            self._run_bg(core.disable_discord_hosts_fix, self._after_discord_hosts_change)
        else:
            self.append_log("Подбор доступных IP для картинок Discord и превью YouTube в hosts...")
            self._run_bg(core.enable_discord_hosts_fix, self._after_discord_hosts_change)

    def _on_refresh_discord_hosts(self):
        self.btn_ds_hosts_toggle.setEnabled(False)
        self.btn_ds_hosts_refresh.setEnabled(False)
        self.append_log("Синхронизация БД IP с GitHub и переподбор рабочих IP (hosts)...")
        self._run_bg(self._refresh_hosts_with_db_sync, self._after_discord_hosts_change)

    def _refresh_hosts_with_db_sync(self) -> tuple[bool, str]:
        core.sync_ip_db_from_github(timeout=4.0)
        return core.enable_discord_hosts_fix()

    def _after_discord_hosts_change(self, res):
        self.btn_ds_hosts_toggle.setEnabled(True)
        self.btn_ds_hosts_refresh.setEnabled(True)
        self._refresh_discord_hosts_ui()
        ok_call, payload = res
        if ok_call:
            ok, msg = payload
            self.append_log(msg)
            if ok:
                QMessageBox.information(self, "Фикс картинок Discord", msg)
            else:
                QMessageBox.warning(self, "Фикс картинок Discord", msg)
        else:
            self.append_log(f"Ошибка фикса Discord hosts: {payload}")
            QMessageBox.warning(self, "Фикс картинок Discord", str(payload))

    def _refresh_dbd_hosts_ui(self):
        if not hasattr(self, "dbd_hosts_status_lbl"):
            return
        st = core.get_dbd_hosts_status()
        if st["enabled"]:
            self.dbd_hosts_status_lbl.setText(
                f"● DbD hosts активен (CF {len(st['cloudfront_ips'])} + Edge {len(st['cloudflare_ips'])} IP)"
            )
            self.dbd_hosts_status_lbl.setStyleSheet("color: #34D399; font-size: 12px; font-weight: 700;")
            self.btn_dbd_hosts_toggle.setText("Отключить DbD hosts")
            want_obj = "DangerStop"
        else:
            self.dbd_hosts_status_lbl.setText("● Исключения DbD активны • hosts выкл.")
            self.dbd_hosts_status_lbl.setStyleSheet("color: #A79AB8; font-size: 12px; font-weight: 700;")
            self.btn_dbd_hosts_toggle.setText("Включить DbD hosts")
            want_obj = "AccentBtn"
        if self.btn_dbd_hosts_toggle.objectName() != want_obj:
            self.btn_dbd_hosts_toggle.setObjectName(want_obj)
            self.btn_dbd_hosts_toggle.style().unpolish(self.btn_dbd_hosts_toggle)
            self.btn_dbd_hosts_toggle.style().polish(self.btn_dbd_hosts_toggle)

    def _on_toggle_dbd_hosts(self):
        st = core.get_dbd_hosts_status()
        self.btn_dbd_hosts_toggle.setEnabled(False)
        self.btn_dbd_diag.setEnabled(False)
        if st["enabled"]:
            self.append_log("Удаление записей Dead by Daylight из файла hosts...")
            self._run_bg(core.disable_dbd_hosts_fix, self._after_dbd_hosts_change)
        else:
            self.append_log("Подбор рабочих CloudFront/Cloudflare IP для Dead by Daylight...")
            self._run_bg(core.enable_dbd_hosts_fix, self._after_dbd_hosts_change)

    def _after_dbd_hosts_change(self, res):
        self.btn_dbd_hosts_toggle.setEnabled(True)
        self.btn_dbd_diag.setEnabled(True)
        self._refresh_dbd_hosts_ui()
        ok_call, payload = res
        if ok_call:
            ok, msg = payload
            self.append_log(msg)
            if ok:
                QMessageBox.information(self, "Dead by Daylight", msg)
            else:
                QMessageBox.warning(self, "Dead by Daylight", msg)
        else:
            self.append_log(f"Ошибка DbD hosts: {payload}")
            QMessageBox.warning(self, "Dead by Daylight", str(payload))

    def _on_diagnose_dbd(self):
        self.btn_dbd_diag.setEnabled(False)
        self.btn_dbd_hosts_toggle.setEnabled(False)
        self.dbd_hosts_status_lbl.setText("● Проверка серверов DbD...")
        self.append_log("Проверка серверов Dead by Daylight (BHVR Auth, CDN, EAC, AWS GameLift)...")
        self._run_bg(core.diagnose_dbd_connectivity, self._after_diagnose_dbd)

    def _after_diagnose_dbd(self, res):
        self.btn_dbd_diag.setEnabled(True)
        self.btn_dbd_hosts_toggle.setEnabled(True)
        self._refresh_dbd_hosts_ui()
        ok_call, payload = res
        if not ok_call or not isinstance(payload, dict):
            self.append_log(f"Ошибка диагностики DbD: {payload}")
            QMessageBox.warning(self, "Dead by Daylight", str(payload))
            return
        lines = []
        for c in payload["checks"]:
            mark = "OK" if c["ok"] else "FAIL"
            line = f"[{mark}] {c['label']} ({c['host']}): {c['info']}"
            lines.append(line)
            self.append_log("  " + line)
        verdict = payload["verdict"]
        self.append_log(f"Итог DbD ({payload['ok_count']}/{payload['total']}): {verdict}")
        report_txt = "\n".join(lines) + f"\n\n{verdict}"
        if payload["ok_count"] == payload["total"]:
            QMessageBox.information(self, "Диагностика Dead by Daylight", report_txt)
        else:
            QMessageBox.warning(self, "Диагностика Dead by Daylight", report_txt)

    def _apply_integrity_badge(self, report: dict):
        self._integrity_report_cache = report
        if not hasattr(self, "dash_integrity_status"):
            return
        ok = bool(report.get("ok"))
        present = int(report.get("present", 0))
        total = int(report.get("total", 0))
        bad = len(report.get("missing") or []) + len(report.get("corrupted") or [])
        def_st = getattr(self, "_defender_status_cache", None) or {}
        def_prefix = ""
        if def_st.get("ok") and not def_st.get("need_admin"):
            def_prefix = "В исключениях • " if def_st.get("excluded") else "Не в исключениях • "
        if ok:
            self.dash_integrity_status.setText(f"● {def_prefix}Файлы {present}/{total} OK")
            self.dash_integrity_status.setStyleSheet("color: #34D399; font-size: 12px; font-weight: 700;")
        else:
            self.dash_integrity_status.setText(f"● {def_prefix}Проблемных файлов: {bad} ({present}/{total})")
            self.dash_integrity_status.setStyleSheet("color: #FBBF24; font-size: 12px; font-weight: 700;")

    def _apply_defender_ui(self, st: dict):
        if isinstance(st, dict):
            self._defender_status_cache = st
        st_cur = getattr(self, "_defender_status_cache", None) or {}
        excluded = bool(st_cur.get("excluded"))
        for attr, add_label in (
            ("btn_dash_defender_add", "Добавить в исключения"),
            ("btn_logs_defender_add", "В исключения Защитника"),
        ):
            btn = getattr(self, attr, None)
            if btn is None:
                continue
            btn.setText("Убрать из исключений" if excluded else add_label)
            want_obj = "DangerStop" if excluded else "AccentBtn"
            if btn.objectName() != want_obj:
                btn.setObjectName(want_obj)
                btn.style().unpolish(btn)
                btn.style().polish(btn)
        rep = getattr(self, "_integrity_report_cache", None)
        if isinstance(rep, dict) and rep:
            self._apply_integrity_badge(rep)

    def _set_sec_buttons_enabled(self, enabled: bool):
        for attr in (
            "btn_dash_defender_add",
            "btn_dash_check_integrity",
            "btn_dash_repair_files",
            "btn_logs_defender_add",
            "btn_logs_check_integrity",
            "btn_logs_repair_files",
        ):
            w = getattr(self, attr, None)
            if w is not None:
                w.setEnabled(enabled)

    def _toggle_defender_worker(self, remove: bool) -> tuple[bool, str, dict]:
        ok, msg = core.remove_defender_exclusions() if remove else core.add_defender_exclusions()
        st = core.get_defender_exclusion_status()
        if ok and st.get("ok") and not st.get("need_admin"):
            st["excluded"] = not remove
        elif ok:
            st = {"ok": True, "need_admin": False, "excluded": not remove}
        return ok, msg, st

    def _on_toggle_defender_exclusions(self):
        cur = getattr(self, "_defender_status_cache", None) or {}
        remove = bool(cur.get("excluded"))
        self._set_sec_buttons_enabled(False)
        if remove:
            self.append_log("Удаление Unfit Zapret из исключений Защитника Windows...")
        else:
            self.append_log("Добавление папки и файлов Unfit Zapret в исключения Защитника Windows...")
        self._run_bg(lambda: self._toggle_defender_worker(remove), self._after_toggle_defender_exclusions)

    def _after_toggle_defender_exclusions(self, res):
        self._set_sec_buttons_enabled(True)
        ok_call, payload = res
        if not ok_call:
            self.append_log(f"Ошибка Защитника Windows: {payload}")
            QMessageBox.warning(self, "Защитник Windows", str(payload))
            return
        ok, msg, st = payload
        self._apply_defender_ui(st)
        self.append_log(msg.replace("\n", " | "))
        if ok:
            QMessageBox.information(self, "Защитник Windows", msg)
        else:
            QMessageBox.warning(self, "Защитник Windows", msg)
        self._refresh_diagnostics()

    def _on_check_integrity(self):
        self._set_sec_buttons_enabled(False)
        self.append_log("Проверка целостности файлов (движок, WinDivert, .bin, Lua, списки)...")
        self._run_bg(core.check_files_integrity, self._after_check_integrity)

    def _after_check_integrity(self, res):
        self._set_sec_buttons_enabled(True)
        ok_call, report = res
        if not ok_call or not isinstance(report, dict):
            self.append_log(f"Ошибка проверки целостности: {report}")
            QMessageBox.warning(self, "Проверка целостности", str(report))
            return
        self._apply_integrity_badge(report)
        self._refresh_diagnostics()
        missing = report.get("missing") or []
        corrupted = report.get("corrupted") or []
        if report.get("ok"):
            msg = f"Все {report['present']}/{report['total']} файлов проверены и целы."
            self.append_log(msg)
            QMessageBox.information(self, "Проверка целостности", msg)
            return
        lines = [f"Проверенные файлы: {report['present']}/{report['total']}."]
        if missing:
            lines.append("Отсутствуют:\n• " + "\n• ".join(missing[:12]))
            if len(missing) > 12:
                lines.append(f"... и ещё {len(missing) - 12}")
        if corrupted:
            lines.append("Повреждены / 0 Б:\n• " + "\n• ".join(corrupted[:12]))
        lines.append("\nНажмите «Восстановить файлы», чтобы скачать или распаковать их заново.")
        msg = "\n\n".join(lines)
        self.append_log(f"Обнаружены проблемы целостности: отсутствует={len(missing)}, повреждено={len(corrupted)}")
        QMessageBox.warning(self, "Проверка целостности", msg)

    def _on_repair_files(self):
        self._set_sec_buttons_enabled(False)
        self.append_log("Восстановление отсутствующих или повреждённых файлов...")
        self._run_bg(core.repair_missing_files, self._after_repair_files)

    def _after_repair_files(self, res):
        self._set_sec_buttons_enabled(True)
        ok_call, payload = res
        if not ok_call:
            self.append_log(f"Ошибка восстановления: {payload}")
            QMessageBox.warning(self, "Восстановление файлов", str(payload))
            self.refresh_all_state()
            return
        ok, msg, report = payload
        if isinstance(report, dict):
            self._apply_integrity_badge(report)
        self.append_log(msg)
        self.refresh_all_state()
        if ok:
            QMessageBox.information(self, "Восстановление файлов", msg)
        else:
            QMessageBox.warning(self, "Восстановление файлов", msg)

    def _on_create_shortcut(self):
        ok, msg = core.create_desktop_shortcut()
        self.append_log(msg)
        if ok:
            QMessageBox.information(self, "Ярлык", msg)
        else:
            QMessageBox.warning(self, "Ярлык", msg)

    def _apply_running_visuals(self, running: bool):
        icon = self.icon_active if running else self.icon_idle
        self.setWindowIcon(icon)
        self.tray_icon.setIcon(icon)
        self.brand_icon_lbl.setPixmap(icon.pixmap(42, 42))
        self.root_canvas.set_active_mode(running)

        if running:
            self.status_banner.setObjectName("StatusBannerActive")
            self.dash_status_title.setText("СИЛА АКТИВНА • ОБХОД ВКЛЮЧЁН")
            self.dash_status_title.setStyleSheet("color: #FDE68A; font-size: 17px; font-weight: 800;")
            pids = core.get_winws_pids()
            pid_str = f" (PID: {', '.join(map(str, pids))})" if pids else ""
            self.dash_status_desc.setText(f"Процесс {core.get_engine_name()} защищает трафик в фоне{pid_str}.")
            self.btn_toggle_bypass.setText("Остановить обход")
            self.btn_toggle_bypass.setObjectName("DangerStop")
            self.sb_status_lbl.setText("● Активен")
            self.sb_status_lbl.setStyleSheet("color: #FBBF24; font-weight: 700; font-size: 12px;")
            self.tray_act_toggle.setText("Остановить обход")
            self.tray_icon.setToolTip(f"{APP_TITLE}\nСтатус: Активен")
        else:
            self.status_banner.setObjectName("StatusBannerStopped")
            self.dash_status_title.setText("ОБХОД ОСТАНОВЛЕН")
            self.dash_status_title.setStyleSheet("color: #FB7185; font-size: 17px; font-weight: 800;")
            self.dash_status_desc.setText("Нажмите «Активировать обход», чтобы пробудить DPI-защиту.")
            self.btn_toggle_bypass.setText("Активировать обход")
            self.btn_toggle_bypass.setObjectName("PrimaryStart")
            self.sb_status_lbl.setText("● Остановлен")
            self.sb_status_lbl.setStyleSheet("color: #FB7185; font-weight: 700; font-size: 12px;")
            self.tray_act_toggle.setText("Активировать обход")
            self.tray_icon.setToolTip(f"{APP_TITLE}\nСтатус: Остановлен")

        for w in (self.status_banner, self.btn_toggle_bypass):
            w.style().unpolish(w)
            w.style().polish(w)

    def _apply_autotune_visuals(self):
        self.setWindowIcon(self.icon_idle)
        self.tray_icon.setIcon(self.icon_idle)
        self.brand_icon_lbl.setPixmap(self.icon_idle.pixmap(42, 42))
        self.root_canvas.set_active_mode(False)

        self.status_banner.setObjectName("StatusBannerStopped")
        self.dash_status_title.setText("АВТО-ТЮНИНГ • ОБХОД ОСТАНОВЛЕН")
        self.dash_status_title.setStyleSheet("color: #C084FC; font-size: 17px; font-weight: 800;")
        self.dash_status_desc.setText("Основной обход отключён на время подбора, чтобы результаты проверки не искажались.")
        self.btn_toggle_bypass.setText("Идёт авто-тюнинг...")
        self.btn_toggle_bypass.setObjectName("DangerStop")
        self.btn_toggle_bypass.setEnabled(False)
        self.btn_restart_bypass.setEnabled(False)
        self.sb_status_lbl.setText("● Авто-тюнинг")
        self.sb_status_lbl.setStyleSheet("color: #C084FC; font-weight: 700; font-size: 12px;")
        self.tray_act_toggle.setText("Идёт авто-тюнинг...")
        self.tray_act_toggle.setEnabled(False)
        self.tray_icon.setToolTip(f"{APP_TITLE}\nСтатус: Авто-тюнинг")

        for w in (self.status_banner, self.btn_toggle_bypass):
            w.style().unpolish(w)
            w.style().polish(w)

    def refresh_all_state(self):
        if self._autotune_active:
            self._is_running = False
            self._apply_autotune_visuals()
        else:
            self._is_running = core.is_winws_running()
            self._apply_running_visuals(self._is_running)

        cfg = core.load_config()
        self._cfg_cache = cfg
        idx = cfg.get("index", 0)
        strat_str = cfg.get("strategy", "")
        strat_label = f"#{idx}" if idx else "Кастомная"
        if 1 <= idx <= len(core.STRATEGIES) and core.STRATEGIES[idx - 1]["args"] == strat_str:
            strat_label = f"#{idx} ({core.STRATEGIES[idx - 1]['name']})"

        self.dash_cfg_strat.setText(f"Стратегия: {strat_label}")
        ws_mode = cfg.get("youtube_ws_mode", "ws-fixer-tcp")
        ws_label = core.YOUTUBE_WS_MODES.get(ws_mode, ws_mode)
        ds_idx = int(cfg.get("discord_strategy_index", 0) or 0)
        ds_tag = f"  •  DS: #{ds_idx}" if ds_idx > 0 else ""
        self.dash_cfg_udp.setText(f"Движок: zapret2 ({core.get_engine_name()})  •  UDP: {cfg.get('udp_mode', 'narrow').upper()}{ds_tag}")
        self.dash_cfg_ws.setText(f"YouTube WS: {ws_label}")
        self.dash_cfg_sni.setText(f"Fake SNI: {cfg.get('fake_sni', 'www.sferum.ru')}")
        self.sb_strat_lbl.setText(f"Стратегия: #{idx if idx else '?'}")
        self._refresh_tg_ui(cfg)
        self._refresh_dns_ai_ui()
        self._refresh_voice_ui()
        self._refresh_discord_hosts_ui()
        self._refresh_dbd_hosts_ui()
        self._refresh_diagnostics()
        self._update_dns_watchdog_timer(cfg)

        info = core.get_autorun_info()
        if info["enabled"]:
            if info["path_matches"]:
                self.dash_autorun_status.setText("ВКЛЮЧЁН (Boot + Logon)" if core.IS_WINDOWS else "ВКЛЮЧЁН (systemd)")
                self.dash_autorun_status.setStyleSheet("color: #FBBF24; font-size: 13px; font-weight: 700;")
                self.sb_autorun_lbl.setText("Автостарт: ВКЛ")
                self.sb_autorun_lbl.setStyleSheet("color: #FBBF24; font-size: 11px;")
            else:
                self.dash_autorun_status.setText("ВКЛЮЧЁН (требуется обновление пути)")
                self.dash_autorun_status.setStyleSheet("color: #FB923C; font-size: 13px; font-weight: 700;")
                self.sb_autorun_lbl.setText("Автостарт: УСТАРЕЛ")
                self.sb_autorun_lbl.setStyleSheet("color: #FB923C; font-size: 11px;")
            self.btn_toggle_autorun.setText("Отключить автозапуск")
            self.btn_toggle_autorun.setObjectName("SecondaryBtn")
        else:
            self.dash_autorun_status.setText("ОТКЛЮЧЁН")
            self.dash_autorun_status.setStyleSheet("color: #A79AB8; font-size: 13px; font-weight: 700;")
            self.sb_autorun_lbl.setText("Автостарт: ВЫКЛ")
            self.sb_autorun_lbl.setStyleSheet("color: #A79AB8; font-size: 11px;")
            self.btn_toggle_autorun.setText("Включить автозапуск")
            self.btn_toggle_autorun.setObjectName("AccentBtn")

        self.btn_toggle_autorun.style().unpolish(self.btn_toggle_autorun)
        self.btn_toggle_autorun.style().polish(self.btn_toggle_autorun)

    def _start_startup_network_tasks(self):
        self._latest_release_url = f"https://github.com/{core.GITHUB_OWNER}/{core.GITHUB_REPO}/releases"
        self._latest_asset_url = ""
        self._run_bg(core.check_files_integrity, self._on_startup_integrity_checked)
        self._run_bg(core.upgrade_discord_hosts_if_needed, self._on_startup_hosts_upgraded)
        self._run_bg(lambda: core.sync_ip_db_from_github(timeout=6.0), self._on_startup_ip_db_synced)
        if core.IS_WINDOWS:
            self._run_bg(core.get_defender_exclusion_status, self._on_startup_defender_checked)
        self._run_bg(core.fetch_github_avatar, self._on_avatar_loaded)
        self._on_check_updates(silent=True)

    def _on_startup_hosts_upgraded(self, res):
        ok_call, payload = res
        if not ok_call or not isinstance(payload, tuple):
            return
        changed, msg = payload
        if msg:
            self.append_log(f"[hosts] {msg}")
        if changed:
            self._refresh_discord_hosts_ui()

    def _on_startup_ip_db_synced(self, res):
        ok_call, payload = res
        if not ok_call or not isinstance(payload, tuple):
            return
        ok, msg, _ = payload
        if ok:
            self.append_log(msg)
            self._populate_dns_provider_combo()
            self._refresh_dns_ai_ui()
            self._refresh_discord_hosts_ui()

    def _on_startup_defender_checked(self, res):
        ok_call, st = res
        if ok_call and isinstance(st, dict):
            self._apply_defender_ui(st)

    def _on_startup_integrity_checked(self, res):
        ok_call, report = res
        if not ok_call or not isinstance(report, dict):
            return
        self._apply_integrity_badge(report)
        self._refresh_diagnostics()
        if not report.get("ok"):
            bad = (report.get("missing") or []) + (report.get("corrupted") or [])
            self.append_log(
                f"[Целостность] Отсутствуют или повреждены файлы ({len(bad)}): {', '.join(bad[:5])}. "
                "Нажмите «Восстановить файлы»."
            )

    def _on_avatar_loaded(self, res):
        ok_call, raw = res
        if ok_call and isinstance(raw, (bytes, bytearray)):
            pm = make_round_avatar(bytes(raw), size=52)
            if pm is not None:
                self.author_avatar_lbl.setPixmap(pm)

    def _on_check_updates(self, silent: bool = False):
        if hasattr(self, "btn_check_update"):
            self.btn_check_update.setEnabled(False)
        if not silent and hasattr(self, "lbl_update_status"):
            self.lbl_update_status.setText("Проверка обновлений на GitHub...")
        self._run_bg(core.check_github_update, lambda r: self._after_check_updates(r, silent))

    def _after_check_updates(self, res, silent: bool):
        if hasattr(self, "btn_check_update"):
            self.btn_check_update.setEnabled(True)
        ok_call, info = res
        if not ok_call or not isinstance(info, dict):
            if not silent:
                self.lbl_update_status.setText("Не удалось проверить обновления.")
            return

        if info.get("has_update"):
            latest = info["latest"]
            self._latest_version = latest
            self._latest_release_url = info["url"]
            self._latest_asset_url = info.get("asset_url", "")
            can_auto_upd = core.can_auto_update(self._latest_asset_url)
            self.btn_sb_update.setText(f"Обновление v{latest}")
            self.btn_sb_update.setVisible(True)
            self.btn_open_release.setText(f"Установить v{latest}" if can_auto_upd else "Перейти на GitHub")
            self.btn_open_release.setVisible(True)
            self.btn_open_github_page.setVisible(can_auto_upd)
            self.lbl_update_status.setText(f"Доступна новая версия: v{latest} (текущая v{core.APP_VERSION})")
            self.lbl_update_status.setStyleSheet("color: #FBBF24; font-size: 12px; font-weight: 700;")
            self.append_log(f"Найдено обновление Unfit Zapret: v{latest}")
            self._prompt_update_choice(latest)
        elif info.get("ok"):
            self.lbl_update_status.setText(f"Установлена актуальная версия: v{core.APP_VERSION}")
            self.lbl_update_status.setStyleSheet("color: #34D399; font-size: 12px; font-weight: 600;")
        else:
            if not silent:
                self.lbl_update_status.setText(f"Версия v{core.APP_VERSION} ({info.get('error', 'офлайн')})")

    def _on_sidebar_update_clicked(self):
        if self._update_worker is not None:
            self.nav_buttons[5].setChecked(True)
            self._switch_page(5)
            return
        self._prompt_update_choice(self._latest_version)

    def _prompt_update_choice(self, latest: str):
        can_auto_upd = core.can_auto_update(self._latest_asset_url)
        dlg = UpdateChoiceDialog(latest, core.APP_VERSION, can_auto_upd, self)
        dlg.exec()
        if dlg.choice == "install":
            self._start_auto_update()
        elif dlg.choice == "github":
            QDesktopServices.openUrl(QUrl(self._latest_release_url))

    def _start_auto_update(self):
        if self._update_worker is not None or not core.can_auto_update(self._latest_asset_url):
            return
        self.nav_buttons[5].setChecked(True)
        self._switch_page(5)
        self.btn_sb_update.setEnabled(False)
        self.btn_sb_update.setText("Загрузка 0%")
        self.btn_open_release.setEnabled(True)
        self.btn_open_release.setText("Отмена")
        self.btn_open_github_page.setEnabled(False)
        self.btn_check_update.setEnabled(False)
        self.lbl_update_status.setText("Подключение к GitHub...")
        self.append_log("Скачивание обновления с GitHub...")
        worker = UpdateWorker(self._latest_asset_url)
        self._update_worker = worker
        worker.progress.connect(self._on_update_progress, Qt.ConnectionType.QueuedConnection)
        worker.finished_res.connect(self._after_apply_update, Qt.ConnectionType.QueuedConnection)
        worker.start()

    def _on_open_update_release(self):
        if self._update_worker is not None:
            self._update_worker.cancel()
            self.btn_open_release.setEnabled(False)
            self.btn_open_release.setText("Отмена...")
            self.lbl_update_status.setText("Отмена скачивания...")
            return

        if core.can_auto_update(self._latest_asset_url):
            self._start_auto_update()
        else:
            QDesktopServices.openUrl(QUrl(self._latest_release_url))

    def _on_update_progress(self, downloaded: int, total: int, text: str):
        if self._update_worker is None or self._update_worker.cancel_event.is_set():
            return
        self.lbl_update_status.setText(text)
        if total > 0:
            pct = min(100, int(downloaded * 100 / total))
            self.btn_sb_update.setText(f"Загрузка {pct}%")
            self.btn_open_release.setText(f"Отмена ({pct}%)")
        else:
            mb = downloaded / (1024 * 1024)
            self.btn_sb_update.setText(f"Загрузка {mb:.1f} МБ")
            self.btn_open_release.setText("Отмена")

    def _after_apply_update(self, ok: bool, msg: str):
        worker = self._update_worker
        self._update_worker = None
        if worker is not None:
            worker.deleteLater()

        self.btn_check_update.setEnabled(True)
        self.btn_sb_update.setEnabled(True)
        self.btn_open_release.setEnabled(True)
        self.btn_open_github_page.setEnabled(True)

        if ok:
            self.lbl_update_status.setText("Обновление скачано! Перезапуск...")
            self.btn_sb_update.setText("Перезапуск...")
            self.btn_open_release.setEnabled(False)
            self.append_log(msg)
            self.tg_proxy.stop()
            core.stop_tg_proxy_detached()
            self._release_ipc_server()
            self._force_quit = True
            self.tray_icon.hide()
            QApplication.quit()
            return

        ver_suffix = f" v{self._latest_version}" if self._latest_version else ""
        can_auto_upd = core.can_auto_update(self._latest_asset_url)
        self.btn_sb_update.setText(f"Обновление{ver_suffix}" if ver_suffix else "Обновление!")
        self.btn_open_release.setText(
            f"Установить{ver_suffix}" if can_auto_upd else "Перейти на GitHub"
        )

        if "отменено" in msg.lower():
            self.lbl_update_status.setText(
                f"Скачивание отменено. Доступна версия{ver_suffix}" if ver_suffix else "Скачивание отменено."
            )
            self.append_log("Скачивание обновления отменено пользователем.")
            return

        self.lbl_update_status.setText(msg)
        self.append_log(f"Ошибка обновления: {msg}")
        ans = QMessageBox.question(
            self,
            "Ошибка обновления",
            f"{msg}\n\nОткрыть страницу релиза в браузере, чтобы скачать вручную?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if ans == QMessageBox.StandardButton.Yes:
            QDesktopServices.openUrl(QUrl(self._latest_release_url))

    def _auto_repair_autorun_if_needed(self):
        info = core.get_autorun_info()
        if info["enabled"] and not info["path_matches"]:
            self.append_log(f"Обнаружен устаревший путь автозапуска ({info.get('command')}). Обновляем задачу...")
            ok, msg = core.enable_autorun()
            self.append_log(msg)
            self.refresh_all_state()

    def _run_bg(self, fn, on_done, *args):
        w = SimpleWorker(fn, *args)
        self._active_workers.append(w)

        def _cleanup(res):
            if w in self._active_workers:
                self._active_workers.remove(w)
            w.deleteLater()
            on_done(res)

        w.finished_res.connect(_cleanup, Qt.ConnectionType.QueuedConnection)
        w.start()

    def _on_toggle_bypass(self):
        if self._autotune_active:
            return
        self.btn_toggle_bypass.setEnabled(False)
        self.btn_restart_bypass.setEnabled(False)
        engine_name = core.get_engine_name()
        if core.is_winws_running():
            self.append_log(f"Остановка {engine_name}...")
            self._run_bg(core.kill_winws, self._after_stop_bypass)
        else:
            self.append_log(f"Запуск обхода {engine_name}...")
            self._run_bg(core.start_bypass_background, self._after_start_bypass)

    def _on_restart_bypass(self):
        if self._autotune_active:
            return
        self.btn_toggle_bypass.setEnabled(False)
        self.btn_restart_bypass.setEnabled(False)
        self.append_log(f"Перезапуск обхода {core.get_engine_name()}...")
        self._run_bg(core.start_bypass_background, self._after_start_bypass)

    def _after_start_bypass(self, res):
        self.btn_toggle_bypass.setEnabled(True)
        self.btn_restart_bypass.setEnabled(True)
        ok_call, payload = res
        if ok_call:
            ok, msg = payload
            self.append_log(msg)
            if not ok:
                QMessageBox.warning(self, "Ошибка запуска", msg)
        else:
            self.append_log(f"Ошибка: {payload}")
            QMessageBox.critical(self, "Ошибка", str(payload))
        self.refresh_all_state()

    def _after_stop_bypass(self, res):
        self.btn_toggle_bypass.setEnabled(True)
        self.btn_restart_bypass.setEnabled(True)
        self.append_log("Обход остановлен.")
        self.refresh_all_state()

    def _on_toggle_autorun(self):
        self.btn_toggle_autorun.setEnabled(False)
        info = core.get_autorun_info()
        if info["enabled"] and info["path_matches"]:
            self.append_log("Отключение автозапуска...")
            self._run_bg(core.disable_autorun, self._after_autorun_change)
        else:
            self.append_log("Настройка автозапуска (Boot + Logon XML)..." if core.IS_WINDOWS else "Настройка systemd-автозапуска...")
            self._run_bg(core.enable_autorun, self._after_autorun_change)

    def _after_autorun_change(self, res):
        self.btn_toggle_autorun.setEnabled(True)
        ok_call, payload = res
        if ok_call:
            ok, msg = payload
            self.append_log(msg)
            if not ok:
                QMessageBox.warning(self, "Автозапуск", msg)
        else:
            self.append_log(f"Ошибка автозапуска: {payload}")
        self.refresh_all_state()

    def _on_run_site_tests(self):
        self.btn_run_tests.setEnabled(False)
        self.test_summary_lbl.setText("Идёт параллельная проверка сайтов...")
        for key, (_, s_lbl) in self.site_badges.items():
            s_lbl.setText("Проверка...")
            s_lbl.setStyleSheet("color: #C084FC; font-size: 12px; font-weight: 600;")
        self.append_log("Запущена проверка доступности сайтов...")
        self._run_bg(core.check_sites_parallel, self._after_site_tests)

    def _after_site_tests(self, res):
        self.btn_run_tests.setEnabled(True)
        ok_call, payload = res
        if not ok_call:
            self.test_summary_lbl.setText(f"Ошибка проверки: {payload}")
            return

        results: dict[str, tuple[bool, str]] = payload
        ok_count = 0
        for key, title, _ in core.TEST_TARGETS:
            ok, code = results.get(key, (False, "ERR"))
            _, s_lbl = self.site_badges[key]
            if ok:
                ok_count += 1
                badge_txt = f"OK ({code})" if str(code).startswith(("WS ", "WSS ")) else f"OK (HTTP {code})"
                s_lbl.setText(badge_txt)
                s_lbl.setStyleSheet("color: #34D399; font-size: 12px; font-weight: 700;")
            else:
                s_lbl.setText(f"FAIL ({code})")
                s_lbl.setStyleSheet("color: #FB7185; font-size: 12px; font-weight: 700;")
            self.append_log(f"  {title}: {'OK' if ok else 'FAIL'} ({code})")

        if ok_count == len(core.TEST_TARGETS):
            self.test_summary_lbl.setText("Все сайты доступны - соединение работает отлично!")
        else:
            self.test_summary_lbl.setText(f"Доступно {ok_count} из {len(core.TEST_TARGETS)} сайтов.")

    def _on_start_autotune(self):
        if self._tune_worker and self._tune_worker.isRunning():
            return
        self._autotune_active = True
        self._apply_autotune_visuals()
        self.tune_status_lbl.setText("Остановка активного обхода перед подбором...")
        self.btn_tune_start.setEnabled(False)
        self.btn_tune_stop.setEnabled(True)
        self.btn_tune_apply.setEnabled(False)
        self.tune_progress.setValue(0)

        for row in range(self.tune_table.rowCount()):
            for col in (2, 3, 4, 5):
                it = self.tune_table.item(row, col)
                it.setText("-")
                it.setForeground(QColor("#A79AB8"))

        self._tune_worker = AutoTuneWorker()
        self._tune_worker.step_started.connect(self._on_tune_step_started, Qt.ConnectionType.QueuedConnection)
        self._tune_worker.step_result.connect(self._on_tune_step_result, Qt.ConnectionType.QueuedConnection)
        self._tune_worker.log_msg.connect(self.append_log, Qt.ConnectionType.QueuedConnection)
        self._tune_worker.finished_all.connect(self._on_tune_finished, Qt.ConnectionType.QueuedConnection)
        self._tune_worker.start()

    def _on_stop_autotune(self):
        if self._tune_worker and self._tune_worker.isRunning():
            self.tune_status_lbl.setText("Остановка подбора...")
            self._tune_worker.request_stop()
            self.btn_tune_stop.setEnabled(False)

    def _on_tune_step_started(self, idx: int, total: int, name: str):
        self.tune_status_lbl.setText(f"Тест {idx}/{total}: {name}...")
        self.tune_progress.setValue(idx - 1)
        self.tune_table.selectRow(idx - 1)

    def _on_tune_step_result(self, idx: int, yt_ok: bool, ds_ok: bool, cdn_ok: bool, note: str):
        row = idx - 1
        self.tune_progress.setValue(idx)

        yt_item = self.tune_table.item(row, 2)
        yt_item.setText("OK" if yt_ok else "FAIL")
        yt_item.setForeground(QColor("#34D399" if yt_ok else "#FB7185"))

        ds_item = self.tune_table.item(row, 3)
        ds_item.setText("OK" if ds_ok else "FAIL")
        ds_item.setForeground(QColor("#34D399" if ds_ok else "#FB7185"))

        cdn_item = self.tune_table.item(row, 4)
        cdn_item.setText("OK" if cdn_ok else "FAIL")
        cdn_item.setForeground(QColor("#34D399" if cdn_ok else "#FB7185"))

        st_item = self.tune_table.item(row, 5)
        st_item.setText(note)
        ok_cnt = int(yt_ok) + int(ds_ok) + int(cdn_ok)
        if ok_cnt == 3 or (yt_ok and ds_ok):
            st_item.setForeground(QColor("#FBBF24"))
        elif ok_cnt >= 1:
            st_item.setForeground(QColor("#C084FC"))
        else:
            st_item.setForeground(QColor("#FB7185"))

    def _on_tune_finished(self, results: list, stopped_early: bool):
        self._autotune_active = False
        self.btn_toggle_bypass.setEnabled(True)
        self.btn_restart_bypass.setEnabled(True)
        self.tray_act_toggle.setEnabled(True)
        self.btn_tune_start.setEnabled(True)
        self.btn_tune_stop.setEnabled(False)
        self.btn_tune_apply.setEnabled(True)

        best_idx = None
        for r in results:
            if r["yt"] and r["ds"] and r.get("cdn"):
                best_idx = r["index"]
                break
        if best_idx is None:
            for r in results:
                if r["yt"] and r["ds"]:
                    best_idx = r["index"]
                    break
        if best_idx is None:
            for r in results:
                if (int(r["yt"]) + int(r["ds"]) + int(bool(r.get("cdn")))) >= 2:
                    best_idx = r["index"]
                    break
        if best_idx is None:
            for r in results:
                if r["yt"] or r["ds"] or r.get("cdn"):
                    best_idx = r["index"]
                    break
        if best_idx is None and results:
            best_idx = 1

        if best_idx is not None:
            self.tune_table.selectRow(best_idx - 1)
            msg = (
                f"Подбор остановлен. Лучшая из проверенных: #{best_idx}."
                if stopped_early
                else f"Готово! Рекомендуемая стратегия: #{best_idx}. Нажмите «Применить выбранную и запустить»."
            )
            self.tune_status_lbl.setText(msg)
        else:
            self.tune_status_lbl.setText("Подбор завершён без результатов.")

        self.refresh_all_state()

    def _on_apply_selected_tune(self):
        row = self.tune_table.currentRow()
        if row < 0 or row >= len(core.STRATEGIES):
            QMessageBox.information(self, "Выбор стратегии", "Выберите строку в таблице стратегий.")
            return

        idx = row + 1
        cfg = core.update_config({"strategy": core.STRATEGIES[row]["args"], "index": idx})
        self._cfg_cache = cfg
        self.append_log(f"Сохранена стратегия #{idx} ({core.STRATEGIES[row]['name']}). Запуск обхода...")
        self.btn_tune_apply.setEnabled(False)
        self._run_bg(core.start_bypass_background, self._after_apply_tune)

    def _after_apply_tune(self, res):
        self.btn_tune_apply.setEnabled(True)
        ok_call, payload = res
        if ok_call:
            ok, msg = payload
            self.append_log(msg)
            if ok:
                self.tune_status_lbl.setText("Стратегия применена, обход запущен!")
            else:
                QMessageBox.warning(self, "Ошибка запуска", msg)
        self.refresh_all_state()

    def _load_settings_into_ui(self):
        cfg = core.load_config()
        idx = cfg.get("index", 1)
        pos = max(0, min(idx - 1, self.combo_strategy.count() - 1))
        self.combo_strategy.setCurrentIndex(pos)

        udp = cfg.get("udp_mode", "narrow")
        if udp == "wide":
            self.rb_udp_wide.setChecked(True)
        elif udp == "extended":
            self.rb_udp_extended.setChecked(True)
        elif udp == "disabled":
            self.rb_udp_disabled.setChecked(True)
        else:
            self.rb_udp_narrow.setChecked(True)

        ds_idx_pos = self.combo_discord_strategy.findData(int(cfg.get("discord_strategy_index", 0) or 0))
        self.combo_discord_strategy.setCurrentIndex(ds_idx_pos if ds_idx_pos >= 0 else 0)

        vp_pos = self.combo_discord_voice_profile.findData(cfg.get("discord_voice_profile", "low_ping"))
        self.combo_discord_voice_profile.setCurrentIndex(vp_pos if vp_pos >= 0 else 0)

        rep_pos = self.combo_voice_repeats.findData(int(cfg.get("discord_voice_repeats", 0) or 0))
        self.combo_voice_repeats.setCurrentIndex(rep_pos if rep_pos >= 0 else 0)

        ttl_pos = self.combo_voice_ttl.findData(int(cfg.get("discord_voice_ttl", 0) or 0))
        self.combo_voice_ttl.setCurrentIndex(ttl_pos if ttl_pos >= 0 else 0)

        self.chk_discord_webrtc_all.setChecked(bool(cfg.get("discord_webrtc_all", False)))

        ws_idx = self.combo_yt_ws.findData(cfg.get("youtube_ws_mode", "ws-fixer-tcp"))
        if ws_idx >= 0:
            self.combo_yt_ws.setCurrentIndex(ws_idx)

        sni = cfg.get("fake_sni", "www.sferum.ru")
        found_sni = self.combo_sni.findData(sni)
        if found_sni >= 0:
            self.combo_sni.setCurrentIndex(found_sni)
            self.edit_custom_sni.setVisible(False)
        else:
            self.combo_sni.setCurrentIndex(self.combo_sni.count() - 1)
            self.edit_custom_sni.setText(sni)
            self.edit_custom_sni.setVisible(True)

        self.chk_minimize_tray.setChecked(cfg.get("minimize_to_tray", True))
        self.chk_tg_dpi.setChecked(cfg.get("tg_dpi_bypass", True))
        self.chk_tg_proxy.setChecked(cfg.get("tg_proxy_enabled", True))
        self.spin_tg_port.setValue(int(cfg.get("tg_proxy_port", 1443) or 1443))

    def _on_sni_combo_changed(self):
        self.edit_custom_sni.setVisible(self.combo_sni.currentData() == "__custom__")

    def _on_save_settings(self):
        idx = self.combo_strategy.currentData()
        udp_mode = "narrow"
        if self.rb_udp_wide.isChecked():
            udp_mode = "wide"
        elif self.rb_udp_extended.isChecked():
            udp_mode = "extended"
        elif self.rb_udp_disabled.isChecked():
            udp_mode = "disabled"

        sni_data = self.combo_sni.currentData()
        if sni_data == "__custom__":
            sni_val = self.edit_custom_sni.text().strip() or "www.sferum.ru"
        else:
            sni_val = sni_data

        cfg = core.load_config()
        old_port = int(cfg.get("tg_proxy_port", 1443) or 1443)
        updates = {
            "index": idx,
            "strategy": core.STRATEGIES[idx - 1]["args"],
            "udp_mode": udp_mode,
            "discord_strategy_index": int(self.combo_discord_strategy.currentData() or 0),
            "discord_voice_profile": str(self.combo_discord_voice_profile.currentData() or "low_ping"),
            "discord_voice_repeats": int(self.combo_voice_repeats.currentData() or 0),
            "discord_voice_ttl": int(self.combo_voice_ttl.currentData() or 0),
            "discord_webrtc_all": self.chk_discord_webrtc_all.isChecked(),
            "youtube_ws_mode": self.combo_yt_ws.currentData() or "ws-fixer-tcp",
            "fake_sni": sni_val,
            "minimize_to_tray": self.chk_minimize_tray.isChecked(),
            "tg_dpi_bypass": self.chk_tg_dpi.isChecked(),
            "tg_proxy_enabled": self.chk_tg_proxy.isChecked(),
            "tg_proxy_port": int(self.spin_tg_port.value()),
        }
        tmp_cfg = {**cfg, **updates}
        updates["tg_proxy_secret"] = core.ensure_tg_secret(tmp_cfg)
        cfg = core.update_config(updates)
        self._cfg_cache = cfg

        if not cfg["tg_proxy_enabled"]:
            self.tg_proxy.stop()
            core.stop_tg_proxy_detached()
        elif cfg["tg_proxy_port"] != old_port or not (self.tg_proxy.is_running() or core.is_tg_proxy_detached_running()):
            self.tg_proxy.stop()
            core.stop_tg_proxy_detached()
            self._ensure_tg_proxy_started(cfg)

        self.append_log(
            f"Настройки сохранены: стратегия #{idx}, DS=#{cfg['discord_strategy_index']}, "
            f"Voice={cfg['discord_voice_profile']}, UDP={udp_mode.upper()}, SNI={sni_val}, "
            f"TG-DPI={'ВКЛ' if cfg['tg_dpi_bypass'] else 'ВЫКЛ'}, TG-Мост={cfg['tg_proxy_port']}"
        )
        if (not self._autotune_active) and core.is_winws_running():
            self.append_log("Перезапускаем обход для применения новых настроек...")
            self.btn_save_settings.setEnabled(False)
            self._run_bg(core.start_bypass_background, self._after_save_settings_restart)
        else:
            self.refresh_all_state()
            QMessageBox.information(self, "Настройки", "Параметры сохранены.")

    def _after_save_settings_restart(self, res):
        self.btn_save_settings.setEnabled(True)
        ok_call, payload = res
        if ok_call:
            ok, msg = payload
            self.append_log(msg)
            if not ok:
                QMessageBox.warning(self, "Ошибка запуска", msg)
        else:
            QMessageBox.warning(self, "Ошибка запуска", str(payload))
        self.refresh_all_state()

    def _load_exclusion_editor(self):
        core.ensure_files_exist()
        fname = self.combo_list_file.currentData()
        fpath = core.LISTS_DIR / fname
        try:
            self.list_editor.setPlainText(fpath.read_text(encoding="utf-8"))
        except Exception as e:
            self.list_editor.setPlainText(f"# Ошибка чтения {fpath}: {e}")

    def _on_save_list_file(self):
        fname = self.combo_list_file.currentData()
        fpath = core.LISTS_DIR / fname
        try:
            fpath.write_text(self.list_editor.toPlainText(), encoding="utf-8")
            self.append_log(f"Сохранён файл списка: {fname}")
            if (not self._autotune_active) and core.is_winws_running():
                self.append_log("Перезапускаем обход для применения списка...")
                self._run_bg(core.start_bypass_background, lambda _: self.refresh_all_state())
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл: {e}")

    def _on_scan_exclusions(self):
        self.btn_scan_vpn.setEnabled(False)
        self.scan_result_lbl.setText("Сканирование процессов и сетевых подключений...")
        self.append_log("Запущено сканирование активных подключений VPN и игр...")
        self._run_bg(core.scan_and_exclude_active_connections, self._after_scan_exclusions)

    def _after_scan_exclusions(self, res):
        self.btn_scan_vpn.setEnabled(True)
        ok_call, payload = res
        if not ok_call:
            self.scan_result_lbl.setText(f"Ошибка: {payload}")
            return
        if not payload["ok"]:
            self.scan_result_lbl.setText(payload["error"])
            return

        added = payload["added"]
        total = payload["found_total"]
        if added:
            for ip_str, cat, proc in added:
                self.append_log(f"  [+] Исключён IP {ip_str} ({cat}: {proc})")
            self.scan_result_lbl.setText(f"Добавлено новых IP: {len(added)} (всего обнаружено: {total}).")
        elif total > 0:
            self.scan_result_lbl.setText(f"Обнаружено подключений: {total}, но все эти IP уже были в списке исключений.")
        else:
            self.scan_result_lbl.setText("Активных VPN или игровых подключений не обнаружено.")

        self._load_exclusion_editor()
        self.refresh_all_state()

    def _refresh_diagnostics(self):
        integrity = core.check_files_integrity()
        self._apply_integrity_badge(integrity)
        if core.IS_WINDOWS:
            drv = "WinDivert32.sys" if (core.BIN_DIR / "WinDivert32.sys").exists() and not (core.BIN_DIR / "WinDivert64.sys").exists() else "WinDivert64.sys"
            checks = [
                ("winws2.exe", (core.BIN_DIR / "winws2.exe").exists()),
                ("winws.exe", (core.BIN_DIR / "winws.exe").exists()),
                ("WinDivert.dll", (core.BIN_DIR / "WinDivert.dll").exists()),
                (drv, (core.BIN_DIR / drv).exists()),
                ("cygwin1.dll", (core.BIN_DIR / "cygwin1.dll").exists()),
                (f"Целостность {integrity['present']}/{integrity['total']}", integrity["ok"]),
                ("zapret_config.json", core.CONFIG_FILE.exists()),
            ]
        else:
            import shutil as _shutil
            engine_bin = core.get_engine_binary()
            checks = [
                (engine_bin.name, engine_bin.exists()),
                ("nft/iptables", bool(_shutil.which("nft") or _shutil.which("iptables"))),
                ("curl", bool(_shutil.which("curl"))),
                (f"Целостность {integrity['present']}/{integrity['total']}", integrity["ok"]),
                ("zapret_config.json", core.CONFIG_FILE.exists()),
            ]
        parts = [f"{name}: {'OK' if ok else 'НЕТ'}" for name, ok in checks]
        autorun_log_info = ""
        if not integrity["ok"]:
            bad = integrity["missing"] + integrity["corrupted"]
            autorun_log_info += f"\nНе хватает / повреждены: {', '.join(bad[:8])}"
        if core.AUTORUN_LOG_FILE.exists():
            try:
                lines = core.AUTORUN_LOG_FILE.read_text(encoding="utf-8", errors="ignore").strip().splitlines()
                if lines:
                    autorun_log_info += f"\nПоследняя запись автозапуска: {lines[-1]}"
            except Exception:
                pass
        conflicts = core.detect_network_conflicts()
        if conflicts:
            autorun_log_info += "\n⚠ " + " | ".join(conflicts)
        self.diag_label.setText(f"[{core.get_platform_label()}]  " + "   |   ".join(parts) + autorun_log_info)

    def _on_open_work_dir(self):
        try:
            if core.IS_WINDOWS:
                os.startfile(str(core.WORK_DIR))
            else:
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(core.WORK_DIR)))
        except Exception as e:
            self.append_log(f"Не удалось открыть папку: {e}")

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason):
        if reason in (
            QSystemTrayIcon.ActivationReason.DoubleClick,
            QSystemTrayIcon.ActivationReason.Trigger,
        ):
            self.show_and_focus()

    def show_and_focus(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _release_ipc_server(self):
        srv = getattr(self, "_ipc_server", None)
        self._ipc_server = None
        if srv is not None:
            try:
                srv.close()
            except Exception:
                pass
        try:
            QLocalServer.removeServer(SINGLE_INSTANCE_KEY)
        except Exception:
            pass

    def _stop_all_timers(self):
        for attr in ("status_timer", "dns_watchdog_timer", "_dns_recheck_timer"):
            t = getattr(self, attr, None)
            if t is not None:
                try:
                    t.stop()
                except Exception:
                    pass

    def _quit_app_keep_bypass(self):
        self._stop_all_timers()
        if self.tg_proxy.is_running():
            port = self.tg_proxy._port
            self.tg_proxy.stop()
            core.start_tg_proxy_detached(port)
        self._release_ipc_server()
        self._force_quit = True
        self.tray_icon.hide()
        QApplication.quit()

    def _quit_app_stop_bypass(self):
        self._stop_all_timers()
        core.kill_winws(timeout=2.0)
        self.tg_proxy.stop()
        core.stop_tg_proxy_detached()
        self._release_ipc_server()
        self._force_quit = True
        self.tray_icon.hide()
        QApplication.quit()

    def closeEvent(self, event):
        cfg = core.load_config()
        if not self._force_quit and cfg.get("minimize_to_tray", True) and self.tray_icon.isVisible():
            event.ignore()
            self.hide()
            if not self._tray_notified_once:
                self._tray_notified_once = True
                self.tray_icon.showMessage(
                    "Unfit Zapret",
                    "Приложение свёрнуто в трей и продолжает работу.",
                    QSystemTrayIcon.MessageIcon.Information,
                    2000,
                )
            return
        self._stop_all_timers()
        self._release_ipc_server()
        self.tray_icon.hide()
        super().closeEvent(event)


def _signal_existing_instance() -> bool:
    sock = QLocalSocket()
    sock.connectToServer(SINGLE_INSTANCE_KEY)
    if sock.waitForConnected(250):
        sock.write(b"SHOW")
        sock.waitForBytesWritten(250)
        sock.disconnectFromServer()
        return True
    return False


def main():
    if not core.is_admin():
        core.relaunch_as_admin()
        sys.exit(0)

    app = QApplication(sys.argv)
    app.setStyle(DemonDarkStyle())
    app.setPalette(_build_dark_palette())
    app.setApplicationName(APP_TITLE)
    ico_file = core.WORK_DIR / "app_icon.ico"
    if not ico_file.is_file():
        ico_file = Path(__file__).resolve().parent / "app_icon.ico"
    if ico_file.is_file():
        app.setWindowIcon(QIcon(str(ico_file)))
    app.setStyleSheet(APP_STYLESHEET)

    if _signal_existing_instance():
        sys.exit(0)

    QLocalServer.removeServer(SINGLE_INSTANCE_KEY)
    server = QLocalServer()
    server.listen(SINGLE_INSTANCE_KEY)

    win = MainWindow(ipc_server=server)

    def _on_new_conn():
        client = server.nextPendingConnection()
        if client:
            client.waitForReadyRead(200)
            client.close()
        win.show_and_focus()

    server.newConnection.connect(_on_new_conn)
    win.show()
    if "--resume-bypass" in sys.argv[1:]:
        QTimer.singleShot(500, lambda: (not core.is_winws_running()) and win._on_toggle_bypass())
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
