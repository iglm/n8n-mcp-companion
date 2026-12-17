# n8n-mcp-companion

**Idiomas / Languages:** [Español](README.md) · [English](README.en.md) · [中文（简体）](README.zh-CN.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [हिन्दी](README.hi.md)

Companion offline e sem dependências para trabalhar com segurança com JSON de fluxos n8n exportados junto a [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT). Nunca se conecta a uma instância n8n e nunca precisa de credenciais.

Autor: Lucas Mateo Tabares Franco. Licença: MIT (ver `LICENSE`).

## Por quê

Antes que um assistente de IA (ou um humano) leia uma exportação de fluxo, normalmente você quer três coisas sem tocar na produção:

1. **Inventário** — quais tipos de nó, *tipos* de credencial, gatilhos e tags estão na exportação, contados, sem valores secretos; além de contagens de nós Code, nós crypto-in-Code, nós com expressões e fluxos malformados (issues upstream #762/#1037/#401, adotado em 2026-12-12).
2. **Validação** — problemas estruturais (tipo de nó faltante, nomes/ids de nó duplicados, conexões apontando para nós desconhecidos, forma JSON malformada) relatados antes que qualquer coisa seja importada em qualquer lugar.
3. **Redação de credenciais** — uma cópia do fluxo com valores que parecem secretos substituídos por `[REDACTED]`, segura para colar em um issue, uma descrição de PR ou um chat.

## Uso

```bash
python3 -m n8n_mcp_companion inventory examples/synthetic-workflow.json
python3 -m n8n_mcp_companion validate  examples/synthetic-workflow.json
python3 -m n8n_mcp_companion redact    examples/synthetic-workflow.json -o /tmp/redacted.json
# run from src/ on PYTHONPATH, or: PYTHONPATH=src python3 -m n8n_mcp_companion ...
```

Códigos de saída: `0` ok, `1` problemas de validação encontrados, `2` entrada ilegível.

## Modelo de segurança

- A entrada é apenas um arquivo local. Sem rede, sem API n8n, sem segredos de ambiente.
- A redação é por chave (`api_key`, `token`, `password`, `secret`, `authorization`, `private_key`, …) mais padrões de valor (`Bearer …`, `sk-…`, hex/base64 longo atribuído a uma chave que parece secreta). As *referências* de credencial em exportações n8n (`{"id": …, "name": …}` sob `credentials`) mantêm seu tipo e nome para que o inventário continue útil; apenas valores secretos são removidos.
- A redação é uma rede de segurança, não uma garantia: revise a saída antes de compartilhar. Em caso de dúvida, não compartilhe a exportação.

## Testes

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Todos os fixtures são sintéticos; nenhum fluxo ou credencial real é usado em nenhuma parte deste repositório.

## Estrutura

```text
src/n8n_mcp_companion/   inventory, validation and redaction (stdlib only)
examples/                synthetic workflow export for trying it out
tests/                   unittest suite, synthetic fixtures only
```

## Estado

Companion ativo, mantido junto ao uso real. Permanece offline por design: se um fluxo não pode ser verificado a partir do seu JSON exportado, isso é relatado como limite em vez de recorrer a credenciais ou a uma instância ao vivo.

## Crédito e licença

MIT. Autor: **Lucas Mateo Tabares Franco**. Crédito de origem: [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT), o projeto ao lado do qual este companion se senta; nenhum código é copiado dele.

---

*Fechamento (revisão 2026-12-13): ativo e em manutenção pela casa. Uso: seguir Uso; trabalha sem rede sobre JSON exportado e redige credenciais antes de compartilhar. Sem chaves, tokens nem dados privados neste README; os segredos vivem fora do repositório, no armazenamento seguro. Autor: Lucas Mateo Tabares Franco.*

<!-- donaciones-lucas-mateo -->
## Apoie este projeto

Este projeto é gratuito e de código aberto sob a sua licença, e continuará sendo. Se ele for útil para você e quiser apoiar o trabalho de Lucas Mateo Tabares Franco, pode fazer uma doação voluntária. Doar não é requisito para usá-lo, não compra recursos nem suporte, e não muda a licença.

- **Binance Pay ID (UID da Binance):** `73300140`

<details>
<summary>Doação com criptomoedas</summary>

- **USDT (rede BEP20 / BNB Smart Chain):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (rede Bitcoin):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (rede Tron / TRC20; depósito mínimo >0,99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

Use apenas a rede indicada para cada ativo; enviar por outra rede pode causar a perda dos fundos.
</details>
