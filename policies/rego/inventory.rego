package zta.inventory

import rego.v1

default allow := false

# Contract validation and trusted attribute resolution belong to the PEP.
permit if {
    input.schema_version == 1
    input.action == "read"
    input.authenticated == true
    input.entitled == true
    input.posture_ok == true
    input.suspended == false
    input.principal_tenant == input.resource_tenant
    is_number(input.signal_age_seconds)
    input.signal_age_seconds >= 0
    input.signal_age_seconds <= 300
}

forbid if {
    input.suspended == true
}

allow if {
    permit
    not forbid
}
