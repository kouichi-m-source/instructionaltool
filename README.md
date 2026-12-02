# 指示注釈ツール (instructionaltool)

画像・PDF・スクリーンショットの上に、番号付きの矩形・矢印・点・線を置き、番号ごとに文章で指示を書いて、Claudeなどに渡すためのツールです。

- **ブラウザ版**: `instructionaltool.html` をブラウザで開くだけ(HTML1ファイル、インストール不要、オフライン可)
- **アプリ版(Windows)**: [Releases](../../releases) の `instructionaltool.exe` をダブルクリックするだけ(インストール不要、アイコン付き)

## 使い方

1. 画像・PDF・スクリーンショットを用意する
   - Ctrl+V で貼り付け / ドロップ / 「ファイルを選ぶ」
   - 画面を右クリック →「クリップボードから貼り付け」
   - 複数枚OK。PDFは取り込むページを選択
2. ツールバーから 矩形 / 矢印 / 点 / 線 を選んで配置(番号は置いた順の通し番号。画像をまたいでも続きます)
3. 右側の番号ごとの欄に指示を入力
4. 出力
   - **HTMLで保存**: 画像・図形・指示を埋め込んだHTML。「保存したHTMLを開く」で読み込んで再編集できます(ブラウザで直接開くと閲覧モード)
   - **Claude用ZIP**: 注釈入りPNG + `instructions.md`
   - **PNG** / **指示文コピー**

### 操作

- 図をクリックで選択。端点・折れ点のドラッグで点だけ移動、それ以外のドラッグで図ごと移動
- 線・矢印の上で右クリック → 点を追加 / 点を削除 / 図を削除
- 矩形の上で右クリック → 同一番号矩形を追加(複数の矩形を1つの指示の対象にできる)
- 「濃さ」スライダーで半透明の度合いを調整
- Ctrl+Z / Ctrl+Y で元に戻す・やり直す、V R A P L キーでツール切り替え

## アプリ版(exe)について

- 画面の表示に Microsoft Edge WebView2 ランタイムを使います。Windows 11 には標準で入っています。Windows 10 で起動できないときは、[Microsoftの配布ページ](https://developer.microsoft.com/microsoft-edge/webview2/)から Evergreen 版を入れてください。
- 署名のないexeなので、初回起動時に Windows の SmartScreen が警告を出すことがあります。「詳細情報」→「実行」で起動できます。
- 保存はWindowsの保存ダイアログで行います(保存先は自分で選んだ場所だけです)。

### exeのビルドとリリース

`.github/workflows/release.yml` が、リリースを公開したときにexeをビルドして、そのリリースへ添付します。

1. GitHubの Releases で、タグ(例: `V1.0.0`)を付けて新しいリリースを作成して公開する
2. Actions が `instructionaltool.exe` をビルドして、リリースに添付する(数分かかります)
3. ビルドの確認だけしたいときは、Actionsタブ → `Build exe and attach to release` → Run workflow(artifactとして保存されます)

ローカルでビルドする場合(Windows):

```
pip install -r requirements.txt
pyinstaller --noconfirm --clean --onefile --windowed --name instructionaltool --icon icon.ico --add-data "instructionaltool.html;." --collect-all webview app.py
```

## 注意

- 「HTMLで保存」で出力したファイルには、貼り付けた画像が丸ごと埋め込まれます。業務資料などを含むファイルを、公開リポジトリやWebに置かないでください。
- PDF読み込みには [pdf.js](https://github.com/mozilla/pdf.js) (Apache License 2.0, v3.11.174) を同梱しています。ライセンスは `THIRD_PARTY_LICENSE_pdfjs.txt` を参照してください。悪意あるPDF対策として `isEvalSupported: false` を指定しています。
- アイコンの元データは `icon.svg` です。
