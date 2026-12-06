# ZTA PR review

- Репозиторий / PR / head SHA / base SHA:
- Изменённые границы и affected flows:
- Доступ к diff, исходникам, тестам и CI:

## Findings (по критичности)

Для каждого: `[Severity] Заголовок — file:line`, наблюдаемое поведение, влияние, связанный control ID, исправление, тест. Не добавляйте искусственные findings. Не утверждайте, что код выполнялся, если был только статический просмотр.

## Проверки изменений

- AuthN: issuer, token type, подпись, срок, audience, service/device identity.
- AuthZ: server-side, object/tenant, route/method, делегирование, default deny.
- PEP: обязательность контроля для каждого изменённого пути.
- Session: reevaluation, отзыв, rotation и stale context.
- Network: изменение ingress/egress, policy scope, management plane.
- Observability: версия решения, reason, privacy, отсутствие секретов в логах.
- Availability: отказ зависимостей, degraded mode, rollout/rollback.
- Regression: исправлены ли прошлые замечания, конфликты, тесты и CI.

## Решение

REQUEST_CHANGES / APPROVE (только в проверенной области) / INSUFFICIENT_EVIDENCE.
Укажите blockers, необязательные рекомендации, что не проверено. Не отправляйте комментарии или approve в GitHub без разрешения пользователя.
