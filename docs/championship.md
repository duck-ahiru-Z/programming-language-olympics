# 本大会候補 v0.3

## 現在の規模

51種目、60言語・96処理系を登録しています。Scheme、Clojure、Swift、DartはCIで全ケースを照合します。各エントリーのソース対応数と検証状態は次のコマンドで集計できます。

```bash
python3 scripts/catalog.py
```

この一覧はソースファイルと登録内容を数えます。検証数はソースハッシュがCIの検証記録と一致した場合だけ反映されます。GitHub Actionsと `bash run.sh championship-check` は、利用可能な処理系をコンパイルし、全51種目・登録サイズの出力をDSLから生成したPython版とチェックイン済みPython版に照合します。Rust/Nim/D/Kotlin/C#/Fortran/Scala/AWK/OCaml/Pascal/Tcl/R/Common Lisp/Scheme/Clojure/Swift/Dart/Julia/Zig/Groovy/Haxe/Haskell/F#/Erlang/Elixir/Ada/Racketの生成版も比較対象です。これは言語移植の動作確認です。アルゴリズム仕様自体の独立した正解判定ではなく、正式な性能測定でもありません。したがって、CI通過だけで独立正解検証済み・大会ランキング対象とはしません。

## 実行

```bash
bash setup.sh
bash scripts/setup-championship.sh
bash run.sh championship-check
```

環境に無い処理系のインストールは自動実行しません。大学の許可を確認してから、必要なツールだけをユーザー領域または大学指定の方法で追加してください。現行の `--install` はAPT一括導入を試みるため、管理者権限が不要と確認できるまでは使わないでください。

正式計測候補はH:上の保存先を設定してから実行します。

```bash
export OLYMPICS_RESULTS_DIR=/mnt/h/<大学指定の個人領域>/language-olympics-results
bash run.sh championship --rounds 10 --timeout 15 --max-runtime 43200
```

実行前に試行数とタイムアウトを全て消費した場合の上限見積もりを表示します。見積もりが `--max-runtime` を超える規模は開始しません。フル構成の最悪上限は既定の約104時間になるため既定の12時間上限では開始しません。大学の利用時間内に収まる規模へ対象や反復回数を減らしてください。実行中に上限へ達すると、完了済み試行を保存して終了します。H: の出力先と同じ実験条件を指定して `bash run.sh championship --resume --out <以前表示された結果ディレクトリ>` と実行すると途中から再開できます。再開時は計測条件・ソースが一致する必要があります。実行時間上限だけは延長できます。

結果は試行ごとに一時ファイルへ書いてから置換し、マニフェストにはソースハッシュ、ツールバージョン、OS/CPU/メモリ情報を記録します。ホスト名、ユーザー名、個人パス、環境変数全体は保存しません。公開前には生ログを確認してください。GNU timeのRSSはプロセス単位の最大RSSで、WSL全体や子プロセス群のピークメモリではありません。cgroupによるプロセス群制限・計測は未実装です。

## 未完了・制限

- 60言語・100処理系の目標には未到達です。現時点の登録は55言語・82エントリーです。
- 全処理系がCIで利用できるとは限らず、利用不能は未検証として扱います。
- 51種目×全サイズを独立計算する正解オラクルはまだありません。47種目に小さな独立確認ベクターがありますが、全入力領域でコード生成元の共通誤りを排除できるものではありません。
- DSLからPython、Rust、Nim、D、Kotlin、C#、Fortran、Scala、AWK、OCaml、Pascal、Tcl、R、Common Lisp、Scheme、Clojure、Swift、Dart版を生成します。Rust/Dは固定幅32bit整数とsieve用byte配列、Nimはネイティブintとbyte配列を使います。Kotlin/C#ではbyte値も32bit整数配列に格納します。既存のC/C++/Java/Go/JavaScript/Perl/PHP/Ruby/Lua向け生成器と、全言語にまたがる型・整数幅・短絡評価の監査器は未整備です。
- WSL2、H:マウント、低メモリ時の復旧、大学VM利用規則は未検証です。
- 性能ランキングは有効化していません。GitHub Actionsの時間・メモリ値を正式結果に使いません。

Swift と Dart は大学の規則に従い、利用可能なツールチェーンを別途用意してください。APT導入コマンドはこれらを自動導入しません。Dart のCIはSDK 3.7.2を使用します。

Julia 1.11 と Zig 0.13 はCIで使用します。大学VMでは許可されたユーザー領域のツールチェーンを利用してください。

F# のCIには .NET SDK 8、Haskell には GHC を使用します。大学VMへの導入は利用規則を確認してください。

Erlang/Elixir/Ada/Racket のCIでは OTP 27 と Elixir 1.18 を使用します。

Lua 5.1/5.2 は Lua 処理系として別々に登録します。Ada は GNAT、Racket は Racket CS で検証します。

Forth/Gforth、Octave、Crystal を追加し、D の LDC と AWK の BusyBox も個別に照合します。

Raku/MoarVM、PowerShell Core、LLVM Flang 18 をCIで検証します。

Algol 68、Prolog、REXX、COBOL、Icon の生成版を追加しました。CIは4分割して全登録サイズを照合します。

Standard ML / PolyML、Common Lisp / ECL、C# / .NET 8 を追加しました。全登録サイズをCIで照合します。

ABCL、Zig cc、Zig c++ も全登録サイズで個別照合済みです。

BASIC / Yabasic、Objective-C / Clang、Scheme / MIT Scheme、Visual Basic .NET、Objective-C / GCCの全登録サイズをCIで照合します。

PostScript / Ghostscript、Emacs Lisp、CoffeeScript、TypeScript、Chicken Scheme、JRuby を追加しました。生成元と全登録サイズの検証をCIに含めます。

LiveScript 1.6、Fennel 1.5.3、GNU Modula-2 13、Deno 2.2.7、QuickJS NG 0.8.0 を検証対象に追加しました。Fennel は `fennel` と `lua5.4`、LiveScript は `lsc` と `node`、QuickJS は `qjs` を PATH に用意してください。V は 0.4.12、Deno は 2.2.7 を CI で使用します。ツールの導入は大学の利用規則を確認してから行ってください。

C/PCC、C/chibicc、Go/GCC Go、Go/TinyGo を追加しました。chibicc は CI でコミット `90d1f7f199cc55b13c7fdb5839d1409806633fdb`、TinyGo は 0.35.0 と Go 1.23.6 を使用します。大学VMでは対応するツールを許可された方法で PATH に用意してください。chibicc のバージョン表示はヘルプ出力を記録します。

JavaScriptCore、SpiderMonkey、mruby を追加しました。mruby は大きな配列の実装上限に対応するため、32768要素を超える配列を4096要素単位で確保します。この違いは測定結果の解釈時に考慮してください。
