# Private Service Access Catalog (PrivateLink, Private Endpoint, PSC)

Catalog validation, policy rules, Terraform module skeletons, and deterministic `.tfvars.json` compilation for private service connectivity across AWS PrivateLink, Azure Private Endpoint, and Google Cloud Private Service Connect.

Built and tested on Python 3.11+ (3.12 in container).

## 1. Executive summary

Managing private service connectivity across AWS PrivateLink, Azure Private Endpoint, and GCP Private Service Connect often leads to inconsistent ports, unclear ownership, and unreviewed endpoint changes. This repository defines catalog entries in `catalog/*.yaml`, validates fields and bounds (`endpoint_port` in `1..65535`, allowed mechanisms and environments, required keys) via `psactl`, and compiles deterministic `.tfvars.json` files into `generated/`.

It separates catalog validation and `.tfvars.json` compilation from live cloud endpoint creation so engineers can review changes in Git and run local validation without cloud credentials.

## 2. Business context

| Item | Statement |
| --- | --- |
| Problem | Inconsistent private endpoint definitions, port errors, and unreviewed service access entries across clouds |
| Stakeholders | Cloud network engineers, platform teams, security and architecture reviewers |
| Drivers | Predictable private connectivity definitions, clear ownership, repeatable validation |
| Constraints | Local validation and tests require zero cloud credentials; `terraform`/`tofu` and `opa` binaries are optional |
| Validation scope | Manifest validation, negative checks, `.tfvars.json` compilation, doctor checks, and unit tests run directly in this repo |

## 3. Architecture at a glance

### Private Connectivity Topology

```mermaid
flowchart TB
    subgraph ConsumerVPCs["Consumer VPCs and VNets"]
        Consumer["Workload Subnets"]
    end

    subgraph CatalogControl["Catalog Validation and Compiler"]
        Catalog["catalog/*.yaml"]
        CLI["psactl.cli"]
        Ledger["CatalogAuditLedger"]
        Catalog --> CLI
        CLI --> Ledger
    end

    subgraph PrivateAccessPlanes["Private Connectivity Mechanisms"]
        PL["aws-privatelink"]
        PE["azure-private-endpoint"]
        PSC["gcp-private-service-connect"]
        Gen["generated/*/*.tfvars.json"]
        CLI --> Gen
        Gen --> PL
        Gen --> PE
        Gen --> PSC
    end

    Consumer -->|"Interface Endpoint"| PL
    Consumer -->|"Private Link IP"| PE
    Consumer -->|"PSC Forwarding Rule"| PSC
```

### Validation and Compilation Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Eng as Engineer or CI
    participant CLI as psactl.cli
    participant Ledger as CatalogAuditLedger
    participant Gen as generated/*.tfvars.json

    Eng->>CLI: validate catalog/*.yaml
    alt Invalid port, mechanism, or environment
        CLI-->>Eng: exit 1 with validation errors
    else Valid catalog entry
        CLI->>Gen: write sorted tfvars.json
        CLI->>Ledger: append(compiled_service_access)
        Ledger-->>CLI: verified event_hash
        CLI-->>Eng: exit 0 with compilation summary
    end
```

### Catalog Entry Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Proposed
    Proposed --> Validated: validate_catalog_entry() passes
    Proposed --> Rejected: schema or port/enum check fails
    Validated --> Compiled: compile_catalog() writes tfvars.json
    Compiled --> Audited: CatalogAuditLedger.verify() ok
    Rejected --> [*]
    Audited --> [*]
```

### Catalog Processing Pipeline

```mermaid
flowchart LR
    Yaml["catalog/*.yaml"] --> Parser["parse_catalog_yaml"]
    Parser --> Validator["validate_catalog_entry"]
    Validator --> Compiler["compile_catalog"]
    Compiler --> Tfvars["generated/*/*.tfvars.json"]
    Compiler --> Ledger["CatalogAuditLedger"]
```

### Governance and Terraform Boundaries

```mermaid
flowchart TB
    subgraph GovernanceBoundary["Catalog Schema and Policy"]
        Cfg["config/catalog_defaults.json"]
        Schema["schema/service_access.schema.json"]
        Doc["scripts/doctor.py"]
        Policy["policies/private_service_access.rego"]
    end

    subgraph TerraformBoundary["Terraform Modules and Stack"]
        AwsMod["infra/modules/aws-interface-endpoint"]
        AzMod["infra/modules/azure-private-link-service"]
        GcpMod["infra/modules/gcp-psc-consumer"]
        Stack["infra/stacks/private-service-catalog"]
        AwsMod --> Stack
        AzMod --> Stack
        GcpMod --> Stack
    end

    Doc --> Cfg
    Doc --> Schema
    Policy -.->|"Policy rule reference"| AwsMod
```

Diagram sources are stored in `diagrams/` (`01-private-access-topology.mmd` through `05-governance-and-terraform-boundaries.mmd`).

## 4. Key design decisions

| Decision | Choice | Rejected alternative |
| --- | --- | --- |
| Catalog source format | YAML manifests under `catalog/*.yaml` | Ad-hoc tickets or unvalidated JSON snippets |
| Connectivity mechanisms | Explicit `aws-privatelink`, `azure-private-endpoint`, `gcp-private-service-connect` | Generic endpoint strings without mechanism type |
| Compiled artifacts | Deterministic `.tfvars.json` files under `generated/<mechanism>/` | On-the-fly generation with no committed output files |
| Audit chain | SHA-256 hash chain in `ledger/catalog_chain.py` | Unlinked log lines |

## 5. Scope

- In scope: YAML catalog parsing, schema/port/mechanism/environment validation, negative tests, deterministic `.tfvars.json` compilation, SHA-256 audit chain verification, Rego policy file, Terraform module/stack skeletons, and 48 Markdown files under `docs/`.
- Out of scope: live AWS/Azure/GCP API calls, endpoint connection approval APIs, private DNS zone provisioning, or automated production Terraform apply.
- Assumptions: `catalog/*.yaml` manifests use flat `key: value` lines and valid mechanism/environment values.

## 6. Technology stack and why

| Component | Choice | Why |
| --- | --- | --- |
| Validator and compiler | Python 3.11+ (`psactl`) | Uses Python standard library (`json`, `hashlib`, `unittest`) with zero required third-party packages |
| Policy rules | Open Policy Agent Rego (`policies/private_service_access.rego`) | Defines catalog eligibility constraints clearly alongside code |
| IaC modules | Terraform HCL (`infra/modules/*`, `infra/stacks/private-service-catalog`) | Organizes consumer endpoint bindings across AWS, Azure, and GCP |
| Documentation set | Markdown under `docs/` (48 files) | Separates architecture, ADRs, operations, security, cloud guides, and testing into focused files |

## 7. Quick start (no cloud credentials needed)

```bash
git clone https://github.com/Adamson-lab/private-service-access-catalog && cd private-service-access-catalog
PYTHONPATH=src python3 -m psactl.cli validate
PYTHONPATH=src python3 -m psactl.cli compile
python3 scripts/doctor.py
python3 -m unittest discover -s tests -p "test_*.py" -v
```

Optional tooling: `terraform`/`tofu` and `opa` are not needed to run the commands above.

## 8. Repository map

| Path | Content |
| --- | --- |
| `catalog/` | Private service access manifests (`*.yaml`) |
| `schema/`, `config/` | Catalog JSON Schema and defaults (`catalog_defaults.json`) |
| `src/psactl/` | YAML parser, entry validator, and `.tfvars.json` compiler |
| `ledger/` | SHA-256 hash-chained audit log (`CatalogAuditLedger`) |
| `generated/` | Compiled `.tfvars.json` files grouped by connectivity mechanism |
| `infra/modules/`, `infra/stacks/` | Terraform modules for AWS PrivateLink, Azure Private Endpoint, and GCP PSC plus stack |
| `policies/` | Rego policy rules (`policies/private_service_access.rego`) |
| `scripts/` | Doctor check (`scripts/doctor.py`) and evidence collector (`scripts/collect_evidence.py`) |
| `diagrams/`, `docs/` | 5 Mermaid diagrams and 48 reference docs across 8 subdirectories |
| `tests/` | Unit, negative validation, compilation, tamper-detection, and benchmark tests |

## 9. Non-functional targets

| Quality | Target | Evidence |
| --- | --- | --- |
| Port and enum safety | Reject invalid ports, mechanisms, environments, or extra keys | `test_validate_and_reject_invalid_entries` |
| Determinism | Repeated compiles produce consistent `.tfvars.json` files | `test_compile_and_catalog_ledger` |
| Tamper detection | Mutating a chained event fails `verify()` | `test_yaml_parser_and_ledger_tamper_detection` |
| Offline test execution | Unit and doctor tests run without cloud credentials | `python3 -m unittest discover -s tests -p "test_*.py" -v` |

## 10. Cost, security, operations, testing

- Architecture docs: `docs/01-architecture/`
- Architecture decision records: `docs/02-adr/`
- Operations runbooks: `docs/03-operations/`
- Security and threat model docs: `docs/04-security/`
- AWS PrivateLink docs: `docs/05-privatelink-aws/`
- Azure Private Endpoint docs: `docs/06-private-endpoint-azure/`
- GCP PSC docs: `docs/07-psc-gcp/`
- Observability and testing docs: `docs/08-observability-and-testing/`

## 11. Validation status (read this)

| Check | Status | Notes |
| --- | --- | --- |
| Catalog validation and negative cases | Tested | Verified via `PYTHONPATH=src python3 -m psactl.cli validate` and `tests/test_psactl.py` |
| Deterministic `.tfvars.json` compilation | Tested | Verified via `PYTHONPATH=src python3 -m psactl.cli compile` |
| Hash ledger tamper detection | Tested | Verified via `tests/test_psactl.py` |
| Live `terraform validate` / `tofu validate` with providers | Not run here | Requires `terraform` or `tofu` binary and provider plugins |
| Live `opa eval` against `policies/private_service_access.rego` | Not run here | Requires `opa` binary in PATH |
| Live AWS, Azure, or GCP endpoint creation | Not done | Out of scope for local validation harness |

## 12. Trade-offs and known limitations

- `parse_catalog_yaml` parses flat `key: value` lines and does not support nested YAML lists or multi-line blocks.
- `CatalogAuditLedger` runs in memory during compilation and does not persist state to an external database.
- `infra/modules/*` and `infra/stacks/private-service-catalog` provide Terraform module structure without calling live cloud APIs.
- `policies/private_service_access.rego` defines Rego policy rules alongside the Python validator rather than running an OPA daemon in unit tests.

## 13. Roadmap

- Add optional `terraform` / `tofu` and `opa` checks when installed in the environment.
- Add duplicate `service_id` detection across `catalog/*.yaml` files.

## 14. Contributing and contact

- See `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `SECURITY.md`.
- Contact: `favouradamson803@gmail.com`.

## 15. License

MIT.
