from schema import dab_response_validator
from time import sleep
from dab_tester import YesNoQuestion, Default_Validations, log
from util.enforcement_manager import EnforcementManager
import json

MANDATORY_KEYS = [
    "KEY_HOME",
    "KEY_UP",
    "KEY_DOWN",
    "KEY_LEFT",
    "KEY_RIGHT",
    "KEY_ENTER",
    "KEY_BACK",
]

class KeyList:
    key_list = []

def key_press(test_result, durationInMs=0, expectedLatencyMs=None):
    try:
        dab_response_validator.validate_dab_response_schema(test_result.response)
    except Exception as error:
        print("Schema error:", error)
        return False
    request = json.loads(test_result.request)
    response  = json.loads(test_result.response)
    # No list available, assuming everything is required.
    if len(KeyList.key_list) <=0:
        if response['status'] != 200:
            return False
    else:
        if request['keyCode'] in KeyList.key_list:
            if response['status'] != 200:
                return False
        else:
            if response['status'] != 501:
                return False
    sleep(1)

    # Remove YesNoQuestion → directly validate
    if isinstance(expectedLatencyMs, int):
        return Default_Validations(test_result, durationInMs, expectedLatencyMs)
    else:
        return True
    
def long_key_press(test_result, durationInMs=0, expectedLatencyMs=None):
    try:
        dab_response_validator.validate_dab_response_schema(test_result.response)
    except Exception as error:
        print("Schema error:", error)
        return False
    request = json.loads(test_result.request)
    response  = json.loads(test_result.response)
    # No list available, assuming everything is required.
    if len(KeyList.key_list) <=0:
        if response['status'] != 200:
            return False
    else:
        if request['keyCode'] in KeyList.key_list:
            if response['status'] != 200:
                return False
        else:
            if response['status'] != 501:
                return False

    sleep(1)
    # Remove YesNoQuestion → directly validate
    if isinstance(expectedLatencyMs, int):
        return Default_Validations(test_result, durationInMs, expectedLatencyMs)
    else:
        return True

def list(test_result, durationInMs=0, expectedLatencyMs=0):
    try:
        dab_response_validator.validate_key_list_schema(test_result.response)
    except Exception as error:
        print("Schema error:", error)
        log(test_result, f"input/key/list FAILED — Schema validation error: {error}")
        return False
    response = json.loads(test_result.response)
    if response['status'] != 200:
        return False
    key_codes = response.get('keyCodes') or []
    if len(key_codes) <= 0:
        log(test_result, "input/key/list FAILED — Returned empty keyCodes list.")
        return False
    KeyList.key_list = key_codes
    EnforcementManager().add_supported_keys(KeyList.key_list)

    key_set = {k.strip() for k in key_codes if isinstance(k, str) and k.strip()}
    missing_keys = [k for k in MANDATORY_KEYS if k not in key_set]

    sleep(0.1)
    latency_ok = Default_Validations(test_result, durationInMs, expectedLatencyMs)
    if missing_keys:
        log(
            test_result,
            f"input/key/list FAILED — Missing {len(missing_keys)} mandatory key(s): [{', '.join(missing_keys)}]",
        )
        log(
            test_result,
            "Reason: Mandatory navigation keys are expected in input/key/list. "
            "If any key is intentionally unsupported by the device, provide justification and ensure input/key-press returns status 501.",
        )
        return False
    return latency_ok
