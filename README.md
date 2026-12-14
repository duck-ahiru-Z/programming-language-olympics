# プログラミング言語運動会

異なるプログラミング言語・処理系を、同じ仕様・入力・実験環境で比較するためのベンチマーク基盤です。公平性と再現性を優先し、GitHub Actionsの実行時間を性能ランキングには使いません。

## 現在の状態

- 実装済み: C/GCC、C++/GCC、CPython、Node.js、Java/OpenJDK、Go
- 競技: 起動、整数反復、GCD合計、エラトステネスの篩
- 大学VMでの正式計測: **未実施**
- 公開ランキング: なし。実測データがない段階で順位は掲載しません。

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

51種目・15処理系の拡張版（検証中）を追加しました。予備実験の後に `bash run.sh championship-check`、候補版の全測定は `bash run.sh championship`。詳しくは [本大会候補の説明](docs/championship.md)。正式ランキングには未使用です。


## 本大会候補

51種目・15処理系（10言語）の候補を追加しています。現時点では目標の60言語・100処理系に未達で、独立した全種目オラクルも未完成です。未検証の処理系や性能順位を実測済みとして扱いません。詳細は [本大会ドキュメント](docs/championship.md) を参照してください。
