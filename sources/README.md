# Официальные источники

| Публикация | Библиография | PDF |
|---|---|---|
| NIST SP 800-207 | Rose S, Borchert O, Mitchell S, Connelly S (2020). Zero Trust Architecture. DOI: 10.6028/NIST.SP.800-207. Август 2020, 59 PDF-страниц. | [Оригинал](https://nvlpubs.nist.gov/nistpubs/specialpublications/NIST.SP.800-207.pdf) |
| NIST SP 800-207A | Chandramouli R, Butcher Z (2023). A Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Location Environments. DOI: 10.6028/NIST.SP.800-207A. Сентябрь 2023, 31 PDF-страница. | [Оригинал](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207A.pdf) |

SP 800-207A развивает cloud-native аспекты SP 800-207. Документы содержат указание на отсутствие авторско-правовой охраны в США и просьбу об атрибуции. Это независимая инженерная переработка без претензии на официальное одобрение NIST. Нумерация § соответствует печатным разделам, не номерам PDF-страниц.

Дата работы с источниками: 2026-12-06. Оба документа доступны через официальные ссылки; просмотрены ключевые разделы и изображения страниц. Прямое получение бинарных файлов в рабочий контейнер не удалось (DNS / download failure), поэтому они не включены в архив. Скрипт `../scripts/fetch-sources.sh` предназначен для загрузки на разрешённой подключённой машине. SHA-256 фиксируется после успешной загрузки; не является внешним доказательством подлинности. Не придумываются контрольные суммы.

## Дополнительные источники v0.2.0

Дата сверки официальных страниц: 2026-12-06. Использованы доступные HTML-разделы и публичные выдержки; не заявляется полное чтение всех PDF.

| Источник | Версия и статус | Ссылка |
|---|---|---|
| NIST SP 1800-35 | Final, июнь 2025 | [Full Document](https://pages.nist.gov/zero-trust-architecture/) |
| NIST SP 800-53, 53A, 53B | Rev. 5, релиз 5.2.0, август 2025 | [CPRT](https://csrc.nist.gov/projects/cprt/catalog) |
| NIST SP 800-63-4, A/B/C-4 | Final, июль 2025 | [Suite](https://pages.nist.gov/800-63-4/) |
| NIST SP 800-82 | Rev. 3 Final, сентябрь 2023 | [CSRC](https://csrc.nist.gov/pubs/sp/800/82/r3/final) |
| NIST SP 800-82 | Rev. 4 IPD, сентябрь 2026; наблюдение, не baseline | [CSRC](https://csrc.nist.gov/pubs/sp/800/82/r4/ipd) |
| CISA ZTMM | v2.0, апрель 2023 | [PDF](https://www.cisa.gov/sites/default/files/2023-04/zero_trust_maturity_model_v2_508.pdf) |
| NSA CSI | Серия 2021–2024, OT CSI 2026 | [Библиотека](https://www.nsa.gov/Cybersecurity/ZIG/CSIs/) |

Перед нормативным утверждением сверять первоисточник, конкретные параметры, статус редакции и применимость. Скрипт fetch-sources.sh по-прежнему загружает только 207/207A. Расширенный архив оригиналов и OSCAL-каталог не включены в Git; каталог и профили можно загрузить отдельно по lock-файлу.

## Фиксированные OSCAL-источники

[OSCAL Content v1.6.0](https://github.com/usnistgov/oscal-content/releases/tag/v1.6.0), commit `f0de6d8d8c059d374f15e0ae07508d82e370fc1d`, SP 800-53 5.2.0, OSCAL 1.2.3. В [oscal-lock.json](oscal-lock.json) записаны проверенные по GitHub Contents API имена, размеры и Git blob SHA-1 пяти артефактов. Это идентификаторы Git, не криптографическая подпись или внешний SHA-256. SHA-256 выводится после проверки скачанных байтов.

На разрешённой подключённой машине: `python3 scripts/oscal_sources.py fetch`. Для изолированной среды переносить файлы только по утверждённой процедуре и проверять `python3 scripts/oscal_sources.py verify`. Доверие к lock-файлу должно быть обеспечено независимо; при изменении upstream использовать отдельный review, не обновлять автоматически. `python3 scripts/catalog.py` проверяет ID, не разрешает baseline и не выполняет полную OSCAL schema validation. CI разделён на локальные unit-тесты и отдельную проверку сетевого скачивания OSCAL на GitHub-hosted runner. Для закрытых контуров используются только офлайн-проверки. Статус сетевого теста проверяйте в GitHub Actions.

## Инженерные источники v0.3.0

Сверены доступные официальные страницы 2026-12-06. IEEE/TCG, RFC, OWASP и живые спецификации используются как дополнительные ориентиры, не как полный текст стандарта. При нормативном аудите фиксировать точную редакцию и применимость; Kubernetes/SPIFFE — версия фактически используемых компонентов.

- Zero Trust Network: [IEEE 802.1X-2020](https://1.ieee802.org/security/802.1x/); [RFC 9190 — EAP-TLS 1.3](https://www.rfc-editor.org/rfc/rfc9190.html).
- Zero Trust Device: [RFC 9334 — RATS](https://www.rfc-editor.org/rfc/rfc9334.html); [RFC 9684 — CHARRA](https://www.rfc-editor.org/rfc/rfc9684.html); [TCG TPM 2.0 Library](https://trustedcomputinggroup.org/resource/tpm-library-specification/).
- Zero Trust Application: [OWASP ASVS 5.0.0](https://asvs.owasp.org/downloads/); [RFC 9700 — OAuth Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html); [RFC 10017 — Browser-Based Applications](https://www.rfc-editor.org/rfc/rfc10017.html); [NIST SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final).
- Zero Trust Infrastructure: [Kubernetes Security Checklist](https://kubernetes.io/docs/concepts/security/security-checklist/); [Kubernetes Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/); [SPIFFE specifications](https://spiffe.io/docs/latest/spiffe-specs/).
- Zero Trust Data: [NIST SP 1800-28](https://csrc.nist.gov/pubs/sp/1800/28/final); [NIST SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final).
- Zero Trust Administration: [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/final); [NIST SP 800-63-4](https://pages.nist.gov/800-63-4/).
- OAuth JWT assertions: [RFC 10070](https://www.rfc-editor.org/rfc/rfc10070.html), дополнительный источник по audience в применимой транзакции.

## Policy Engineering v0.4.0

- [OPA Policy Language](https://www.openpolicyagent.org/docs/policy-language), [Bundles](https://www.openpolicyagent.org/docs/management-bundles), [Decision Logs](https://www.openpolicyagent.org/docs/management-decision-logs).
- [Cedar Authorization](https://docs.cedarpolicy.com/auth/authorization.html), [Validation](https://docs.cedarpolicy.com/policies/validation.html), [Security](https://docs.cedarpolicy.com/other/security.html).
- [OPA v1.23.0](https://github.com/open-policy-agent/opa/releases/tag/v1.23.0), [Cedar CLI v4.15.0](https://github.com/cedar-policy/cedar/releases/tag/cedar-policy-cli-v4.15.0). Фиксированные версии и SHA-256 из метаданных релизов см. [lock](../policies/tools-lock.json). Проверка метаданных не является независимой проверкой подписи. Документация живых сайтов может меняться; для нормативной оценки фиксировать редакции. Дата сверки: 2026-12-06.

## Architecture Assurance v0.5.0

- [NIST SP 800-30 Rev. 1](https://csrc.nist.gov/pubs/sp/800/30/r1/final), Final, сентябрь 2012 — риск.
- [NIST SP 800-160 Vol. 2 Rev. 1](https://csrc.nist.gov/pubs/sp/800/160/v2/r1/final), Final, декабрь 2021 — cyber resiliency engineering.
- [Microsoft Threat Modeling Tool / STRIDE](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-getting-started) — методика категорий угроз.

Сверены официальные страницы 2026-12-06; не заявляется полное чтение PDF. Локальные инварианты и валидатор — инженерные дополнения.

## OSCAL Compliance Engineering v0.6.0

[OSCAL 1.2.3 Reference](https://pages.nist.gov/OSCAL-Reference/models/v1.2.3/) и [официальный релиз](https://github.com/usnistgov/OSCAL/releases/tag/v1.2.3). Размеры и SHA-256 семи схем зафиксированы в [lock](../oscal/schemas-lock.json) из release metadata. Схемы загружаются отдельно. Сверены официальные страницы 2026-12-06; все metaschema constraints не проверяются.

## AI Agent Evaluation v0.9.0

- [NIST AI RMF 1.0](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10), 2023; [MEASURE](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/).
- [NIST AI 600-1 Generative AI Profile](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence), 2024.

Применены как ориентиры для воспроизводимой оценки; метрики и корпус локальные, не нормативная сертификация. Проверены официальные страницы 2026-12-07.
