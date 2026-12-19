# 追加処理系の調査

| 言語 | 処理系 | 配布元 | ライセンス | Linux 検証 |
| --- | --- | --- | --- | --- |
| Pike | Pike 8.0 | https://pike.lysator.liu.se/ | GPL / LGPL / MPL（構成要素により異なる） | Ubuntu パッケージ、全登録サイズを照合 |
| Ring | Ring 1.27 | https://github.com/ring-lang/ring | MIT | タグからユーザー領域にビルド、全登録サイズを照合 |

依存物の再配布時は各配布元のライセンスと付属文書を確認してください。CIは出力照合専用です。

Hare、Dafny、Elm、PureScript、Idris 2、Agda、Lean、Pony、Mercury、Factor は今後の調査候補です。未実装・未検証のため参加数に含めません。
