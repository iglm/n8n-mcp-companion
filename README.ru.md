# n8n-mcp-companion

**Idiomas / Languages:** [Español](README.md) · [English](README.en.md) · [中文（简体）](README.zh-CN.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [हिन्दी](README.hi.md)

Офлайн-companion без зависимостей для безопасной работы с экспортированным JSON workflow n8n рядом с [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT). Он никогда не подключается к экземпляру n8n и никогда не нуждается в учётных данных.

Автор: Lucas Mateo Tabares Franco. Лицензия: MIT (см. `LICENSE`).

## Зачем

Прежде чем ИИ-ассистент (или человек) прочитает экспорт workflow, обычно нужны три вещи, не трогая продакшн:

1. **Инвентаризация** — какие типы узлов, *типы* учётных данных, триггеры и теги есть в экспорте, подсчитанные, без секретных значений; плюс подсчёты узлов Code, узлов crypto-in-Code, узлов с выражениями и некорректных workflow (upstream issues #762/#1037/#401, принято 2026-12-12).
2. **Валидация** — структурные проблемы (отсутствующий тип узла, дублирующиеся имена/id узлов, соединения, указывающие на неизвестные узлы, некорректная форма JSON), сообщаемые до того, как что-либо будет импортировано куда-либо.
3. **Редактирование учётных данных** — копия workflow, где похожие на секреты значения заменены на `[REDACTED]`, безопасная для вставки в issue, описание PR или чат.

## Использование

```bash
python3 -m n8n_mcp_companion inventory examples/synthetic-workflow.json
python3 -m n8n_mcp_companion validate  examples/synthetic-workflow.json
python3 -m n8n_mcp_companion redact    examples/synthetic-workflow.json -o /tmp/redacted.json
# run from src/ on PYTHONPATH, or: PYTHONPATH=src python3 -m n8n_mcp_companion ...
```

Коды выхода: `0` ok, `1` найдены проблемы валидации, `2` нечитаемый ввод.

## Модель безопасности

- Ввод — только локальный файл. Без сети, без API n8n, без секретов окружения.
- Редактирование основано на ключах (`api_key`, `token`, `password`, `secret`, `authorization`, `private_key`, …) плюс паттерны значений (`Bearer …`, `sk-…`, длинный hex/base64, присвоенный похожему на секрет ключу). *Ссылки* на учётные данные в экспортах n8n (`{"id": …, "name": …}` под `credentials`) сохраняют свой тип и имя, чтобы инвентаризация оставалась полезной; удаляются только секретные значения.
- Редактирование — это страховочная сеть, а не гарантия: проверяйте вывод перед тем, как делиться. При сомнении не делитесь экспортом.

## Тесты

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Все fixtures синтетические; ни один реальный workflow или учётные данные не используются нигде в этом репозитории.

## Структура

```text
src/n8n_mcp_companion/   inventory, validation and redaction (stdlib only)
examples/                synthetic workflow export for trying it out
tests/                   unittest suite, synthetic fixtures only
```

## Состояние

Активный companion, поддерживаемый рядом с реальным использованием. Он остаётся офлайн по дизайну: если workflow нельзя проверить по его экспортированному JSON, это сообщается как ограничение вместо обращения к учётным данным или живому экземпляру.

## Кредит и лицензия

MIT. Автор: **Lucas Mateo Tabares Franco**. Кредит происхождения: [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT), проект, рядом с которым находится этот companion; код из него не копируется.

---

*Закрытие (обзор 2026-12-13): активен и поддерживается домом. Использование: следовать Использованию; работает офлайн с экспортированным JSON и редактирует учётные данные перед тем, как делиться. Без ключей, токенов или частных данных в этом README; секреты живут вне репозитория, в безопасном хранилище. Автор: Lucas Mateo Tabares Franco.*

<!-- donaciones-lucas-mateo -->
## Поддержать этот проект

Этот проект бесплатен и имеет открытый исходный код по своей лицензии и останется таким. Если он полезен вам и вы хотите поддержать работу Lucas Mateo Tabares Franco, вы можете сделать добровольное пожертвование. Пожертвование не требуется для использования, не покупает функции или поддержку и не меняет лицензию.

- **Binance Pay ID (UID Binance):** `73300140`

<details>
<summary>Пожертвование криптовалютой</summary>

- **USDT (сеть BEP20 / BNB Smart Chain):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (сеть Bitcoin):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (сеть Tron / TRC20; минимальный депозит >0,99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

Используйте только сеть, указанную для каждого актива; отправка по другой сети может привести к потере средств.
</details>
