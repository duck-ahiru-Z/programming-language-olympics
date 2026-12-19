# 大学VMでの中断・再開

WSL のリポジトリ直下で実行します。H: が大学の案内に従って /mnt/h にマウントされていることを確認してください。結果は H: に直接保存します。

まず測定計画を一度だけ作成します。以下は操作確認用の小規模な例です。正式測定では必要な処理系・競技・サイズを指定してください。省略した選択項目は全登録対象になります。

```bash
python3 scripts/plan-experiment.py create --output /mnt/h/olympics-plan.json --environment-id university-vm --languages python-cpython --events integer gcd --sizes integer=10000 --per-shard 1 --rounds 5
bash scripts/lab-session.sh start /mnt/h/olympics-session-01 /mnt/h/olympics-plan.json
```

別の端末から停止を要求できます。実行中のビルドまたは試行が終了した後に停止します。停止完了を確認してからログアウトしてください。

```bash
bash scripts/lab-session.sh stop /mnt/h/olympics-session-01
bash scripts/lab-session.sh status /mnt/h/olympics-session-01
```

次回は同じチェックアウトと環境で再開します。

```bash
bash scripts/lab-session.sh resume /mnt/h/olympics-session-01
```

停電や強制終了時も保存済みの試行を再利用します。ソース、処理系バージョン、環境などが変わると既存の再開検証が拒否します。その場合は新しいセッションを作成してください。ビルドは再実行されることがあります。停止要求後のプロセス終了前に同じセッションを再開しないでください。結果件数は成功件数を意味しません。各 shard の summary.csv と試行 JSON で失敗を確認してください。
