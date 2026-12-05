import shutil

import pytest

from tools.benchmarks.governance_receipt import ROOT, benchmark_record, benchmark_stdio, summarize


def test_benchmark_record_keeps_only_sanitized_metrics():
    record = benchmark_record(
        fixture="prompt_synthesis", operation="assessment", repetition=0, sample=0,
        elapsed_ms=20, outcome="ok", request_bytes=120, response_bytes=180, spawns=(5, 7),
    )
    assert set(record) == {
        "schema_version", "fixture", "operation", "repetition", "sample", "elapsed_ms", "outcome",
        "request_bytes", "response_bytes", "python_spawns", "python_sync_ms", "sqlite_ms", "node_rss_bytes", "hash_ms", "serialize_ms",
    }
    assert record["python_spawns"] == 2
    assert record["python_sync_ms"] == 12


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js indisponível")
def test_benchmark_stdio_measures_real_responses():
    records = []
    benchmark_stdio(shutil.which("node"), ROOT, records, samples=1, repetitions=1,
                    timeout=45, instrument=True)
    assert len(records) == 5
    assert all(record["outcome"] == "ok" and record["response_bytes"] > 0 for record in records)
    assert next(record for record in records if record["fixture"] == "advisory")["python_spawns"] == 1
    assert all(row["p99"] >= row["p95"] >= row["p50"] for row in summarize(records))

@pytest.mark.skipif(not shutil.which("node"), reason="Node.js indisponível")
def test_runtime_bundles_initial_lifecycle_assessment():
    import subprocess

    node = shutil.which("node")
    if subprocess.run([node, "-e", "require('node:sqlite')"], capture_output=True, timeout=10).returncode:
        pytest.skip("node:sqlite indisponível")
    records = []
    benchmark_stdio(node, ROOT, records, samples=1, repetitions=1, timeout=45,
                    instrument=True, lifecycle_version=1)
    workflow = {r["operation"]: r for r in records if r["fixture"] == "prompt_synthesis"}
    assert workflow["assessment"]["python_spawns"] == 1
    assert workflow["dispatch_query"]["python_spawns"] == 0
