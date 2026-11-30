"""Вспомогательные функции для сохранения кадров."""
 
import os
from datetime import datetime
 
import cv2
 
 
def make_filename(prefix="frame"):
    """Имя файла с таймстампом: frame_20261101_153045.png."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}.png"
 
 
def save_frame(frame, folder="captures", prefix="frame"):
    """Сохранить кадр (BGR) в папку и вернуть путь к файлу.
 
    Используется cv2.imencode + tofile, чтобы корректно работали
    пути с кириллицей (cv2.imwrite на Windows их не поддерживает).
    Бросает OSError, если файл записать не удалось.
    """
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, make_filename(prefix))
 
    ok, buffer = cv2.imencode(".png", frame)
    if not ok:
        raise OSError("Не удалось закодировать кадр в PNG")
    buffer.tofile(path)
    return path
