# utils/image_loader.py

from PIL import Image, ImageTk


def load_image(path, size=(300, 300)):
    try:
        img = Image.open(path)
        img = img.resize(size)
        return ImageTk.PhotoImage(img)
    except Exception as e:
        print(f"Image load error: {e}")
        return None