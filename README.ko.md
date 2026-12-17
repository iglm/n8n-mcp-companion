# n8n-mcp-companion

**Idiomas / Languages:** [Español](README.md) · [English](README.en.md) · [中文（简体）](README.zh-CN.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [हिन्दी](README.hi.md)

[czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp)(MIT)와 함께 내보낸 n8n 워크플로 JSON을 안전하게 작업하기 위한 오프라인, 의존성 없는 companion. n8n 인스턴스에 절대 연결하지 않으며 자격 증명이 절대 필요하지 않습니다.

작성자: Lucas Mateo Tabares Franco. 라이선스: MIT (`LICENSE` 참조).

## 왜

AI 어시스턴트(또는 사람)가 워크플로 내보내기를 읽기 전에, 보통 프로덕션을 건드리지 않고 세 가지를 원합니다:

1. **인벤토리** — 내보내기에 어떤 노드 유형, 자격 증명 *유형*, 트리거, 태그가 있는지, 비밀 값 없이 개수; 추가로 Code 노드, crypto-in-Code 노드, 식을 가진 노드, 잘못된 워크플로의 개수(업스트림 issues #762/#1037/#401, 2026-12-12 채택).
2. **검증** — 무엇이든 어디든 가져오기 전에 보고되는 구조적 문제(노드 유형 누락, 노드 이름/id 중복, 알 수 없는 노드를 가리키는 연결, 잘못된 JSON 형태).
3. **자격 증명 삭제** — 비밀처럼 보이는 값을 `[REDACTED]`로 교체한 워크플로 사본, issue, PR 설명 또는 채팅에 안전하게 붙여넣을 수 있습니다.

## 사용법

```bash
python3 -m n8n_mcp_companion inventory examples/synthetic-workflow.json
python3 -m n8n_mcp_companion validate  examples/synthetic-workflow.json
python3 -m n8n_mcp_companion redact    examples/synthetic-workflow.json -o /tmp/redacted.json
# run from src/ on PYTHONPATH, or: PYTHONPATH=src python3 -m n8n_mcp_companion ...
```

종료 코드: `0` 정상, `1` 검증 문제 발견, `2` 읽을 수 없는 입력.

## 보안 모델

- 입력은 로컬 파일뿐입니다. 네트워크 없음, n8n API 없음, 환경 비밀 없음.
- 삭제는 키 기반(`api_key`, `token`, `password`, `secret`, `authorization`, `private_key`, …)에 값 패턴(`Bearer …`, `sk-…`, 비밀처럼 보이는 키에 할당된 긴 hex/base64)을 더합니다. n8n 내보내기의 자격 증명 *참조*(`credentials` 아래 `{"id": …, "name": …}`)는 유형과 이름을 유지해 인벤토리가 유용하게 남습니다; 비밀 값만 제거됩니다.
- 삭제는 안전망이지 보장이 아닙니다: 공유 전에 출력을 검토하세요. 의심스러우면 내보내기를 공유하지 마세요.

## 테스트

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

모든 fixtures는 합성입니다; 이 저장소 어디에서도 실제 워크플로나 자격 증명이 사용되지 않습니다.

## 구조

```text
src/n8n_mcp_companion/   inventory, validation and redaction (stdlib only)
examples/                synthetic workflow export for trying it out
tests/                   unittest suite, synthetic fixtures only
```

## 상태

실제 사용과 함께 유지되는 활성 companion. 설계상 오프라인으로 남습니다: 워크플로를 내보낸 JSON으로 확인할 수 없으면 자격 증명이나 라이브 인스턴스에 의존하는 대신 제한으로 보고됩니다.

## 크레딧과 라이선스

MIT. 작성자: **Lucas Mateo Tabares Franco**. 출처 크레딧: [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp)(MIT), 이 companion이 곁에 있는 프로젝트; 거기서 코드를 복사하지 않습니다.

---

*마무리(2026-12-13 검토): 활성 상태이며 집에서 유지합니다. 사용법: 사용법을 따르세요; 내보낸 JSON을 오프라인으로 작업하고 공유 전에 자격 증명을 삭제합니다. 이 README에는 키, 토큰, 개인 데이터가 없습니다; 비밀은 저장소 밖 안전한 저장소에 있습니다. 작성자: Lucas Mateo Tabares Franco.*

<!-- donaciones-lucas-mateo -->
## 이 프로젝트 후원하기

이 프로젝트는 라이선스에 따라 무료 오픈 소스이며 앞으로도 그럴 것입니다. 유용하다고 느끼고 Lucas Mateo Tabares Franco의 작업을 후원하고 싶다면 자발적으로 기부할 수 있습니다. 기부는 사용 요건이 아니며, 기능이나 지원을 구매하지 않고, 라이선스를 변경하지 않습니다.

- **Binance Pay ID (Binance UID):** `73300140`

<details>
<summary>암호화폐 기부</summary>

- **USDT (BEP20 / BNB Smart Chain 네트워크):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (Bitcoin 네트워크):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (Tron / TRC20 네트워크; 최소 입금 >0.99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

각 자산에 표시된 네트워크만 사용하세요. 다른 네트워크로 보내면 자금을 잃을 수 있습니다.
</details>
