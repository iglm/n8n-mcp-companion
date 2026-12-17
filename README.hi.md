# n8n-mcp-companion

**Idiomas / Languages:** [Español](README.md) · [English](README.en.md) · [中文（简体）](README.zh-CN.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [हिन्दी](README.hi.md)

[czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT) के साथ निर्यात किए गए n8n वर्कफ़्लो JSON के साथ सुरक्षित रूप से काम करने के लिए ऑफ़लाइन, निर्भरता-मुक्त companion। यह कभी n8n इंस्टेंस से नहीं जुड़ता और कभी क्रेडेंशियल की ज़रूरत नहीं पड़ती।

लेखक: Lucas Mateo Tabares Franco। लाइसेंस: MIT (`LICENSE` देखें)।

## क्यों

AI सहायक (या मनुष्य) के वर्कफ़्लो निर्यात पढ़ने से पहले, आप आमतौर पर प्रोडक्शन को छुए बिना तीन चीज़ें चाहते हैं:

1. **इन्वेंटरी** — निर्यात में कौन से नोड प्रकार, क्रेडेंशियल *प्रकार*, ट्रिगर और टैग हैं, गिने हुए, बिना गुप्त मानों के; साथ ही Code नोड, crypto-in-Code नोड, अभिव्यक्ति वाले नोड और खराब वर्कफ़्लो की गिनती (अपस्ट्रीम issues #762/#1037/#401, 2026-12-12 को अपनाया गया)।
2. **सत्यापन** — संरचनात्मक समस्याएँ (नोड प्रकार गायब, नोड नाम/id दोहरे, अज्ञात नोडों की ओर इशारा करने वाले कनेक्शन, खराब JSON आकार) किसी भी चीज़ को कहीं आयात करने से पहले बताई जाती हैं।
3. **क्रेडेंशियल संपादन** — वर्कफ़्लो की एक प्रति जिसमें गुप्त दिखने वाले मान `[REDACTED]` से बदले गए हैं, issue, PR विवरण या चैट में चिपकाने के लिए सुरक्षित।

## उपयोग

```bash
python3 -m n8n_mcp_companion inventory examples/synthetic-workflow.json
python3 -m n8n_mcp_companion validate  examples/synthetic-workflow.json
python3 -m n8n_mcp_companion redact    examples/synthetic-workflow.json -o /tmp/redacted.json
# run from src/ on PYTHONPATH, or: PYTHONPATH=src python3 -m n8n_mcp_companion ...
```

एग्ज़िट कोड: `0` ठीक, `1` सत्यापन समस्याएँ मिलीं, `2` अपठनीय इनपुट।

## सुरक्षा मॉडल

- इनपुट केवल स्थानीय फ़ाइल है। कोई नेटवर्क नहीं, कोई n8n API नहीं, कोई वातावरण रहस्य नहीं।
- संपादन कुंजी-आधारित है (`api_key`, `token`, `password`, `secret`, `authorization`, `private_key`, …) साथ ही मान पैटर्न (`Bearer …`, `sk-…`, गुप्त दिखने वाली कुंजी को सौंपा लंबा hex/base64)। n8n निर्यात में क्रेडेंशियल *संदर्भ* (`credentials` के तहत `{"id": …, "name": …}`) अपना प्रकार और नाम रखते हैं ताकि इन्वेंटरी उपयोगी रहे; केवल गुप्त मान हटाए जाते हैं।
- संपादन सुरक्षा जाल है, गारंटी नहीं: साझा करने से पहले आउटपुट की समीक्षा करें। संदेह होने पर, निर्यात साझा न करें।

## परीक्षण

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

सभी fixtures सिंथेटिक हैं; इस रिपॉज़िटरी में कहीं भी कोई असली वर्कफ़्लो या क्रेडेंशियल उपयोग नहीं होता।

## संरचना

```text
src/n8n_mcp_companion/   inventory, validation and redaction (stdlib only)
examples/                synthetic workflow export for trying it out
tests/                   unittest suite, synthetic fixtures only
```

## स्थिति

सक्रिय companion, असली उपयोग के साथ बनाए रखा गया। यह डिज़ाइन से ऑफ़लाइन रहता है: यदि वर्कफ़्लो उसके निर्यात किए गए JSON से नहीं जाँचा जा सकता, तो क्रेडेंशियल या लाइव इंस्टेंस का सहारा लेने के बजाय उसे सीमा के रूप में बताया जाता है।

## श्रेय और लाइसेंस

MIT। लेखक: **Lucas Mateo Tabares Franco**। मूल श्रेय: [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT), वह परियोजना जिसके साथ यह companion बैठता है; वहाँ से कोई कोड कॉपी नहीं किया जाता।

---

*समापन (समीक्षा 2026-12-13): सक्रिय और घर द्वारा बनाए रखा गया। उपयोग: उपयोग का पालन करें; निर्यात किए गए JSON पर ऑफ़लाइन काम करता है और साझा करने से पहले क्रेडेंशियल संपादित करता है। इस README में कोई कुंजियाँ, टोकन या निजी डेटा नहीं; रहस्य रिपॉज़िटरी से बाहर, सुरक्षित भंडार में रहते हैं। लेखक: Lucas Mateo Tabares Franco।*

<!-- donaciones-lucas-mateo -->
## इस परियोजना का समर्थन करें

यह परियोजना अपने लाइसेंस के तहत मुफ़्त और ओपन सोर्स है, और ऐसी ही रहेगी। यदि यह आपको उपयोगी लगे और आप Lucas Mateo Tabares Franco के काम का समर्थन करना चाहें, तो आप स्वैच्छिक दान कर सकते हैं। दान करना इसके उपयोग की शर्त नहीं है, इससे सुविधाएँ या सहायता नहीं मिलती, और लाइसेंस नहीं बदलता।

- **Binance Pay ID (Binance UID):** `73300140`

<details>
<summary>क्रिप्टोकरेंसी दान</summary>

- **USDT (BEP20 / BNB Smart Chain नेटवर्क):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (Bitcoin नेटवर्क):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (Tron / TRC20 नेटवर्क; न्यूनतम जमा >0.99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

प्रत्येक संपत्ति के लिए दिखाए गए नेटवर्क का ही उपयोग करें; किसी अन्य नेटवर्क से भेजने पर धन खो सकता है।
</details>
