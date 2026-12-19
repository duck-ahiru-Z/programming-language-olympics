# 大学VMでの環境と分割実験

## 処理系の選択導入

`scripts/detect-runtimes.py` は登録コマンドの存在を確認します。存在確認だけでは実装の正しさは判定できません。 `--probe` は登録済みバージョンコマンドも実行します。

```bash
python3 scripts/detect-runtimes.py
python3 scripts/detect-runtimes.py --probe --json
```

`scripts/toolchains.py` は信頼できるローカルZIPとSHA-256固定のmanifestから、選択した処理系だけをユーザー領域へ導入します。sudo、APT、ネットワーク取得は行いません。配布元の署名・ハッシュとライセンスは事前に確認してください。第三者の配布物を再配布できるとは限りません。

既に許可されたLinux用の再配置可能な環境がある場合、管理者が認めた場所で次のように束ねます。実行ファイルと補助実行ファイルをすべて指定してください。シンボリックリンクは未対応です。

```bash
python3 scripts/toolchains.py pack /path/to/toolchain /path/to/new-bundle \
  --package example --version 1.0 --license LICENSE-ID --source UPSTREAM-URL \
  --executable bin/example
```

生成されたmanifestは配布元の検証後に信頼できる場所へ保管します。複数パッケージのmanifestは各 `packages` を統合し、ZIPの相対パスとハッシュを確認してください。ハッシュは改変検出用で、作成者の認証は行いません。

```bash
bash scripts/vm-setup.sh /mnt/h/olympics-bundles/manifest.json example
python3 scripts/toolchains.py status --manifest /mnt/h/olympics-bundles/manifest.json
python3 scripts/toolchains.py backup --manifest /mnt/h/olympics-bundles/manifest.json /mnt/h/olympics-bundles-backup
```

statusが表示するPATH設定を確認して適用します。復元はバックアップのmanifestを指定してinstallします。完了済みパッケージは検証して再利用し、中断したパッケージは最初から展開します。強制終了後に残った .stage-* は処理が停止したことを確認してから整理してください。初期manifestやバイナリは同梱していません。

## 固定レシピからの選択導入

Linux x86_64用Denoの固定レシピを用意しています。大学のネットワーク利用規則を確認してから取得してください。ダウンロードは指定時のみ行い、SHA-256を検証します。管理者権限は使用しません。

```bash
python3 scripts/fetch-toolchain.py install javascript-deno
python3 scripts/fetch-toolchain.py install javascript-deno --offline
```

表示されたPATH設定を確認して適用してください。既定のキャッシュは ~/.cache/olympics/toolchains、導入先は ~/.local/share/olympics/toolchains です。Hドライブに保存する場合は --cache と --root を指定できます。レシピのSHA-256は GitHub 配布ZIPについて JuliaBinaryWrappers/Deno_jll.jl の公開メタデータで照合した値です。配布元とライセンスは src/toolchain-recipes.json を参照してください。取得後も処理系の全競技検証は別途必要です。

## 分割と再開

```bash
python3 scripts/plan-experiment.py create --output plan.json --environment-id lab-a \
  --languages python-cpython --events integer gcd --sizes integer=10000,100000 \
  --per-shard 5 --rounds 5 --max-runtime 43200
python3 scripts/plan-experiment.py run --plan plan.json --results /mnt/h/olympics-results/run-01 --shard 0
```

`--all` はシャードを順番に実行します。同じ出力先で再実行すると完了済み試行を再利用します。設定やソース、環境が変わると再開を拒否します。環境IDには個人名を含めないでください。実行前に最悪時間を表示します。過去の同一環境・ソース・処理系バージョンの実測セッションを `--estimate-from DIR` で指定すると、成功試行の中央値を利用します。未測定ケースはタイムアウト値で見積もり、ビルド時間は別枠です。見積もりは保証ではなく、実行時間上限は別途適用します。

```bash
python3 scripts/checkpoint.py snapshot /mnt/h/olympics-results/run-01/shard-000 /mnt/h/olympics-snapshot-01
python3 scripts/checkpoint.py restore /mnt/h/olympics-snapshot-01 /mnt/h/olympics-results/restored-01
python3 scripts/report-results.py /mnt/h/olympics-results/restored-01 --out /mnt/h/olympics-report-01
```

コピー先は新規ディレクトリに限ります。snapshotは各ファイルをハッシュ検証します。実行中のコピーは全試行の同一時刻スナップショットを保証しません。停止後の取得を推奨します。ハッシュは署名ではありません。

## メモリと公平性

`--memory-mib` は測定プロセスごとの仮想アドレス空間上限です。JITは実メモリが少なくても失敗することがあります。ビルドには適用しません。大学が委譲した書き込み可能なcgroup v2がある場合のみ、`--cgroup-root` と任意の `--cgroup-memory-mib` を指定できます。memory.peakとOOM回数を記録し、測定子孫の合計メモリを制限できます。cgroupの値はRSSと定義が異なります。利用者側での権限変更は行いません。実際の委譲環境での検証が必要です。

HTML/CSV/JSONは単一セッションの実測から生成します。ランキングは記録時と現在の独立レビュー、ソースハッシュ、環境ID、成功回数などを確認した場合のみ表示します。初期ポリシーでは承認されません。CIの性能値は使用しません。

## 分割結果の集計

同じ計画で実行したシャードを指定します。元の計画がない場合や全シャードが揃わない場合、横断ランキングは表示しません。環境・ソース・設定の不一致や処理系の重複は拒否します。実行日時が異なることによる負荷変動は別途確認してください。

```bash
python3 scripts/report-shards.py /mnt/h/olympics-results/run-01/shard-* \
  --plan plan.json --out /mnt/h/olympics-report-shards-01
```

個別のランキング承認条件は引き続き適用されます。処理系ごとの成功率とビルド時間は runtimes.csv / runtimes.json に出力します。
