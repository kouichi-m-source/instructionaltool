"""`.shiji` ファイルを、ダブルクリックでこのアプリ(exe)で開けるようにする(Windows専用)。

書き込むのは、ユーザー単位のレジストリ(HKEY_CURRENT_USER\\Software\\Classes)のうち、
`.shiji` と `instructionaltool.shiji` に関する項目だけです。管理者権限は要りません。
ほかの拡張子や、システム全体の設定には触れません。
"""
import os
import shutil
import sys

PROGID = "instructionaltool.shiji"
EXT = ".shiji"
CLASSES = r"Software\Classes"
APP_KEY = r"Software\instructionaltool"
ICON_NAME = "shiji.ico"


class _Reg:
    """winreg の薄い包み。テストでは、これを差し替える。"""

    def __init__(self):
        import winreg

        self.w = winreg
        self.root = winreg.HKEY_CURRENT_USER

    def get(self, path, name=""):
        try:
            with self.w.OpenKey(self.root, path) as k:
                return self.w.QueryValueEx(k, name)[0]
        except OSError:
            return None

    def set(self, path, value, name="", dword=False):
        with self.w.CreateKeyEx(self.root, path, 0, self.w.KEY_WRITE) as k:
            self.w.SetValueEx(k, name, 0, self.w.REG_DWORD if dword else self.w.REG_SZ, value)

    def subkeys(self, path):
        try:
            with self.w.OpenKey(self.root, path) as k:
                out, i = [], 0
                while True:
                    try:
                        out.append(self.w.EnumKey(k, i))
                        i += 1
                    except OSError:
                        return out
        except OSError:
            return []

    def delete(self, path):
        self.w.DeleteKey(self.root, path)


def supported():
    """Windowsのexe(PyInstallerで固めたもの)のときだけ使える。"""
    return sys.platform == "win32" and bool(getattr(sys, "frozen", False))


def _paths(exe=None):
    exe = exe or sys.executable
    base = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
    icon = os.path.join(base, "instructionaltool", ICON_NAME)
    return exe, icon, '"%s" "%%1"' % exe


def _delete_tree(reg, path):
    for sub in reg.subkeys(path):
        _delete_tree(reg, path + "\\" + sub)
    try:
        reg.delete(path)
    except OSError:
        pass


def _notify():
    try:
        import ctypes

        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)  # SHCNE_ASSOCCHANGED
    except Exception:
        pass


def status(reg=None, exe=None):
    """'ok'(設定済み・今のexeを指している) / 'stale'(設定済みだが、別の場所のexeを指している) / 'none'(未設定)"""
    reg = reg or _Reg()
    _, _, command = _paths(exe)
    if reg.get(CLASSES + "\\" + EXT) != PROGID:
        return "none"
    cur = reg.get(CLASSES + "\\" + PROGID + r"\shell\open\command")
    if cur is None:
        return "none"
    return "ok" if cur == command else "stale"


def asked(reg=None):
    reg = reg or _Reg()
    return bool(reg.get(APP_KEY, "AssocAsked"))


def mark_asked(reg=None):
    reg = reg or _Reg()
    reg.set(APP_KEY, 1, "AssocAsked", dword=True)


def register(reg=None, exe=None, icon_src=None):
    reg = reg or _Reg()
    exe, icon, command = _paths(exe)
    try:  # アイコンは、exeを動かしても消えないよう、ユーザーのフォルダへ書き出す
        src = icon_src
        if src and os.path.isfile(src):
            os.makedirs(os.path.dirname(icon), exist_ok=True)
            shutil.copyfile(src, icon)
    except OSError:
        pass
    reg.set(CLASSES + "\\" + EXT, PROGID)
    reg.set(CLASSES + "\\" + PROGID, "指示注釈ファイル")
    reg.set(CLASSES + "\\" + PROGID + r"\DefaultIcon", icon + ",0")
    reg.set(CLASSES + "\\" + PROGID + r"\shell\open\command", command)
    _notify()


def unregister(reg=None):
    reg = reg or _Reg()
    if reg.get(CLASSES + "\\" + EXT) == PROGID:  # 自分の登録だけを消す
        _delete_tree(reg, CLASSES + "\\" + EXT)
    _delete_tree(reg, CLASSES + "\\" + PROGID)
    _notify()
