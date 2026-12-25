"""関連付けの登録・解除を、レジストリの代わりの辞書で確かめる。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import assoc  # noqa: E402

EXT_KEY = assoc.CLASSES + "\\" + assoc.EXT


class FakeReg:
    def __init__(self):
        self.data = {}

    def get(self, path, name=""):
        return self.data.get(path, {}).get(name)

    def set(self, path, value, name="", dword=False):
        self.data.setdefault(path, {})[name] = value

    def subkeys(self, path):
        head = path + "\\"
        return sorted({k[len(head):].split("\\")[0] for k in self.data if k.startswith(head)})

    def delete(self, path):
        if self.data.pop(path, None) is None:
            raise OSError(path)  # 本物のレジストリと同じ例外にする


def test_register_status_unregister():
    reg = FakeReg()
    assert assoc.status(reg, "a.exe") == "none"
    assoc.register(reg, "a.exe")
    assert assoc.status(reg, "a.exe") == "ok"
    assert assoc.status(reg, "moved.exe") == "stale"
    assoc.unregister(reg)
    assert assoc.status(reg, "a.exe") == "none"


def test_unregister_keeps_other_apps_extension():
    reg = FakeReg()
    reg.set(EXT_KEY, "other.app")
    assoc.unregister(reg)
    assert reg.get(EXT_KEY) == "other.app"


def test_asked_flag():
    reg = FakeReg()
    assert not assoc.asked(reg)
    assoc.mark_asked(reg)
    assert assoc.asked(reg)
