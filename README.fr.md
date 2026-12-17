# n8n-mcp-companion

**Idiomas / Languages:** [Español](README.md) · [English](README.en.md) · [中文（简体）](README.zh-CN.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [हिन्दी](README.hi.md)

Companion hors ligne et sans dépendances pour travailler en sécurité avec le JSON de workflows n8n exportés aux côtés de [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT). Il ne se connecte jamais à une instance n8n et n'a jamais besoin d'identifiants.

Auteur : Lucas Mateo Tabares Franco. Licence : MIT (voir `LICENSE`).

## Pourquoi

Avant qu'un assistant IA (ou un humain) lise un export de workflow, on veut généralement trois choses sans toucher à la production :

1. **Inventaire** — quels types de nœuds, *types* d'identifiants, déclencheurs et tags sont dans l'export, comptés, sans valeurs secrètes ; plus les comptes des nœuds Code, nœuds crypto-in-Code, nœuds portant des expressions et workflows malformés (issues upstream #762/#1037/#401, adopté le 2026-12-12).
2. **Validation** — problèmes structurels (type de nœud manquant, noms/ids de nœud dupliqués, connexions pointant vers des nœuds inconnus, forme JSON malformée) signalés avant que quoi que ce soit soit importé où que ce soit.
3. **Rédaction des identifiants** — une copie du workflow avec les valeurs d'apparence secrète remplacées par `[REDACTED]`, sûre à coller dans un issue, une description de PR ou un chat.

## Utilisation

```bash
python3 -m n8n_mcp_companion inventory examples/synthetic-workflow.json
python3 -m n8n_mcp_companion validate  examples/synthetic-workflow.json
python3 -m n8n_mcp_companion redact    examples/synthetic-workflow.json -o /tmp/redacted.json
# run from src/ on PYTHONPATH, or: PYTHONPATH=src python3 -m n8n_mcp_companion ...
```

Codes de sortie : `0` ok, `1` problèmes de validation trouvés, `2` entrée illisible.

## Modèle de sécurité

- L'entrée est uniquement un fichier local. Pas de réseau, pas d'API n8n, pas de secrets d'environnement.
- La rédaction est par clé (`api_key`, `token`, `password`, `secret`, `authorization`, `private_key`, …) plus des motifs de valeur (`Bearer …`, `sk-…`, long hex/base64 assigné à une clé d'apparence secrète). Les *références* d'identifiants dans les exports n8n (`{"id": …, "name": …}` sous `credentials`) conservent leur type et leur nom pour que l'inventaire reste utile ; seules les valeurs secrètes sont supprimées.
- La rédaction est un filet de sécurité, pas une garantie : examinez la sortie avant de partager. En cas de doute, ne partagez pas l'export.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Tous les fixtures sont synthétiques ; aucun workflow ni identifiant réel n'est utilisé nulle part dans ce dépôt.

## Structure

```text
src/n8n_mcp_companion/   inventory, validation and redaction (stdlib only)
examples/                synthetic workflow export for trying it out
tests/                   unittest suite, synthetic fixtures only
```

## État

Companion actif, maintenu au fil de l'usage réel. Il reste hors ligne par conception : si un workflow ne peut pas être vérifié à partir de son JSON exporté, c'est signalé comme une limite au lieu de recourir à des identifiants ou à une instance en direct.

## Crédit et licence

MIT. Auteur : **Lucas Mateo Tabares Franco**. Crédit d'origine : [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT), le projet aux côtés duquel ce companion se tient ; aucun code n'en est copié.

---

*Clôture (révision 2026-12-13) : actif et maintenu par la maison. Utilisation : suivre Utilisation ; travaille hors ligne sur le JSON exporté et rédige les identifiants avant de partager. Aucune clé, token ni donnée privée dans ce README ; les secrets vivent hors du dépôt, dans le magasin sécurisé. Auteur : Lucas Mateo Tabares Franco.*

<!-- donaciones-lucas-mateo -->
## Soutenir ce projet

Ce projet est gratuit et open source sous sa licence, et il le restera. Si vous le trouvez utile et souhaitez soutenir le travail de Lucas Mateo Tabares Franco, vous pouvez faire un don volontaire. Le don n'est pas requis pour l'utiliser, n'achète ni fonctionnalités ni support, et ne change pas la licence.

- **Binance Pay ID (UID Binance):** `73300140`

<details>
<summary>Don en cryptomonnaies</summary>

- **USDT (réseau BEP20 / BNB Smart Chain):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (réseau Bitcoin):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (réseau Tron / TRC20 ; dépôt minimum >0,99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

Utilisez uniquement le réseau indiqué pour chaque actif ; un envoi sur un autre réseau peut entraîner la perte des fonds.
</details>
