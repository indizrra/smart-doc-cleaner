import sys
from PySide6.QtWidgets import QApplication
from app.ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)   # bikin aplikasi Qt
    window = MainWindow()           # bikin window utama
    window.show()                   # tampilkan window
    sys.exit(app.exec())            # jalankan event loop

if __name__ == "__main__":
    main()
