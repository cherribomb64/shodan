#!/usr/bin/env python3
"""
rtspgrid - a tiny, open-source RTSP grid viewer.

Works with any RTSP source (Dahua, Hikvision, Reolink, Axis, generic ONVIF cams...).

Install:
    pip install PySide6 python-vlc
    (and install VLC itself, libVLC is the decoder)

Run:
    python rtspgrid.py

Controls:
    - Pick a layout preset (1x1, 2x2, 3x3...) or set custom rows/cols
    - Type an RTSP URL into an empty cell and press Enter
    - Mute / Delete buttons sit in each cell's bottom-left corner
    - Double-click a camera to fullscreen it, double-click again (or Esc) to go back
    - F11 toggles app fullscreen; layout + URLs are saved automatically
"""
import json
import os
import sys
from pathlib import Path

# libVLC embeds via X11 on Linux; force XWayland/xcb so video attaches to Qt widgets.
if sys.platform.startswith("linux") and "QT_QPA_PLATFORM" not in os.environ:
    os.environ["QT_QPA_PLATFORM"] = "xcb"

import vlc
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QLineEdit, QMainWindow, QPushButton, QSpinBox, QStackedLayout,
    QVBoxLayout, QWidget,
)

CONFIG_PATH = Path.home() / ".config" / "rtspgrid.json"
PRESETS = ["1x1", "2x2", "3x3", "4x4", "5x5", "Custom"]

STYLE = """
QWidget { background: #14161a; color: #d7dae0; font-size: 12px; }
QFrame#cell { border: 1px solid #2a2e36; }
QFrame#cell[selected="true"] { border: 1px solid #4a90e2; }
QLineEdit { background: #1d2025; border: 1px solid #333844; padding: 6px; border-radius: 3px; }
QLineEdit:focus { border: 1px solid #4a90e2; }
QPushButton { background: #23272e; border: 1px solid #333844; padding: 3px 10px; border-radius: 3px; }
QPushButton:hover { background: #2d323b; }
QPushButton:disabled { color: #555; }
QPushButton#del:hover { background: #7a2b2b; }
QSpinBox, QComboBox { background: #1d2025; border: 1px solid #333844; padding: 2px 6px; border-radius: 3px; }
QLabel#status { color: #7d8594; }
"""


def normalize_url(url: str) -> str:
    """Let people type 'user:pass@192.168.1.10/stream' without the rtsp:// prefix."""
    url = url.strip()
    if url and "://" not in url:
        url = "rtsp://" + url.lstrip("/")
    return url


class VideoFrame(QFrame):
    doubleClicked = Signal()

    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WA_NativeWindow, True)  # real window handle for libVLC
        self.setStyleSheet("background: black;")

    def mouseDoubleClickEvent(self, e):
        self.doubleClicked.emit()


class Cell(QFrame):
    changed = Signal()
    fullscreenToggle = Signal(object)

    def __init__(self, instance: vlc.Instance):
        super().__init__()
        self.setObjectName("cell")
        self.url = ""
        self.muted = True
        self.active = False  # should be playing (visible)
        self.player = instance.media_player_new()
        self.instance = instance

        # --- prompt page ---
        prompt = QWidget()
        pl = QVBoxLayout(prompt)
        pl.addStretch()
        self.edit = QLineEdit()
        self.edit.setPlaceholderText("user:pass@192.168.1.10:554/stream  (rtsp:// optional)")
        self.edit.returnPressed.connect(self._connect_clicked)
        btn = QPushButton("Connect")
        btn.clicked.connect(self._connect_clicked)
        pl.addWidget(QLabel("Enter RTSP link"), alignment=Qt.AlignHCenter)
        pl.addWidget(self.edit)
        pl.addWidget(btn, alignment=Qt.AlignHCenter)
        pl.addStretch()

        # --- video page ---
        self.video = VideoFrame()
        self.video.doubleClicked.connect(lambda: self.fullscreenToggle.emit(self))

        self.stack = QStackedLayout()
        self.stack.addWidget(prompt)
        self.stack.addWidget(self.video)

        # --- bottom-left control bar ---
        self.mute_btn = QPushButton("Unmute")
        self.mute_btn.clicked.connect(self.toggle_mute)
        self.del_btn = QPushButton("Delete")
        self.del_btn.setObjectName("del")
        self.del_btn.clicked.connect(self.delete)
        self.status = QLabel("")
        self.status.setObjectName("status")
        bar = QHBoxLayout()
        bar.setContentsMargins(4, 2, 4, 4)
        bar.addWidget(self.mute_btn)
        bar.addWidget(self.del_btn)
        bar.addWidget(self.status, 1)
        self.bar_widget = QWidget()
        self.bar_widget.setLayout(bar)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addLayout(self.stack, 1)
        root.addWidget(self.bar_widget)

        self._refresh_ui()

    # ---- state ----
    def set_url(self, url: str, muted: bool = True):
        self.url = normalize_url(url)
        self.muted = muted
        self.edit.setText(self.url)
        self._refresh_ui()

    def _refresh_ui(self):
        has = bool(self.url)
        self.stack.setCurrentIndex(1 if has else 0)
        self.mute_btn.setEnabled(has)
        self.del_btn.setEnabled(has)
        self.mute_btn.setText("Unmute" if self.muted else "Mute")
        self.status.setText(self.url.split("@")[-1] if has else "empty")

    def _connect_clicked(self):
        url = normalize_url(self.edit.text())
        if not url:
            return
        self.edit.setText(url)
        self.url = url
        self.muted = True
        self._refresh_ui()
        if self.active:
            self.play()
        self.changed.emit()

    def toggle_mute(self):
        self.muted = not self.muted
        self.player.audio_set_mute(self.muted)
        self._refresh_ui()
        self.changed.emit()

    def delete(self):
        self.stop()
        self.url = ""
        self.edit.clear()
        self._refresh_ui()
        self.changed.emit()

    # ---- playback ----
    def _attach(self):
        wid = int(self.video.winId())
        if sys.platform.startswith("linux"):
            self.player.set_xwindow(wid)
        elif sys.platform == "win32":
            self.player.set_hwnd(wid)
        elif sys.platform == "darwin":
            self.player.set_nsobject(wid)
        # let Qt receive clicks instead of libVLC swallowing them
        self.player.video_set_mouse_input(False)
        self.player.video_set_key_input(False)

    def play(self):
        self.active = True
        if not self.url:
            return
        self._attach()
        media = self.instance.media_new(self.url)
        media.add_option(":rtsp-tcp")  # TCP transport; ignored if the option is unavailable
        self.player.set_media(media)
        self.player.audio_set_mute(self.muted)
        self.player.play()

    def stop(self):
        self.active = False
        self.player.stop()

    def watchdog(self):
        """Auto-reconnect dropped streams."""
        if self.active and self.url:
            if self.player.get_state() in (vlc.State.Ended, vlc.State.Error, vlc.State.Stopped, vlc.State.NothingSpecial):
                self.play()

    def mouseDoubleClickEvent(self, e):
        if self.url:
            self.fullscreenToggle.emit(self)

    def release(self):
        self.player.stop()
        self.player.release()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("rtspgrid")
        self.resize(1280, 760)

        # low-latency libVLC, TCP for reliability over bad networks
        # (--rtsp-tcp is NOT set here: it only exists when VLC's live555 plugin is
        #  installed, and an unknown instance option makes vlc.Instance() return None.
        #  It's applied per-stream in Cell.play() instead.)
        self.instance = vlc.Instance(
            "--network-caching=300", "--live-caching=300",
            "--clock-jitter=0", "--clock-synchro=0", "--no-audio-time-stretch",
            "--no-snapshot-preview", "--quiet",
        ) or vlc.Instance("--quiet")
        if self.instance is None:
            raise SystemExit("libVLC failed to initialise. Is VLC installed?")
        self.cells: list[Cell] = []
        self.fs_cell: Cell | None = None
        self._was_maximized = False

        cfg = self._load()
        self.rows = cfg.get("rows", 2)
        self.cols = cfg.get("cols", 2)
        self.gap = cfg.get("gap", 2)
        saved_cells = cfg.get("cells", [])

        # ---- toolbar ----
        self.preset = QComboBox()
        self.preset.addItems(PRESETS)
        self.rows_sp = QSpinBox(); self.rows_sp.setRange(1, 10); self.rows_sp.setValue(self.rows)
        self.cols_sp = QSpinBox(); self.cols_sp.setRange(1, 10); self.cols_sp.setValue(self.cols)
        self.gap_sp = QSpinBox(); self.gap_sp.setRange(0, 20); self.gap_sp.setValue(self.gap)
        self.top_chk = QCheckBox("Always on top")
        mute_all = QPushButton("Mute all")
        mute_all.clicked.connect(self.mute_all)

        tb = QHBoxLayout()
        tb.setContentsMargins(6, 6, 6, 6)
        for w in (QLabel("Layout"), self.preset, QLabel("Rows"), self.rows_sp,
                  QLabel("Cols"), self.cols_sp, QLabel("Gap"), self.gap_sp,
                  mute_all, self.top_chk):
            tb.addWidget(w)
        tb.addStretch()
        self.toolbar = QWidget()
        self.toolbar.setLayout(tb)

        # ---- grid ----
        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)

        central = QWidget()
        cl = QVBoxLayout(central)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(0)
        cl.addWidget(self.toolbar)
        cl.addWidget(self.grid_host, 1)
        self.setCentralWidget(central)

        # restore cells (keep extras so shrinking/growing the grid doesn't lose URLs)
        for c in saved_cells:
            cell = self._new_cell()
            cell.set_url(c.get("url", ""), c.get("muted", True))

        self.preset.currentTextChanged.connect(self._preset_changed)
        self.rows_sp.valueChanged.connect(self._spin_changed)
        self.cols_sp.valueChanged.connect(self._spin_changed)
        self.gap_sp.valueChanged.connect(self._gap_changed)
        self.top_chk.toggled.connect(self._toggle_top)

        self._sync_preset_combo()
        self.rebuild()

        self.timer = QTimer(self)
        self.timer.timeout.connect(lambda: [c.watchdog() for c in self.cells])
        self.timer.start(5000)

    # ---- config ----
    def _load(self):
        try:
            return json.loads(CONFIG_PATH.read_text())
        except Exception:
            return {}

    def save(self):
        try:
            CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            CONFIG_PATH.write_text(json.dumps({
                "rows": self.rows, "cols": self.cols, "gap": self.gap,
                "cells": [{"url": c.url, "muted": c.muted} for c in self.cells],
            }, indent=2))
        except Exception as e:
            print("save failed:", e)

    # ---- cells / layout ----
    def _new_cell(self) -> Cell:
        cell = Cell(self.instance)
        cell.changed.connect(self.save)
        cell.fullscreenToggle.connect(self.toggle_cell_fullscreen)
        self.cells.append(cell)
        return cell

    def rebuild(self):
        n = self.rows * self.cols
        while len(self.cells) < n:
            self._new_cell()

        while self.grid.count():
            self.grid.takeAt(0)

        self.grid.setSpacing(self.gap)
        self.grid.setContentsMargins(self.gap, self.gap, self.gap, self.gap)
        for i, cell in enumerate(self.cells):
            if i < n:
                self.grid.addWidget(cell, i // self.cols, i % self.cols)
                cell.show()
                cell.play() if cell.url else setattr(cell, "active", True)
            else:
                cell.hide()
                cell.stop()
        for r in range(10):
            self.grid.setRowStretch(r, 1 if r < self.rows else 0)
            self.grid.setColumnStretch(r, 1 if r < self.cols else 0)
        self.save()

    def _sync_preset_combo(self):
        name = f"{self.rows}x{self.cols}"
        self.preset.blockSignals(True)
        self.preset.setCurrentText(name if name in PRESETS and self.rows == self.cols else "Custom")
        self.preset.blockSignals(False)

    def _preset_changed(self, text):
        if text == "Custom":
            return
        r, c = (int(x) for x in text.split("x"))
        self.rows_sp.blockSignals(True); self.cols_sp.blockSignals(True)
        self.rows_sp.setValue(r); self.cols_sp.setValue(c)
        self.rows_sp.blockSignals(False); self.cols_sp.blockSignals(False)
        self.rows, self.cols = r, c
        self.rebuild()

    def _spin_changed(self):
        self.rows, self.cols = self.rows_sp.value(), self.cols_sp.value()
        self._sync_preset_combo()
        self.rebuild()

    def _gap_changed(self, v):
        self.gap = v
        self.grid.setSpacing(v)
        self.grid.setContentsMargins(v, v, v, v)
        self.save()

    def _toggle_top(self, on):
        self.setWindowFlag(Qt.WindowStaysOnTopHint, on)
        self.show()

    def mute_all(self):
        for c in self.cells:
            c.muted = True
            c.player.audio_set_mute(True)
            c._refresh_ui()
        self.save()

    # ---- fullscreen ----
    def toggle_cell_fullscreen(self, cell: Cell):
        n = self.rows * self.cols
        visible = self.cells[:n]
        if self.fs_cell is None:
            self.fs_cell = cell
            self._was_maximized = self.isMaximized()
            self.toolbar.hide()
            self.grid.setSpacing(0)
            self.grid.setContentsMargins(0, 0, 0, 0)
            for c in visible:
                if c is not cell:
                    c.stop()
                    c.hide()
            self.showFullScreen()
        else:
            self.fs_cell = None
            self.toolbar.show()
            self.grid.setSpacing(self.gap)
            self.grid.setContentsMargins(self.gap, self.gap, self.gap, self.gap)
            for c in visible:
                c.show()
                if c.url:
                    c.play()
                else:
                    c.active = True
            self.showMaximized() if self._was_maximized else self.showNormal()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape and self.fs_cell is not None:
            self.toggle_cell_fullscreen(self.fs_cell)
        elif e.key() == Qt.Key_F11:
            self.showNormal() if self.isFullScreen() else self.showFullScreen()
        else:
            super().keyPressEvent(e)

    def closeEvent(self, e):
        self.save()
        self.timer.stop()
        for c in self.cells:
            c.release()
        self.instance.release()
        super().closeEvent(e)


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
