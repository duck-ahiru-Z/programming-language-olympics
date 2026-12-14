# 拡張ロードマップ（未実装の候補を含む）

## 参加候補

初版実装済: C/GCC, C++/GCC, Python/CPython, JavaScript/Node.js, Java/OpenJDK, Go。

追加候補（処理系別枠を含む。インストール可能性、バージョン、容量は未検証）:

- 第2波: Rust, Ruby, PHP, Perl, Lua, Bash, AWK, Fortran, Pascal, C/Clang, C++/Clang, Python/PyPy, LuaJIT
- 第3波: Zig, Nim, D, Ada, Kotlin, Scala, Groovy, Clojure, C#, F#, Visual Basic .NET, Haskell, OCaml, Erlang, Elixir, R, Julia, GNU Octave
- 第4波: Swift, Dart, COBOL, Crystal, Prolog, Common Lisp, Scheme, Racket, Standard ML, Tcl, Raku, Odin, V, JavaScript/Bun, JavaScript/Deno, Java/GraalVM, Smalltalk

50以上の言語・処理系エントリを目指す。言語数と処理系数は別々に集計する。全SDKを同時に保持することは必須とせず、Hドライブの容量とVMの利用規則に応じて導入グループを分ける。同一大会として比較する場合は同一VMセッションで全対象を測るか、別大会として公開する。

## 競技候補50（* は初版実装）

| 部門 | 種目 |
|---|---|
| 基礎 | 整数演算*, 浮動小数点, 剰余, ビット演算, 条件分岐 |
| 数学 | 素数探索*, フィボナッチ, 最大公約数*, 円周率, 階乗 |
| 探索 | 線形, 二分, BFS, DFS, ダイクストラ |
| ソート | バブル, クイック, マージ, ヒープ, 標準ライブラリ |
| データ構造 | 配列, 連結リスト, ハッシュ表, スタック, キュー |
| 文字列 | 連結, 検索, 正規表現, 置換, Unicode |
| 数値計算 | 行列積, 転置, 数値積分, FFT, モンテカルロ |
| データ処理 | JSON, CSV, 集計, ファイル読み込み, 書き込み |
| 応用 | SHA-256, 圧縮, 展開, 画像処理, 並列計算 |
| 実行環境 | 起動時間*, コンパイル時間, 成果物サイズ, 実行環境容量, 最小Hello World RSS |

種目追加時は、入力の決定性、正解参照、データ型・アルゴリズム、許可ライブラリ、時間・メモリ予算を先に定義する。標準ライブラリ部門は同一アルゴリズム部門とは別。ファイルI/OはローカルLinuxファイルシステムとキャッシュ条件を明記する。

## 将来の公開サイト

種目、サイズ、部門、セッションで絞り込み。速度とメモリの散布図、データサイズ別の変化、全試行のばらつき、失敗の理由、実装コード、バージョン、測定条件を閲覧可能にする。GitHub Pagesを候補とする。正式データがないうちは順位を掲載しない。
