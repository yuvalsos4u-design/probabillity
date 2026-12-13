from PySide6.QtWidgets import QApplication, QWidget, QLabel
from PySide6.QtGui import QPixmap
from pathlib import Path

class AboutWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle('About Me')
        self.setGeometry(100, 100, 340, 490)

        self.my_name = QLabel('the name is yuval benbenishti\n I am the maker of this software\n mail: yuvalsos4u@gmail.com', self)
        self.my_name.setGeometry(20, 20, 300, 60)

        image_path = Path(__file__).with_name('techmarine.jpeg')
        image = QPixmap(str(image_path)).scaled(300, 300)
        self.my_picture = QLabel(self)
        self.my_picture.setGeometry(20, 90, 300, 300)
        self.linkedin = QLabel('<a href="https://www.linkedin.com/in/yuval-benbenishti-394b06351/">My LinkedIn Profile</a>', self)
        self.linkedin.setGeometry(20, 400, 300, 30)
        self.linkedin.setOpenExternalLinks(True)
        self.github = QLabel('<a href="https://github.com/yuvalsos4u-design/Heat-Transfer">GitHub Repository</a>', self)
        self.github.setGeometry(20, 435, 300, 30)
        self.github.setOpenExternalLinks(True)
        self.my_picture.setPixmap(image)

if __name__ == '__main__':
    app = QApplication()
    window = AboutWindow()
    window.show()
    app.exec()