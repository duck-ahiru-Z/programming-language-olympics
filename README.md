# プログラミング言語運動会

共通仕様の競技を、言語・処理系ごとに正解照合し、大学VMで測定するプロジェクトです。

## 参加状況

[参加言語・処理系・競技の自動集計](docs/coverage.md) を参照してください。登録数と CI の正解照合結果は区別します。

```bash
python3 scripts/catalog.py
python3 scripts/update-coverage.py --check
```

開発目標は100言語以上、150処理系以上、可能なら200処理系以上です。51競技と全登録サイズの照合を維持します。特殊な実行モデルは通常部門と分けます。

## 大学VM

WSL2 Ubuntuで大学の利用規則を確認し、Linux側のホームにリポジトリを置いてください。

```bash
git clone https://github.com/duck-ahiru-Z/programming-language-olympics.git ~/language-olympics
cd ~/language-olympics
bash setup.sh
bash scripts/setup-championship.sh
```

必要な処理系を許可された方法で用意し、Hドライブのマウント先を確認してから実行します。

```bash
bash run.sh championship-check
bash run.sh pilot --out /mnt/h/language-olympics-results/pilot-01
```

再開は同じ設定・チェックアウトで `--resume` を付けます。全処理系の同時導入は不要です。詳細は [大学VM向け分割実験・環境管理](docs/vm-experiments.md) と [大会実行手順](docs/championship.md) と [測定監査](docs/validation.md) を参照してください。

## 開発

```bash
python3 -m unittest discover -s tests -v
python3 src/championship_codegen.py --all
python3 scripts/update-coverage.py
```

[言語・競技の追加](docs/adding.md) と [競技規則](docs/rules.md) を参照してください。CIは正解照合に使用し、CIの性能値を大会順位に使用しません。正式ランキングは独立オラクルと環境の承認が必要で、初期状態は公開不可です。

測定結果は自動公開しません。公開前に個人情報を確認してください。リポジトリの再利用ライセンスは未設定です。

大学VMでの停止・再開手順は [実験セッション](docs/lab-sessions.md) を参照してください。
