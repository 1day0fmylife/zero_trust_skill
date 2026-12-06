permit(
    principal is User,
    action == Action::"read",
    resource is Inventory
) when {
    context.authenticated &&
    context.entitled &&
    context.posture_ok &&
    !context.suspended &&
    principal.tenant == resource.tenant &&
    context.signal_age_seconds >= 0 &&
    context.signal_age_seconds <= 300
};

forbid(
    principal,
    action,
    resource
) when {
    context.suspended
};
