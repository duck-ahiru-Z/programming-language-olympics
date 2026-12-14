# 本大会候補 v0.2

予備実験とは別の51種目・15処理系（10言語）を登録。各種目3サイズ（起動のみ1）・10反復、予備1回、最大24,915試行。1プログラムずつ実行。全処理系の検証前の候補版であり正式結果ではない。

## 実行
- bash scripts/setup-championship.sh
- 大学の許可がある場合のみ OLYMPICS_ALLOW_APT_INSTALL=YES bash scripts/setup-championship.sh --install
- bash run.sh championship-check
- bash run.sh championship

Bunは自動導入しない。未導入処理系はmissing_toolとして記録する。Hドライブの保存容量を事前確認。長時間実行は大学の規則内で行う。中断時は同じ出力先・条件で python3 championship.py --rounds 10 --resume --out PATH を使用する。別VMセッションの試行は正式比較で混ぜない。

## 制約
共通の手続き的アルゴリズムを各言語へ展開した実装。ネイティブ配列表現は言語間で異なる。入力生成・起動・チェックサムも計測に含む。Python実装を参照値とするため独立した全種目の正解監査が必要。未検証のランキングを出さないよう本大会候補のrank_eligibleは無効化した。処理系50以上、独立参照値、全コードの実行確認、パッケージ固定、メモリ上限、大学VM検証は未完了。

src/championship_algorithms.json はアルゴリズム仕様、src/championship.json は種目と処理系の登録。51種目には整数・探索・ソート・配列・グラフ・DP等が含まれる。bitsetは算術によるビット表現、adler32は結果を縮約したチェックサムである。実ファイルI/O・浮動小数点・並列・JIT定常性能は別部門として追加する。
