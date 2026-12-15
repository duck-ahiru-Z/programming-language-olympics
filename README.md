# プログラミング言語運動会

異なるプログラミング言語・処理系を、同じ仕様・入力・実験環境で比較するためのベンチマーク基盤です。公平性と再現性を優先し、GitHub Actionsの実行時間を性能ランキングには使いません。

## 現在の状態

- 本大会候補: 51競技、60言語・96処理系（Bash、V、LiveScript、Fennel、Modula-2を追加）
- 正式計測: **未実施**
- 公開ランキング: なし。CIの動作確認を性能順位として掲載しません。
- 60言語・100処理系の目標には未到達

## 大学VMで始める

WSL2 Ubuntuを起動し、Hドライブの場所を大学の案内どおり確認してください。リポジトリはLinux側のホームに置き、結果だけをHドライブに保存します。

```bash
git clone https://github.com/duck-ahiru-Z/programming-language-olympics.git ~/language-olympics
cd ~/language-olympics
bash scripts/setup.sh
free -h && nproc && df -h . /mnt/h
```

`setup.sh` は読み取り専用の環境確認です。大学の規則を確認し、パッケージ導入が許可される場合に限り、sudoが利用できることを確かめて次を実行します。管理者権限は自動取得しません。

```bash
OLYMPICS_ALLOW_APT_INSTALL=YES bash scripts/setup.sh --install
```

スモーク実行は全言語・全競技の最小入力を確認します。

```bash
mkdir -p /mnt/h/language-olympics-results
python3 runner.py --smoke --rounds 1 --out /mnt/h/language-olympics-results/smoke-01
```

パイロットは全入力サイズを各5回測ります。正式ランキングの確定ではありません。

```bash
python3 runner.py --rounds 5 --out /mnt/h/language-olympics-results/pilot-01
```

中断したセッションは、同じチェックアウト・設定・結果フォルダで `--resume` を付けて再開できます。ソース、処理系バージョン、実験設定が一致しない場合は再開を拒否します。別の実験には新しい出力フォルダを使ってください。

## 測定の読み方

各試行は新しいプロセスで実行し、CPUコアを1つに固定して実行順をseedでシャッフルします。wall timeはプロセス起動から終了まで。GNU timeのRSSはプロセス単位の高水位であり、子プロセスツリー全体やWSL全体のメモリではありません。実行環境の負荷、WSLの設定、CPU周波数などを含めて解釈してください。処理系をまたぐ単純な総合順位は作りません。

`summary.csv` の `rank_eligible` は試行条件を満たした候補を示す機械判定であり、結果の妥当性を自動認定するものではありません。正式公開前に測定条件・ログ・コードを人が確認します。

## プライバシー

測定プロセスにはPATHなど必要最小限の環境だけを渡します。ホスト名、ユーザー名、ホームパス、boot IDはマニフェストに記録しません。標準出力・標準エラー本文は保存せず、バイト数とハッシュのみ記録します。測定結果はローカルに残り、自動公開・自動pushしません。公開前にファイル内容を確認してください。

## 開発

`python3 -m unittest discover -s tests -v` でテストします。GitHub ActionsはテストとCLI確認のみを実行し、ベンチマークランキングには利用しません。言語・競技の追加方法は [docs/adding.md](docs/adding.md)、測定規則は [docs/rules.md](docs/rules.md) を参照してください。

## ライセンス

ライセンスは未設定です。再利用条件を決めるまで、第三者による再配布・改変の許諾を明示していません。

## 本大会候補

全51種目の候補実装があります。処理系と動作検証の数は [集計コマンド](docs/championship.md#現在の規模) で確認してください。DSLからRust/Nim/D/Kotlin/C#/Fortran/Scala/AWK/OCaml/Pascal/Tcl/R/Common Lisp/Scheme/Clojure/Swift/Dart/Julia/Zig/Groovy/Haxe/Haskell/F#/Erlang/Elixir/Ada/Racketを生成し、CIで全登録サイズを照合します。まだ独立した全種目オラクル、大学VMでの検証、60言語・100処理系への拡張が残っています。正式ランキングには使用していません。

LiveScript 1.6、Fennel 1.5.3、GNU Modula-2 13、Deno 2.2.7、QuickJS NG 0.8.0 を検証対象に追加しました。Fennel は `fennel` と `lua5.4`、LiveScript は `lsc` と `node`、QuickJS は `qjs` を PATH に用意してください。V は 0.4.12、Deno は 2.2.7 を CI で使用します。ツールの導入は大学の利用規則を確認してから行ってください。

C/PCC、C/chibicc、Go/GCC Go、Go/TinyGo を追加しました。chibicc は CI でコミット `90d1f7f199cc55b13c7fdb5839d1409806633fdb`、TinyGo は 0.35.0 と Go 1.23.6 を使用します。大学VMでは対応するツールを許可された方法で PATH に用意してください。chibicc のバージョン表示はヘルプ出力を記録します。

JavaScriptCore、SpiderMonkey、mruby を追加しました。mruby は大きな配列の実装上限に対応するため、32768要素を超える配列を4096要素単位で確保します。この違いは測定結果の解釈時に考慮してください。
