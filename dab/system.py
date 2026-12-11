from time import sleep
from dab_tester import YesNoQuestion, Default_Validations, log
import jsons
from jsonschema import validators as jsonschema_validators
from packaging.version import Version, InvalidVersion
from schema import dab_response_validator
from util.enforcement_manager import EnforcementManager
from logger import LOGGER
from schema import list_system_settings_schema_20, list_system_settings_schema_21
import dab_tester

def restart(test_result, durationInMs=0,expectedLatencyMs=0):
    try:
        dab_response_validator.validate_dab_response_schema(test_result.response)
    except Exception as error:
        print("Schema error:", error)
        return False
    response  = jsons.loads(test_result.response)
    if response['status'] != 200:
        return False
    LOGGER.info("system/restart issued. Device will reboot; subsequent preflight health-check will wait for readiness.")
    return YesNoQuestion(test_result, "Device re-started?")

def settings_get(test_result, durationInMs=0,expectedLatencyMs=0):
    try:
        dab_response_validator.validate_get_system_settings_response_schema(test_result.response)
    except Exception as error:
        print("Schema error:", error)
        return False
    response  = jsons.loads(test_result.response)
    if response['status'] != 200:
        return False
    sleep(0.1)
    return Default_Validations(test_result, durationInMs, expectedLatencyMs)

def settings_set(test_result, durationInMs=0,expectedLatencyMs=0):
    try:
        dab_response_validator.validate_set_system_settings_response_schema(test_result.response)
    except Exception as error:
        print("Schema error:", error)
        return False
    response = jsons.loads(test_result.response)
    if response['status'] != 200:
        return False
    sleep(0.1)
    return Default_Validations(test_result, durationInMs, expectedLatencyMs)

def settings_list(test_result, durationInMs=0, expectedLatencyMs=0):
    try:
        response = jsons.loads(test_result.response)
    except Exception as error:
        LOGGER.warn(f"system/settings/list: JSON parse error: {error}")
        try:
            test_result.logs.append(f"system/settings/list: JSON parse error: {error}")
        except Exception:
            pass
        EnforcementManager().set_supported_settings(None)
        return False

    # Update supported settings map regardless; callers can decide how to use it
    EnforcementManager().set_supported_settings(response)

    status = response.get("status")
    if status != 200:
        msg = f"system/settings/list returned status {status}; skipping required-fields check."
        try:
            LOGGER.result(msg)
        finally:
            try:
                test_result.logs.append(msg)
            except Exception:
                pass
        return False
    # Determine DAB version and version-filtered spec schema (2.1 settings are never checked on 2.0)
    version = getattr(dab_tester, "DAB_VERSION", None) or "2.0"
    try:
        is_21 = Version(str(version)) >= Version("2.1")
    except InvalidVersion:
        is_21 = str(version) == "2.1"
    schema = list_system_settings_schema_21 if is_21 else list_system_settings_schema_20
    required_settings = [k for k in schema.get("required", []) if k != "status"]

    # Check missing settings and settings explicitly claimed as not supported for this DAB version
    missing = []
    unsupported = []
    for key in required_settings:
        if key not in response:
            missing.append(key)
            continue
        val = response[key]
        if isinstance(val, bool) and val is False:
            unsupported.append(f"{key} (false)")
        elif isinstance(val, list) and len(val) == 0:
            unsupported.append(f"{key} ([])")
        elif (
            isinstance(val, dict)
            and "min" in val
            and "max" in val
            and isinstance(val["min"], (int, float))
            and isinstance(val["max"], (int, float))
            and val["min"] >= val["max"]
        ):
            unsupported.append(f"{key} (min={val['min']}, max={val['max']})")

    # Validate non-required schema criteria (field types/structure) for the active DAB version
    schema_errors = []
    try:
        validator_cls = jsonschema_validators.validator_for(schema)
        validator = validator_cls(schema)
        for err in validator.iter_errors(response):
            if err.validator == "required":
                continue
            path = ".".join(str(p) for p in err.path)
            schema_errors.append(f"{path}: {err.message}" if path else err.message)
    except Exception as error:
        schema_errors.append(str(error))

    sleep(0.1)
    latency_ok = Default_Validations(test_result, durationInMs, expectedLatencyMs)

    if missing or unsupported or schema_errors:
        log(
            test_result,
            f"system/settings/list (DAB {version}) FAILED — Response does not satisfy DAB {version} spec criteria.",
        )
        if missing:
            log(test_result, f"  Missing setting(s) ({len(missing)}): [{', '.join(missing)}]")
        if unsupported:
            log(test_result, f"  Claimed as not supported ({len(unsupported)}): [{', '.join(unsupported)}]")
        if schema_errors:
            log(test_result, f"  Schema validation error(s): [{'; '.join(schema_errors)}]")
        log(
            test_result,
            f"Reason: All DAB {version} spec settings are expected in system/settings/list. "
            f"If any setting is intentionally unsupported by the device, provide justification and ensure system/settings/set returns status 501.",
        )
        return False

    return latency_ok

def start_log_collection(test_result, durationInMs=0, expectedLatencyMs=0):
    try:
        dab_response_validator.validate_start_log_collection_response_schema(test_result.response)
    except Exception as error:
        print("Schema error:", error)
        return False
    response = jsons.loads(test_result.response)
    if response['status'] != 200:
        return False
    sleep(0.1)
    return Default_Validations(test_result, durationInMs, expectedLatencyMs)

def stop_log_collection(test_result, durationInMs=0, expectedLatencyMs=0):
    try:
        dab_response_validator.validate_stop_log_collection_response_schema(test_result.response)
    except Exception as error:
        print("Schema error:", error)
        return False
    response = jsons.loads(test_result.response)
    if response['status'] != 200:
        return False
    sleep(0.1)
    return Default_Validations(test_result, durationInMs, expectedLatencyMs)


def power_mode_get(test_result, durationInMs=0, expectedLatencyMs=0):
    try:
        dab_response_validator.validate_power_mode_get_response_schema(test_result.response)
    except Exception as error:
        print("Schema error:", error)
        return False
    response = jsons.loads(test_result.response)
    if response['status'] != 200:
        return False
    sleep(0.1)
    return Default_Validations(test_result, durationInMs, expectedLatencyMs)

def power_mode_set(test_result, durationInMs=0, expectedLatencyMs=0):
    try:
        dab_response_validator.validate_power_mode_set_response_schema(test_result.response)
    except Exception as error:
        print("Schema error:", error)
        return False
    response = jsons.loads(test_result.response)
    if response['status'] != 200:
        return False
    sleep(0.1)
    return Default_Validations(test_result, durationInMs, expectedLatencyMs)
