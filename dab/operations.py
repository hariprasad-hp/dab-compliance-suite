from schema import dab_response_validator
from time import sleep
import dab_tester
from dab_tester import YesNoQuestion, Default_Validations, log
import jsons
from packaging.version import Version, InvalidVersion
from util.enforcement_manager import EnforcementManager

# Expected DAB operations per spec version (excludes operations/list itself per DAB spec §5.1).
REQUIRED_OPERATIONS_20 = [
    "applications/list",
    "applications/launch",
    "applications/launch-with-content",
    "applications/get-state",
    "applications/exit",
    "device/info",
    "system/restart",
    "system/settings/list",
    "system/settings/get",
    "system/settings/set",
    "input/key/list",
    "input/key-press",
    "input/long-key-press",
    "output/image",
    "device-telemetry/start",
    "device-telemetry/stop",
    "app-telemetry/start",
    "app-telemetry/stop",
    "health-check/get",
    "voice/list",
    "voice/set",
    "voice/send-audio",
    "voice/send-text",
]

REQUIRED_OPERATIONS_21 = REQUIRED_OPERATIONS_20 + [
    "applications/install",
    "applications/uninstall",
    "applications/clear-data",
    "applications/install-from-app-store",
    "system/power-mode/get",
    "system/power-mode/set",
    "system/factory-reset",
    "system/network-reset",
    "system/logs/start-collection",
    "system/logs/stop-collection",
    "content/search",
    "content/recommendations",
    "content/open",
]


def _expected_operations_for_version(version: str):
    try:
        is_21 = Version(str(version)) >= Version("2.1")
    except InvalidVersion:
        is_21 = str(version) == "2.1"
    return REQUIRED_OPERATIONS_21 if is_21 else REQUIRED_OPERATIONS_20


def list(test_result, durationInMs=0, expectedLatencyMs=0):
    try:
        dab_response_validator.validate_list_supported_operation_response_schema(test_result.response)
    except Exception as error:
        print("Schema error:", error)
        log(test_result, f"operations/list FAILED — Schema validation error: {error}")
        return False
    response = jsons.loads(test_result.response)
    if response['status'] != 200:
        return False
    operations = response.get('operations') or []
    EnforcementManager().add_supported_operations(operations)

    version = getattr(dab_tester, "DAB_VERSION", None) or "2.0"
    expected_ops = _expected_operations_for_version(version)
    returned_ops = {op.strip() for op in operations if isinstance(op, str) and op.strip()}
    missing = [op for op in expected_ops if op not in returned_ops]

    sleep(0.1)
    latency_ok = Default_Validations(test_result, durationInMs, expectedLatencyMs)
    if missing:
        log(
            test_result,
            f"operations/list (DAB {version}) FAILED — Missing {len(missing)} expected operation(s): [{', '.join(missing)}]",
        )
        log(
            test_result,
            f"Reason: All DAB {version} spec operations are expected in operations/list. "
            f"If any operation is intentionally unsupported by the device, provide justification and ensure it returns status 501.",
        )
        return False
    return latency_ok
