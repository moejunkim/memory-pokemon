#!/usr/bin/env python3
"""Memory Pokemon - macOS desktop widget."""
import json
import math
import os

import objc
from AppKit import (
    NSApplication, NSApplicationActivationPolicyAccessory, NSWindow,
    NSWindowStyleMaskBorderless, NSBackingStoreBuffered, NSColor, NSView,
    NSImage, NSMenu, NSMenuItem, NSTimer, NSScreen, NSFont, NSFontAttributeName,
    NSForegroundColorAttributeName, NSShadow, NSShadowAttributeName,
    NSWindowCollectionBehaviorCanJoinAllSpaces,
    NSWindowCollectionBehaviorStationary,
    NSCompositingOperationSourceOver, NSCompositingOperationCopy,
    NSRectFillUsingOperation, NSApp,
)
from Foundation import NSObject, NSMakeRect, NSMakePoint, NSMakeSize, NSAttributedString

import metrics as mc
import pokemon_assets as poke

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "config.json")
REFRESH_SEC = 4.0
NSStatusWindowLevel = 25
IMAGEBOTTOM = 46.0
SIZES = {"Small": 78.0, "Medium": 104.0, "Large": 138.0, "Huge": 176.0}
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


def layout_for(image_size):
    return image_size + 24.0, image_size + IMAGEBOTTOM + 8.0


class PokemonView(NSView):
    def initWithFrame_(self, frame):
        self = objc.super(PokemonView, self).initWithFrame_(frame)
        if self is None:
            return None
        self._image = None
        self._l1 = ""
        self._l2 = ""
        self._bob = 0.0
        self._image_size = 100.0
        self._controller = None
        return self

    def setController_(self, c):
        self._controller = c

    def setImageSize_(self, image_size):
        self._image_size = image_size

    def updateImage_l1_l2_(self, image, l1, l2):
        self._image = image
        self._l1 = l1
        self._l2 = l2
        self.setNeedsDisplay_(True)

    def setBob_(self, v):
        self._bob = v
        self.setNeedsDisplay_(True)

    def mouseDownCanMoveWindow(self):
        return True

    def drawRect_(self, rect):
        NSColor.clearColor().set()
        NSRectFillUsingOperation(self.bounds(), NSCompositingOperationCopy)
        w = self.frame().size.width
        x = (w - self._image_size) / 2.0
        y = IMAGEBOTTOM + self._bob
        if self._image is not None:
            self._image.drawInRect_fromRect_operation_fraction_(
                NSMakeRect(x, y, self._image_size, self._image_size),
                NSMakeRect(0, 0, 0, 0), NSCompositingOperationSourceOver, 1.0)
        else:
            self._drawPlaceholder_x_y_size_(x, y, self._image_size)
        self._line_size_y_w_(self._l1, 14, 24, w)
        self._line_size_y_w_(self._l2, 12, 7, w)

    def _drawPlaceholder_x_y_size_(self, x, y, size):
        NSColor.colorWithCalibratedWhite_alpha_(1.0, 0.65).set()
        NSRectFillUsingOperation(NSMakeRect(x + 8, y + 8, size - 16, size - 16),
                                 NSCompositingOperationSourceOver)

    def _line_size_y_w_(self, text, fsize, y, w):
        if not text:
            return
        shadow = NSShadow.alloc().init()
        shadow.setShadowColor_(NSColor.colorWithCalibratedWhite_alpha_(0.0, 0.9))
        shadow.setShadowBlurRadius_(2.5)
        shadow.setShadowOffset_(NSMakeSize(0, -1))
        attrs = {
            NSFontAttributeName: NSFont.boldSystemFontOfSize_(fsize),
            NSForegroundColorAttributeName: NSColor.whiteColor(),
            NSShadowAttributeName: shadow,
        }
        s = NSAttributedString.alloc().initWithString_attributes_(text, attrs)
        s.drawAtPoint_(NSMakePoint((w - s.size().width) / 2.0, y))

    def rightMouseDown_(self, event):
        if self._controller is not None:
            self._controller.popUpMenu_(event)


class PokemonController(NSObject):
    def initWithView_window_(self, view, window):
        self = objc.super(PokemonController, self).init()
        if self is None:
            return None
        self.view = view
        self.window = window
        self.cfg = load_config()
        self.phase = 0.0
        self.score = 0.0
        self.pokemon_no = poke.MIN_POKEMON_NO
        self.detail = []
        return self

    def start(self):
        self.applyLayout()
        NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
            REFRESH_SEC, self, b"refresh:", None, True)
        NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
            0.06, self, b"animate:", None, True)

    def applyLayout(self):
        image_size = SIZES.get(self.cfg["size"], SIZES[DEFAULT["size"]])
        w, h = layout_for(image_size)
        fr = self.window.frame()
        top = fr.origin.y + fr.size.height
        self.window.setFrame_display_(NSMakeRect(fr.origin.x, top - h, w, h), True)
        self.view.setFrame_(NSMakeRect(0, 0, w, h))
        self.view.setImageSize_(image_size)
        self.refresh_(None)

    def animate_(self, timer):
        self.phase += 0.13
        self.view.setBob_(math.sin(self.phase) * (2.0 + 3.0 * self.score / 100.0))

    def refresh_(self, timer):
        disk = mc.disk_usage()
        _, vm, sw = mc.pressure_score()
        dpct = disk.percent
        self.score = dpct
        self.pokemon_no = poke.pokemon_no_from_percent(dpct)
        image_path = poke.get_pokemon_image_path(HERE, self.pokemon_no)
        img = NSImage.alloc().initWithContentsOfFile_(image_path) if image_path else None
        self.view.updateImage_l1_l2_(img, f"Disk {dpct:.0f}%", poke.pokemon_label(self.pokemon_no))

        cache_note = "cached" if image_path else "image unavailable"
        self.detail = [
            f"Pokemon: {poke.pokemon_label(self.pokemon_no)} ({cache_note})",
            f"Disk {dpct:.0f}%  -  {mc.human_gb(disk.used)} / {mc.human_gb(disk.total)}  (free {mc.human_gb(disk.free)})",
            f"RAM {vm.percent:.0f}%  -  {mc.human_gb(vm.used)} / {mc.human_gb(vm.total)}",
        ]
        if sw.total > 0:
            self.detail.append(f"Swap {sw.percent:.0f}%  -  {mc.human_gb(sw.used)} / {mc.human_gb(sw.total)}")
        self.detail.append("Top memory apps")
        try:
            for name, rss in mc.top_memory_apps():
                self.detail.append(f"{rss / 1024 ** 2:,.0f} MB   {name}")
        except Exception:
            pass

    def setSize_(self, sender):
        self.cfg["size"] = sender.representedObject()
        save_config(self.cfg)
        self.applyLayout()

    def popUpMenu_(self, event):
        menu = NSMenu.alloc().init()
        for line in self.detail:
            it = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(line, None, "")
            it.setEnabled_(False)
            menu.addItem_(it)
        menu.addItem_(NSMenuItem.separatorItem())

        size_menu = NSMenu.alloc().init()
        for label in SIZES:
            it = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(label, b"setSize:", "")
            it.setTarget_(self)
            it.setRepresentedObject_(label)
            if label == self.cfg["size"]:
                it.setState_(1)
            size_menu.addItem_(it)
        si = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_("Size", None, "")
        si.setSubmenu_(size_menu)
        menu.addItem_(si)

        menu.addItem_(NSMenuItem.separatorItem())
        r = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_("Refresh", b"refresh:", "")
        r.setTarget_(self)
        menu.addItem_(r)
        q = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_("Quit", b"quit:", "")
        q.setTarget_(self)
        menu.addItem_(q)
        NSMenu.popUpContextMenu_withEvent_forView_(menu, event, self.view)

    def quit_(self, sender):
        NSApp.terminate_(self)


def main():
    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)

    cfg = load_config()
    image_size = SIZES.get(cfg["size"], SIZES[DEFAULT["size"]])
    w, h = layout_for(image_size)
    screen = NSScreen.mainScreen().frame()
    rect = NSMakeRect(screen.size.width - w - 40, screen.size.height - h - 80, w, h)
    window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
        rect, NSWindowStyleMaskBorderless, NSBackingStoreBuffered, False)
    window.setOpaque_(False)
    window.setBackgroundColor_(NSColor.clearColor())
    window.setLevel_(NSStatusWindowLevel)
    window.setMovableByWindowBackground_(True)
    window.setHasShadow_(False)
    window.setCollectionBehavior_(
        NSWindowCollectionBehaviorCanJoinAllSpaces
        | NSWindowCollectionBehaviorStationary)

    view = PokemonView.alloc().initWithFrame_(NSMakeRect(0, 0, w, h))
    window.setContentView_(view)
    controller = PokemonController.alloc().initWithView_window_(view, window)
    view.setController_(controller)

    window.orderFrontRegardless()
    controller.start()
    app.run()


if __name__ == "__main__":
    main()

