"""指示注釈ツール (instructionaltool) - HTMLを内蔵したWindows用アプリ版。

instructionaltool.html を、Windows標準のWebView2で表示するだけの薄い包みです。
画面(JavaScript)からは、保存(save_file / save_files)、使い方を別ウィンドウで開く(open_help)、
起動時に渡された .shiji の読み込み(get_startup_file)、.shiji の関連付けの確認・設定・解除
(assoc_*)だけを呼べます。保存先は、保存ダイアログでユーザーが選んだ場所に限ります。
"""
import base64
import os
import sys

import webview

import assoc

APP_TITLE = "指示注釈ツール"
HTML_NAME = "instructionaltool.html"
MAX_SHIJI_BYTES = 400 * 1024 * 1024

# 使い方ウィンドウの先頭に付ける。画面側から渡されるHTMLでも、外部と通信できないようにする。
HELP_HEAD = (
    '<!DOCTYPE html><meta charset="utf-8">'
    '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
    "script-src 'unsafe-inline' 'unsafe-eval'; style-src 'unsafe-inline'; img-src data:; "
    "connect-src 'none'; base-uri 'none'; form-action 'none'\">"
)

FILE_TYPES = {
    ".html": "HTMLファイル (*.html)",
    ".zip": "ZIPファイル (*.zip)",
    ".png": "PNG画像 (*.png)",
    ".md": "Markdownファイル (*.md)",
    ".shiji": "指示注釈ファイル (*.shiji)",
}


def resource_path(name):
    """PyInstallerで固めた実行時でも、ソースから実行したときでも、同梱ファイルを指す。"""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


class Api:
    """画面(JavaScript)から呼ばれる機能。"""

    def __init__(self):
        self._help = None  # 使い方ウィンドウ(アンダースコア始まりは画面から呼べない)

    def open_help(self, html):
        """使い方を、メインとは別のウィンドウで開く。開いていれば前面に出す。"""
        if not isinstance(html, str) or len(html) > 2_000_000:
            return False
        win = self._help
        if win is not None:
            try:
                win.restore()
                win.show()
                win.on_top = True
                win.on_top = False
                return True
            except Exception:
                self._help = None
        win = webview.create_window(
            "使い方 - " + APP_TITLE,
            html=HELP_HEAD + html,
            width=780,
            height=900,
            min_size=(420, 360),
            resizable=True,
        )
        win.events.closed += self._on_help_closed
        self._help = win
        return True

    def _on_help_closed(self):
        self._help = None

    def close_help(self):
        """メインを閉じるときに、使い方ウィンドウも一緒に閉じる。"""
        win, self._help = self._help, None
        if win is not None:
            try:
                win.destroy()
            except Exception:
                pass

    def save_file(self, filename, b64):
        """Windowsの保存ダイアログを開き、選ばれた場所へ保存する。

        戻り値: 保存したパス。キャンセルされたときは None。
        """
        window = webview.windows[0]
        name = os.path.basename(str(filename))
        ext = os.path.splitext(name)[1].lower()
        types = (FILE_TYPES[ext],) if ext in FILE_TYPES else ()
        result = window.create_file_dialog(
            webview.FileDialog.SAVE, save_filename=name, file_types=types
        )
        if not result:
            return None
        path = result if isinstance(result, str) else result[0]
        if ext and not path.lower().endswith(ext):
            path += ext
        data = base64.b64decode(b64)
        with open(path, "wb") as fh:
            fh.write(data)
        return path

    def get_startup_file(self):
        """.shiji をダブルクリック(または exe へドロップ)して起動したとき、そのファイルの中身を返す。

        画面から任意のパスは渡せない。読めるのは、起動時に渡されたファイル1つだけ。
        """
        for arg in sys.argv[1:]:
            if arg.lower().endswith(".shiji") and os.path.isfile(arg):
                if os.path.getsize(arg) > MAX_SHIJI_BYTES:
                    return None
                with open(arg, "r", encoding="utf-8") as fh:
                    return {"name": os.path.basename(arg), "text": fh.read()}
        return None

    def assoc_status(self):
        """.shiji の関連付けの状態。exe以外(ソース実行など)では supported が False。"""
        if not assoc.supported():
            return {"supported": False}
        try:
            return {"supported": True, "state": assoc.status(), "asked": assoc.asked()}
        except Exception:
            return {"supported": False}

    def assoc_set(self):
        """.shiji をダブルクリックでこのexeで開く設定を書き込む(ユーザー単位)。"""
        if not assoc.supported():
            return False
        try:
            assoc.register(icon_src=resource_path(assoc.ICON_NAME))
            assoc.mark_asked()
            return True
        except Exception:
            return False

    def assoc_unset(self):
        """.shiji の関連付けを解除する。"""
        if not assoc.supported():
            return False
        try:
            assoc.unregister()
            assoc.mark_asked()
            return True
        except Exception:
            return False

    def assoc_never_ask(self):
        """起動時の確認を、今後は出さない。"""
        if not assoc.supported():
            return False
        try:
            assoc.mark_asked()
            return True
        except Exception:
            return False

    def save_files(self, files):
        """フォルダ選択ダイアログを1回だけ開き、複数ファイルをまとめて保存する。

        files: [{"name": ファイル名, "b64": base64データ}, ...]
        戻り値: 保存先フォルダ。キャンセルされたときは None。
        既存ファイルは上書きせず、連番を付けて保存する。
        """
        window = webview.windows[0]
        result = window.create_file_dialog(webview.FileDialog.FOLDER)
        if not result:
            return None
        folder = result if isinstance(result, str) else result[0]
        for fl in files:
            name = os.path.basename(str(fl.get("name", ""))) or "file"
            base, ext = os.path.splitext(name)
            path, n = os.path.join(folder, name), 1
            while os.path.exists(path):
                n += 1
                path = os.path.join(folder, f"{base}_{n}{ext}")
            with open(path, "wb") as fh:
                fh.write(base64.b64decode(fl.get("b64", "")))
        return folder


def show_error(message):
    try:
        import ctypes

        ctypes.windll.user32.MessageBoxW(0, message, APP_TITLE, 0x10)
    except Exception:
        print(message, file=sys.stderr)


def refresh_association():
    """設定済みなのに、exeを移動して古い場所を指しているときは、今の場所で登録し直す。"""
    try:
        if assoc.supported() and assoc.status() == "stale":
            assoc.register(icon_src=resource_path(assoc.ICON_NAME))
    except Exception:
        pass


def main():
    refresh_association()
    api = Api()
    window_kwargs = dict(
        title=APP_TITLE,
        url=resource_path(HTML_NAME),
        js_api=api,
        width=1440,
        height=900,
        min_size=(960, 640),
    )
    main_window = webview.create_window(**window_kwargs)
    main_window.events.closed += api.close_help
    try:
        webview.start(gui="edgechromium" if sys.platform == "win32" else None)
    except Exception as exc:  # WebView2が無い場合など
        show_error(
            "画面の表示に必要な「Microsoft Edge WebView2 ランタイム」が見つからない可能性があります。\n"
            "Microsoftの配布ページから「Evergreen」版を入れてから、もう一度起動してください。\n"
            "https://developer.microsoft.com/microsoft-edge/webview2/\n\n"
            "詳細: " + str(exc)
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
