#!/usr/bin/env python3
"""Memory Pokemon - Windows desktop widget."""
import json
import math
import os
import sys

import psutil
from PySide6 import QtCore, QtGui, QtWidgets

import pokemon_assets as poke

if getattr(sys, "frozen", False):
    APPDIR = os.path.dirname(sys.executable)
else:
    APPDIR = os.path.dirname(os.path.abspath(__file__))

CONFIG = os.path.join(APPDIR, "config.json")
REFRESH_MS = 4000
IMAGEBOTTOM = 46
SIZES = {"Small": 78, "Medium": 104, "Large": 138, "Huge": 176}
DEFAULT = {"size": "Medium"}


def load_config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            c = json.load(f)
        size = c.get("size", DEFAULT["size"])
        if size not in SIZES:
            size = DEFAULT["size"]
        return {"size": size}
    except Exception:
        return dict(DEFAULT)


def save_config(cfg):
    try:
        with open(CONFIG, "w", encoding="utf-8") as f:
            json.dump({"size": cfg.get("size", DEFAULT["size"])}, f, ensure_ascii=False)
    except Exception:
        pass


def disk_usage():
    drive = os.path.splitdrive(APPDIR)[0] + os.sep or "C:\\"
    for path in ("C:\\", drive):
        try:
            return psutil.disk_usage(path)
        except Exception:
            continue
    return psutil.disk_usage(os.getcwd())


def human_gb(n):
    return f"{n / 1024 ** 3:.1f} GB"


def top_memory_apps(limit=5):
    totals = {}
    for p in psutil.process_iter(["name", "memory_info"]):
        try:
            m = p.info["memory_info"]
            if not m:
                continue
            name = p.info.get("name") or "?"
            totals[name] = totals.get(name, 0) + m.rss
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:limit]


class PokemonWidget(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            QtCore.Qt.WindowType.FramelessWindowHint
            | QtCore.Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle("Memory Pokemon")

        self.cfg = load_config()
        self.pix = None
        self.l1 = ""
        self.l2 = ""
        self.detail = []
        self.bob = 0.0
        self.phase = 0.0
        self.score = 0.0
        self.pokemon_no = poke.MIN_POKEMON_NO
        self._drag = None

        size = self.image_size()
        w, h = size + 24, size + IMAGEBOTTOM + 8
        scr = QtGui.QGuiApplication.primaryScreen().availableGeometry()
        self.setGeometry(scr.right() - w - 40, scr.top() + 60, w, h)

        self.t_refresh = QtCore.QTimer(self)
        self.t_refresh.timeout.connect(self.refresh)
        self.t_refresh.start(REFRESH_MS)
        self.t_anim = QtCore.QTimer(self)
        self.t_anim.timeout.connect(self.animate)
        self.t_anim.start(60)
        QtCore.QTimer.singleShot(0, self.refresh)

    def image_size(self):
        return SIZES.get(self.cfg["size"], SIZES[DEFAULT["size"]])

    def apply_layout(self):
        size = self.image_size()
        self.resize(size + 24, size + IMAGEBOTTOM + 8)
        self.refresh()

    def refresh(self):
        disk = disk_usage()
        vm = psutil.virtual_memory()
        sw = psutil.swap_memory()
        dpct = disk.percent
        self.score = dpct
        self.pokemon_no = poke.pokemon_no_from_percent(dpct)
        image_path = poke.get_pokemon_image_path(APPDIR, self.pokemon_no)
        self.pix = QtGui.QPixmap(image_path) if image_path else None
        self.l1 = f"Disk {dpct:.0f}%"
        self.l2 = poke.pokemon_label(self.pokemon_no)

        cache_note = "cached" if image_path else "image unavailable"
        self.detail = [
            f"Pokemon: {poke.pokemon_label(self.pokemon_no)} ({cache_note})",
            f"Disk {dpct:.0f}%  -  {human_gb(disk.used)} / {human_gb(disk.total)}  (free {human_gb(disk.free)})",
            f"RAM {vm.percent:.0f}%  -  {human_gb(vm.used)} / {human_gb(vm.total)}",
        ]
        if sw.total > 0:
            self.detail.append(f"Swap {sw.percent:.0f}%  -  {human_gb(sw.used)} / {human_gb(sw.total)}")
        self.detail.append("Top memory apps")
        try:
            for name, rss in top_memory_apps():
                self.detail.append(f"{rss / 1024 ** 2:,.0f} MB   {name}")
        except Exception:
            pass
        self.update()

    def animate(self):
        self.phase += 0.13
        self.bob = math.sin(self.phase) * (2.0 + 3.0 * self.score / 100.0)
        self.update()

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QtGui.QPainter.RenderHint.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        size = self.image_size()
        x = (w - size) / 2.0
        y = 6.0 + self.bob
        rect = QtCore.QRectF(x, y, size, size)
        if self.pix and not self.pix.isNull():
            p.drawPixmap(rect, self.pix, QtCore.QRectF(self.pix.rect()))
        else:
            self._placeholder(p, rect)
        self._text(p, self.l1, 11, True, QtCore.QRect(0, h - 34, w, 18))
        self._text(p, self.l2, 9, True, QtCore.QRect(0, h - 16, w, 14))

    def _placeholder(self, p, rect):
        p.setPen(QtGui.QPen(QtGui.QColor(0, 0, 0, 180), 2))
        p.setBrush(QtGui.QColor(255, 255, 255, 170))
        p.drawEllipse(rect.adjusted(8, 8, -8, -8))
        self._text(p, poke.pokemon_label(self.pokemon_no), 10, True, rect.toRect())

    def _text(self, p, text, pt, bold, rect):
        if not text:
            return
        f = QtGui.QFont()
        f.setPointSize(pt)
        f.setBold(bold)
        p.setFont(f)
        align = QtCore.Qt.AlignmentFlag.AlignHCenter | QtCore.Qt.AlignmentFlag.AlignVCenter
        p.setPen(QtGui.QColor(0, 0, 0, 235))
        p.drawText(rect.adjusted(1, 1, 1, 1), align, text)
        p.setPen(QtGui.QColor(255, 255, 255))
        p.drawText(rect, align, text)

    def mousePressEvent(self, e):
        if e.button() == QtCore.Qt.MouseButton.LeftButton:
            self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self._drag is not None and (e.buttons() & QtCore.Qt.MouseButton.LeftButton):
            self.move(e.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, _):
        self._drag = None

    def contextMenuEvent(self, e):
        menu = QtWidgets.QMenu()
        for line in self.detail:
            a = menu.addAction(line)
            a.setEnabled(False)
        menu.addSeparator()

        sm = menu.addMenu("Size")
        for label in SIZES:
            a = sm.addAction(label)
            a.setCheckable(True)
            a.setChecked(label == self.cfg["size"])
            a.triggered.connect(lambda _=False, s=label: self.set_size(s))

        menu.addSeparator()
        menu.addAction("Refresh", self.refresh)
        menu.addAction("Quit", QtWidgets.QApplication.quit)
        menu.exec(e.globalPos())

    def set_size(self, label):
        self.cfg["size"] = label
        save_config(self.cfg)
        self.apply_layout()


def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    widget = PokemonWidget()
    widget.show()
    widget.raise_()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()


