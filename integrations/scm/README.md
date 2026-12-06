# SCM catalog import contract v1

Нейтральный контракт импорта локального каталога Zero Trust Skill. Не является OSCAL catalog или API конкретного продукта.

```bash
python3 scripts/scm_import.py digest data/catalog.json
python3 scripts/scm_import.py plan data/catalog.json --expected-sha256 APPROVED_SHA256
```

В production digest должен быть получен из независимого утверждённого релиза. Команда digest — локальная утилита, её собственный вывод не устанавливает доверие. Команда plan читает только файл кандидата и опциональный ранее утверждённый локальный каталог: `--current /approved/catalog.json --current-sha256 APPROVED_CURRENT_SHA256`. Она проверяет хеши, строгую структуру JSON, дубликаты, версии и стабильные ID. Предел 2 MiB, 4096 контролей, строки ограничены. План различает новый импорт, повтор, обновление, конфликт одной версии и downgrade. При обновлении возвращает added/changed/removed IDs; изменения требуют review и пересогласования оценки. Не изменяет файлы, базу, политики или сеть. Не подтверждает подлинность издателя. Историю утверждённых версий и trusted digest хранит принимающая платформа. Сравнение версий только MAJOR.MINOR.PATCH.

## Рекомендуемый доменный контракт

| Сущность | Ключ | Правило |
|---|---|---|
| Catalog revision | namespace, version, digest | Неизменяемая утверждённая версия |
| Control revision | catalog revision, control_id | История источника и требований |
| Scope revision | scope_id, revision | Согласованные активы и применимость |
| Evidence metadata | scope_id, evidence_id | Provenance, observed_at, expiry, protected reference |
| Assessment | scope revision, control revision, assessment_id | Отдельные статусы и доказательства |
| Risk / remediation | scope_id, risk_id / action_id | Владелец, срок, утверждение, повторная оценка |

Сервер устанавливает авторизованный scope из доверенной identity. API и БД принимающей платформы не определены этим контрактом. Read-only адаптеры представляют наблюдения и unknown, не команды. Импорт и отчётность не входят в путь enforcement. Подробности см. [профиль](../../references/profiles/scm.md).
