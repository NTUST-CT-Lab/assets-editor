from typing import Optional
import sys, webbrowser

from PySide6.QtCore import (Qt, QProcess, Slot, )
from PySide6.QtGui import (QPixmap, )
from PySide6.QtWidgets import (
    QMainWindow,
    QLabel,
    QLineEdit,
    QGridLayout,
    QFrame,
    QPushButton,
    QWidget,
    QComboBox,
    QProgressBar,
    QMessageBox,
    QStatusBar,
)


from .settings import *
from .settings import __version__
from .asset_editor import AssetEditorWindow

l10n = load_localization("welcome")
_ = l10n.gettext

class WelcomeWindow(QMainWindow):
    def __init__(
        self,
        parent: Optional[QMainWindow] = None, /,
        windowIcon: Optional[QPixmap] = None,
    ):
        super().__init__(parent, flags=Qt.WindowType.WindowStaysOnTopHint, )

        self.setWindowTitle(_("Initial Setup"))
        self.setMinimumSize(640, 560)
        if windowIcon:
            self.setWindowIcon(windowIcon, )
            windowIcon = windowIcon.scaledToWidth(192, mode=Qt.TransformationMode.SmoothTransformation)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QGridLayout()
        central_widget.setLayout(layout)

        dummy_label = QLabel()
        layout.addWidget(dummy_label, 0, 0, 1, 3)

        icon_label = QLabel(pixmap=windowIcon, )
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label, 1, 0, 1, 3)

        self.welcome_label = QLabel()
        self.welcome_label.linkActivated.connect(self.__on_email_link_clicked)
        self.welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.welcome_label, 2, 0, 1, 3, alignment=Qt.AlignmentFlag.AlignTop)

        # display language selection
        display_language_label = QLabel(_("Display Language: "))
        layout.addWidget(display_language_label, 3, 0, alignment=Qt.AlignmentFlag.AlignRight)
        self.display_language_combo = QComboBox()
        name_mapping = get_localization_names()
        for i, loc in enumerate(get_available_localizations()):
            self.display_language_combo.addItem(name_mapping.get(loc, loc), userData=loc)
        
        now_language = get_localization()
        self.display_language_combo.setCurrentText(name_mapping.get(now_language, now_language))
        self.display_language_combo.currentIndexChanged.connect(self.__on_display_language_changed)
        layout.addWidget(self.display_language_combo, 3, 1, 1, 2)

        layout.addWidget(QFrame(
            frameShape=QFrame.Shape.HLine, frameShadow=QFrame.Shadow.Sunken
        ), 4, 0, 1, 3)

        # Repository clone location
        clone_location_label = QLabel(_("Clone Project From: "))
        layout.addWidget(clone_location_label, 5, 0, alignment=Qt.AlignmentFlag.AlignRight)
        self.clone_location_edit = QLineEdit(
            text=get_setting("git", "last_clone_url", get_repository_url(), ),
        )
        layout.addWidget(self.clone_location_edit, 5, 1, 1, 2)

        project_location_label = QLabel(_("Clone Project To: "))
        layout.addWidget(project_location_label, 6, 0, alignment=Qt.AlignmentFlag.AlignRight)
        self.project_location_edit = QLineEdit(text=get_temporary_path().absolute().as_posix(), )
        layout.addWidget(self.project_location_edit, 6, 1, 1, 2)

        commiter_email_label = QLabel(_("Committer Email: "))
        layout.addWidget(commiter_email_label, 7, 0, alignment=Qt.AlignmentFlag.AlignRight)
        self.committer_email_edit = QLineEdit(
            text=get_setting("git", "user_email", get_git_config("user.email", None, default="")),
        )
        self.committer_email_edit.textChanged.connect(self.__change_hello_text)
        layout.addWidget(self.committer_email_edit, 7, 1, 1, 2)

        commiter_name_label = QLabel(_("Committer Name: "))
        layout.addWidget(commiter_name_label, 8, 0, alignment=Qt.AlignmentFlag.AlignRight)
        self.committer_name_edit = QLineEdit(
            text=get_setting("git", "user_name", get_git_config("user.name", None, default="")),
        )
        self.committer_name_edit.textChanged.connect(self.__change_hello_text)
        layout.addWidget(self.committer_name_edit, 8, 1)
        project_open_button = QPushButton(_("Open"))
        project_open_button.clicked.connect(self.__on_open_project_location_clicked)
        layout.addWidget(project_open_button, 8, 2)
        self.__change_hello_text()

        self.clone_progress = QProgressBar(
            minimum=0, maximum=0, textVisible=True, alignment=Qt.AlignmentFlag.AlignCenter,
        )
        layout.addWidget(self.clone_progress, 9, 0, 1, 3)
        self.clone_progress.hide()

        # display application version
        __status_bar = QStatusBar(sizeGripEnabled=False, )
        __status_bar.addPermanentWidget(QLabel(f"{_('Version: ')}{__version__}"))
        self.setStatusBar(__status_bar)

        self.clone_process = QProcess(self)
        self.clone_process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.clone_process.finished.connect(self.__on_clone_finished, )
        self.clone_process.errorOccurred.connect(self.__on_clone_error, )
        self.clone_process.readyReadStandardOutput.connect(self.__on_clone_ready_read, )
        self.clone_process.setProgram("git")

    @Slot(str, )
    def __change_hello_text(self, t=None):
        email = self.committer_email_edit.text().strip()
        name = self.committer_name_edit.text().strip()

        if name and email:
            msg = _("Hello, <a href='mailto:{email}'>{name}</a>! Welcome to NTUST CT Lab Asset Editor!").format(name=name, email=email)
        elif name:
            msg = _("Hello, {name}! Welcome to NTUST CT Lab Asset Editor!").format(name=name)
        else:
            msg = _("Welcome to NTUST CT Lab Asset Editor!")

        self.welcome_label.setText(msg)

    @Slot(str, )
    def __on_email_link_clicked(self, link: str):
        webbrowser.open(link)

    @Slot(int, QProcess.ExitStatus, )
    def __on_clone_finished(self, exitCode: int, exitStatus: QProcess.ExitStatus):
        if exitStatus == QProcess.ExitStatus.NormalExit and exitCode == 0:
            set_setting("git", "last_clone_url", self.clone_location_edit.text(), )
            set_setting("git", "user_email", self.committer_email_edit.text(), )
            set_setting("git", "user_name", self.committer_name_edit.text(), )
            set_git_config("user.email", self.committer_email_edit.text(), None, )
            set_git_config("user.name", self.committer_name_edit.text(), None, )
            self.__editor = AssetEditorWindow(
                self.project_location_edit.text(),
                windowIcon=self.windowIcon(),
            )

            self.__editor.show()
            self.close()
        else:
            QMessageBox.warning(
                self, _("Clone Failed") + f" ({exitCode})",
                _("Failed to clone the repository. Please check the URL and your network connection.")
                + f" ({exitStatus})",
            )
        self.clone_progress.hide()

    @Slot(QProcess.ProcessError, )
    def __on_clone_error(self, error: QProcess.ProcessError):
        QMessageBox.critical(self, _("Clone Failed"), _("Failed to clone the repository.") + f" ({error})", )
        self.clone_progress.hide()

    @Slot()
    def __on_clone_ready_read(self):
        output = self.clone_process.readAllStandardOutput().data()
        if isinstance(output, bytes | bytearray):
            output = output.decode("utf-8")
        else:
            output = str(output)
        
        self.__set_progress(output)

    def __set_progress(self, git_output: str):
        for line in git_output.splitlines():
            title, now, total = parseGitProgress(
                line, self.clone_progress.format(),
                self.clone_progress.value(), self.clone_progress.maximum(),
            )
            self.clone_progress.setRange(0, total)
            self.clone_progress.setValue(now)
            self.clone_progress.setFormat(f"{title}: %p%")

    @Slot()
    def __on_open_project_location_clicked(self):
        if not self.clone_location_edit.text():
            QMessageBox.warning(self, _("No Repository URL"), _("Please enter a repository URL first."))
            self.clone_location_edit.setFocus()
            return

        if not self.project_location_edit.text():
            QMessageBox.warning(self, _("No Project Location"), _("Please enter a project location first."))
            self.project_location_edit.setFocus()
            return
        
        if not self.committer_email_edit.text():
            QMessageBox.warning(self, _("No Committer Email"), _("Please enter a committer email first."))
            self.committer_email_edit.setFocus()
            return
        
        if not self.committer_name_edit.text():
            QMessageBox.warning(self, _("No Committer Name"), _("Please enter a committer name first."))
            self.committer_name_edit.setFocus()
            return
        
        project_location_remote_url = get_git_config(
            "remote.origin.url", self.project_location_edit.text(), default="",
        )

        if not project_location_remote_url:
            self.clone_progress.setRange(0, 0)
            self.clone_progress.setFormat(_("Cloning repository..."))
            self.clone_progress.show()
            self.clone_process.setArguments([
                "clone", "--progress",
                self.clone_location_edit.text(),
                self.project_location_edit.text(),
            ])
            self.clone_process.start()
            return

        if project_location_remote_url != self.clone_location_edit.text():
            QMessageBox.warning(
                self, _("Invalid Project Location"),
                _("The specified project location does not contain a valid Git repository with the specified remote URL.")
            )
            self.clone_location_edit.setFocus()
            return
        
        self.__on_clone_finished(0, QProcess.ExitStatus.NormalExit)
    
    @Slot(int, )
    def __on_display_language_changed(self, idx: int):
        locale = self.display_language_combo.itemData(idx)
        if not locale or locale == get_localization():
            return
        
        set_setting("l10n", "locale", locale)
        # restart the application to apply the new language setting
        QProcess.startDetached(sys.executable, sys.argv)
        self.close()

