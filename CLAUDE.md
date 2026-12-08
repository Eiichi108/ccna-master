# CCNA Master（公開版）

CCNA 200-301 の学習サイト。GitHub Pages で公開している：https://eiichi108.github.io/ccna-master/
静的サイト（index.html が data.json と audio/*.mp3 を読み込むだけ）。data.json は `src/` から作る。

## 大事なルール
- 問題・教科書・授業台本は**すべてオリジナル**。既存の問題集（特に市販・有料サイトの問題）の文面・図・数値をまねしたものは入れない。
- 作業者の個人用サイト（別の問題集の問題を含む版）は claude.ai のアーティファクトとして別管理。このリポジトリには入れない。
- 文章は初心者向けのやさしい日本語。略語は初出で正式名を添える。ただし**本番レベル（lv 2）の問題文**は、本番に近い言い回しにしてよい（解説・覚え方はやさしいまま）。基準は `src/questions/INSTRUCTIONS.md`。
- **push するとすぐ公開される**。commit と push はセットで行う（ユーザーの OK をもらったら、commit してそのまま push まで）。
- **data.json は直接編集しない**。`src/` を直して `python tools/build.py` で作り直す。

## 改善案の置き場
- `notes/` … 改善案・指示書・調べた結果を置く場所（.gitignore で公開しない）。`1_新しい指示/`（これから）→ `2_対応中/` → `3_済み/` の順に移し、一覧は `notes/README.md`。改善を頼まれたら、まず `1_新しい指示/` を確認する

## ファイル構成
- `src/` … 編集するのはここ
  - `lessons/lNN.json` … 第NN回の教科書 `pages`（`t` 見出し、`svg` 図、`b` 本文、`p` ポイント、`ex` 出力の例（文字列のリスト。本文の下に端末風に出す。行の「←」から右は読み方の印として色が変わる。出力の読み方を説明するときは言葉だけにせず例を付ける）、`steps` 図の①②に合わせた手順（1つ1文の箇条書き）、`more` 「くわしく」にたたむ補足（`ex` もここに入る）、`bf: 1` 本文を箇条書きより先に出す。本文は150字くらいまで（DESIGN.md 6章）、`quiz` 小テスト。小テストが「上の出力で」のように別のページの図を使うときは `quiz.ref`＝何ページ前か（build がそのページの code を、なければ svg を写す。svg には答えの書き込みが多いので注意）か、`quiz.code` に答えを書かない図を直接書く）と授業 `cls`（`lines`: `sp` 先生/生徒、`t` 字幕、`y` 読み上げ用の読み、`w:1` 確認の問題で止まる行（1回に何か所あってもよい。止まる場面のページは `quiz`）、`sc` 場面。`seg` 各行の [開始秒, 長さ]、`a` 音声）。セリフは1行＝1つのオブジェクト
  - `questions/lNN.json` … 第NN回の問題。形式と作り方のルールは `src/questions/INSTRUCTIONS.md`。**問題IDの番号（P13-01 の 13）は旧50回のときのもので、今の回とは一致しない**（進捗がIDで保存されているので変えない）。どの回かはファイルで決まる。旧→新の対応は `map_from_old.json`
  - `lessons/DESIGN.md` … 授業（全81回）の設計書。新しい回を作るときの決まり（形・長さ・生徒の行30%以上など）
  - `base/` … `glossary`（用語集 G）、`figures`（図解レッスン L）、`commands`（コマンド練習 C）、`labs`（設定演習 B）、`guides`（図・出力の読み方ガイド RG）、`classes`（各回一覧 CP）、`domains`（分野 D）
- `data.json` … build で作る出力（1行に圧縮）。レコードの種類は `r` で区別し、Q（問題）・O（出題順）・QP（問題→[回, ページ]）と、CP・L の `q`（問題IDの一覧）は問題から自動で作られる（src/base 側の `q` は使われない）
- `index.html` … アプリ本体（HTML/CSS/JS を1ファイルに）。進捗は localStorage（キー `ccna_master_pub1`）に保存
  - 設定の「名前で進み具合を保存」：入れた名前（`ccna_master_name`）で Firebase の Firestore（プロジェクト `ccna-master-sync`、東京）の `users/{名前}/data/progress2`・`sessions` に保存する（REST で読み書き、中身は JSON 文字列 `j`）。名前を知っている人は読み書きできる（家族・友人向けの割り切り）。claude.ai で開いたときは今まで通り claude のユーザーIDで保存
- `firebase/` … Firestore のルール（`firestore.rules`）。直したら `firebase` フォルダーで `npx firebase-tools deploy --only firestore:rules`（作業者の Google アカウントでログイン済みのとき）
- `audio/lNN.mp3` … 第NN回の授業音声（1回1本）。字幕との対応は `cls.seg`
- `tools/` … `build.py`（src→data.json、最後に check も実行）、`check.py`、`srcio.py`（src の読み書き・整形の共通部品）、`rd.py`（読み `y` の変換表 `auto()`）、`audio/voicevox_build.py`（授業音声づくり）

## よくある作業
- **問題を直す・追加する**：`src/questions/lNN.json` を編集 → `python tools/build.py`
- **教科書を直す**：`src/lessons/lNN.json` の `pages` を編集（図は SVG の文字列）→ `python tools/build.py`
- **授業で扱っていない内容を問題に出すとき**は、`tools/extra_pages.py` の `EXTRA` にその回の「もっとくわしく」のページを書き、`QPAGE` で問題の参照ページをそこに向ける（build が教科書の最後に足す。授業の pages は変えないので音声・字幕はずれない）。構成図は `tools/qfigs.py`
- 教科書の図（svg）にコマンド例を描いたときは、同じページの `code` に同じコマンドを文字で書く（アプリが「図のコマンドを文字で見る・コピー」として出す。pages の数と並びは変えない）
- 4択・5択の選択肢は、アプリが表示のたびに並べかえる（一問一答・模擬試験とも）。src の並び順や正解の位置は画面に出ない
- **字幕（t）には読み仮名を書かない**。「/24」「Gi0/1」「::」「192.168.1.1」のように表記で書き、読みは `y`（`tools/rd.py` の `auto()` が作る）に任せる。IPアドレスは「の」でつないで読む（192の168の1の1）
- **授業のセリフを直す**：`src/lessons/lNN.json` の `cls.lines` を編集（読みが特殊なら `y` も。`tools/rd.py` の `auto()` で作れる）→ 音声を作り直す：
  `python tools/audio/voicevox_build.py NN`（VOICEVOX を起動しておく。ffmpeg と numpy が必要。seg の保存と build まで自動）
  セリフの行数を変えたのに音声を作り直さないと、check で「seg と lines の数が違う」になる
- **用語集などを直す**：`src/base/*.json` を編集 → `python tools/build.py`
- src を Python で書き換えるときは `srcio.save()` を使うと、今の整形のまま保存できる
- 動作確認：`python -m http.server` → http://localhost:8000/

## 注意
- Windows の PowerShell でファイルを表示すると日本語が文字化けすることがある。Read ツールか、`python -X utf8` を使う。
- 音声は VOICEVOX（四国めたん／ずんだもん、各ノーマル）。サイトにクレジット表記を残すこと。
