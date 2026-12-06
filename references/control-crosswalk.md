# Crosswalk: SP 800-53 Rev. 5 / 800-53A

Источник: [официальный каталог CPRT](https://csrc.nist.gov/projects/cprt/catalog), [SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/final), [релиз 5.2.0](https://csrc.nist.gov/News/2025/nist-releases-revision-to-sp-800-53-controls), [SP 800-53A](https://csrc.nist.gov/pubs/sp/800/53/a/r5/final), [SP 800-53B](https://csrc.nist.gov/pubs/sp/800/53/b/upd1/final). Использовать версионированный каталог и выбранный baseline, учитывать tailoring, параметры и enhancements. Таблица — авторские связи по смыслу, не официальный mapping NIST и не доказательство compliance.

| Локальные контроли | Связанные ID 800-53 | Предлагаемые доказательства |
|---|---|---|
| ZT-01, ZT-05 | CM-8, RA-3, RA-5 | Инвентарь, оценка риска, отчёт о состоянии |
| ZT-03, ZT-04, ENG-03 | AC-2, AC-3, AC-6 | Жизненный цикл учётных записей, политика, тесты минимальных прав |
| ZT-08, ZTA-14 | AC-4, SC-7 | Матрица информационных потоков, правила границ |
| ZT-06, ID-SEG-REC-4 | IA-2, IA-5, IA-11 | MFA, управление аутентификаторами, повторная аутентификация |
| ID-SEG-REC-1, ID-SEG-REC-2 | SC-8, SC-12, SC-13, IA-3, IA-9 | Защищённый канал, ключи и проверка идентичностей |
| ID-SEG-REC-3, ID-SEG-REC-5 | AC-3, AC-6 | Авторизация сервисов и ресурсов |
| MON-CNA-REQ-3, ENG-07 | AU-2, AU-3, AU-6, AU-9, AU-12 | События, корреляция, защита и генерация аудита |
| ZT-07, MON-DATA-USE-1 | CA-7, SI-4 | Мониторинг состояния и обработка сигналов |
| ENG-01, ZT-12 | CP-2, CP-4, CP-10, IR-4 | План непрерывности, испытания восстановления, реагирование |
| ENG-02, ENG-05 | CM-3, CM-5, AC-5, SA-11 | Управление изменениями, разделение обязанностей, тесты |
| ZT-13, ENG-09 | CA-2, CA-5, PL-2 | Оценка контролей, план устранения, план безопасности |
| ENG-25, ENG-26, ENG-27, ENG-28, ENG-29 | AC-4, SC-7, IA-3, CM-6 | Профиль network: конкретные цели оценки и применимость определяются отдельно |
| ENG-30, ENG-31, ENG-32, ENG-33, ENG-34 | IA-3, IA-5, CM-8, SI-7 | Профиль device: конкретные цели оценки и применимость определяются отдельно |
| ENG-35, ENG-36, ENG-37, ENG-38, ENG-39 | AC-3, AC-6, IA-11, SA-11 | Профиль application: конкретные цели оценки и применимость определяются отдельно |
| ENG-40, ENG-41, ENG-42, ENG-43, ENG-44 | AC-6, CM-3, CM-6, SC-8, SI-7 | Профиль infrastructure: конкретные цели оценки и применимость определяются отдельно |
| ENG-45, ENG-46, ENG-47, ENG-48, ENG-49 | AC-4, AC-6, SC-28, AU-9, MP-6 | Профиль data: конкретные цели оценки и применимость определяются отдельно |
| ENG-50, ENG-51, ENG-52, ENG-53, ENG-54 | AC-2, AC-5, AC-6, IA-2, AU-12 | Профиль administration: конкретные цели оценки и применимость определяются отдельно |
| ENG-55, ENG-56, ENG-57, ENG-58, ENG-59, ENG-60, ENG-61, ENG-62, ENG-63, ENG-64 | AC-3, AC-6, CM-3, CM-5, AU-12, CA-7, SA-11 | Policy engineering: контракт, тесты, управление версиями и аудит; цели оценки определяются отдельно |
| ENG-65, ENG-66, ENG-67, ENG-68, ENG-69, ENG-70, ENG-71, ENG-72, ENG-73, ENG-74 | RA-3, PL-2, SA-8, AC-4, CP-2, CP-4, CP-10, CA-5, CA-7, CM-3 | Architecture assurance: модель, риск, границы, отказ и повторная оценка; цели оценки отдельно |
| ENG-75, ENG-76, ENG-77, ENG-78, ENG-79 | PL-2, CA-2, CA-5, CA-7, CM-3, AU-9 | OSCAL lifecycle: versions, assessment records, risk traceability; applicable objectives assessed separately |
| ENG-80, ENG-81, ENG-82, ENG-83, ENG-84 | CA-7, CM-3, CM-8, AC-3, AC-5, AU-9 | SCM integration: controlled import, separation of duties and evidence provenance; not a normative mapping |
| ENG-85, ENG-86, ENG-87, ENG-88, ENG-89 | CM-3, CM-6, CA-7, SA-11 | Configuration review: bounded static observations, provenance and regression review; not normative coverage |

## Процедура оценки

Для каждого выбранного ID зафиксировать точную редакцию, параметры организации, применимые enhancements и границу системы. По 800-53A подобрать методы examine/interview/test и глубину/охват. Привязать доказательство к версии конфигурации, дате, владельцу и конкретной цели оценки. Фиксировать неоценённые цели отдельно от неудовлетворённых. Связь из таблицы не означает полного покрытия контроля. При конфликте профилей руководствоваться утверждённым baseline и риском, не количеством PASS.

Релиз 5.2.0 включает обновления каталога по надёжности обновлений ПО; при разработке проверяйте применимый каталог и процедуры оценки, а не старый PDF как единственный источник. Полный OSCAL-каталог не поставляется внутри репозитория; фиксированный официальный каталог и четыре профиля доступны через `scripts/oscal_sources.py`. `scripts/catalog.py` проверяет существование ID, но не разрешает профиль, не валидирует схему OSCAL и не устанавливает нормативную эквивалентность. Машиночитаемые связи в [crosswalk.json](../data/crosswalk.json).
