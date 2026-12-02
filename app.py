"""指示注釈ツール (instructionaltool) - HTMLを内蔵したWindows用アプリ版。

instructionaltool.html を、Windows標準のWebView2で表示するだけの薄い包みです。
画面(JavaScript)からは save_file だけを呼べます。保存先は、保存ダイアログで
ユーザーが選んだ場所に限ります。
"""
import base64
import os
import sys

import webview

APP_TITLE = "指示注釈ツール"
HTML_NAME = "instructionaltool.html"

FILE_TYPES = {
    ".html": "HTMLファイル (*.html)",
    ".zip": "ZIPファイル (*.zip)",
    ".png": "PNG画像 (*.png)",
    ".md": "Markdownファイル (*.md)",
}


def resource_path(name):
    """PyInstallerで固めた実行時でも、ソースから実行したときでも、同梱ファイルを指す。"""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


class Api:
    """画面(JavaScript)から呼ばれる機能。"""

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


def main():
    window_kwargs = dict(
        title=APP_TITLE,
        url=resource_path(HTML_NAME),
        js_api=Api(),
        width=1440,
        height=900,
        min_size=(960, 640),
    )
    webview.create_window(**window_kwargs)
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
