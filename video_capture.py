import os
import sys
 
import cv2
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QLabel, QMainWindow, QPushButton,
    QSizePolicy, QVBoxLayout, QWidget,
)
 
from frame_utils import save_frame
 
CAMERA_INDEX = 0
FRAME_INTERVAL_MS = 30   # ~33 кадра в секунду
SAVE_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "captures")
 
 
class VideoCaptureApp(QMainWindow):
    """Приложение видеозахвата."""
 
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Видеозахват")
        self.setGeometry(100, 100, 800, 600)
 
        self.current_frame = None  # последний прочитанный кадр (BGR)
        self.cap = self.open_camera(CAMERA_INDEX)
 
        self.init_ui()
 
    @staticmethod
    def open_camera(index):
        """Открыть камеру; вернуть VideoCapture или None, если не удалось."""
        # На Windows бэкенд DirectShow открывает камеру заметно быстрее
        if sys.platform.startswith("win"):
            cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        else:
            cap = cv2.VideoCapture(index)
        if cap is not None and cap.isOpened():
            return cap
        if cap is not None:
            cap.release()
        return None
 
    def init_ui(self):
        """Инициализация интерфейса."""
        self.video_label = QLabel("Камера не открыта")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setMinimumSize(640, 480)
        # Ignored: размер QLabel не растёт вслед за размером картинки
        self.video_label.setSizePolicy(
            QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored
        )
 
        self.frame_button = QPushButton("Сделать снимок кадра")
        self.frame_button.clicked.connect(self.capture_frame)
 
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
 
        layout = QVBoxLayout()
        layout.addWidget(self.video_label, stretch=1)
        layout.addWidget(self.frame_button)
        layout.addWidget(self.status_label)
 
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)
 
        # Таймер запрашивает новый кадр каждые FRAME_INTERVAL_MS мс
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_frame)
 
        if self.cap is not None:
            self.timer.start(FRAME_INTERVAL_MS)
        else:
            self.video_label.setText(
                "Ошибка: камера не найдена или занята другим приложением"
            )
            self.frame_button.setEnabled(False)
 
    def update_frame(self):
        """Прочитать кадр с камеры и показать его в окне."""
        ret, frame = self.cap.read()
        if not ret:
            self.timer.stop()
            self.current_frame = None
            self.video_label.setText("Ошибка чтения кадра с камеры")
            self.frame_button.setEnabled(False)
            return
 
        self.current_frame = frame
 
        # OpenCV хранит цвета в BGR, а Qt ожидает RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, _ = rgb_frame.shape
        bytes_per_line = 3 * w
 
        qimage = QImage(
            rgb_frame.data, w, h, bytes_per_line,
            QImage.Format.Format_RGB888
        )
        pixmap = QPixmap.fromImage(qimage)  # копирует данные из буфера
        self.video_label.setPixmap(
            pixmap.scaled(
                self.video_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.FastTransformation,
            )
        )
 
    def capture_frame(self):
        """Сохранить текущий кадр в файл с таймстампом."""
        if self.current_frame is None:
            self.status_label.setText("Нет кадра для сохранения")
            return
        try:
            path = save_frame(self.current_frame.copy(), SAVE_FOLDER)
        except OSError as e:
            self.status_label.setText(f"Ошибка сохранения: {e}")
            return
        self.status_label.setText(f"Кадр сохранён: {path}")
 
    def closeEvent(self, event):
        """Закрытие окна: останавливаем таймер и освобождаем камеру."""
        self.timer.stop()
        if self.cap is not None and self.cap.isOpened():
            self.cap.release()
        event.accept()
 
 
def main():
    app = QApplication(sys.argv)
    window = VideoCaptureApp()
    window.show()
    sys.exit(app.exec())
 
 
if __name__ == "__main__":
    main()

