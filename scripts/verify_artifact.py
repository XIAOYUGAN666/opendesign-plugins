"""Independent extracted-byte verification; no Connector private imports."""
import argparse
import ast
from bisect import bisect_left
import email.parser
import hashlib
import io
import json
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
import subprocess
import tempfile
import threading
import time
import tomllib
import zipfile

NAMESPACE = "io.github.xiaoyugan666.native"
MAX_ARCHIVE = 1024 * 1024 * 1024
MAX_FILE = 256 * 1024 * 1024

PROBE_PHASES = frozenset({"startup", "ready", "connect", "initialize", "listTools", "metadataCall", "runtime"})
SAFE_ERRORS = frozenset({"localResource", "unsafeArchivePath", "unsafeArchive", "outputMustBeFreshAndOutsideRepository", "missingSource", "reparseSource", "unsafeProviderModule", "rootChangedDuringBuild", "typedStagedCatalogMismatch", "invalidArtifact", "archiveReceiptMismatch", "releaseReceiptMismatch", "rootReleaseMismatch", "providerRootVersionMismatch", "providerRootInputsMismatch", "filesDigestMismatch", "invalidFileInventory", "fileDigestMismatch", "undeclaredFile", "toolCatalogDigestMismatch", "unsupportedPreviewNormalization", "startupDeclarationVersionMismatch", "sbomDigestMismatch", "riskEvidenceMismatch", "unknownBuildIdentityProfile", "buildIdentityMismatch", "sbomRuntimeMismatch", "stagedToolCatalogMismatch", "runtimeIsolationMismatch", "stagedProviderProbeFailed", "stagedProviderProbeTimeout", "providerReadyTimeout"}) | frozenset("stagedProviderProbeFailed_" + phase for phase in PROBE_PHASES)
BUILD_PHASE_ERRORS = frozenset({
    "nativeBindingMismatch", "runtimeDownloadFailed", "runtimeIntegrityFailed",
    "runtimeDependenciesFailed", "buildIdentityFailed", "nativeBuildFailed",
    "nativeProbeBuildFailed", "nativeProbeFailed", "stageConversionFailed",
    "providerStageFailed",
})


def safe_error_category(error):
    if isinstance(error, ValueError) and str(error) in SAFE_ERRORS:
        return str(error)
    if isinstance(error, subprocess.TimeoutExpired):
        return "buildStepTimeout"
    if isinstance(error, subprocess.CalledProcessError):
        diagnostic = error.stderr
        if isinstance(diagnostic, bytes):
            diagnostic = diagnostic.decode("utf-8", errors="replace")
        if isinstance(diagnostic, str) and len(diagnostic) <= 256:
            for category in BUILD_PHASE_ERRORS:
                if diagnostic.strip() == "artifactBuildFailed:" + category:
                    return category
        return "buildStepFailed"
    return "verificationFailed"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicateKey")
        result[key] = value
    return result


def read_json(data):
    def reject(_value):
        raise ValueError("invalidJsonConstant")
    return json.loads(data, object_pairs_hook=unique, parse_constant=reject)


def portable_stdio_commands(data: bytes) -> tuple[str, ...]:
    descriptor = read_json(data)
    if descriptor.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json":
        raise ValueError("invalidPortableMcpSchema")
    commands = []
    for server in descriptor["mcpServers"].values():
        command = server.get("command")
        args = server.get("args", [])
        if (
            set(server) - {"type", "command", "args"} or server.get("type") != "stdio"
            or not isinstance(command, str) or not command.startswith("./")
            or not isinstance(args, list) or any(not isinstance(item, str) for item in args)
        ):
            raise ValueError("invalidPortableMcpCommand")
        commands.append("/".join(safe_path(command[2:])))
    return tuple(commands)


def verify_tool_capabilities(entries: list, servers: dict, tools: list, *, timeouts: dict | None = None) -> None:
    """Cross-check signed references against the artifact's declared tools."""
    if timeouts and not timeouts.keys() <= servers.keys():
        raise ValueError("invalidConnectorTimeout")
    descriptors = {item["name"]: item for item in tools}
    capabilities = {(entry["server"], entry["tool"]): entry for entry in entries}
    seen = set()
    for entry in entries:
        key = (entry["server"], entry["tool"])
        if key in seen or key[0] not in servers or key[1] not in descriptors:
            raise ValueError("invalidToolCapability")
        seen.add(key)
        props = descriptors[key[1]]["inputSchema"].get("properties", {})
        files = entry.get("files", [])
        names = {ref["parameter"] for ref in files}
        if len(names) != len(files) or (files and servers[key[0]].get("type") != "stdio"):
            raise ValueError("invalidProjectReference")
        file_fields = names.copy()
        for ref in files:
            if ref.get("when"):
                if ref["when"]["parameter"] in file_fields or ref["access"] != "write":
                    raise ValueError("invalidProjectReference")
                names.add(ref["when"]["parameter"])
        if program := entry.get("program"):
            if program["parameter"] in names:
                raise ValueError("invalidProgramParameter")
            names.add(program["parameter"])
        receipt = entry.get("receipt") or {}
        if receipt.get("idParameter"):
            names.add(receipt["idParameter"])
        targets = list(entry.get("targets", []))
        if entry.get("instance"):
            targets.append(entry["instance"])
        for path in targets:
            head, dot, _ = path.partition(".")
            names.add(head)
            if dot and props.get(head, {}).get("type") in ("string", "integer", "number", "boolean"):
                raise ValueError("invalidToolTarget")
        mutates = entry.get("program") or any(ref["access"] == "write" for ref in files)
        if mutates and descriptors[key[1]].get("annotations", {}).get("readOnlyHint") is True:
            raise ValueError("contradictoryAccess")
        linked = set(entry.get("related", []))
        if query := receipt.get("queryTool"):
            other = capabilities.get((key[0], query), {}).get("receipt", {})
            if (
                other.get("queryTool") != query or not other.get("idParameter")
                or descriptors.get(query, {}).get("annotations", {}).get("readOnlyHint") is not True
            ):
                raise ValueError("invalidStatusQuery")
            linked.add(query)
        if not names.issubset(props) or not linked.issubset(descriptors):
            raise ValueError("unresolvedToolCapability")


def validate_setup_declaration(identity: dict, files: set[str]) -> None:
    extension = identity.get("extensions", {}).get("ai.opendesign.desktop", {})
    setup = extension.get("setup")
    if setup is None:
        return
    if (
        not isinstance(setup, dict) or not {"command", "args"} <= setup.keys()
        or setup.keys() - {"command", "args", "diagnostics", "credentialSlots", "settings"}
        or not isinstance(setup["command"], str) or not isinstance(setup["args"], list)
        or type(setup.get("diagnostics", False)) is not bool
    ):
        raise ValueError("invalidPortableSetup")
    if "settings" in setup and not isinstance(setup["settings"], dict):
        raise ValueError("invalidPortableSetup")
    declared = identity.get("extensions", {}).get("io.github.xiaoyugan666.native", {}).get("secretSlots", [])
    fields = {slot["fieldId"] for slot in declared}
    slots = setup.get("credentialSlots", {})
    if not isinstance(slots, dict) or any(
        step not in {"prepare", "diagnose"} or not isinstance(field, str)
        or field not in fields or (step == "diagnose" and setup.get("diagnostics") is not True)
        for step, field in slots.items()
    ):
        raise ValueError("invalidPortableSetup")
    command = "/".join(safe_path(setup["command"]))
    if command not in files or any(not isinstance(arg, str) for arg in setup["args"]):
        raise ValueError("missingPortableSetupCommand")


def safe_path(name):
    parts = name.split("/")
    if any(
        part in {"", ".", ".."} or part.endswith((".", " "))
        or PureWindowsPath(part).is_reserved()
        or any(c in '\\:*?"<>|' or ord(c) < 32 for c in part)
        for part in parts
    ):
        raise ValueError("unsafeArchivePath")
    return parts


LOCAL_FOLDERS = frozenset({
    ".git", ".venv", ".cache", ".mypy_cache", ".pytest_cache", ".ruff_cache",
    "__pycache__", "node_modules", "credentials",
})
LOCAL_SUFFIXES = frozenset({".key", ".pem", ".p12", ".pfx", ".pyc", ".pyo"})


def resource_path(name):
    """Only distributable resources may be copied from source directories."""
    parts = safe_path(name)
    for part in parts:
        key = part.casefold()
        if key in LOCAL_FOLDERS or key == ".env" or key.startswith(".env.") or Path(key).suffix in LOCAL_SUFFIXES:
            raise ValueError("localResource")
    return parts


def file_digest(path):
    with path.open("rb") as stream:
        return "sha256:" + hashlib.file_digest(stream, "sha256").hexdigest()


def extract(archive, root):
    if root.is_symlink() or root.is_junction() or any(root.iterdir()):
        raise ValueError("unsafeArchive")
    files, total = {}, 0
    with zipfile.ZipFile(archive) as source:
        for item in source.infolist():
            parts = safe_path(item.orig_filename)
            name = item.orig_filename.casefold()
            total += item.file_size
            if (
                name in files or item.is_dir() or item.flag_bits & 1
                or stat.S_IFMT(item.external_attr >> 16) not in (0, stat.S_IFREG)
                or (item.create_system == 0 and item.external_attr & stat.FILE_ATTRIBUTE_REPARSE_POINT)
                or item.file_size > MAX_FILE or total > MAX_ARCHIVE
            ):
                raise ValueError("unsafeArchive")
            files[name] = item, root.joinpath(*parts)
        names = sorted(files)
        for name in names:
            # Reject a file used as another member's parent in either order.
            index = bisect_left(names, name + "/")
            if index < len(names) and names[index].startswith(name + "/"):
                raise ValueError("unsafeArchive")
        for item, target in files.values():
            target.parent.mkdir(parents=True, exist_ok=True)
            with source.open(item) as stream, target.open("xb") as output:
                shutil.copyfileobj(stream, output, 256 * 1024)
                if output.tell() != item.file_size:
                    raise ValueError("unsafeArchive")


def extract_verified(archive, envelope, root):
    # Extract the same bytes that passed receipt validation even if the
    # candidate at its original path is replaced during verification.
    expected = envelope["byteLength"]
    if type(expected) is not int or not 0 < expected <= MAX_ARCHIVE:
        raise ValueError("archiveReceiptMismatch")
    with tempfile.SpooledTemporaryFile(max_size=8 * 1024 * 1024) as snapshot:
        hasher = hashlib.sha256()
        with archive.open("rb") as stream:
            while block := stream.read(256 * 1024):
                if snapshot.tell() + len(block) > expected:
                    raise ValueError("archiveReceiptMismatch")
                hasher.update(block)
                snapshot.write(block)
        if snapshot.tell() != expected or "sha256:" + hasher.hexdigest() != envelope["sha256"]:
            raise ValueError("archiveReceiptMismatch")
        snapshot.seek(0)
        extract(snapshot, root)


def validate(value, schema, definition=None):
    # Official validator, offline registry: unrecognized references fail closed.
    from jsonschema import FormatChecker, validators
    from referencing import Registry
    if definition:
        schema = {"$schema": schema.get("$schema", "https://json-schema.org/draft/2020-12/schema"), "$defs": schema["$defs"], "$ref": "#/$defs/" + definition}
    def deny(_uri):
        raise ValueError("externalSchemaReference")
    validator = validators.validator_for(schema)
    validator.check_schema(schema)
    checker = FormatChecker()
    # Width semantics extend the official format hook, never copied field schemas.
    def register_widths(node):
        if isinstance(node, dict):
            width = re.fullmatch(r"(u?)int(8|16|32|64)", str(node.get("format", "")))
            if width:
                bits = int(width[2])
                lower, upper = (0, 2**bits) if width[1] else (-2**(bits-1), 2**(bits-1))
                checker.checks(width[0])(lambda number, lower=lower, upper=upper: type(number) is int and lower <= number < upper)
            for child in node.values():
                register_widths(child)
        elif isinstance(node, list):
            for child in node:
                register_widths(child)
    register_widths(schema)
    validator(schema, registry=Registry(retrieve=deny), format_checker=checker).validate(value)


def release_identity(identity, *, release_sequence):
    # Publisher counter follows the exported ReleaseManifestV1 uint64 field.
    if type(release_sequence) is not int or not 1 <= release_sequence <= 2**64 - 1:
        raise ValueError("invalidReleaseSequence")
    native = identity["extensions"][NAMESPACE]
    keys = ("platform", "hostContract", "agentContract", "startupEnvelopeVersion", "entrypoint", "module", "components", "mcp", "software", "adapter", "configurationSchemaVersion")
    result = {k: native[k] for k in keys}
    if "native" in native:
        result["native"] = native["native"]
    result.update(manifestSchemaVersion=1, packageId=identity["name"], pluginVersion=identity["version"], releaseSequence=release_sequence, artifactVariantId=f"{native['platform']['os']}-{native['platform']['architecture']}-{native['software']['product']}-{native['software']['major']}")
    return result


def validate_configuration_declaration(schema):
    from jsonschema import validators
    validators.validator_for(schema).check_schema(schema)


# Runs inside the archive's embedded interpreter and imports only official clients.
# Connector startup is its public -m/anonymous-stdin interface, discovery standard MCP.
PROBE = r'''
import asyncio,json,os,socket,sys,uuid,platform
from pathlib import Path
from importlib.metadata import version
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.types import PaginatedRequestParams
import httpx2
from jsonschema import validators
from referencing import Registry
sys.stdout.reconfigure(encoding='utf-8')
probe_stage='startup'
async def main():
 global probe_stage
 root=Path(sys.argv[1]); release=json.loads((root/'release.json').read_text('utf-8'))
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
 connector='ci_'+uuid.uuid4().hex; token=uuid.uuid4().hex+uuid.uuid4().hex
 binding={'packageId':release['packageId'],'releaseDigest':'sha256:'+'0'*64,'connectorInstanceId':connector,'generation':1,'configurationRevision':1,'secretRevision':0}
 envelope={'schemaVersion':3,'mode':'metadata','binding':binding,'bind':{'host':'127.0.0.1','port':port,'path':'/mcp'},'bearerToken':token,'connectorBuildId':release['connectorBuildId'],'configuration':{},'secrets':[],'dataDirectory':None,'nativePeer':None}
 schema=json.loads((root/'startup-envelope.schema.json').read_text('utf-8'))
 validator=validators.validator_for(schema); validator.check_schema(schema)
 def deny(_uri): raise ValueError('externalSchemaReference')
 validator(schema,registry=Registry(retrieve=deny)).validate(envelope)
 env={k:os.environ[k] for k in ('SystemRoot','WINDIR','TEMP','TMP') if k in os.environ}
 process=await asyncio.create_subprocess_exec(sys.executable,'-I','-s','-B','-m',release['module'],cwd=root,env=env,stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
 try:
  process.stdin.write(json.dumps(envelope,separators=(',',':')).encode()+b'\n'); await process.stdin.drain()
  probe_stage='ready'
  try: ready=json.loads(await asyncio.wait_for(process.stdout.readline(),30))
  except TimeoutError: raise ValueError('providerReadyTimeout') from None
  expected={'schemaVersion':3,'kind':'ready','binding':binding,'connectorBuildId':release['connectorBuildId'],'port':port}
  if ready!=expected: raise ValueError('invalidReady')
  async def drain_lifecycle():
   sequence=0
   lifecycle=json.loads((root/'execution-status.schema.json').read_text('utf-8'))
   while True:
    line=await process.stdout.readline()
    if not line: return
    if len(line)>4096: raise ValueError('oversizedLifecycleFrame')
    frame=json.loads(line)
    validators.validator_for(lifecycle)(lifecycle,registry=Registry(retrieve=deny)).validate(frame)
    if frame.get('kind')!='status' or frame.get('generation')!=1 or frame.get('connectorInstanceId')!=connector or type(frame.get('sequence')) is not int or frame['sequence']<=sequence: raise ValueError('invalidLifecycleStatus')
    sequence=frame['sequence']
  drain=asyncio.create_task(drain_lifecycle())
  probe_stage='connect'
  async with httpx2.AsyncClient(headers={'Authorization':'Bearer '+token},trust_env=False) as http:
   async with streamable_http_client(f'http://127.0.0.1:{port}/mcp',http_client=http) as streams:
    async with ClientSession(streams[0],streams[1]) as client:
     probe_stage='initialize'
     await client.initialize(); declarations=[]; cursor=None; seen=set()
     probe_stage='listTools'
     while True:
      page=await client.list_tools(params=PaginatedRequestParams(cursor=cursor) if cursor else None)
      declarations.extend(t.model_dump(mode='json',by_alias=True,exclude_none=True) for t in page.tools)
      cursor=page.next_cursor
      if not cursor: break
      if cursor in seen or len(seen)>1024: raise ValueError('invalidToolPagination')
      seen.add(cursor)
     tools=sorted(declarations,key=lambda t:t['name'])
     if len({t['name'] for t in tools})!=len(tools): raise ValueError('duplicateToolIdentity')
     probe_stage='metadataCall'
     for tool in tools:
      result=await client.call_tool(tool['name'],{})
      if not getattr(result,'is_error',False): raise ValueError('metadataToolDispatched')
  probe_stage='runtime'
  if drain.done() and drain.exception(): raise drain.exception()
  print(json.dumps({'preview':{'normalizationVersion':1,'tools':tools},'ready':ready,'runtime':{'python':platform.python_version(),'architecture':platform.machine(),'isolated':sys.flags.isolated,'packages':{w['name']:version(w['name']) for w in json.loads((root/'runtime-lock.json').read_text('utf-8'))['wheels']},'executable':sys.executable}},ensure_ascii=False,separators=(',',':')))
 finally:
  if process.returncode is None: process.kill()
  await process.wait()
  if 'drain' in locals():
   drain.cancel()
   try: await drain
   except asyncio.CancelledError: pass
try:
 asyncio.run(asyncio.wait_for(main(),65))
except Exception as error:
 failure='providerReadyTimeout' if isinstance(error,ValueError) and str(error)=='providerReadyTimeout' else 'stagedProviderProbeTimeout' if isinstance(error,TimeoutError) else 'stagedProviderProbeFailed_'+probe_stage if probe_stage in {'startup','ready','connect','initialize','listTools','metadataCall','runtime'} else 'stagedProviderProbeFailed'
 print(json.dumps({'probeFailure':failure},separators=(',',':')))
 raise SystemExit(1) from None
'''


STDIO_PROBE = r'''
import asyncio
import json
import os
import platform
import sys
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import PaginatedRequestParams

async def probe():
    root = Path(sys.argv[1])
    release = json.loads((root / "release.json").read_bytes())
    servers = json.loads((root / "mcp.json").read_bytes())["mcpServers"]
    declaration, = servers.values()
    if declaration != {
        "type": "stdio",
        "command": "./" + release["entrypoint"],
        "args": ["-m", release["module"]],
    }:
        raise ValueError("invalidStdioDeclaration")
    with TemporaryDirectory(prefix="candidate-stdio-") as data:
        env = {key: os.environ[key] for key in ("SystemRoot", "WINDIR", "TEMP", "TMP") if key in os.environ}
        env["PLUGIN_DATA"] = data
        params = StdioServerParameters(
            command=sys.executable, args=["-I", "-B", *declaration["args"], "--metadata"],
            cwd=str(root), env=env,
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as client:
                await client.initialize()
                tools, seen = [], set()
                cursor = None
                while True:
                    page = await client.list_tools(params=PaginatedRequestParams(cursor=cursor) if cursor else None)
                    tools.extend(tool.model_dump(mode="json", by_alias=True, exclude_none=True) for tool in page.tools)
                    cursor = page.nextCursor
                    if cursor is None:
                        break
                    if cursor in seen or len(seen) >= 1024:
                        raise ValueError("invalidToolPagination")
                    seen.add(cursor)
                if len({tool["name"] for tool in tools}) != len(tools):
                    raise ValueError("duplicateToolIdentity")
                for tool in tools:
                    if (await client.call_tool(tool["name"], {})).isError is not True:
                        raise ValueError("metadataToolDispatched")
    locked = json.loads((root / "runtime-lock.json").read_bytes())
    return {
        "preview": {"normalizationVersion": 1, "tools": sorted(tools, key=lambda tool: tool["name"])},
        "runtime": {
            "python": platform.python_version(), "architecture": platform.machine(),
            "isolated": sys.flags.isolated, "executable": sys.executable,
            "packages": {wheel["name"]: version(wheel["name"]) for wheel in locked["wheels"]},
        },
    }

try:
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(asyncio.run(asyncio.wait_for(probe(), 65)), ensure_ascii=False))
except Exception:
    print(json.dumps({"probeFailure": "stagedProviderProbeFailed"}))
    raise SystemExit(1) from None
'''

def discover(root):
    environment = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "TEMP", "TMP") if k in os.environ}
    release = read_json((root / "release.json").read_bytes())
    executable = root.joinpath(*safe_path(release["entrypoint"]))
    probe = STDIO_PROBE if release["mcp"]["transport"] == "stdio" else PROBE
    process = subprocess.Popen([str(executable), "-I", "-s", "-B", "-c", probe, str(root)], cwd=root, env=environment, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    chunks = []
    oversized = threading.Event()
    def stop_tree():
        if process.poll() is None:
            subprocess.run([str(Path(environment["SystemRoot"]) / "System32/taskkill.exe"), "/F", "/T", "/PID", str(process.pid)], env=environment, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
    def read_output():
        length = 0
        while chunk := process.stdout.read(65536):
            length += len(chunk)
            if length > 16 * 1024 * 1024:
                oversized.set()
                stop_tree()
                break
            chunks.append(chunk)
    reader = threading.Thread(target=read_output, daemon=True)
    reader.start()
    try:
        process.wait(timeout=75)
    except subprocess.TimeoutExpired:
        stop_tree()
        process.wait(timeout=10)
        raise ValueError("stagedProviderProbeTimeout") from None
    finally:
        if process.poll() is None:
            stop_tree()
            process.wait(timeout=10)
        reader.join(timeout=10)
        process.stdout.close()
    if process.returncode or oversized.is_set() or reader.is_alive():
        try:
            failure = read_json(b"".join(chunks))
            if set(failure) == {"probeFailure"} and failure["probeFailure"] in ({"providerReadyTimeout", "stagedProviderProbeTimeout"} | {"stagedProviderProbeFailed_" + phase for phase in PROBE_PHASES}):
                raise ValueError(failure["probeFailure"])
        except (TypeError, KeyError, json.JSONDecodeError):
            pass
        raise ValueError("stagedProviderProbeFailed")
    return read_json(b"".join(chunks))


def verify_build_identity(root, module, identity, expected):
    """Rebuild a fixed public input profile from extracted bytes, never code."""
    if identity.get("profile") == "native-build-record-v1":
        return verify_native_build_identity(root, module, identity, expected)
    if set(identity) != {"profile", "files"} or identity["profile"] != "input-manifest-v1":
        raise ValueError("unknownBuildIdentityProfile")
    parts = module.split(".")
    if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", part) for part in parts):
        raise ValueError("unsafeProviderModule")
    base = root / "runtime/python/Lib/site-packages"
    for name in ("pyproject.toml", "uv.lock"):
        outer, embedded = root / name, base / name
        if not outer.is_file() or not embedded.is_file() or outer.read_bytes() != embedded.read_bytes():
            raise ValueError("providerRootInputsMismatch")
    source = base / parts[0]
    files = list(source.rglob("*.py")) + [base / "pyproject.toml", base / "uv.lock"]
    for name in ("runtime-lock.json", "release-input.json"):
        path = base / "packaging" / name
        if path.exists():
            files.append(path)
    manifest = {path.relative_to(base).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in files}
    if not list(source.rglob("*.py")) or identity["files"] != manifest or expected != digest(canonical(manifest)):
        raise ValueError("buildIdentityMismatch")


def verify_native_build_identity(root, module, identity, expected):
    """Verify public source records against deployed bytes; never execute them."""
    if identity != {"profile": "native-build-record-v1", "recordPath": "contracts/connector-build.json"}:
        raise ValueError("unknownBuildIdentityProfile")
    try:
        _verify_native_build_identity(root, module, expected)
    except (OSError, ValueError, TypeError, KeyError, SyntaxError, UnicodeError, RecursionError):
        raise ValueError("buildIdentityMismatch") from None


def _verify_native_build_identity(root, module, expected):
    parts = module.split(".")
    if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", part) for part in parts):
        raise ValueError("invalidModule")
    record = read_json((root / "contracts/connector-build.json").read_bytes())
    if set(record) != {"schemaVersion", "packageId", "releaseVersion", "providerSource", "contractSource", "buildInputs", "pythonRuntime", "native"} or record["schemaVersion"] != 1 or type(record["schemaVersion"]) is not int:
        raise ValueError("invalidRecord")
    plugin = read_json((root / "plugin.json").read_bytes())
    if record["packageId"] != plugin["name"] or record["releaseVersion"] != plugin["version"] or expected != digest(canonical(record)):
        raise ValueError("invalidRecordIdentity")
    native = record["native"]
    if set(native) != {"targetFrameworks", "pluginId", "inputs"} or native["targetFrameworks"] != ["net48", "net8.0"] or not re.fullmatch(r"[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}", native["pluginId"]):
        raise ValueError("invalidNativeRecord")

    def records(items):
        result, seen = {}, set()
        if not isinstance(items, list) or not items:
            raise ValueError("missingInputs")
        for item in items:
            if set(item) != {"path", "sha256"}:
                raise ValueError("invalidInput")
            path = item["path"]
            safe_path(path)
            if path.casefold() in seen or not re.fullmatch(r"sha256:[a-f0-9]{64}", item["sha256"]):
                raise ValueError("duplicateInput")
            seen.add(path.casefold())
            result[path] = item["sha256"]
        return result

    base = root / "runtime/python/Lib/site-packages"
    source = base / parts[0]
    actual = {}
    for path in sorted(source.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
            continue
        data = path.read_bytes()
        if path == source / "build_identity.py":
            text = data.decode("utf-8")
            tree = ast.parse(text)
            stores = [node for node in ast.walk(tree) if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and node.id == "CONNECTOR_BUILD_ID"]
            assignment = 'CONNECTOR_BUILD_ID = "' + expected + '"'
            if len(stores) != 1 or text.splitlines().count(assignment) != 1:
                raise ValueError("invalidBuildAssignment")
            data = text.replace(assignment, 'CONNECTOR_BUILD_ID = "<connector-build-id>"', 1).encode("utf-8")
        actual[path.relative_to(base).as_posix()] = digest(data)
    declared = records(record["providerSource"])
    if source / "build_identity.py" not in source.rglob("*.py") or declared != actual:
        raise ValueError("providerInputMismatch")
    actual_contracts = {path.relative_to(root).as_posix(): digest(path.read_bytes()) for path in sorted((root / "contracts").rglob("*.json")) if path.name not in {"connector-build.json", "tool-catalog.json"}}
    if records(record["contractSource"]) != actual_contracts:
        raise ValueError("contractInputMismatch")
    build_inputs = records(record["buildInputs"])
    native_inputs = records(native["inputs"])
    required = {"connector/pyproject.toml", "connector/uv.lock", "global.json", "connector/packaging/runtime-lock.json", "native/packages.lock.json", "native/package/manifest.yml"}
    projects = {name for name in native_inputs if re.fullmatch(r"native/[^/]+\.csproj", name)}
    if len(projects) != 1 or set(build_inputs) != required | projects or not all(name.startswith("native/") and (name.endswith(".cs") or name in projects or name in {"native/packages.lock.json", "native/package/manifest.yml"}) for name in native_inputs):
        raise ValueError("invalidInputSet")
    all_inputs = dict(build_inputs)
    for name, value in native_inputs.items():
        if name in all_inputs and all_inputs[name] != value:
            raise ValueError("conflictingInput")
        all_inputs[name] = value
    staged_inputs = {path.relative_to(root / "source-inputs").as_posix(): digest(path.read_bytes()) for path in (root / "source-inputs").rglob("*") if path.is_file()}
    if staged_inputs != all_inputs:
        raise ValueError("sourceInputMismatch")
    for name in ("pyproject.toml", "uv.lock"):
        original = root / "source-inputs/connector" / name
        if original.read_bytes() != (root / name).read_bytes() or original.read_bytes() != (base / name).read_bytes():
            raise ValueError("deployedInputMismatch")
    runtime_bytes = (root / "source-inputs/connector/packaging/runtime-lock.json").read_bytes()
    if runtime_bytes != (base / "packaging/runtime-lock.json").read_bytes():
        raise ValueError("runtimeInputMismatch")
    runtime = read_json(runtime_bytes)["python"]
    if record["pythonRuntime"] != {key: runtime[key] for key in ("version", "architecture", "byteLength", "sha256")}:
        raise ValueError("runtimeIdentityMismatch")
    effective = read_json((root / "runtime-lock.json").read_bytes())
    if set(effective) != {"schemaVersion", "python", "platform", "wheels", "native"} or effective["schemaVersion"] != 1 or type(effective["schemaVersion"]) is not int or effective["platform"] != "windows-x86_64-cp312" or effective["python"] != runtime:
        raise ValueError("effectiveRuntimeMismatch")
    frozen = tomllib.loads((base / "uv.lock").read_text("utf-8"))
    normalize = lambda name: re.sub(r"[-_.]+", "-", name).lower()
    project = tomllib.loads((base / "pyproject.toml").read_text("utf-8"))["project"]
    own_name, own_version = normalize(project["name"]), project["version"]
    own_lock = [p for p in frozen["package"] if normalize(p["name"]) == own_name]
    if own_version != record["releaseVersion"] or len(own_lock) != 1 or own_lock[0]["version"] != own_version or own_lock[0].get("source") != {"editable": "."}:
        raise ValueError("providerDistributionIdentityMismatch")
    installed = {}
    installed_tags = {}
    for path in base.glob("*.dist-info/METADATA"):
        metadata = email.parser.BytesParser().parsebytes(path.read_bytes())
        name, version = normalize(metadata["Name"]), metadata["Version"]
        if name in installed or not isinstance(version, str):
            raise ValueError("duplicateDistribution")
        installed[name] = version
        wheel_metadata = email.parser.BytesParser().parsebytes((path.parent / "WHEEL").read_bytes())
        installed_tags[name] = set(wheel_metadata.get_all("Tag", []))
        if name == own_name and (path.parent / "direct_url.json").exists():
            raise ValueError("privateProviderDistribution")
    if installed.pop(own_name, None) != own_version or installed_tags.pop(own_name, None) != {"py3-none-any"}:
        raise ValueError("providerDistributionMetadataMismatch")
    # The verifier runs in the locked Windows CP312 tool environment, not the
    # extracted Connector. Reuse public wheel rules rather than copy tag logic.
    from packaging.tags import sys_tags
    from packaging.utils import parse_wheel_filename
    target_tags = {tag: rank for rank, tag in enumerate(sys_tags())}
    selected = {}
    for wheel in effective["wheels"]:
        if set(wheel) != {"name", "version", "filename", "url", "byteLength", "sha256"} or wheel["name"] != normalize(wheel["name"]) or wheel["name"] in selected:
            raise ValueError("invalidRuntimeWheel")
        packages = [package for package in frozen["package"] if normalize(package["name"]) == wheel["name"] and package["version"] == wheel["version"]]
        if len(packages) != 1 or not any(wheel["url"] == candidate["url"] and wheel["sha256"] == candidate["hash"] and wheel["byteLength"] == candidate["size"] and wheel["filename"] == candidate["url"].rsplit("/", 1)[-1] for candidate in packages[0].get("wheels", [])):
            raise ValueError("unfrozenRuntimeWheel")
        candidates = []
        for candidate in packages[0].get("wheels", []):
            filename = candidate["url"].rsplit("/", 1)[-1]
            tags = parse_wheel_filename(filename)[3]
            matches = [target_tags[tag] for tag in tags if tag in target_tags]
            if matches:
                candidates.append((min(matches), filename))
        if not candidates or wheel["filename"] != min(candidates)[1] or {str(tag) for tag in parse_wheel_filename(wheel["filename"])[3]} != installed_tags.get(wheel["name"]):
            raise ValueError("runtimeWheelTargetMismatch")
        selected[wheel["name"]] = wheel["version"]
    if selected != installed:
        raise ValueError("installedRuntimeMismatch")


def native_runtime_packages(root, release, locked):
    """Native components contributed to the exact runtime package inventory."""
    native = release.get("native")
    if native is None:
        if locked.get("native", []) != []:
            raise ValueError("nativeArtifactMismatch")
        return set()
    try:
        path = native["relativePath"]
        data = root.joinpath(*safe_path(path)).read_bytes()
        expected_lock = [{"name": native["packageId"], "version": native["version"], "path": path, "sha256": native["sha256"]}]
        record = read_json((root / "contracts/connector-build.json").read_bytes())
        if locked.get("native") != expected_lock or digest(data) != native["sha256"] or record["native"]["pluginId"] != native["pluginId"] or record["native"]["targetFrameworks"] != ["net48", "net8.0"] or digest((root / "contracts/protocol.json").read_bytes()) != native["contractDigest"]:
            raise ValueError("invalidNativeBinding")
        # This checks container closure, not assembly semantics. The existing
        # trusted native verifier checks GUID/build metadata and capability.
        with tempfile.TemporaryDirectory(prefix="native-container-") as temporary:
            extracted = Path(temporary)
            extract(io.BytesIO(data), extracted)
            names = {p.relative_to(extracted).as_posix() for p in extracted.rglob("*") if p.is_file()}
            if "manifest.yml" not in names or not all(name == "manifest.yml" or re.fullmatch(r"(?:net48|net8\.0)/[^/]+\.(?:rhp|dll)", name) for name in names) or any(not any(name.startswith(target + "/") and name.endswith(".rhp") for name in names) for target in ("net48", "net8.0")):
                raise ValueError("invalidNativeMembers")
            if any(Path(name).name.casefold() in {"rhinocommon.dll", "rhino.ui.dll", "eto.dll", "grasshopper.dll", "gh_io.dll"} or (Path(name).name.casefold().startswith("eto.") and name.lower().endswith(".dll")) for name in names):
                raise ValueError("bundledSoftwareAssembly")
    except (OSError, ValueError, TypeError, KeyError, zipfile.BadZipFile):
        raise ValueError("nativeArtifactMismatch") from None
    return {(native["packageId"], native["version"], "NOASSERTION", native["sha256"][7:])}


def verify_artifact(archive: Path, receipt: Path, schema_bundle: Path, *, trusted_keys=None, unsigned_candidate=False) -> dict[str, str]:
    archive = archive.resolve(strict=True)
    if not 0 < archive.stat().st_size <= MAX_ARCHIVE:
        raise ValueError("invalidArtifact")
    signed = read_json(receipt.read_bytes())
    if unsigned_candidate:
        if "signature" in signed:
            raise ValueError("signedReceiptInUnsignedMode")
        shape = {**signed, "signature": ""}
    else:
        shape = signed
    contract = read_json((schema_bundle / "host-contract.v3.schema.json").read_bytes())
    validate(shape, contract, "SignedReleaseV1")
    if type(signed["notBefore"]) is not int or type(signed["expiresAt"]) is not int or signed["notBefore"] <= 0 or signed["expiresAt"] <= signed["notBefore"] or signed["revoked"] is not False:
        raise ValueError("invalidReceiptValidity")
    if not unsigned_candidate:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        key = (trusted_keys or {}).get(signed["publisherKeyId"])
        if key is None or not re.fullmatch(r"[a-f0-9]{128}", signed["signature"]):
            raise ValueError("untrustedReceipt")
        payload = {k: v for k, v in signed.items() if k != "signature"}
        Ed25519PublicKey.from_public_bytes(key).verify(bytes.fromhex(signed["signature"]), canonical({"signatureSchemaVersion": 1, **payload}))
        if not signed["notBefore"] <= int(time.time()) < signed["expiresAt"]:
            raise ValueError("receiptExpiredOrNotYetValid")
    with tempfile.TemporaryDirectory(prefix="artifact-verify-") as folder:
        root = Path(folder)
        extract_verified(archive, signed["archive"], root)
        descriptor = root / "mcp.json"
        if descriptor.is_file():
            for command in portable_stdio_commands(descriptor.read_bytes()):
                if not (root / command).is_file():
                    raise ValueError("missingPortableMcpCommand")
        if (root / "plugin.json").is_file():
            validate_setup_declaration(
                read_json((root / "plugin.json").read_bytes()),
                {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()},
            )
        release = read_json((root / "release.json").read_bytes())
        if release != signed["release"]:
            raise ValueError("releaseReceiptMismatch")
        validate(release, contract, "ReleaseManifestV1")
        identity = read_json((root / "plugin.json").read_bytes())
        validate(identity, read_json((schema_bundle / "agent-plugins-1.0.0.schema.json").read_bytes()))
        desktop_extension = identity.get("extensions", {}).get("ai.opendesign.desktop", {})
        if "fileOperations" in desktop_extension:
            raise ValueError("obsoleteFileOperations")
        agent_contract = read_json((schema_bundle / "agent-plugin-runtime.schema.json").read_bytes())
        for section in ("toolCapabilities", "guidance"):
            if section in desktop_extension:
                validate(desktop_extension[section], agent_contract[section])
        if "agents" in desktop_extension:
            agents = desktop_extension["agents"]
            validate(agents, agent_contract["pluginAgents"])
            paths = agents["files"]
            if len(set(paths)) != len(paths) or any(not root.joinpath(*safe_path(path)).is_file() for path in paths):
                raise ValueError("invalidPluginRoles")
        validate(identity["extensions"][NAMESPACE], read_json((schema_bundle / "host-native.schema.json").read_bytes()))
        for key, value in release_identity(identity, release_sequence=release["releaseSequence"]).items():
            if release.get(key) != value:
                raise ValueError("rootReleaseMismatch")
        project = tomllib.loads((root / "pyproject.toml").read_text("utf-8"))["project"]
        if project["version"] != identity["version"]:
            raise ValueError("providerRootVersionMismatch")
        inventory_bytes = (root / "files.json").read_bytes()
        inventory = read_json(inventory_bytes)
        if release["filesDigest"] != digest(inventory_bytes) or set(inventory) != {"schemaVersion", "files"} or inventory["schemaVersion"] != 1:
            raise ValueError("filesDigestMismatch")
        expected = {"files.json", "release.json"}
        for item in inventory["files"]:
            if set(item) != {"path", "byteLength", "sha256"} or item["path"] in expected:
                raise ValueError("invalidFileInventory")
            path = root.joinpath(*safe_path(item["path"]))
            if type(item["byteLength"]) is not int or path.stat().st_size != item["byteLength"] or file_digest(path) != item["sha256"]:
                raise ValueError("fileDigestMismatch")
            expected.add(item["path"])
        if {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()} != expected:
            raise ValueError("undeclaredFile")
        try:
            from .presentation_assets import validate_assets
        except ImportError:
            from presentation_assets import validate_assets
        validate_assets(root, identity)
        preview_bytes = (root / "tool-preview.json").read_bytes()
        preview = read_json(preview_bytes)
        if canonical(preview) != preview_bytes or release["toolCatalogDigest"] != digest(preview_bytes):
            raise ValueError("toolCatalogDigestMismatch")
        preview_schema = read_json((root / "tool-preview.schema.json").read_bytes())
        validate(preview, preview_schema)
        if "toolCapabilities" in desktop_extension:
            verify_tool_capabilities(
                desktop_extension["toolCapabilities"].get("tools", []),
                read_json((root / "mcp.json").read_bytes())["mcpServers"],
                preview["tools"],
                timeouts=desktop_extension["toolCapabilities"].get("timeouts"),
            )
        if preview_schema["properties"]["normalizationVersion"].get("const") != 1:
            raise ValueError("unsupportedPreviewNormalization")
        configuration = read_json(root.joinpath(*safe_path(identity["extensions"][NAMESPACE]["configurationSchemaPath"])).read_bytes())
        validate_configuration_declaration(configuration)
        if release["mcp"]["transport"] != "stdio":
            startup = read_json((root / "startup-envelope.schema.json").read_bytes())
            from jsonschema import validators
            validators.validator_for(startup).check_schema(startup)
            version = startup.get("properties", {}).get("schemaVersion", {})
            if release["startupEnvelopeVersion"] != 3 or version.get("minimum") != 3 or version.get("maximum") != 3:
                raise ValueError("startupDeclarationVersionMismatch")
        if release["sbomDigest"] != digest((root / "sbom.spdx.json").read_bytes()):
            raise ValueError("sbomDigestMismatch")
        risk = read_json((root / "risk-review.json").read_bytes())
        validate(risk, read_json((root / "risk-review.schema.json").read_bytes()))
        module = release["module"].split(".")
        if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", part) for part in module):
            raise ValueError("unsafeProviderModule")
        source_root = root / "runtime/python/Lib/site-packages" / module[0]
        embedded_input = source_root.parent / "packaging/release-input.json"
        if embedded_input.exists():
            expected_input = {"generatedFrom": "../plugin.json", "rootSha256": digest((root / "plugin.json").read_bytes()), "releaseIdentity": release_identity(identity, release_sequence=release["releaseSequence"])}
            if embedded_input.read_bytes() != canonical(expected_input):
                raise ValueError("providerRootInputsMismatch")
        sources = [{"path": p.relative_to(source_root).as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(source_root.rglob("*.py"))]
        if not sources or risk["sourceFiles"] != sources or risk["sourceDigest"] != digest(canonical(sources)) or risk["connectorBuildId"] != release["connectorBuildId"] or risk["previewDigest"] != release["toolCatalogDigest"] or risk["status"] not in {"pending-review/internal-fixture-only", "pending-review/connector-candidate"} or risk["engineeringAcceptance"] != "not-performed":
            raise ValueError("riskEvidenceMismatch")
        if "buildIdentity" in risk:
            verify_build_identity(root, release["module"], risk["buildIdentity"], release["connectorBuildId"])
        elif risk["connectorBuildId"] != digest(canonical(sources)):
            raise ValueError("buildIdentityMismatch")
        locked = read_json((root / "runtime-lock.json").read_bytes())
        sbom = read_json((root / "sbom.spdx.json").read_bytes())
        expected_packages = {(x["name"], x["version"], x["url"], x["sha256"][7:]) for x in locked["wheels"]}
        expected_packages.add(("python", "3.12.10", locked["python"]["url"], locked["python"]["sha256"][7:]))
        expected_packages.add((identity["name"], identity["version"], "NOASSERTION", release["connectorBuildId"][7:]))
        expected_packages.update(native_runtime_packages(root, release, locked))
        actual_packages = {(x["name"], x["versionInfo"], x["downloadLocation"], x["checksums"][0]["checksumValue"]) for x in sbom["packages"]}
        if sbom["name"] != identity["name"] or len(sbom["packages"]) != len(expected_packages) or actual_packages != expected_packages or any(x["checksums"][0]["algorithm"] != "SHA256" for x in sbom["packages"]):
            raise ValueError("sbomRuntimeMismatch")
        observed = discover(root)
        if observed["preview"] != preview:
            raise ValueError("stagedToolCatalogMismatch")
        if release["mcp"]["transport"] != "stdio":
            validate(observed["ready"], read_json((root / "execution-status.schema.json").read_bytes()))
        runtime = observed["runtime"]
        if runtime["python"] != "3.12.10" or runtime["architecture"].upper() != "AMD64" or runtime["isolated"] != 1 or runtime["packages"] != {w["name"]:w["version"] for w in locked["wheels"]} or not Path(runtime["executable"]).is_relative_to(root):
            raise ValueError("runtimeIsolationMismatch")
    return {"archiveDigest": signed["archive"]["sha256"], "filesDigest": release["filesDigest"], "toolCatalogDigest": release["toolCatalogDigest"], "verification": "unsigned-candidate" if unsigned_candidate else "signed-receipt"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("schema_bundle", type=Path)
    parser.add_argument("--unsigned", action="store_true")
    parser.add_argument("--public-key", help="Caller-controlled raw Ed25519 public key hex")
    parser.add_argument("--key-id")
    args = parser.parse_args()
    try:
        keys = {args.key_id: bytes.fromhex(args.public_key)} if args.public_key and args.key_id else None
        print(canonical(verify_artifact(args.archive, args.receipt, args.schema_bundle, trusted_keys=keys, unsigned_candidate=args.unsigned)).decode())
    except Exception as error:
        parser.exit(1, "artifactVerificationFailed:" + safe_error_category(error) + "\n")


if __name__ == "__main__":
    main()
