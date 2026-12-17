# n8n-mcp-companion

**Idiomas / Languages:** [Español](README.md) · [English](README.en.md) · [中文（简体）](README.zh-CN.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [हिन्दी](README.hi.md)

[czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp)（MIT）と並んで、エクスポートされた n8n ワークフロー JSON を安全に扱うためのオフラインで依存関係のない companion。n8n インスタンスに接続することは決してなく、認証情報も決して必要としません。

著者：Lucas Mateo Tabares Franco。ライセンス：MIT（`LICENSE` を参照）。

## なぜか

AI アシスタント（または人間）がワークフローのエクスポートを読む前に、本番に触れずに通常3つのことが欲しくなります：

1. **インベントリ** — エクスポートにどのノードタイプ、認証情報の*タイプ*、トリガー、タグがあるか、秘密の値なしで数えたもの。さらに Code ノード、crypto-in-Code ノード、式を持つノード、不正なワークフローの数（上流 issues #762/#1037/#401、2026-12-12 採用）。
2. **検証** — 何かがどこかにインポートされる前に報告される構造的問題（ノードタイプの欠落、ノード名/id の重複、不明なノードを指す接続、不正な JSON 形状）。
3. **認証情報の墨消し** — 秘密らしく見える値を `[REDACTED]` に置き換えたワークフローのコピー。issue、PR 説明、チャットに安全に貼り付けられます。

## 使用法

```bash
python3 -m n8n_mcp_companion inventory examples/synthetic-workflow.json
python3 -m n8n_mcp_companion validate  examples/synthetic-workflow.json
python3 -m n8n_mcp_companion redact    examples/synthetic-workflow.json -o /tmp/redacted.json
# run from src/ on PYTHONPATH, or: PYTHONPATH=src python3 -m n8n_mcp_companion ...
```

終了コード：`0` 正常、`1` 検証問題が見つかった、`2` 読めない入力。

## 安全モデル

- 入力はローカルファイルのみです。ネットワークなし、n8n API なし、環境の秘密なし。
- 墨消しはキーに基づきます（`api_key`、`token`、`password`、`secret`、`authorization`、`private_key`、…）に加えて値パターン（`Bearer …`、`sk-…`、秘密らしく見えるキーに割り当てられた長い hex/base64）。n8n エクスポート内の認証情報*参照*（`credentials` の下の `{"id": …, "name": …}`）はタイプと名前を保持し、インベントリが有用なままになります。秘密の値だけが削除されます。
- 墨消しは安全網であり、保証ではありません：共有する前に出力を確認してください。疑わしい場合は、エクスポートを共有しないでください。

## テスト

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

すべての fixtures は合成です。このリポジトリのどこでも実際のワークフローや認証情報は使用されません。

## 構造

```text
src/n8n_mcp_companion/   inventory, validation and redaction (stdlib only)
examples/                synthetic workflow export for trying it out
tests/                   unittest suite, synthetic fixtures only
```

## 状態

実際の使用と並んで維持されるアクティブな companion。設計上オフラインのままです：ワークフローがエクスポートされた JSON から確認できない場合、認証情報やライブインスタンスに頼るのではなく、制限として報告されます。

## クレジットとライセンス

MIT。著者：**Lucas Mateo Tabares Franco**。起源のクレジット：[czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp)（MIT）、この companion が寄り添うプロジェクト。そこからコードはコピーされません。

---

*締めくくり（2026-12-13 レビュー）：アクティブで本家が維持しています。使用法：使用法に従ってください。エクスポートされた JSON をオフラインで処理し、共有前に認証情報を墨消しします。この README にはキー、トークン、プライベートデータはありません。秘密はリポジトリの外、安全な保管庫にあります。著者：Lucas Mateo Tabares Franco。*

<!-- donaciones-lucas-mateo -->
## このプロジェクトを支援する

このプロジェクトはそのライセンスの下で無料かつオープンソースであり、今後もそうあり続けます。役に立つと感じ、Lucas Mateo Tabares Franco の仕事を支援したい場合は、任意で寄付できます。寄付は使用の要件ではなく、機能やサポートを購入するものでもなく、ライセンスを変更するものでもありません。

- **Binance Pay ID（Binance UID）:** `73300140`

<details>
<summary>暗号資産による寄付</summary>

- **USDT（BEP20 / BNB Smart Chain ネットワーク）:** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC（Bitcoin ネットワーク）:** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX（Tron / TRC20 ネットワーク；最低入金 >0.99 TRX）:** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

各資産に示されたネットワークのみを使用してください。別のネットワークで送ると資金を失う可能性があります。
</details>
