from typing import (Optional, Iterable, Any, )
import os, time
from pathlib import (Path, )
 
from PySide6.QtCore import (Qt, Slot, QProcess, QJsonDocument, )
from PySide6.QtGui import (QCloseEvent, QPixmap, QIcon, )
from PySide6.QtWidgets import (
    QInputDialog,
    QMainWindow,
    QPushButton,
    QGridLayout,
    QWidget,
    QComboBox,
    QProgressBar,
    QMessageBox,
)

from .settings import *
from .editor import ImagePickerTranslation
from .editor.management import ResourceManager, ResourcePathResolver
from .__editor_setup import setup_editor

l10n = load_localization("editor")
_ = l10n.gettext

class AEImagePickerTranslation(ImagePickerTranslation):
    def addButton(self) -> str:
        return _("Add")
    
    def removeButton(self) -> str:
        return _("Remove")
    
    def resourceManagerTitle(self) -> str:
        return _("Image Manager")
    
    def dialogTitle(self, labelText: Optional[str]) -> str:
        return _('Select Image for %l').replace('%l', labelText) if labelText else _("Select Image")
    
    def subFolderLabel(self) -> str:
        return _("Subfolder (optional): ")
    
    def imageFilter(self, extensions: Optional[Iterable[str]]) -> str:
        if extensions:
            return _("Allowed Images (*)")
        else:
            return _("All Images (*)")
    
    def noImageSelected(self) -> str:
        return _("(no image)")
    
class AEResourcePathResolver(ResourcePathResolver):
    def __init__(self, prefix: str, ):
        super().__init__()
        self.prefix = prefix

    def importPathToRelativePath(self, path: str, ) -> str:
        return path.removeprefix(self.prefix, )
    
    def exportPathFromRelativePath(self, path: str, ) -> str:
        return self.prefix + path
    
    def resolveNameConflict(self, name: str) -> str:
        p = Path(name, )
        ext = p.suffix
        base = p.stem
        counter = 1
        while True:
            newName = f"{base}_{counter}{ext}"
            if not (Path(self.prefix, ) / newName).exists():
                return newName

    def isImportantResource(self, fullPath: str, ) -> bool:
        if os.path.isdir(fullPath, ):
            return True
        if '.git' in fullPath:
            return True
        if 'default' in fullPath:
            return True
        if fullPath.endswith(('.json', '.gitignore', '.bat', '.cmd', '.sh')):
            return True
        if '.' not in fullPath.split('/')[-1]:
            return True
        
        return False
    

class AssetEditorWindow(QMainWindow):
    def __init__(
        self,
        projectPath: str = os.getcwd(),
        parent: Optional[QMainWindow] = None, /,
        windowIcon: Optional[QPixmap | QIcon] = None, 
    ):
        super().__init__(parent)
        centralWidget = QWidget()
        self.setCentralWidget(centralWidget)

        layout = QGridLayout()
        centralWidget.setLayout(layout)
        
        self.__projectPath = projectPath
        self.__resourceManager = ResourceManager(
            self.__projectPath,
            AEResourcePathResolver("/assets/"),
        )

        self.__undoStack: list[str] = []
        self.__currState = "main"
        self.__redoStack: list[str] = []

        self.__saveButton = QPushButton(_("Save"))
        self.__saveButton.clicked.connect(self.save, )
        layout.addWidget(self.__saveButton, 0, 0)

        self.__undoButton = QPushButton(_("Undo"))
        self.__undoButton.clicked.connect(self.undo, )
        layout.addWidget(self.__undoButton, 0, 1)

        self.__redoButton = QPushButton(_("Redo"))
        self.__redoButton.clicked.connect(self.redo, )
        layout.addWidget(self.__redoButton, 0, 2)

        self.__projectSelector = QComboBox(editable=True, )
        self.__projectSelector.currentIndexChanged.connect(self.__onProjectSelected, )
        layout.addWidget(self.__projectSelector, 0, 3, 1, 5)

        self.__editor = setup_editor(
            self.__resourceManager,
            AEImagePickerTranslation(),
            self,
            labelText=_("Asset Editor"),
            windowIcon=windowIcon,
        )
        
        self.__editor.onEdited.connect(self.__onEdited, )
        layout.addWidget(self.__editor.bindEditingWidget(centralWidget), 1, 0, 1, 8)

        self.__progressBar = QProgressBar()
        layout.addWidget(self.__progressBar, 2, 0, 1, 8)
        self.__progressBar.setVisible(False)
        
        self.__changeTitle(_("No Project"))
        if windowIcon:
            self.setWindowIcon(windowIcon)
        
        self.__git_process = QProcess(self, )
        self.__git_process.setProgram("git")
        self.__git_process.readyReadStandardOutput.connect(self.__on_git_ready_read_stdout, )
        self.__git_process.readyReadStandardError.connect(self.__on_git_ready_read_stderr, )
        self.__git_process.finished.connect(self.__on_git_finished, )
        self.__git_process.errorOccurred.connect(self.__on_git_error, )

        self.__updateProjectList()
        self.__filePath = ""
        self.__currentValue = None
        self.__projectSelector.setCurrentText(_("Select Project"))
        self.resetProject()

    def __changeTitle(self, title: str):
        self.setWindowTitle(f"{self.__editor.labelText} ({self.__projectPath}) - {title}")

    def __updateProjectList(self, ):
        oldText = self.__projectSelector.currentText()
        self.__projectSelector.blockSignals(True)
        self.__projectSelector.clear()
        self.__projectSelector.addItem(_("Select Project"), userData="", )
        self.__projectSelector.addItem(_("New Project"), userData="...", )
        for file in os.listdir(self.__projectPath):
            if file.endswith(".json") and os.path.isfile(os.path.join(self.__projectPath, file)):
                self.__projectSelector.addItem(file, userData=os.path.join(self.__projectPath, file), )

        self.__projectSelector.setCurrentText(oldText)
        self.__projectSelector.blockSignals(False)

    @Slot(int, )
    def __onProjectSelected(self, index: int, ):
        filePath = self.__projectSelector.itemData(index, role=Qt.ItemDataRole.UserRole)
        if filePath == "":
            self.__filePath = ""
        elif filePath == "...":
            self.newProject()
        else:
            self.openProject(filePath)

    @Slot()
    def __on_git_ready_read_stdout(self, ):
        output = self.__git_process.readAllStandardOutput().data()
        if isinstance(output, bytes | bytearray, ):
            output = output.decode("utf-8", )
        else:
            output = str(output, )
        
        for line in output.splitlines():
            title, now, total = parseGitProgress(
                line, self.__progressBar.format(),
                self.__progressBar.value(), self.__progressBar.maximum()
            )
            self.__progressBar.setRange(0, total, )
            self.__progressBar.setValue(now, )
            self.__progressBar.setFormat(f"{title}: %p%", )
    
    @Slot()
    def __on_git_ready_read_stderr(self, ):
        output = self.__git_process.readAllStandardError().data()
        if isinstance(output, bytes | bytearray, ):
            output = output.decode("utf-8", )
        else:
            output = str(output, )
        
        if output.strip().startswith("fatal:"):
            QMessageBox.critical(
                self, _("Git Error"),
                _("An error occurred while executing git:\n") + output,
            )

    @Slot(int, QProcess.ExitStatus, QProcess.ExitStatus, )
    def __on_git_finished(self, exitCode: int, exitStatus: QProcess.ExitStatus, ):
        if exitStatus != QProcess.ExitStatus.NormalExit or exitCode != 0:
            QMessageBox.critical(
                self, _("Git Error"),
                _("Git command finished with errors. Exit code: ") + str(exitCode),
            )

    @Slot(QProcess.ProcessError, )
    def __on_git_error(self, error: QProcess.ProcessError, ):
        QMessageBox.critical(
            self, _("Git Error"),
            _("An error occurred while executing git command: ") + str(error),
        )
        self.__progressBar.setVisible(False, )

    def __loadValueFromFile(self, filePath: str):
        with open(filePath, "r", encoding="utf-8") as f:
            return QJsonDocument.fromJson(f.read().encode("utf-8", )).toVariant()
            
    def __unloadValueToFile(self, filePath: str, value: Any):
        with open(filePath, "w", encoding="utf-8") as f:
            f.write(QJsonDocument(value).toJson().toStdString())

    def closeEvent(self, event: QCloseEvent) -> None:
        if self.__haveUnsavedChanges():
            super().closeEvent(event)
        else:
            event.ignore()
            
    def __haveUnsavedChanges(self, ):
        if self.__filePath and self.__undoStack:
            self.__progressBar.setRange(0, 0)
            self.__progressBar.setFormat(_("Checking for unsaved changes..."))
            self.__progressBar.setVisible(True)
            response = QMessageBox.question(
                self, _("Unsaved Changes"),
                _("You have unsaved changes. Do you want to save before next step?"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel,
            )
            self.__progressBar.setVisible(False)
            if response == QMessageBox.StandardButton.No:
                self.resetProject()
            elif response == QMessageBox.StandardButton.Yes:
                self.saveProject()
            else:
                return False
        
        return True

    def resetProject(self, ):
        self.__progressBar.setRange(0, 0)
        self.__progressBar.setFormat(_("Resetting project..."))
        self.__progressBar.setVisible(True)
        # git checkout main
        self.__git_process.start("git", ["-C", self.__projectPath, "checkout", "main"], )
        self.__git_process.waitForFinished()
        self.__undoStack.clear()
        self.__currState = "main"
        self.__redoStack.clear()
        self.__progressBar.setVisible(False)
    
    def newProject(self, ):
        if self.__haveUnsavedChanges():
            self.__progressBar.setRange(0, 0)
            self.__progressBar.setFormat(_("Creating new project..."))
            self.__progressBar.setVisible(True)
            fileName, ok = QInputDialog.getText(
                self, _("New Project"), _("Enter new project name:")
            )
            if ok and fileName:
                fn = f"{fileName.strip()}.json"
                filePath = os.path.join(self.__projectPath, fn)
                self.__unloadValueToFile(filePath, self.__editor.getValue())
                self.__updateProjectList()
                self.__filePath = filePath
                self.__setEditorValueWithOriginalFile()
                # git add .
                self.__git_process.start("git", ["-C", self.__projectPath, "add", "."], )
                self.__git_process.waitForFinished()
                # git commit -m "Creating new project <fileName>"
                self.__git_process.start("git", [
                    "-C", self.__projectPath, "commit", "-m", f"Creating new project {fn}"
                ], )
                self.__git_process.waitForFinished()
                self.__changeTitle(fileName)

                self.__projectSelector.blockSignals(True)
                self.__projectSelector.setCurrentText(fn)
                self.__projectSelector.blockSignals(False)

        self.__progressBar.setVisible(False)

    def openProject(self, filePath: str):
        if self.__haveUnsavedChanges():
            self.__progressBar.setRange(0, 0)
            self.__progressBar.setFormat(_("Opening project: ") + filePath)
            self.__progressBar.setVisible(True)

            self.__filePath = filePath
            self.__setEditorValueWithOriginalFile()
            fn = os.path.basename(filePath)
            self.__changeTitle(fn)
            
            self.__projectSelector.blockSignals(True)
            self.__projectSelector.setCurrentText(fn)
            self.__projectSelector.blockSignals(False)

        self.__progressBar.setVisible(False)

    def __checkUnreferencedResources(self, ):
        unreferencedResources = [
            r for r in self.__resourceManager.listResources() if r.refCount <= 0
        ]
        if unreferencedResources:
            response = QMessageBox.question(
                self, _("Unreferenced Resources"),
                _("The following resources are not referenced by any assets:") + "\r\n" +
                "\r\n".join([r.path for r in unreferencedResources]) + "\r\n" + _("Do you want to remove them?"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if response == QMessageBox.StandardButton.Yes:
                self.__progressBar.setRange(0, len(unreferencedResources), )
                for i in range(len(unreferencedResources), ):
                    self.__progressBar.setFormat(_("Removing resource: ") + f"{unreferencedResources[i].path}")
                    self.__progressBar.setValue(i, )
                    resourceFile = unreferencedResources[i]
                    self.__resourceManager.removeResource(resourceFile.path, True)
                    os.remove(resourceFile.path, )

    def __checkUnmanagedResources(self, ):
        self.__projectSelector.blockSignals(True)
        self.__editor.blockSignals(True)
        for i in range(self.__projectSelector.count(), ):
            filePath = self.__projectSelector.itemData(i, role=Qt.ItemDataRole.UserRole)
            if filePath and filePath.endswith(".json"):
                self.__editor.setValue(self.__loadValueFromFile(filePath), )
        if self.__filePath:
            self.__editor.setValue(self.__loadValueFromFile(self.__filePath), )
        self.__editor.blockSignals(False)
        self.__projectSelector.blockSignals(False)

        unmanagedFilePaths = self.__resourceManager.listNotManagedFilesUnderRoot()
        if unmanagedFilePaths:
            response = QMessageBox.question(
                self, _("Unmanaged Resources"),
                _("The following files under the assets directory are not managed by the resource manager:") + "\r\n" +
                "\r\n".join(unmanagedFilePaths) + "\r\n" + _("Do you want to remove them?"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if response == QMessageBox.StandardButton.Yes:
                self.__progressBar.setRange(0, len(unmanagedFilePaths), )
                for i in range(len(unmanagedFilePaths), ):
                    self.__progressBar.setFormat(_("Removing file: ") + f"{unmanagedFilePaths[i]}")
                    self.__progressBar.setValue(i, )
                    os.remove(unmanagedFilePaths[i], )

    @Slot()
    def save(self, ):
        if self.__undoStack:
            if self.__filePath:
                self.saveProject()
                self.openProject(self.__filePath)

    def saveProject(self, ):
        if self.__undoStack:
            if self.__filePath:
                self.__progressBar.setRange(0, 0)
                self.__progressBar.setFormat(_("Saving project..."))
                self.__progressBar.setVisible(True)
                self.__progressBar.setFormat(_("Checking resources..."))
                self.__checkUnmanagedResources()
                self.__progressBar.setFormat(_("Checking unreferenced resources..."))
                self.__checkUnreferencedResources()

                # git checkout main
                self.__progressBar.setFormat(_("Uploading to remote repo..."))
                self.__git_process.start("git", ["-C", self.__projectPath, "checkout", "main"], )
                self.__git_process.waitForFinished()
                # git rebase <last save branch>
                self.__git_process.start("git", ["-C", self.__projectPath, "rebase", self.__currState], )
                self.__git_process.waitForFinished()
                # git push origin main
                self.__git_process.start("git", ["-C", self.__projectPath, "push", "origin", "main"], )
                self.__git_process.waitForFinished()

                self.__undoStack.clear()
                self.__currState = "main"
                self.__redoStack.clear()

                QMessageBox.information(
                    self, _("Save Successful"),
                    _("Project saved and changes pushed to remote repository successfully.\r\nYou will be able to see the changes of website after a few minutes.")
                )
                self.__progressBar.setVisible(False)

    @Slot()
    def __onEdited(self, ):
        newValue = self.__editor.getValue()
        if self.__currentValue != newValue:
            self.__currentValue = newValue
            if self.__filePath:
                self.__changeTitle(os.path.basename(self.__filePath) + "*")
                self.__unloadValueToFile(self.__filePath, newValue)
                self.commitChanges()
            else:
                self.__changeTitle(_("Unsaved Project*"))

    def commitChanges(self, ):
        self.__progressBar.setRange(0, 0)
        self.__progressBar.setFormat(_("Committing changes..."))
        self.__progressBar.setVisible(True)
        branchName = f"save_{int(time.time_ns(), )}"
        # git checkout -b save@<now timestamp>
        self.__git_process.start("git", ["-C", self.__projectPath, "checkout", "-b", branchName], )
        self.__git_process.waitForFinished()
        if self.__git_process.exitStatus() == QProcess.ExitStatus.NormalExit and self.__git_process.exitCode() == 0:
            self.__undoStack.append(self.__currState, )
            self.__currState = branchName
            self.__redoStack.clear()
            # git add .
            self.__git_process.start("git", ["-C", self.__projectPath, "add", "."], )
            self.__git_process.waitForFinished()
             # git commit -m "Auto-saving changes at <timestamp>"
            self.__git_process.start("git", ["-C", self.__projectPath, "commit", "-m", f"Auto-saving changes at {branchName}"], )
            self.__git_process.waitForFinished()
        
        self.__progressBar.setVisible(False)

    @Slot()
    def undo(self, ):
        self.__progressBar.setRange(0, 0)
        self.__progressBar.setFormat(_("Undoing changes..."))
        self.__progressBar.setVisible(True)
        if not self.__undoStack:
            QMessageBox.information(self, _("No States"), _("There are no states to undo."))
        else:
            lastState = self.__undoStack.pop()
            self.__redoStack.append(self.__currState, )
            self.__currState = lastState
            # git checkout <lastState>
            self.__git_process.start("git", ["-C", self.__projectPath, "checkout", lastState], )
            self.__git_process.waitForFinished()
            self.__setEditorValueWithOriginalFile()
        
        self.__progressBar.setVisible(False)

    @Slot()
    def redo(self, ):
        self.__progressBar.setRange(0, 0)
        self.__progressBar.setFormat(_("Redoing changes..."))
        self.__progressBar.setVisible(True)
        if not self.__redoStack:
            QMessageBox.information(self, _("No States"), _("There are no states to redo."))
        else:
            nextState = self.__redoStack.pop()
            self.__undoStack.append(self.__currState, )
            self.__currState = nextState
            # git checkout <nextState>
            self.__git_process.start("git", ["-C", self.__projectPath, "checkout", nextState], )
            self.__git_process.waitForFinished()
            self.__setEditorValueWithOriginalFile()

        self.__progressBar.setVisible(False)

    def __setEditorValueWithOriginalFile(self, ):
        if self.__filePath:
            self.__resourceManager.clearResources(False, )
            self.__currentValue = self.__loadValueFromFile(self.__filePath)
            self.__editor.setValue(self.__currentValue, )
