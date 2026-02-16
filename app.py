import os, sys
import webbrowser
import polib

from PySide6.QtCore import Qt, QProcess
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication, QMessageBox, QWidget


from src.settings import load_localization
from src.splash import SplashScreen
from src.welcome import WelcomeWindow

l10n = load_localization("app")
_ = l10n.gettext

def convert_po_to_mo(po_file_path, mo_file_path):
    po = polib.pofile(po_file_path)
    po.save_as_mofile(mo_file_path)

def check_git_installation():
    try:
        process = QProcess()
        process.start("git", ["--version"])
        if not process.waitForStarted() or not process.waitForFinished():
            return False
        
        if process.exitStatus() == QProcess.ExitStatus.NormalExit and process.exitCode() == 0:
            return True
        else:
            return False
    except Exception:
        return False

if __name__ == "__main__":

    # create application instance
    app = QApplication(sys.argv)
    splash = SplashScreen(QPixmap("assets/splash.png"))
    splash.show(1000)
    # convert all .po files in the l10n directory to .mo files
    splash.changeStatus(_("Loading localization"))
    for (dirpath, dirnames, filenames) in os.walk("locales"):
        for fi in range(len(filenames)):
            splash.changePercentage(50 * fi / len(filenames))
            filename = filenames[fi]
            if filename.endswith(".po"):
                po_file_path = os.path.join(dirpath, filename)
                mo_file_path = os.path.join(dirpath, filename[:-3] + ".mo")
                convert_po_to_mo(po_file_path, mo_file_path)
    
    splash.changeStatus(_("Checking Git installation"))
    splash.changePercentage(50)
    if not check_git_installation():
        splash.changePercentage(60)
        message_box = QMessageBox()
        message_box.setIcon(QMessageBox.Icon.Warning)
        message_box.setWindowTitle(_("Git Not Found"))
        message_box.setText(_("Git is not installed on your system. Please install Git to use this application."))
        message_box.setInformativeText(_("Would you like to open the Git installation guide?"))
        message_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        result = message_box.exec()
        if result == QMessageBox.StandardButton.Yes:
            webbrowser.open("https://git-scm.com/downloads")

        splash.changeStatus(_("Exiting application"))
        splash.changePercentage(100)
        app.processEvents()
        sys.exit(1)
    
    splash.changeStatus(_("Starting application"))
    splash.changePercentage(75)
    welcome = WelcomeWindow(windowIcon=QPixmap("assets/splash.png"), )
    welcome.show()
    splash.changeStatus(_("Waiting"))
    splash.changePercentage(95)
    app.processEvents()
    splash.changeStatus(_("Done"))
    splash.changePercentage(100)
    splash.finish(welcome)
    sys.exit(app.exec())
