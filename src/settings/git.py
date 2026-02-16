from typing import  Optional, Tuple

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