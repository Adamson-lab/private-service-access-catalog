from pathlib import Path
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ledger.catalog_chain import CatalogAuditLedger
from psactl.cli import compile_catalog, parse_catalog_yaml, run_validate, validate_catalog_entry
from scripts.doctor import run_doctor


class TestPrivateServiceAccessCatalog(unittest.TestCase):
    def test_validate_and_reject_invalid_entries(self) -> None:
        ok, errs = validate_catalog_entry({
            "service_id": "svc-snowflake-aws-01",
            "service_name": "com.amazonaws.vpce.us-east-1.snowflake",
            "mechanism": "aws-privatelink",
            "endpoint_port": 443,
            "environment": "prod",
            "owner_team": "data-platform",
            "consumer_vpc_ref": "vpc-prod-core-01",
        })
        self.assertTrue(ok, errs)

        bad_ok, bad_errs = validate_catalog_entry({
            "service_id": "s1",
            "service_name": "bad",
            "mechanism": "unknown-link",
            "endpoint_port": 70000,
            "environment": "qa",
            "owner_team": "ops",
            "consumer_vpc_ref": "v1",
        })
        self.assertFalse(bad_ok)
        self.assertGreaterEqual(len(bad_errs), 4)

    def test_compile_and_catalog_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "catalog").mkdir()
            (root / "catalog" / "sample.yaml").write_text(
                "service_id: svc-sample-01\n"
                "service_name: privatelink.blob.core.windows.net\n"
                "mechanism: azure-private-endpoint\n"
                "endpoint_port: 443\n"
                "environment: dev\n"
                "owner_team: platform-dev\n"
                "consumer_vpc_ref: vnet-dev-01\n",
                encoding="utf-8",
            )
            summary = compile_catalog(root)
            self.assertEqual(summary["compiled_count"], 1)
            self.assertTrue(summary["chain_valid"])
            out_path = root / summary["entries"][0]["output"]
            self.assertTrue(out_path.exists())

    def test_doctor_and_validate_on_repo(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(run_doctor(root), 0)
        self.assertEqual(run_validate(root), 0)

    def test_yaml_parser_and_ledger_tamper_detection(self) -> None:
        parsed = parse_catalog_yaml("tls: true\nport: 443\nmech: aws-privatelink\n")
        self.assertEqual(parsed, {"tls": True, "port": 443, "mech": "aws-privatelink"})

        ledger = CatalogAuditLedger()
        ledger.append("create", {"svc": "s1"})
        ledger.append("update", {"svc": "s2"})
        self.assertTrue(ledger.verify()[0])

        # Mutate first event digest to verify tamper detection.
        ledger._events[0] = ledger._events[0].__class__(
            seq=1,
            prev_hash="0" * 64,
            kind="create",
            payload_json='{"svc":"s1"}',
            event_hash="a" * 64,
        )
        ok, _ = ledger.verify()
        self.assertFalse(ok)

    def test_bench_entry_validation(self) -> None:
        sample = {
            "service_id": "svc-snowflake-aws-01",
            "service_name": "com.amazonaws.vpce.us-east-1.snowflake",
            "mechanism": "aws-privatelink",
            "endpoint_port": 443,
            "environment": "prod",
            "owner_team": "data-platform",
            "consumer_vpc_ref": "vpc-prod-core-01",
        }
        iters = 2000
        t0 = time.perf_counter()
        for _ in range(iters):
            ok, _ = validate_catalog_entry(sample)
            self.assertTrue(ok)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        print(f"BENCH validate_catalog_entry ({iters} ops): {elapsed_ms:.2f} ms ({(elapsed_ms / iters) * 1000:.2f} us/op)")


if __name__ == "__main__":
    unittest.main()
