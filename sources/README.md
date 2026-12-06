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
