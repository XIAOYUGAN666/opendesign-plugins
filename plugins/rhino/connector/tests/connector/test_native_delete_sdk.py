"""Opt-in real Rhino SDK/compiled Bridge receipts checked by their Connector contract."""

from __future__ import annotations

import json
import importlib
import os
from pathlib import Path
import subprocess
import re

import pytest

from rhino_mcp.validation import validate_response


@pytest.fixture(scope="module")
def native_delete_receipts(tmp_path_factory):
    sdk = os.environ.get("RHINO_TEST_SDK_SYSTEM_DIR")
    native = os.environ.get("RHINO_TEST_NATIVE_NET48_DIR")
    if not sdk or not native:
        pytest.skip("requires explicit exact Rhino SDK and compiled net48 Bridge paths")
    sdk_root, native_root = Path(sdk), Path(native)
    assert (sdk_root / "RhinoCommon.dll").is_file()
    assert (native_root / "RhinoMcpBridge.rhp").is_file()
    compiler = (
        Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    )
    assert compiler.is_file()
    source = Path(__file__).parents[1] / "fixtures/native_delete_sdk.cs"
    output = tmp_path_factory.mktemp("native-delete-sdk") / "DeleteSdkProbe.exe"
    built = subprocess.run(
        [
            str(compiler),
            "/nologo",
            "/target:exe",
            f"/out:{output}",
            f"/reference:{sdk_root / 'RhinoCommon.dll'}",
            "/reference:System.Web.Extensions.dll",
            str(source),
            str(source.with_name("native_profile_sdk.cs")),
        ],
        capture_output=True,
        text=True,
        errors="replace",
        timeout=60,
        check=False,
    )
    assert built.returncode == 0, built.stdout + built.stderr
    skill = Path(__file__).resolve().parents[3] / "skills/parametric-modeling"
    guide = (skill / "references/native-recovery.md").read_text(encoding="utf-8")
    examples = re.findall(r"~~~csharp\n(.+?)\n~~~", guide, re.S)
    sample = next(code for code in examples if "doc.Objects.Replace(" in code)
    example = output.with_name("working-example.cs")
    example.write_text(sample, encoding="utf-8")
    probe = subprocess.run(
        [str(output), str(sdk_root), str(native_root)],
        env={
            **os.environ,
            "RHINO_TEST_SURVEY_PATH": str(skill / "scripts/survey.cs"),
            "RHINO_TEST_ORGANIZE_PATH": str(skill / "scripts/organize.cs"),
            "RHINO_TEST_EXAMPLE_PATH": str(example),
            "RHINO_TEST_RECOVER_PATH": str(skill / "scripts/recover.cs"),
            "RHINO_TEST_TRACE_PATH": str(skill / "scripts/trace.cs"),
        },
        capture_output=True,
        text=True,
        errors="replace",
        timeout=120,
        check=False,
    )
    assert probe.returncode == 0, probe.stdout + probe.stderr
    lines = [
        line.removeprefix("RESULT_JSON=")
        for line in probe.stdout.splitlines()
        if line.startswith("RESULT_JSON=")
    ]
    assert len(lines) == 1
    report = json.loads(lines[0])
    assert report["softwareBuild"] == "8.26.25349.19001"
    return {case["kind"]: case for case in report["cases"]}


@pytest.mark.parametrize("kind", ["object", "all", "layer"])
def test_real_native_delete_receipt_matches_locked_contract_and_postconditions(
    native_delete_receipts,
    kind,
):
    case = native_delete_receipts[kind]
    validate_response(
        "delete_layer" if kind == "layer" else "delete_object",
        case["result"],
        raise_on_error=True,
    )
    assert case["result"]["deleted"] is True
    if kind == "all":
        assert case["objectCount"] == 0
        assert case["result"]["count"] == 2
        assert case["result"]["scope"] == "all"
    else:
        assert case["targetMissing"]
        assert case["result"]["id"] == case["targetId"]
        if kind == "object":
            assert case["anchorPreserved"] and case["objectCount"] == 1
        else:
            assert case["defaultPreserved"]
            assert case["currentLayerId"] == case["defaultLayerId"]


def test_layer_tool_formats_actual_sdk_receipt_without_missing_message(
    native_delete_receipts, monkeypatch
):
    case = native_delete_receipts["layer"]
    module = importlib.import_module("rhino_mcp.tools.delete_layer")
    calls = []

    class ObservedReceipt:
        def send_command(self, command, parameters):
            calls.append((command, parameters))
            return case["result"]

    monkeypatch.setattr(module, "get_rhino_connection", lambda _ctx: ObservedReceipt())
    assert (
        module.delete_layer(None, guid=case["targetId"])
        == "Layer SDK_DELETE_LAYER deleted"
    )
    assert calls == [("delete_layer", {"guid": case["targetId"]})]

def test_real_sdk_undo_group_is_one_undo_step_and_preserves_owner(native_delete_receipts):
    case = native_delete_receipts["undo_group"]
    validate_response("begin_undo_group", case["begin"], raise_on_error=True)
    validate_response("end_undo_group", case["end"], raise_on_error=True)
    assert case["end"]["end_reason"] == "requested"
    assert case["end"]["command_count"] == 2
    assert case["foreignWrite"] and case["foreignEnd"] and case["undoInGroup"]
    assert case["undo"]["success"] and case["afterUndo"] == 0
    assert case["redo"]["success"] and case["afterRedo"] == 2
    assert case["forced"]["end_reason"] == "forced"


@pytest.mark.parametrize("action", ["create", "update"])
def test_real_sdk_saved_archive_reads_hidden_locked_and_identity_set(native_delete_receipts, action):
    import hashlib

    case = native_delete_receipts["archive_" + action]
    read = case["read"]
    validate_response("save_rhino_document", case["saved"], raise_on_error=True)
    validate_response("inspect_rhino_archive", read, raise_on_error=True)
    assert read["objects"] == 3 and read["solid_breps"] == 2
    assert read["hidden"] == read["locked"] == read["tagged"] == 1
    assert read["breps_with_cylinders"] == 1 and read["invalid"] == 0
    assert {"path": "Parent::Child", "count": 1} in read["by_layer"]
    digest = hashlib.sha256("\n".join(sorted(case["expected"])).encode()).hexdigest()
    assert read["object_ids_sha256"] == digest


def test_real_sdk_script_measures_the_rotated_hidden_box(native_delete_receipts):
    script = native_delete_receipts["profiles"]["inspect"]
    assert script["success"], script.get("message")
    assert script["output"] == "3 True 93 11 7 True"


def test_profile_uses_a_round_members_local_axis_after_recovery(native_delete_receipts):
    result = native_delete_receipts["inclined_round"]["inclined"]
    assert result["success"], (result.get("message"), result.get("output"))
    assert result["output"] == "measured in cylinder frame"


def test_real_sdk_resolves_layer_object_and_default_appearance(native_delete_receipts):
    script = native_delete_receipts["appearance"]["check"]
    assert script["success"], script.get("message")
    assert script["output"] == "layer, object, default"
    receipt = native_delete_receipts["appearance"]["receipt"]
    for command in ("get_object_attributes", "update_object_attributes"):
        validate_response(command, receipt, raise_on_error=True)
    assert receipt["appearance"]["material_name"] == "Sample A"
    assert receipt["appearance"]["draw_argb"] == -16744320
    assert receipt["appearance"]["diffuse_argb"] == -32944


def test_profile_separates_topological_passages_from_rim_and_face_counts(native_delete_receipts):
    result = native_delete_receipts["openings"]["openings"]
    assert result["success"], (result.get("message"), result.get("output"))
    # A solid analytical cylinder, two polygon prisms and a box have no tunnel.
    # A tubular prism and a pierced plate each have two opening rims but one tunnel.
    assert result["output"] == "0,0,0,0,1,1"


def test_real_sdk_round_proposals_keep_nonround_features_and_original(native_delete_receipts):
    result = native_delete_receipts["round"]["trial"]
    assert result["success"], (result.get("message"), result.get("output"))
    assert result["output"] == "1/0 1/1 0/2 ok"


def test_proposals_expose_the_measured_rims_separately_from_chord_displacement(native_delete_receipts):
    trial = native_delete_receipts["feature_measurements"]["measurements"]
    assert trial["success"], (trial.get("message"), trial.get("output"))
    assert trial["output"] == "bore4,bore8,stock13,stock20"


def test_reusable_skill_survey_measures_without_editing(native_delete_receipts):
    record = native_delete_receipts["skill_survey"]
    response = record["survey"]
    assert response["success"], (response.get("message"), response.get("output"))
    assert record["unchanged"]
    report = response["output"]
    assert "roundCandidates=3" in report and "outside=2" in report
    assert "bores=2" in report and "errors=0" in report
    assert "cylinders=" in report and "layers=" in report


def test_functional_assignments_preserve_identity_and_unselected_geometry(native_delete_receipts):
    report = native_delete_receipts["organization"]
    for stage in ("rows", "trial", "chosen", "check", "again"):
        assert report[stage]["success"], (stage, report[stage])
    assert report["detached"]["success"], report["detached"].get("message")
    assert report["detached"]["output"] == "same"
    assert "remaining=0" in report["rows"]["output"]
    assert "selected=5" in report["trial"]["output"] and "changed=0" in report["trial"]["output"]
    assert report["untouched"], report
    for stage in ("conflict", "blocked", "malformed", "stale", "retry"):
        assert "changed=0" in report[stage]["output"] and "refused" in report[stage]["output"]
    assert "changed=5" in report["chosen"]["output"], report["chosen"]
    assert "registered=5" in report["again"]["output"]
    assert report["retryClean"] and report["keptOther"]
    assert report["restored"] and report["retainedGeometry"]
    assert report["count"] == report["records"] == 4
    assert report["keptAttrs"] and report["keptHidden"] and report["keptPlot"]
    assert report["physical"] and report["guide"] and report["classified"] == 3
    layers = report["check"]["output"].splitlines()
    assert sum("::Vertical " in line for line in layers) == 3
    assert sum("Furniture finish" in line for line in layers) == 3
    assert any("Factory item 3" in line and "Furniture finish" not in line for line in layers)
    assert any("::Cabinet::Side" in line for line in layers)


def test_role_evidence_reports_contrasts_and_exceptions_without_changes(native_delete_receipts):
    result = native_delete_receipts["contrast"]["contrast"]
    assert result["success"], (result.get("message"), result.get("output"))
    assert native_delete_receipts["skill_survey"]["unchanged"]
    report = result["output"]
    assert "objects=7" in report and "errors=0" in report
    assert "Parent::Child" in report and "Point" in report
    assert "along=oblique" in report and "along=vertical" in report
    assert "passages=1" in report and "passages=0" in report
    assert "contrastLayers=1" in report and "nearest" in report
    assert "example=" in report


def test_contrast_samples_across_layers_and_resumes_without_duplicates(native_delete_receipts):
    page = native_delete_receipts["balanced"]
    for result in ("first", "tail", "focused"):
        assert page[result]["success"], page[result]
    first, tail, focused = (page[i]["output"] for i in ("first", "tail", "focused"))
    assert "Parent::Child" in first and "example=" in first
    assert first.count("example=") == 2
    assert "Parent::Child" in next(s for s in first.splitlines()[::-1] if "example=" in s)
    assert focused.count("example=") == 1 and "Parent::Child" in focused

    def ids(report):
        return re.findall(r"example=(\S+)", report)

    assert not set(ids(first)).intersection(ids(tail))
    assert set(ids(first + tail)) == set(ids(native_delete_receipts["contrast"]["contrast"]["output"]))


def test_trace_reports_end_leads_and_sections_with_mixed_selection(native_delete_receipts):
    sample = native_delete_receipts["trace"]
    result = sample["sampleTrace"]
    assert result["success"] and sample["unchanged"], result
    output = result["output"]
    assert sample["boxId"] in output and sample["cylinderId"] in output
    assert "Parent::Child" in output and "not found" in output and "Point" in output
    assert "axialZ=1" in output and "11x7" in output and "46x46" in output
    assert output.count("support leads") == 4


def test_trace_follows_a_unique_short_id_and_checks_only_overlapping_rounds(native_delete_receipts):
    sample = native_delete_receipts["roundmates"]
    result = sample["mates"]
    assert sample["make"]["success"] and result["success"], result
    text = result["output"]
    assert "stock D=16" in text and "bore D=18" in text and "radialGap=1 " in text
    assert "overlap=16" in text and text.count("radialGap=") == 1
    assert "not found 123" in text


def test_reusable_recovery_requires_current_family_keys_and_preserves_identity(native_delete_receipts):
    assert "batch" in native_delete_receipts, "reusable recovery program missing"
    batch = native_delete_receipts["batch"]
    for result in ("preview", "invalid", "one", "retry", "recheck"):
        assert batch[result]["success"], batch[result]
    preview = batch["preview"]["output"]
    assert "eligible=3" in preview and "changed=0" in preview and preview.count("key=") == 3
    plate = next(line for line in preview.splitlines() if "outer=0 bores=1" in line)
    assert "bores-only" in plate and "diameter=8" in plate
    assert "vertexError=" in plate and "sag=" in plate and "sides=20" in plate
    assert "stale" in batch["invalid"]["output"] and batch["unchanged"]
    assert "changed=1" in batch["one"]["output"] and batch["changed"] == 1
    assert batch["identitiesKept"] and batch["retryClean"]
    assert "stale" in batch["retry"]["output"] and "eligible=2" in batch["recheck"]["output"]


def test_recovery_excludes_locked_and_metadata_and_detects_stale_geometry(native_delete_receipts):
    assert "change_detected" in native_delete_receipts, "missing exchange probe"
    batch = native_delete_receipts["change_detected"]
    for result in ("extra", "preview", "shifted", "stale"):
        assert batch[result]["success"], batch[result]
    preview = batch["preview"]["output"]
    assert "eligible=2" in preview and "protected=2" in preview, preview
    assert "stale" in batch["stale"]["output"] and batch["unchanged"]


def test_skill_sample_replaces_only_approved_ids_in_synthetic_doc(native_delete_receipts):
    case = native_delete_receipts["skill_sample"]
    assert case["edit"]["success"], case["edit"]
    assert case["identitiesKept"] and case["changed"] == 3
    assert "roundCandidates=0" in case["check"]["output"]
