
from typing import Tuple

from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtWidgets import QSplashScreen, QWidget

class SplashScreen(QSplashScreen):
    def __init__(self, /, pixmap: QPixmap | QImage, dot_range: Tuple[int, int] = (0, 6), dot_spacing_ms: int = 200):
        super().__init__(pixmap)

        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self._timeout = False
        self._timeout_widget = None
        self.timer.timeout.connect(self._on_timeout)

        self.statusText = ""
        self.percentage = .0

        self.dot_no = 0
        self.dot_range = dot_range
        self.dot_counter = QTimer(self)
        self.dot_counter.timeout.connect(self._on_dot_counter_timeout)
        self.dot_counter.start(dot_spacing_ms)

    @Slot()
    def _on_timeout(self):
        self._timeout = True

    def _showMessage(self):
        dots = '.' * self.dot_no
        super().showMessage(
            f"{self.statusText}{dots} {self.percentage:.0f}%",
            alignment=Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignCenter,
            color=Qt.GlobalColor.white
        )

    @Slot()
    def _on_dot_counter_timeout(self):
        self.dot_no = (self.dot_no + 1) % (self.dot_range[1] - self.dot_range[0] + 1) + self.dot_range[0]
        self._showMessage()

    def show(self, at_least_ms: int = 0):
        super().show()
        self._timeout = False
        self.timer.start(at_least_ms)

    @Slot()
    def _finish(self) -> None:
        if self._timeout_widget is not None:
            super().finish(self._timeout_widget)
        self.timer.timeout.disconnect(self._finish)
    
    def finish(self, w: QWidget) -> None:
        if self._timeout:
            super().finish(w)
        else:
            self._timeout_widget = w
            self.timer.timeout.connect(self._finish)

    def changeStatus(self, text: str):
        self.statusText = text
        self._showMessage()

    def changePercentage(self, percentage: float):
        self.percentage = percentage
        self._showMessage()
