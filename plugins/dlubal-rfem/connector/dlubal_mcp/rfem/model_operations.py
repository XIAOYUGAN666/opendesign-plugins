"""Bounded RFEM operations without caller-supplied Python or filesystem methods."""

import json
import re
from typing import Annotated, Literal

from fastmcp.tools.tool import ToolResult
from google.protobuf.json_format import ParseDict, ParseError
from pydantic import BaseModel, ConfigDict, Field, JsonValue

from dlubal_mcp.core.off_loop import off_event_loop
from dlubal_mcp.core.product_execution import execution_response, read_application_info
from dlubal_mcp.rfem.execution import fingerprint
from dlubal_mcp.rfem.model_binding import bound_connection, canonical_guid

OBJECT_MODULES = {
    "Material": "structure_core",
    "CrossSection": "structure_core",
    "Node": "structure_core",
    "Line": "structure_core",
    "Member": "structure_core",
    "NodalSupport": "types_for_nodes",
    "StaticAnalysisSettings": "loading",
    "LoadCase": "loading",
    "NodalLoad": "loads",
    "MemberLoad": "loads",
}


class ModelObject(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal[
        "Material",
        "CrossSection",
        "Node",
        "Line",
        "Member",
        "NodalSupport",
        "StaticAnalysisSettings",
        "LoadCase",
        "NodalLoad",
        "MemberLoad",
    ]
    no: int = Field(ge=1, le=1_000_000, strict=True)
    fields: dict[str, JsonValue] = Field(default_factory=dict, max_length=128)


def prepare_objects(objects, rfem):
    """Construct and validate every protobuf before admitting any model writes."""
    prepared, seen = [], set()
    for item in objects:
        identity = (item.kind, item.no)
        if identity in seen or "no" in item.fields:
            raise ValueError("duplicate_object_number")
        seen.add(identity)
        if any(key.startswith("_") for key in item.fields):
            raise ValueError("private_field_denied")
        constructor = getattr(getattr(rfem, OBJECT_MODULES[item.kind]), item.kind)
        # Constructors are an explicit allowlist. SDK protobuf validation rejects
        # unknown fields, wrong scalar types, enum values and invalid structures.
        prepared.append(
            ParseDict(
                {"no": item.no, **item.fields},
                constructor(),
                ignore_unknown_fields=False,
            )
        )
    return prepared


def object_types(rfem):
    return {
        kind: rfem.ObjectType.Value(
            "OBJECT_TYPE_" + re.sub(r"(?<!^)(?=[A-Z])", "_", kind).upper()
        )
        for kind in OBJECT_MODULES
    }


class ObjectChange(ModelObject):
    action: Literal["create","update"]
    expected_digest: str | None = None


def object_snapshot(obj):
    from google.protobuf.json_format import MessageToDict
    fields = MessageToDict(obj,preserving_proto_field_name=True)
    return {"fields":fields, "digest":fingerprint(json.dumps(fields,sort_keys=True),None)}


def register_model_operations(mcp, session, manager, control=None, *, managed=False):
    @mcp.tool(
        annotations={"readOnlyHint": True},
        description="Verify the live RFEM API connection and read its version. No model or Python script is required. Does not disclose license identities.",
    )
    @off_event_loop
    def get_rfem_application_info() -> dict:
        return read_application_info(session, "rfem", control)

    @mcp.tool(
        description=(
            "Create a NEW RFEM model from bounded typed objects in dependency order. "
            "Does not execute Python, open files, delete objects or modify existing models. "
            "Use inspect_rfem_api for installed field names; fields use SDK SI units. "
            "z_axis explicitly sets and verifies the NEW model's axis before any objects are written. "
            "Requested objects matching RFEM defaults update those defaults within the new model only. "
            "The resulting model_guid identifies the new model. Partial writes remain on failure; "
            "query get_rfem_execution with the same caller-owned execution_id, never replay. "
            "Rigid support fields accept the SDK JSON string 'Infinity'. "
            "A CrossSection name RFEM rejects leaves no section behind; [cross-section] output lines "
            "report what RFEM stored. Ask the user before substituting a rejected or changed section."
        )
    )
    @off_event_loop
    def write_rfem_model(
        model_name: Annotated[str, Field(min_length=1, max_length=128)],
        objects: Annotated[list[ModelObject], Field(min_length=1, max_length=1000)],
        z_axis: Literal["up", "down"],
        execution_id: str | None = None,
        context_id: str = "",
    ) -> ToolResult:
        from dlubal.api import common, rfem

        try:
            payload = json.dumps(
                {
                    "model_name": model_name,
                    "z_axis": z_axis,
                    "objects": [o.model_dump() for o in objects],
                },
                sort_keys=True,
                allow_nan=False,
            )
            if len(payload.encode()) > 1024 * 1024:
                raise ValueError("model_request_too_large")
            prepared = prepare_objects(objects, rfem)

            def work(capture, record):
                with bound_connection(
                    session, common, None, record, capture.print
                ) as bound:
                    bound.create_model(name=model_name)
                    expected = getattr(
                        rfem.BaseData.GeneralSettings,
                        "GLOBAL_AXES_ORIENTATION_Z" + z_axis.upper(),
                    )
                    base_data = bound.get_base_data()
                    base_data.general_settings.global_axes_orientation = expected
                    bound.set_base_data(base_data=base_data)
                    if (
                        bound.get_base_data().general_settings.global_axes_orientation
                        != expected
                    ):
                        raise RuntimeError(
                            "New model axis orientation could not be verified; no objects were written"
                        )
                    defaults = {
                        (obj.object_type, obj.no, obj.parent_no)
                        for obj in bound.get_object_id_list().object_id
                    }
                    types = object_types(rfem)
                    for obj in prepared:
                        identity = (
                            types[obj.DESCRIPTOR.name],
                            obj.no,
                            getattr(obj, "load_case", 0),
                        )
                        if identity in defaults:
                            bound.update_object(obj)
                        else:
                            bound.create_object(obj)
                    capture.print(
                        f"Wrote {len(prepared)} objects with global Z axis {z_axis}. Calculation has not been requested."
                    )

            return execution_response(
                manager.submit(
                    execution_id,
                    context_id,
                    fingerprint("write_rfem_model:" + payload, None),
                    work,
                    details={"tool": "write_rfem_model"},
                )
            )
        except (ValueError, TypeError, ParseError) as exc:
            if managed and isinstance(exc, ParseError):
                return execution_response({
                    "state": "rejected",
                    "error": "Invalid object fields. Check field types with inspect_rfem_api.",
                })
            return execution_response({"state": "rejected", "error": str(exc)[:1024]})

    @mcp.tool(
        description=(
            "Calculate all loadings of one explicitly identified RFEM model. No Python or file access. "
            "Does not suppress RFEM warnings. A returned running/unknown status is not success; "
            "query get_rfem_execution by the exact execution_id. Read engineering results separately."
        )
    )
    @off_event_loop
    def calculate_rfem_model(
        model_guid: str,
        execution_id: str | None = None,
        context_id: str = "",
    ) -> ToolResult:
        from dlubal.api import common

        try:
            guid = canonical_guid(model_guid)

            def work(capture, record):
                with bound_connection(session, common, guid, record) as bound:
                    result = bound.calculate_all(skip_warnings=False)
                    if not result.succeeded:
                        raise RuntimeError(
                            "RFEM did not confirm a successful calculation. Inspect RFEM warnings."
                        )
                    capture.print(
                        "RFEM confirmed calculation success. Read results before drawing engineering conclusions."
                    )

            return execution_response(
                manager.submit(
                    execution_id,
                    context_id,
                    fingerprint("calculate_rfem_model:v1", guid),
                    work,
                    details={"tool": "calculate_rfem_model"},
                )
            )
        except ValueError as exc:
            return execution_response({"state": "rejected", "error": str(exc)[:1024]})

    @mcp.tool(annotations={"readOnlyHint":True,"destructiveHint":False},
              description="Read up to 100 typed RFEM objects and their update digests. Specify load_case for child objects.")
    @off_event_loop
    def read_rfem_objects(model_guid:str, refs:Annotated[list[ModelObject],Field(min_length=1,max_length=100)]) -> list[dict]:
        from dlubal.api import common, rfem
        requests=prepare_objects(refs,rfem)
        with bound_connection(session,common,canonical_guid(model_guid),lambda _:None) as app:
            return [object_snapshot(app.get_object(obj)) for obj in requests]

    @mcp.tool(description="Create or replace complete typed objects on one model. Updates require the matching digest from read_rfem_objects. Read back after partial failures.")
    @off_event_loop
    def edit_rfem_objects(model_guid:str,changes:Annotated[list[ObjectChange],Field(min_length=1,max_length=100)],execution_id:str,context_id:str="")->ToolResult:
        from dlubal.api import common, rfem
        guid=canonical_guid(model_guid)
        try:
            objects = prepare_objects(changes, rfem)
        except (ValueError, TypeError, ParseError):
            if not managed:
                raise
            return execution_response({
                "state": "rejected",
                "error": "Invalid object changes. Check object numbers and fields with inspect_rfem_api.",
            })
        key=fingerprint("edit:"+json.dumps([x.model_dump() for x in changes],sort_keys=True),guid)

        def work(capture,record):
            with bound_connection(session,common,guid,record) as app:
                types=object_types(rfem)
                ids={(item.object_type,item.no,item.parent_no) for item in app.get_object_id_list().object_id}
                for change,obj in zip(changes,objects):
                    exists=(types[change.kind],change.no,getattr(obj,"load_case",0)) in ids
                    if exists!=(change.action=="update"):
                        raise ValueError("Object identity conflict")
                    if exists and object_snapshot(app.get_object(obj))["digest"]!=change.expected_digest:
                        raise ValueError("Object changed")
                for change,obj in zip(changes,objects):
                    if change.action=="create":
                        app.create_object(obj)
                    else:
                        app.update_object(obj)
                    capture.print(f"{change.kind} {change.no} {object_snapshot(app.get_object(obj))['digest']}")
        return execution_response(
            manager.submit(
                execution_id, context_id, key, work, details={"tool": "edit_rfem_objects"}
            )
        )

    return ["write_rfem_model", "calculate_rfem_model", "get_rfem_application_info","read_rfem_objects","edit_rfem_objects"]
