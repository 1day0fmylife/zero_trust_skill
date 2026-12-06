# Zero Trust Architecture Skill

Независимое инженерное руководство и Agent Skill для проектирования, ревью и поэтапного внедрения архитектуры Zero Trust (ZTA). Версия 0.9.0 · 2026-12-06 · русский язык.

Основа: NIST SP 800-207 (2020) и дополняющая публикация NIST SP 800-207A (2023). Это не официальный продукт NIST, не сертификация и не исчерпывающее нормативное заключение. Дополнительные инженерные правила помечаются `ENG`.

## Начало работы

- [SKILL.md](SKILL.md) — инструкции для AI-агента: архитектура, аудит, ревью PR, план миграции.
- [GUIDE.md](GUIDE.md) — основное руководство.
- [Матрица контролей](references/controls.md) — проверяемые требования и доказательства.
- [Cloud-native](references/cloud-native.md), [корпоративная инфраструктура](references/enterprise.md), [закрытые контуры](references/isolated.md), [эксплуатация](references/operations.md) — специализированные профили.
- [Шаблоны](templates/) и [пример](examples/) — артефакты проектирования.
- [Источники](sources/README.md) — библиография и статус исходных PDF.

## Расширенные профили v0.2.0

- [Практическое внедрение](references/implementation.md) — SP 1800-35.
- [Цифровая идентичность](references/identity.md) — SP 800-63-4.
- [Crosswalk и оценка](references/control-crosswalk.md) — SP 800-53/53A/53B Rev. 5.
- [OT/ICS](references/ot-ics.md) — SP 800-82 Rev. 3.
- [Модель зрелости CISA](references/maturity.md) и [семь NSA pillars](references/nsa-pillars.md).
- [Оценка зрелости](templates/maturity-assessment.md), [оценка контролей](templates/control-assessment.md).

Матрица содержит 116 локальных/исходный ID. Это не полный каталог 800-53 и не официальная оценка CISA. Дополнительные источники перечислены с версиями и статусами; PDF не поставляются.

## Инженерные профили v0.3.0

- [Zero Trust Network](references/profiles/network.md)
- [Zero Trust Device](references/profiles/device.md)
- [Zero Trust Application](references/profiles/application.md)
- [Zero Trust Infrastructure](references/profiles/infrastructure.md)
- [Zero Trust Data](references/profiles/data.md)
- [Zero Trust Administration](references/profiles/administration.md)

30 новых локальных ENG-контролей; [машиночитаемый индекс профилей](data/profiles.json) предлагает область оценки, не заменяя анализ рисков. Для выбора нескольких профилей: `python3 scripts/profile_scope.py network device`. Результат — проект scope, не отчёт о прохождении контролей.

## Policy Engineering v0.4.0

- [Инженерный профиль](references/profiles/policy.md) — контракт PDP/PEP, инварианты, жизненный цикл, review и rollback.
- [Policy lab](policies/README.md) — Python, OPA/Rego, Cedar и общий корпус из 25 синтетических запросов.
- `python3 scripts/profile_scope.py policy application` — предлагаемая область ревью.
- `python3 scripts/policy_lab.py` — офлайн проверка учебного контракта, реальные движки опциональны.
- [Шаблон policy review](templates/policy-review.md).

10 новых локальных контролей ENG-55–64. Это учебная модель, не production PDP и не доказательство соответствия.

## Architecture Assurance v0.5.0

- [Профиль threat modeling](references/profiles/assurance.md) — STRIDE, trust boundaries, risk ownership, resilience и regression review.
- [Локальная модель](assurance/README.md), [синтетический пример](assurance/model.example.json), [шаблон](templates/architecture-assurance.md).
- `python3 scripts/assurance.py validate assurance/model.example.json` — проверка деклараций.
- `python3 scripts/assurance.py diff assurance/model.example.json assurance/model.example.json` — сравнение версий.
- `python3 scripts/profile_scope.py assurance policy` — предлагаемый scope.

10 новых ENG-контролей. Проверка модели не доказывает фактическую безопасность.

## OSCAL Compliance Engineering v0.6.0

- [Профиль](references/profiles/compliance.md), [шаблон](templates/oscal-review.md).
- [OSCAL lab](oscal/README.md) — семь связанных синтетических JSON-документов, официальные схемы 1.2.3 и отдельные проверки ссылок.
- `python3 scripts/profile_scope.py compliance assurance` — предлагаемая область.
- `python3 scripts/oscal_schema.py bundle oscal/examples` — после установки зависимости и загрузки схем.

Пять новых ENG-контролей. Локальный audit JSON остаётся отдельным форматом, универсальный экспорт не реализован.

## SCM Integration v0.7.0

- [Профиль](references/profiles/scm.md) и [контракт](integrations/scm/README.md).
- `python3 scripts/profile_scope.py scm compliance` — предлагаемая область оценки.
- `python3 scripts/scm_import.py plan data/catalog.json --expected-sha256 APPROVED_SHA256` — read-only план импорта с проверкой утверждённого digest.

Пять новых локальных контролей. Не является серверной интеграцией или системой автоматического воздействия.

## Automated Configuration Review v0.8.0

- [Профиль](references/profiles/config-review.md), [лаборатория](review/README.md), [шаблон](templates/config-review.md).
- `python3 scripts/config_review.py kubernetes review/fixtures/pod.json` — шесть ограниченных правил для двух форматов; JSON/SARIF.
- `python3 scripts/profile_scope.py config-review assurance` — проект области ревью.

Другие технологии — экспертные чеклисты, не автоматические сканеры. Нет сетевых действий и исполнения конфигураций.

## AI Agent Evaluation v0.9.0

- [Протокол оценки](evaluation/README.md), [сценарии](evaluation/prompts.json), [ключ](evaluation/answer-key.json), [шаблон](templates/agent-evaluation.md).
- 14 публичных синтетических сценариев, 42 утверждения, 4 экспертных измерения; локальный scorer и compare.
- Данные fixtures не являются ответами LLM. Реальные модели не запускаются CI; сравнение требует отдельной согласованной оценки и независимого holdout.

Каталог сохраняет 116 контролей: evaluation измеряет качество скилла, не добавляет искусственных требований ZTA.

## Машиночитаемые контроли и доказательства

- [data/catalog.json](data/catalog.json) — 116 локальных контроль, синхронизирован с Markdown.
- [data/crosswalk.json](data/crosswalk.json) — смысловые связи с SP 800-53, не эквивалентность.
- [Методика доказательств](references/evidence.md), [пример отчёта](examples/assessment.example.json).
- `python3 scripts/audit.py examples/assessment.example.json` — проверка структуры отчёта.
- `python3 scripts/oscal_sources.py fetch` — явная загрузка пяти фиксированных официальных OSCAL-файлов на разрешённой машине.
- `python3 scripts/oscal_sources.py verify` — проверка локальных файлов без сети.
- `python3 scripts/catalog.py` — проверка существования ID crosswalk в верифицированном каталоге.
- `python3 -m unittest discover -s tests` — офлайн unit-тесты.

Источники скачиваются отдельно, не включены в Git. Локальный JSON не является OSCAL Assessment Results.

## Установка скилла

Скопируйте каталог целиком в директорию скиллов совместимого агента. Для OpenCode, например, используйте `.opencode/skills/zero-trust-architecture/` в проекте; для других клиентов проверьте путь и поддержку Agent Skills в их конфигурации. Название каталога должно совпадать с `name` в SKILL.md. Не переносите один SKILL.md без references/ и templates/.

Примеры запросов:

- «Проведи Zero Trust review архитектуры корпоративной сети; верни матрицу рисков и план миграции».
- «Проверь PR по workload identity и авторизации; приведи доказательства с file:line».
- «Спроектируй ZTA для изолированного Kubernetes и офисной инфраструктуры».

## Первоначальная загрузка оригиналов

На машине с разрешённым интернет-доступом: `bash scripts/fetch-sources.sh`. Файлы PDF в первоначальный архив не включены: рабочая среда не смогла разрешить адрес NIST. Текст и ключевые схемы официальных публикаций были доступны через веб-просмотр. Скрипт сохраняет оригиналы и SHA-256; контрольные суммы необходимо отдельно подтвердить по доверенному каналу, если это требуется вашей процедурой импорта.

## Проверка и публикация

`python3 scripts/check.py` — локальная проверка структуры, ссылок и идентификаторов матрицы. Не является тестом безопасности инфраструктуры. CI проверяет структуру и синтаксис скрипта загрузки при изменениях. Это не тест поведения агента и не проверка безопасности инфраструктуры. Лицензия на авторские дополнения оставлена на решение владельца; публикации NIST атрибутированы отдельно.
