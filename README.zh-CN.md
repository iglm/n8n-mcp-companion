# n8n-mcp-companion

**Idiomas / Languages:** [Español](README.md) · [English](README.en.md) · [中文（简体）](README.zh-CN.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [हिन्दी](README.hi.md)

离线、无依赖的 companion，用于与 [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp)（MIT）一起安全处理导出的 n8n 工作流 JSON。它从不连接 n8n 实例，也从不需要凭据。

作者：Lucas Mateo Tabares Franco。许可证：MIT（见 `LICENSE`）。

## 为什么

在 AI 助手（或人）读取工作流导出之前，你通常希望在不触碰生产环境的情况下得到三样东西：

1. **清单** — 导出中有哪些节点类型、凭据*类型*、触发器和标签，已计数，无秘密值；此外还有 Code 节点、crypto-in-Code 节点、带表达式节点和格式错误工作流的计数（上游 issues #762/#1037/#401，2026-12-12 采用）。
2. **验证** — 在任何东西导入任何地方之前报告结构问题（缺少节点类型、节点名称/id 重复、连接指向未知节点、JSON 形状格式错误）。
3. **凭据脱敏** — 工作流的副本，其中看似秘密的值替换为 `[REDACTED]`，可以安全粘贴到 issue、PR 描述或聊天中。

## 使用

```bash
python3 -m n8n_mcp_companion inventory examples/synthetic-workflow.json
python3 -m n8n_mcp_companion validate  examples/synthetic-workflow.json
python3 -m n8n_mcp_companion redact    examples/synthetic-workflow.json -o /tmp/redacted.json
# run from src/ on PYTHONPATH, or: PYTHONPATH=src python3 -m n8n_mcp_companion ...
```

退出代码：`0` 正常，`1` 发现验证问题，`2` 输入不可读。

## 安全模型

- 输入只是本地文件。无网络、无 n8n API、无环境秘密。
- 脱敏基于键（`api_key`、`token`、`password`、`secret`、`authorization`、`private_key`、…）加上值模式（`Bearer …`、`sk-…`、分配给看似秘密键的长 hex/base64）。n8n 导出中的凭据*引用*（`credentials` 下的 `{"id": …, "name": …}`）保留其类型和名称，使清单保持有用；仅删除秘密值。
- 脱敏是安全网，不是保证：分享前检查输出。有疑问时，不要分享导出。

## 测试

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

所有 fixtures 都是合成的；本仓库任何地方都不使用真实工作流或凭据。

## 结构

```text
src/n8n_mcp_companion/   inventory, validation and redaction (stdlib only)
examples/                synthetic workflow export for trying it out
tests/                   unittest suite, synthetic fixtures only
```

## 状态

活跃的 companion，与实际使用一起维护。它按设计保持离线：如果工作流无法从其导出的 JSON 检查，则将其报告为限制，而不是求助于凭据或实时实例。

## 致谢和许可证

MIT。作者：**Lucas Mateo Tabares Franco**。来源致谢：[czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp)（MIT），这个 companion 所伴随的项目；不从中复制代码。

---

*结尾（2026-12-13 审查）：活跃并由本家维护。使用：遵循使用；离线处理导出的 JSON 并在分享前脱敏凭据。本 README 中无密钥、令牌或私人数据；秘密位于仓库之外的安全存储中。作者：Lucas Mateo Tabares Franco。*

<!-- donaciones-lucas-mateo -->
## 支持这个项目

本项目在其许可证下免费且开源，并将一直如此。如果你觉得它有用，并想支持 Lucas Mateo Tabares Franco 的工作，可以自愿捐赠。捐赠不是使用它的必要条件，不会购买功能或支持，也不会改变许可证。

- **Binance Pay ID（Binance UID）:** `73300140`

<details>
<summary>加密货币捐赠</summary>

- **USDT（BEP20 / BNB Smart Chain 网络）:** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC（Bitcoin 网络）:** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX（Tron / TRC20 网络；最低存款 >0.99 TRX）:** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

请仅使用每个资产所示的网络；通过其他网络发送可能导致资金损失。
</details>
