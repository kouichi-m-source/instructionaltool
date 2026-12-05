# 指示注釈ツール (instructionaltool)

画像・PDF・スクリーンショットの上に、番号付きの矩形・矢印・点・線を置き、番号ごとに文章で指示を書いて、Claudeなどに渡すためのWindowsアプリです。

## はじめかた

1. [Releases](../../releases) から最新の `instructionaltool.exe` をダウンロードする
2. ダブルクリックで起動する(インストール不要)

- 初回起動時、署名のないexeのため Windows の SmartScreen が警告を出すことがあります。「詳細情報」→「実行」で起動できます。
- 画面の表示に Microsoft Edge WebView2 ランタイムを使います。Windows 11 には標準で入っています。Windows 10 で起動できないときは、[Microsoftの配布ページ](https://developer.microsoft.com/microsoft-edge/webview2/)から Evergreen 版を入れてください。
- 使い方は、画面右上の「使い方」ボタンから、図つきで読めます(別ウィンドウで開きます)。

## 使い方

1. 画像・PDF・スクリーンショットを用意する
   - Ctrl+V で貼り付け / 画面へドロップ / 「ファイルを選ぶ」
   - 画面を右クリック →「クリップボードから貼り付け」
   - 複数枚OK。PDFは取り込むページを選択
2. ツールバーから 矩形 / 矢印 / 点 / 線 を選んで配置する(番号は置いた順の通し番号。画像をまたいでも続きます)
3. 右側の番号ごとの欄に指示を入力する
4. 保存・出力する
   - **保存(.shiji)**: 画像・図形・指示を1つのファイルに保存します。あとで開き直して再編集できます
   - **Claude用zipで出力**: 注釈入りPNG + `instructions.md` をまとめたzipです。Claudeに渡すときはこれです
   - 右の「＞」→ **pngで画像のみ出力**(全ページを `01_◯◯.png` … の別ファイルで保存。フォルダを1回選びます) / **mdで説明文のみ出力**(`instructions.md` を保存)。zipを開けないAIには、PNGとmdを別々に添付してください
   - **リセット**(右端): 画像と指示内容を消して最初の状態に戻します(確認あり。先に保存してください)

### 保存ファイル(.shiji)を開く

- 「保存したファイルを開く」から選ぶか、`.shiji` を画面へドロップする
- `.shiji` をダブルクリックして開く: 初回だけ、ファイルを右クリック →「プログラムから開く」→ instructionaltool.exe →「常にこのアプリを使う」を選びます
- 以前のバージョンで保存したHTMLは開けません

### 操作

- 図をクリックで選択。端点・折れ点のドラッグで点だけ移動、それ以外のドラッグで図ごと移動
- クリックだけでも、標準サイズの図を置けます
- 図の上で右クリック → **同一番号の図を追加**(矩形・矢印・線・点とも。同じ番号の複数の図を、1つの指示の対象にできます) / この図だけ削除 / 図を削除
- 線・矢印の上で右クリック → 点を追加 / 点を削除
- 矩形は上の丸いハンドルをドラッグして回転(Shiftで15度刻み)。回転角は `instructions.md` にも記録されます
- 「濃さ」スライダーで半透明の度合いを調整
- Ctrl+Z / Ctrl+Y で元に戻す・やり直す、V R A P L キーでツール切り替え

## 注意

- 保存ファイル(.shiji)には、貼り付けた画像が丸ごと入ります。業務資料などを含むファイルを、公開リポジトリやWebに置かないでください。
- 保存・出力は、Windowsの保存ダイアログ(またはフォルダ選択)で、自分で選んだ場所にだけ書き込みます。
- 読み込める `.shiji` は400MBまでです。内容は検証してから開くため、形式の違うファイルは拒否されます。
- PDF読み込みには [pdf.js](https://github.com/mozilla/pdf.js) (Apache License 2.0, v3.11.174) を同梱しています。ライセンスは `THIRD_PARTY_LICENSE_pdfjs.txt` を参照してください。悪意あるPDF対策として `isEvalSupported: false` を指定しています。
- アイコンの元データは `icon.png`(1024px)です。`icon.ico` はそこから作っています。

## 開発者向け

### ブラウザで動かす

`instructionaltool.html` をブラウザで開くと、exeと同じ画面が動きます(動作確認用)。ブラウザ版では、保存やPNG出力はブラウザのダウンロードになります。

### exeのビルドとリリース

`.github/workflows/release.yml` が、リリースを公開したときにexeをビルドして、そのリリースへ添付します。

1. GitHubの Releases で、タグ(例: `V1.0.1`)を付けて新しいリリースを作成して公開する
2. Actions が `instructionaltool.exe` をビルドして、リリースに添付する(数分かかります)
3. ビルドの確認だけしたいときは、Actionsタブ → `Build exe and attach to release` → Run workflow(artifactとして保存されます)

ローカルでビルドする場合(Windows):

```
pip install -r requirements.txt
pyinstaller --noconfirm --clean --onefile --windowed --name instructionaltool --icon icon.ico --add-data "instructionaltool.html;." --collect-all webview app.py
```

### ファイル構成

- `instructionaltool.html`: アプリ本体(HTML1ファイル)
- `app.py`: exe用の起動部分(pywebview)。保存・フォルダ選択・使い方ウィンドウ・`.shiji` のダブルクリック起動だけを画面側へ公開しています
- `icon.ico` / `icon.png`: アイコン
