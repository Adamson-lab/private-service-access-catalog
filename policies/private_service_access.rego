package psa.catalog

import rego.v1

default allow := false

allow if {
	input.mechanism in {
		"aws-privatelink",
		"azure-private-endpoint",
		"gcp-private-service-connect",
	}
	input.environment in {"dev", "staging", "prod"}
	input.endpoint_port >= 1
	input.endpoint_port <= 65535
	count(input.service_id) >= 3
}
