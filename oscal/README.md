# OSCAL 1.2.3 lab

Семь синтетических документов в [examples](examples/): Catalog, Profile, Component Definition, SSP, AP, AR, POA&M. demo-access/demo-review не являются NIST ID. Это учебный формат, не результат реального аудита или решение об авторизации.

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-oscal.txt
python3 scripts/oscal_schema.py fetch
python3 scripts/oscal_schema.py verify
python3 scripts/oscal_schema.py validate oscal/examples/ssp.json
python3 scripts/oscal_schema.py bundle oscal/examples
```

Загрузку выполнять на разрешённой подключённой машине. Для offline перенести утверждённые схемы и Python wheelhouse, проверить хеши по доверенному lock и установить зависимости без индекса. Версия jsonschema фиксирована, транзитивные зависимости не зафиксированы хешами; организация утверждает их отдельно. [Lock](schemas-lock.json) содержит размеры и SHA-256 официальных релизных схем, не заменяет проверку происхождения lock или подписи.

Schema validation проверяет семь корневых моделей. Bundle checker работает для фиксированных имён локального примера, плоского каталога, явной выборки без tailoring и одного результата. Проверяет выбранные ID, импорты, компоненты, scope, перенос открытых рисков и наблюдений в POA&M. Не интерпретирует внешние URI, не разрешает общие профили и не проверяет все metaschema constraints, сроки и доказательства. Не использовать как production compliance engine. Реальные документы требуют отдельной проверки применимости, происхождения и целей оценки.

Unicode property escapes in official schema patterns are evaluated with the pinned Python regex engine. Schema bytes remain unchanged. This compatibility layer is not a claim of complete ECMA-262 regex equivalence. Use only approved local inputs; untrusted production ingestion requires independent bounded processing.
