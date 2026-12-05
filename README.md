# 指示注釈ツール (instructionaltool)

画像・PDF・スクリーンショットの上に、番号付きの矩形・矢印・点・線を置き、番号ごとに文章で指示を書いて、Claudeなどに渡すためのツールです。

- **ブラウザ版**: `instructionaltool.html` をブラウザで開くだけ(動作確認・開発用。普段使いはexe版を想定)
- **アプリ版(Windows)**: [Releases](../../releases) の `instructionaltool.exe` をダブルクリックするだけ(インストール不要、アイコン付き)

## 使い方

1. 画像・PDF・スクリーンショットを用意する
   - Ctrl+V で貼り付け / ドロップ / 「ファイルを選ぶ」
   - 画面を右クリック →「クリップボードから貼り付け」
   - 複数枚OK。PDFは取り込むページを選択
2. ツールバーから 矩形 / 矢印 / 点 / 線 を選んで配置(番号は置いた順の通し番号。画像をまたいでも続きます)
3. 右側の番号ごとの欄に指示を入力
4. 出力
   - **保存(.shiji)**: 画像・図形・指示を1つのファイルに保存します。「保存したファイルを開く」か、画面へのドロップで再編集できます。exe版は、.shiji をダブルクリックして開けます(初回だけ、右クリック →「プログラムから開く」→ instructionaltool.exe →「常にこのアプリを使う」)。以前のHTML保存ファイルは開けません
   - **Claude用zipで出力**: 注釈入りPNG + `instructions.md`
   - 右の「＞」→ **pngで画像のみ出力**(全ページを `01_◯◯.png`… の別ファイルで保存。exe版はフォルダを1回選択) / **mdで説明文のみ出力**(`instructions.md`を保存)。zipを開けないAIには、PNGとmdを別々に添付してください
   - **リセット**(右端): 画像と指示内容を消して最初の状態に戻します(確認あり。先に保存してください)

### 操作

- 図をクリックで選択。端点・折れ点のドラッグで点だけ移動、それ以外のドラッグで図ごと移動
- 線・矢印の上で右クリック → 点を追加 / 点を削除 / 図を削除
- 図の上で右クリック → 同一番号の図を追加(矩形・矢印・線・点とも。同じ番号の複数の図を1つの指示の対象にできる) / この図だけ削除
- 矩形は上の丸いハンドルをドラッグして回転(Shiftで15度刻み)。回転角はinstructions.mdにも記録されます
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

- 「保存(.shiji)」で出力したファイルには、貼り付けた画像が丸ごと埋め込まれます。業務資料などを含むファイルを、公開リポジトリやWebに置かないでください。
- PDF読み込みには [pdf.js](https://github.com/mozilla/pdf.js) (Apache License 2.0, v3.11.174) を同梱しています。ライセンスは `THIRD_PARTY_LICENSE_pdfjs.txt` を参照してください。悪意あるPDF対策として `isEvalSupported: false` を指定しています。
- アイコンの元データは `icon.png`(1024px)です。`icon.ico` はそこから作っています。
