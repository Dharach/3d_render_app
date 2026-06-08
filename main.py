import sys
import qdarktheme


from PySide6.QtWidgets import QApplication

from MainApp import MainApp


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    app = QApplication(sys.argv)

    app.setStyleSheet(qdarktheme.load_stylesheet("dark"))
    mainApp = MainApp()
    mainApp.show()
    sys.exit(app.exec())


# See PyCharm help at https://www.jetbrains.com/help/pycharm/
