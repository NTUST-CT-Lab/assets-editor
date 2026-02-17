from typing import  (Optional, Tuple, Any, TypeVar, )

from PySide6.QtCore import (QProcess, )


T = TypeVar("T")

def get_git_config(key: str, dirPath: Optional[str], default: T = None) -> T | str:
    process = QProcess()
    process.setProgram("git")
    args = ["config", key]
    if dirPath:
        args.insert(1, f"--file={dirPath}/.git/config")
    else:
        args.insert(1, "--global")
    process.setArguments(args)
    process.start()
    process.waitForFinished()
    output = process.readAllStandardOutput().data()
    if isinstance(output, bytes | bytearray):
        output = output.decode("utf-8")
    else:
        output = str(output)
    if output.strip():
        return output.strip()
    return default

def set_git_config(key: str, value: Any, dirPath: Optional[str]=None):
    process = QProcess()
    process.setProgram("git")
    args = ["config", key, str(value)]
    if dirPath:
        args.insert(1, f"--file={dirPath}/.git/config")
    else:
        args.insert(1, "--global")
    process.setArguments(args)
    process.start()
    process.waitForFinished()

def parseGitProgress(line: str, oldTitle: str = "", oldNow: int = 0, oldTotal: int = 0) -> Tuple[str, int, int]:
    now = oldNow or 0
    total = oldTotal or 0
    title = oldTitle.strip() or "..."
    if '%' in line:
        title = line.removeprefix('remote: ').split(': ')[0]
        try:
            progress = line.split('% (')[1].split(')')[0]
            (n, t) = progress.split('/')
            now = int(n)
            total = int(t)
        except Exception:
            pass
    
    return title, now, total