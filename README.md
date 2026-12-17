# n8n-mcp-companion

**Idiomas / Languages:** [Español](README.md) · [English](README.en.md) · [中文（简体）](README.zh-CN.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [हिन्दी](README.hi.md)

Companion sin conexión y sin dependencias para trabajar de forma segura con JSON de flujos n8n exportados junto a [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT). Nunca se conecta a una instancia de n8n y nunca necesita credenciales.

Autor: Lucas Mateo Tabares Franco. Licencia: MIT (ver `LICENSE`).

## Por qué

Antes de que un asistente de IA (o un humano) lea una exportación de flujo, normalmente quieres tres cosas sin tocar producción:

1. **Inventario** — qué tipos de nodo, *tipos* de credencial, disparadores y etiquetas hay en la exportación, contados, sin valores secretos; además conteos de nodos Code, nodos crypto-in-Code, nodos con expresiones y flujos malformados (issues upstream #762/#1037/#401, adoptado 2026-12-12).
2. **Validación** — problemas estructurales (tipo de nodo faltante, nombres/ids de nodo duplicados, conexiones que apuntan a nodos desconocidos, forma JSON malformada) reportados antes de importar nada en ningún sitio.
3. **Redacción de credenciales** — una copia del flujo con valores que parecen secretos reemplazados por `[REDACTED]`, segura para pegar en un issue, una descripción de PR o un chat.

## Uso

```bash
python3 -m n8n_mcp_companion inventory examples/synthetic-workflow.json
python3 -m n8n_mcp_companion validate  examples/synthetic-workflow.json
python3 -m n8n_mcp_companion redact    examples/synthetic-workflow.json -o /tmp/redacted.json
# run from src/ on PYTHONPATH, or: PYTHONPATH=src python3 -m n8n_mcp_companion ...
```

Códigos de salida: `0` ok, `1` problemas de validación encontrados, `2` entrada ilegible.

## Modelo de seguridad

- La entrada es solo un archivo local. Sin red, sin API de n8n, sin secretos de entorno.
- La redacción es por clave (`api_key`, `token`, `password`, `secret`, `authorization`, `private_key`, …) más patrones de valor (`Bearer …`, `sk-…`, hex/base64 largo asignado a una clave que parece secreta). Las *referencias* de credencial en exportaciones n8n (`{"id": …, "name": …}` bajo `credentials`) conservan su tipo y nombre para que el inventario siga siendo útil; solo se eliminan los valores secretos.
- La redacción es una red de seguridad, no una garantía: revisa la salida antes de compartir. Ante la duda, no compartas la exportación.

## Pruebas

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Todos los fixtures son sintéticos; ningún flujo ni credencial real se usa en ninguna parte de este repositorio.

## Estructura

```text
src/n8n_mcp_companion/   inventory, validation and redaction (stdlib only)
examples/                synthetic workflow export for trying it out
tests/                   unittest suite, synthetic fixtures only
```

## Estado

Companion activo, mantenido junto al uso real. Permanece sin conexión por diseño: si un flujo no puede verificarse desde su JSON exportado, eso se reporta como límite en lugar de recurrir a credenciales o a una instancia en vivo.

## Crédito y licencia

MIT. Autor: **Lucas Mateo Tabares Franco**. Crédito de origen: [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT), el proyecto junto al que se sienta este companion; no se copia código de él.

---

*Cierre (revisión 2026-12-13): activo y en mantenimiento por la casa. Uso: seguir Uso; trabaja sin red sobre JSON exportado y redacta credenciales antes de compartir. Sin claves, tokens ni datos privados en este README; los secretos viven fuera del repositorio, en el almacén seguro. Autor: Lucas Mateo Tabares Franco.*

<!-- donaciones-lucas-mateo -->
## Apoya este proyecto

Este proyecto es gratuito y de código abierto bajo su licencia, y seguirá siéndolo. Si te resulta útil y quieres apoyar el trabajo de Lucas Mateo Tabares Franco, puedes hacer una donación voluntaria. Donar no es requisito para usarlo, no compra funciones ni soporte, y no cambia la licencia.

- **Binance Pay ID (UID de Binance):** `73300140`

<details>
<summary>Donación con criptomonedas</summary>

- **USDT (red BEP20 / BNB Smart Chain):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (red Bitcoin):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (red Tron / TRC20; depósito mínimo >0,99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

Usa únicamente la red indicada para cada activo; enviar por otra red puede causar la pérdida de los fondos.
</details>
