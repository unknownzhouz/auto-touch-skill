#!/usr/bin/env python3
"""自动按键点击 Skill tooling: doctor / devices / info / init / packages / capture / crop / dump-ui / patch / validate / pack."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SKILL_VERSION = "1.1.0"

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))
from schema_check import load_schema, validate_schema  # noqa: E402
PROTOCOL_VERSION = "1.1"
OCR_MODE_TEXT = frozenset({"A", "B", "D"})
OCR_MODE_EXTRACT = frozenset({"A", "B", "C", "D"})
SUPPORTED_PROTOCOLS = frozenset({PROTOCOL_VERSION})
OPEN_ACTION_TYPES = frozenset(
    {
        "empty",
        "click",
        "swipe",
        "gesture",
        "inputText",
        "openApp",
        "closeApp",
        "key",
        "toast",
        "clickImage",
        "clickContinue",
        "clickArea",
        "clickAreaRandom",
        "gestureMulti",
        "clickText",
        "clickColor",
        "clickNode",
        "scrollRow",
        "openWeb",
        "openWeMiniApp",
        "volume",
        "vibrate",
        "variable",
        "extract",
        "http",
        "script",
        # 本次开放
        "slide",
        "mergeSlide",
        "clickFeature",
        "gestureGroup",
        "globalMonitor",
        "listenNotify",
        "countdown",
        "multiJump",
        "dialogTip",
        "excelRead",
        "excelWrite",
        "email",
        "shareFile",
        "playSound",
        "ai",
    }
)
NODE_DEPTH_RE = re.compile(r"^\d+(?:-\d+)?$")
VAR_INTERP_RE = re.compile(r"@\{([^{}]+)\}")
KEY_CODES = frozenset(
    {
        "back",
        "home",
        "recents",
        "screenshot",
        "notifications",
        "quickSettings",
        "powerDialog",
        "lock",
    }
)
ID_RE = re.compile(r"^(act|grp)_([a-z][a-z0-9_]{0,31}|[1-9][0-9]{0,8})$")
ACT_ID_RE = re.compile(r"^act_([a-z][a-z0-9_]{0,31}|[1-9][0-9]{0,8})$")
GRP_ID_RE = re.compile(r"^grp_([a-z][a-z0-9_]{0,31}|[1-9][0-9]{0,8})$")
IMAGE_PATH_RE = re.compile(r"^images/[a-z0-9_]+\.png$")
FILE_PATH_RE = re.compile(r"^files/[a-z0-9_./-]+$")
VAR_ID_RE = re.compile(r"^var_[a-z][a-z0-9_]{0,31}$")
TG_ID_RE = re.compile(r"^tg_[a-z][a-z0-9_]{0,31}$")
COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
BOUNDS_RE = re.compile(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]")
FOCUS_RE = re.compile(r"mCurrentFocus=Window\{[^ ]+ [^ ]+ ([A-Za-z0-9._]+)/")
FOCUSED_APP_RE = re.compile(r"mFocusedApp=ActivityRecord\{[^ ]+ [^ ]+ ([A-Za-z0-9._]+)/")
MAX_GESTURE_MS = 60_000
MAX_TOAST_MS = 60_000
MIN_AREA_STEP = 1
DEFAULT_CLICK_INTERVAL_MS = 100
DEFAULT_CLICK_DURATION_MS = 80
DEFAULT_SWIPE_DURATION_MS = 1000
DEFAULT_GESTURE_DURATION_MS = 400
DEFAULT_IMAGE_THRESHOLD = 0.85
DEFAULT_CLICK_COLOR_THRESHOLD = 0.95
DEFAULT_CONDITION_COLOR_THRESHOLD = 0.85
DEFAULT_CHECK_COUNT = 1
DEFAULT_CHECK_INTERVAL_MS = 500
DEFAULT_SCRIPT_TIMEOUT_MS = 30_000
DEFAULT_VIBRATE_DURATION_MS = 1000
DEFAULT_VIBRATE_COUNT = 1
DEFAULT_VIBRATE_INTERVAL_MS = 100
MAX_SCRIPT_CHARS = 32 * 1024
MAX_RESOLUTION_WIDTH = 9_999
MAX_RESOLUTION_HEIGHT = 9_999
MAX_HTTP_TIMEOUT_MS = 50_000
WARN_IMAGE_BYTES = 2_000_000
DEFAULT_RETRY_INTERVAL_MS = 100
FLOW_TYPES = frozenset({"next", "stop", "pause", "goto"})
MONITOR_FLOW_TYPES = FLOW_TYPES | {"stopMonitor"}
POINT_TYPES = frozenset({"fixed", "var", "move", "image", "text", "color", "node"})
AI_PROVIDERS = ("deepseek", "glm", "doubao", "qwen", "kimi", "custom")
AI_FORMATS = ("openai", "claude", "gemini", "openaiResponses")
MAX_PLAY_SOUND_PRESET = 5
COMMON_KEYS = frozenset(
    {"itemType", "id", "name", "delayMs", "loop", "onSuccess", "onFail", "enabled", "when"}
)
RETRY_KEYS = frozenset({"checkCount", "checkIntervalMs", "duration"})
NODE_KEYS = frozenset(
    {"packageName", "nodeClass", "nodeId", "nodeText", "textMatch", "nodeDesc", "nodeDepth", "nodeIndex"}
)
SEARCH_REGION_KEYS = frozenset({"searchRegion", "searchRegionVar"})
ARRAY_INDEX_KEYS = frozenset({"arrayIndex", "arrayIndexVar"})
VAR_TYPES = frozenset(
    {"text", "number", "position", "area", "picture", "textArray", "numberArray", "time", "timeNow"}
)
TIME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}( \d{2}:\d{2}:\d{2})?|\d{2}:\d{2}:\d{2})$")
ACTION_KEYS: dict[str, frozenset[str]] = {
    "empty": frozenset(),
    "click": frozenset({"x", "y", "varId", "duration"}),
    "swipe": frozenset({"startX", "startY", "endX", "endY", "startVarId", "endVarId", "duration", "startHoldMs", "endHoldMs"}),
    "gesture": frozenset({"points", "duration", "reverse"}),
    "inputText": frozenset({"text", "textGroup", "varId", "replace"}) | ARRAY_INDEX_KEYS,
    "openApp": frozenset({"packageName", "appName"}),
    "closeApp": frozenset({"packageName", "appName"}),
    "key": frozenset({"keyCode", "count", "intervalMs"}),
    "toast": frozenset({"text", "durationMs", "waitFinish"}),
    "clickImage": frozenset({"imagePath", "varId", "threshold"}) | SEARCH_REGION_KEYS | RETRY_KEYS,
    "clickContinue": frozenset({"x", "y", "varId", "clickCount", "intervalMs", "duration"}),
    "clickArea": frozenset({"region", "stepX", "stepY", "intervalMs", "duration"}),
    "clickAreaRandom": frozenset({"region", "varId", "clickCount", "intervalMs", "duration"}),
    "gestureMulti": frozenset({"fingers"}),
    "clickText": frozenset({"text", "varId", "source", "matchMode", "matchIndex", "ocrMode"}) | SEARCH_REGION_KEYS | RETRY_KEYS,
    "clickColor": frozenset({"color", "threshold", "x", "y"}) | SEARCH_REGION_KEYS | RETRY_KEYS,
    "clickNode": NODE_KEYS | frozenset({"clickMode"}) | SEARCH_REGION_KEYS | RETRY_KEYS,
    "scrollRow": frozenset(
        {"packageName", "nodeClass", "nodeId", "nodeDepth", "nodeIndex", "scrollType", "direction", "row", "varId", "scrollInterval"}
    ),
    "openWeb": frozenset({"url", "varId"}) | ARRAY_INDEX_KEYS,
    "openWeMiniApp": frozenset({"appId", "appName"}),
    "volume": frozenset({"mode", "percent"}),
    "vibrate": frozenset({"durationMs", "count", "intervalMs"}),
    "variable": frozenset(
        {
            "varId", "op", "value", "judge", "region", "searchRegion", "searchRegionVar",
            "imagePath", "targetVarId", "arrayIndex", "arrayIndexVar",
        }
    ),
    "extract": frozenset(
        {
            "mode", "text", "saveTo", "packageName", "nodeClass", "nodeId", "nodeDepth",
            "nodeIndex", "ocrMode", "timeFormat",
        }
    ) | SEARCH_REGION_KEYS | ARRAY_INDEX_KEYS,
    "http": frozenset(
        {"method", "url", "headers", "params", "body", "contentType", "saveTo", "timeoutMs", "parses", "retryCount", "raw"}
    ),
    "script": frozenset({"code", "scriptPath", "timeoutMs"}),
    "slide": frozenset({"start", "end", "via", "duration", "checkCount", "checkIntervalMs"}),
    "mergeSlide": frozenset({"target", "duration", "startHoldMs", "endHoldMs", "checkCount", "checkIntervalMs"}),
    "clickFeature": frozenset({"imagePath", "varId", "threshold"}) | SEARCH_REGION_KEYS | RETRY_KEYS,
    "gestureGroup": frozenset({"mode", "count", "items"}),
    "globalMonitor": frozenset({"mode", "sync", "checkIntervalMs", "monitors"}),
    "listenNotify": frozenset({"text", "varId", "source", "matchMode", "timeoutSec", "clickNotify"}),
    "countdown": frozenset({"durationMs", "varId", "then", "showUi"}),
    "multiJump": frozenset({"items", "checkCount", "checkIntervalMs"}),
    "dialogTip": frozenset({"title", "content", "tabs", "autoCloseMs"}),
    "excelRead": frozenset({"path", "format", "row", "rowMode", "cols"}),
    "excelWrite": frozenset({"path", "format", "row", "rowMode", "cols"}),
    "email": frozenset({"from", "authCode", "smtpHost", "smtpPort", "ssl", "to", "subject", "content"}),
    "shareFile": frozenset({"path"}),
    "playSound": frozenset({"source", "sound", "url", "text", "count", "intervalMs", "waitFinish"}),
    "ai": frozenset(
        {"provider", "model", "apiKey", "question", "images", "mode", "saveTo", "parses", "customUrl", "apiFormat", "headers", "compress"}
    ),
}
SCRIPT_KEYS = frozenset(
    {
        "protocolVersion",
        "taskId",
        "taskName",
        "description",
        "launchType",
        "resolution",
        "dpi",
        "items",
        "variables",
        "textGroups",
    }
)
MANIFEST_KEYS = frozenset(
    {
        "protocolVersion",
        "skillVersion",
        "createdAt",
        "generator",
        "device",
        "resolution",
        "dpi",
        "orientation",
    }
)
FORBIDDEN_MARKERS = ("@type", "actionTypeSingle", "ActionTypeClickImage", "JobBackup")


def _issue(level: str, message: str) -> dict[str, str]:
    return {"level": level, "message": message}


def _err(message: str) -> dict[str, str]:
    return _issue("error", message)


def _warn(message: str) -> dict[str, str]:
    return _issue("warning", message)


HINT_RULES: tuple[tuple[str, str, str, str], ...] = (
    ("nodeDepth", "NODE_DEPTH", "从 dump 抄 depth 写入 nodeDepth，根节点为 1。", "references/02-vision-actions.md"),
    ("too broad", "NODE_TOO_BROAD", "补 nodeId 或 nodeText 或 nodeDesc，不要只写包名和类名。", "references/02-vision-actions.md"),
    ("packageName required", "NODE_PACKAGE", "when.node 与 extract.mode=node 必须带 dump 来的 packageName。", "references/playbooks/choose-locator.md"),
    ("nodeClass required", "NODE_CLASS", "clickNode/scrollRow 必须带 dump 来的 nodeClass。", "references/02-vision-actions.md"),
    ("duration must be", "CLICK_INTERVAL", "连点/区域点击的 duration 不能大于 intervalMs；多指连点必须小于 intervalMs。省略间隔时按 100ms 比较。", "references/constraints.md"),
    ("requires stepX", "AREA_STEP", "clickArea 必须写 stepX/stepY，且都 >= 1。", "references/constraints.md"),
    ("not open", "CLOSED_ACTION", "改用开放枚举中的 actionType，closed 名单见 closed-actions.md。", "references/closed-actions.md"),
    ('protocolVersion must be "1.1"', "PROTOCOL_11", "把 manifest 与 script 的 protocolVersion 都改成 1.1。", "references/ir-schema.md"),
    ("out of resolution", "COORD_BOUNDS", "坐标必须是采集分辨率像素，且 0 <= x <= width、0 <= y <= height。", "references/constraints.md"),
    ("unknown fields", "UNKNOWN_FIELD", "删掉幻觉字段，只保留对应分册里的字段名。先查 action-catalog 找到分册。", "references/action-catalog.md"),
    ("missing image file", "MISSING_IMAGE", "用 crop 把模板写到 images/，并让 imagePath 指向该文件。", "references/playbooks/crop-click-image.md"),
    ("missing file", "MISSING_FILE", "补 files/ 下被引用的文本组或脚本文件。", "references/05-data-file.md"),
    ("dangling", "DANGLING_REF", "修正 goto target，或先声明 variables / textGroups。", "references/ir-schema.md"),
    ("must be object e.g.", "FLOW_OBJECT", "onSuccess/onFail 必须是 {type, target?} 对象。", "references/ir-schema.md"),
    ("must match manifest.resolution", "RESOLUTION_MISMATCH", "让 script.resolution 与 manifest.resolution 保持一致。", "references/ir-schema.md"),
    ("schema:", "SCHEMA", "按 ir-schema.md 与对应动作分册改字段类型、必填项和枚举，不要打开 schema JSON。", "references/ir-schema.md"),
    ("scope must be job|global", "VAR_SCOPE", "变量默认关联当前任务。只有用户明确要求全局变量时才写 scope=global。", "references/05-variables.md"),
    ("undeclared interpolated variable", "VAR_INTERP", "字符串插值写成 @{变量名}，且该 name 必须在本包 variables 里声明。", "references/05-variables.md"),
    ("does not interpolate", "VAR_INTERP_UNSUPPORTED", "这个字段运行时不会替换 @{变量名}，改用固定值或已开放的变量写法。", "references/05-variables.md"),
    (".capture/nodes.json missing", "DUMP_REQUIRED", "先 dump-ui --query <目标> -o ./task_bundle/.capture/nodes.json，再从 stdout 匹配节点抄字段。", "references/02-vision-actions.md"),
    ("not found in .capture/nodes.json", "DUMP_MISMATCH", "重新 dump-ui --query，并从 stdout 匹配节点粘贴 clickNodeDraft。", "references/02-vision-actions.md"),
    ("nodes.json is unreadable", "DUMP_UNREADABLE", "重新 dump-ui 覆盖 .capture/nodes.json。", "references/tool.md"),
    ("nodes.json has no nodes", "DUMP_EMPTY", "dump 为空时改用 clickImage 或 clickText。", "references/playbooks/choose-locator.md"),
    ("must match script.protocolVersion", "PROTOCOL_MISMATCH", "让 manifest.protocolVersion 与 script.protocolVersion 保持一致。", "references/ir-schema.md"),
    ("not a valid png", "BAD_PNG", "模板必须是真实 PNG，重新 crop 到 images/。", "references/playbooks/crop-click-image.md"),
    ("gesture total duration", "GESTURE_TOTAL", "手势各点 durationMs 之和不能超过 60000。", "references/constraints.md"),
    ("taskName must not contain slash", "TASK_NAME", "任务名不要包含 / 或 \\。", "references/ir-schema.md"),
    ("script file exceeds", "SCRIPT_FILE", "脚本文件不能超过 32KB。", "references/05-data-file.md"),
    ("extract mode=node", "EXTRACT_NODE", "extract.mode=node 原生编辑强制包名和类名。nodeId 建议从 dump 抄。", "references/05-data-file.md"),
    ("must be integer >= 0 for scrollRow", "SCROLL_DEPTH", "scrollRow.nodeDepth 必须是 dump 的整数 depth，不能写范围。", "references/playbooks/scroll-list.md"),
    ("must be integer >= 0 for scrollRow", "SCROLL_INDEX", "scrollRow.nodeIndex 省略或写 0 表示第一个，不能写 -1。", "references/02-vision-actions.md"),
    ("requires searchRegion, searchRegionVar, or x+y", "COLOR_TARGET", "找色原生编辑器要求限制区域或指定位置，二者写一种。", "references/02-vision-actions.md"),
    ("only works on number variables", "VAR_TYPE", "四则运算只用于 number 变量；文本变量只用 set / judge eq|ne。", "references/05-data-file.md"),
    ("GET cannot have body", "HTTP_GET_BODY", "GET 不要写 body；查询参数放 params。", "references/05-data-file.md"),
    ("body string must be a JSON object", "HTTP_BODY", "json 的字符串 body 必须能解析成 JSON 对象，导入后按字段编码。", "references/05-data-file.md"),
    ("ocrMode only allowed", "OCR_MODE_PATH", "ocrMode 只写在 OCR 路径上：clickText/when.text 的 source=ocr，或 extract.mode=ocr。", "references/constraints.md"),
    ("ocrMode omitted", "OCR_MODE_DEFAULT", "OCR 路径省略 ocrMode 时按原生默认 A。建议显式写：clickText/when.text 为 A|B|D，extract.mode=ocr 为 A|B|C|D。", "references/constraints.md"),
    ("ocrMode must be", "OCR_MODE", "clickText 与 when.text 只能写 A|B|D；extract.mode=ocr 可写 A|B|C|D。", "references/constraints.md"),
    ("must be var_* of an integer number variable", "VAR_INT", "延时、循环、序号和滚动行要用整数 number 变量，写成 var_*。", "references/05-variables.md"),
    ("use only one of", "VAR_MODE", "同一字段的固定值、随机值和变量 id 只能写一种，导入才会选对运行时类型。", "references/05-variables.md"),
    ("start.type", "SLIDE_POINT", "slide 的 start 不能写 move；途经点和终点才可以相对移动。", "references/06-slide.md"),
    ("then required", "NESTED_FLOW", "multiJump 每个条件、globalMonitor 每个监听项都要写 then。", "references/07-flow.md"),
    ("expr only allowed", "WHEN_EXPR", "只有 match=expr 时才写 expr，公式如 1&(2|3)。", "references/04-structure.md"),
    ("must be time variable", "COUNTDOWN_VAR", "countdown.varId 必须是 time 变量。", "references/07-flow.md"),
    ("rowMode=append", "EXCEL_ROW", "excelWrite 的 append 不要写 row。", "references/09-files.md"),
    ("must be picture variable", "AI_IMAGE", "ai.images 只能写 picture 变量 id。", "references/10-ai.md"),
    ("then.type", "NESTED_FLOW", "动作内部 then 只能用该动作允许的流程类型。", "references/07-flow.md"),
)


def _annotate_issue(item: dict[str, str]) -> dict[str, str]:
    out = dict(item)
    if item.get("code") == "APP_VALUE":
        return out
    message = item.get("message", "")
    for needle, code, hint, doc in HINT_RULES:
        if needle in message:
            out["code"] = code
            out["hint"] = hint
            out["doc"] = doc
            break
    if "code" not in out and item.get("level") == "error":
        out["code"] = "VALIDATE"
        out["hint"] = "按 message 修改对应字段，必要时回看 constraints.md 与相关 playbook。"
        out["doc"] = "references/constraints.md"
    return out


def _print_issues(issues: list[dict[str, str]]) -> None:
    for item in issues:
        print(json.dumps(_annotate_issue(item), ensure_ascii=False))


def _adb_prefix(serial: str | None) -> list[str]:
    cmd = ["adb"]
    if serial:
        cmd.extend(["-s", serial])
    return cmd


def _run(cmd: list[str], timeout: int = 30) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _adb(serial: str | None, args: list[str], timeout: int = 30) -> subprocess.CompletedProcess[str]:
    if shutil.which("adb") is None:
        raise FileNotFoundError("adb not found in PATH")
    return _run(_adb_prefix(serial) + args, timeout=timeout)


def _parse_devices(text: str) -> list[dict[str, str]]:
    devices: list[dict[str, str]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("List of devices"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        devices.append({"serial": parts[0], "state": parts[1]})
    return devices


def resolve_serial(serial: str | None) -> tuple[str | None, list[dict[str, str]]]:
    proc = _adb(None, ["devices"])
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "adb devices failed")
    devices = _parse_devices(proc.stdout)
    ready = [d for d in devices if d["state"] == "device"]
    if serial:
        match = next((d for d in devices if d["serial"] == serial), None)
        if match is None:
            raise RuntimeError(f"serial not found: {serial}")
        if match["state"] != "device":
            raise RuntimeError(f"device {serial} state={match['state']}")
        return serial, devices
    if not devices:
        raise RuntimeError("no devices; connect a phone/emulator and authorize USB debugging")
    if len(ready) == 1:
        return ready[0]["serial"], devices
    if len(ready) > 1:
        serials = ", ".join(d["serial"] for d in ready)
        raise RuntimeError(f"multiple devices ({serials}); pass --serial or ADB_SERIAL")
    states = ", ".join(f"{d['serial']}={d['state']}" for d in devices)
    raise RuntimeError(f"no authorized device ({states})")


def read_display(serial: str) -> dict[str, Any]:
    size_proc = _adb(serial, ["shell", "wm", "size"])
    dens_proc = _adb(serial, ["shell", "wm", "density"])
    model_proc = _adb(serial, ["shell", "getprop", "ro.product.model"])
    if size_proc.returncode != 0:
        raise RuntimeError(size_proc.stderr.strip() or "wm size failed")
    width = height = None
    for line in size_proc.stdout.splitlines():
        if ":" in line:
            raw = line.split(":", 1)[1].strip()
            if "x" in raw:
                w, h = raw.lower().split("x", 1)
                width, height = int(w), int(h)
    if not width or not height:
        raise RuntimeError(f"cannot parse wm size: {size_proc.stdout!r}")
    dpi = None
    for line in dens_proc.stdout.splitlines():
        if ":" in line:
            try:
                dpi = int(line.split(":", 1)[1].strip())
            except ValueError:
                pass
    orientation = "portrait" if height >= width else "landscape"
    return {
        "serial": serial,
        "model": (model_proc.stdout or "").strip(),
        "resolution": {"width": width, "height": height},
        "dpi": dpi,
        "orientation": orientation,
    }


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _check_unknown_keys(node: dict[str, Any], allowed: frozenset[str], nid: str, issues: list[dict[str, str]]) -> None:
    extra = sorted(set(node) - allowed)
    if extra:
        issues.append(_err(f"{nid}: unknown fields {extra}"))


def _duration_peak(value: Any) -> float | None:
    if _is_number(value):
        return float(value)
    if isinstance(value, list) and len(value) == 2 and all(_is_number(v) for v in value):
        return float(max(value[0], value[1]))
    return None


def _check_delay_or_duration(
    value: Any,
    label: str,
    issues: list[dict[str, str]],
    allow_range: bool = True,
    max_ms: float | None = None,
    min_ms: float = 0,
) -> None:
    if _is_number(value):
        if value < min_ms:
            issues.append(_err(f"{label} must be >= {min_ms:g}"))
        elif max_ms is not None and value > max_ms:
            issues.append(_err(f"{label} must be <= {max_ms:g} (accessibility / runtime cap)"))
        return
    if allow_range and isinstance(value, list) and len(value) == 2 and all(_is_number(v) for v in value):
        if value[0] < min_ms or value[1] < min_ms:
            issues.append(_err(f"{label} range must be >= {min_ms:g}"))
        elif value[0] > value[1]:
            issues.append(_err(f"{label} range min>max"))
        elif max_ms is not None and (value[0] > max_ms or value[1] > max_ms):
            issues.append(_err(f"{label} range must be <= {max_ms:g}"))
        return
    issues.append(_err(f"{label} must be number or [min,max]"))


def _is_var_id(value: Any) -> bool:
    return isinstance(value, str) and bool(VAR_ID_RE.match(value))


def _check_declared_var(
    var_id: Any,
    label: str,
    declared_vars: dict[str, str],
    issues: list[dict[str, str]],
    expect: str | None = None,
    allowed: set[str] | frozenset[str] | None = None,
) -> bool:
    if not _is_var_id(var_id):
        issues.append(_err(f"{label}: invalid var id {var_id!r}"))
        return False
    if var_id not in declared_vars:
        issues.append(_err(f"{label}: dangling variable {var_id}"))
        return False
    actual = declared_vars[var_id]
    if expect and actual != expect:
        issues.append(_err(f"{label}: {var_id} must be {expect} variable"))
        return False
    if allowed and actual not in allowed:
        issues.append(_err(f"{label}: {var_id} must be {'|'.join(sorted(allowed))} variable"))
        return False
    return True


def _is_time_text(value: Any) -> bool:
    return isinstance(value, str) and bool(TIME_RE.match(value.strip()))


def _check_point_value(value: Any, width: int, height: int, label: str, issues: list[dict[str, str]]) -> None:
    if not isinstance(value, list) or len(value) != 2 or not _is_number(value[0]) or not _is_number(value[1]):
        issues.append(_err(f"{label} must be [x,y] pixels"))
        return
    _xy_in_screen(value[0], value[1], width, height, label, issues)


def _check_search_region(
    node: dict[str, Any],
    label: str,
    width: int,
    height: int,
    declared_vars: dict[str, str],
    issues: list[dict[str, str]],
    required: bool = False,
) -> None:
    has_region = "searchRegion" in node
    has_var = _is_var_id(node.get("searchRegionVar"))
    if has_region and has_var:
        issues.append(_err(f"{label}: use only one of searchRegion or searchRegionVar"))
        return
    if required and not has_region and not has_var:
        issues.append(_err(f"{label}: searchRegion or searchRegionVar required"))
        return
    if has_region:
        _check_region(node.get("searchRegion"), width, height, f"{label}.searchRegion", issues)
    if "searchRegionVar" in node:
        if not has_var:
            issues.append(_err(f"{label}.searchRegionVar invalid: {node.get('searchRegionVar')!r}"))
        else:
            _check_declared_var(node.get("searchRegionVar"), f"{label}.searchRegionVar", declared_vars, issues, expect="area")


def _check_color_target(node: dict[str, Any], label: str, issues: list[dict[str, str]]) -> None:
    has_region = "searchRegion" in node or _is_var_id(node.get("searchRegionVar"))
    has_point = "x" in node and "y" in node
    if not has_region and not has_point:
        issues.append(_err(f"{label}: clickColor/when.color requires searchRegion, searchRegionVar, or x+y"))


def _check_image_or_var(
    node: dict[str, Any],
    label: str,
    bundle: Path,
    referenced_images: set[str],
    declared_vars: dict[str, str],
    issues: list[dict[str, str]],
) -> None:
    has_path = isinstance(node.get("imagePath"), str) and bool(node.get("imagePath"))
    has_var = _is_var_id(node.get("varId"))
    if has_path == has_var:
        issues.append(_err(f"{label}: use only one of imagePath or varId"))
        return
    if has_var:
        _check_declared_var(node.get("varId"), f"{label}.varId", declared_vars, issues, expect="picture")
        return
    image_path = node.get("imagePath")
    if not isinstance(image_path, str) or not IMAGE_PATH_RE.match(image_path) or ".." in image_path:
        issues.append(_err(f"{label}: bad imagePath"))
        return
    referenced_images.add(image_path)
    if not (bundle / image_path).is_file():
        issues.append(_err(f"missing image file: {image_path}"))


def _check_array_index(
    node: dict[str, Any],
    label: str,
    declared_vars: dict[str, str],
    declared_values: dict[str, Any],
    issues: list[dict[str, str]],
    needed: bool,
) -> None:
    has_idx = "arrayIndex" in node
    has_var = "arrayIndexVar" in node
    if not needed:
        if has_idx or has_var:
            issues.append(_err(f"{label}: arrayIndex/arrayIndexVar only when varId is an array"))
        return
    if has_idx and has_var:
        issues.append(_err(f"{label}: use only one of arrayIndex or arrayIndexVar"))
        return
    if has_idx:
        idx = node.get("arrayIndex")
        if not isinstance(idx, int) or isinstance(idx, bool):
            issues.append(_err(f"{label}.arrayIndex must be integer"))
    if has_var:
        _check_int_var(node.get("arrayIndexVar"), f"{label}.arrayIndexVar", declared_vars, declared_values, issues)


def _check_int_var(
    var_id: Any,
    label: str,
    declared_vars: dict[str, str],
    declared_values: dict[str, Any],
    issues: list[dict[str, str]],
) -> None:
    if not _check_declared_var(var_id, label, declared_vars, issues, expect="number"):
        return
    raw = declared_values.get(var_id)
    if isinstance(raw, float) and raw % 1 != 0:
        issues.append(_err(f"{label}: {var_id} must be var_* of an integer number variable"))
    elif _is_number(raw) and float(raw) % 1 != 0:
        issues.append(_err(f"{label}: {var_id} must be var_* of an integer number variable"))


def _check_delay_ms(
    value: Any,
    label: str,
    declared_vars: dict[str, str],
    declared_values: dict[str, Any],
    issues: list[dict[str, str]],
) -> None:
    if _is_var_id(value):
        _check_int_var(value, label, declared_vars, declared_values, issues)
        return
    if _is_number(value):
        if value < 0:
            issues.append(_warn(f"{label} < 0; native delay editor can save any integer"))
        return
    if isinstance(value, list) and len(value) == 2 and all(_is_number(v) for v in value):
        if value[0] < 0 or value[1] < 0:
            issues.append(_warn(f"{label} range < 0; native delay editor can save any integer"))
        if value[0] > value[1]:
            issues.append(_warn(f"{label} range min>max; native delay editor swaps the two values"))
        return
    issues.append(_err(f"{label} must be number or [min,max]"))


def _check_press_lt_interval(
    duration: Any,
    interval: Any,
    label: str,
    issues: list[dict[str, str]],
    default_interval: float = DEFAULT_CLICK_INTERVAL_MS,
    allow_equal: bool = True,
) -> None:
    peak = _duration_peak(duration) if duration is not None else None
    if peak is None:
        return
    gap = interval if _is_number(interval) else default_interval
    too_long = peak > float(gap) if allow_equal else peak >= float(gap)
    if too_long:
        op = "<=" if allow_equal else "<"
        issues.append(_err(f"{label}: duration must be {op} intervalMs ({gap:g})"))


def _check_match_index(
    value: Any,
    label: str,
    issues: list[dict[str, str]],
    declared_vars: dict[str, str] | None = None,
    declared_values: dict[str, Any] | None = None,
) -> None:
    if _is_var_id(value):
        _check_int_var(value, label, declared_vars or {}, declared_values or {}, issues)
        return
    if not isinstance(value, int) or isinstance(value, bool):
        issues.append(_err(f"{label} must be integer or var_*"))
        return
    # Native match-index editors save any integer, including values below -1.


def _check_ocr_mode(
    node: dict[str, Any],
    label: str,
    issues: list[dict[str, str]],
    *,
    ocr_path: bool,
    allowed: frozenset[str],
) -> None:
    if not ocr_path:
        if "ocrMode" in node:
            issues.append(_err(f"{label}.ocrMode only allowed on OCR path"))
        return
    if "ocrMode" not in node:
        issues.append(_warn(f"{label}.ocrMode omitted; native default is A"))
        return
    mode = node.get("ocrMode")
    allowed_text = "|".join(sorted(allowed))
    if mode not in allowed:
        issues.append(_err(f"{label}.ocrMode must be {allowed_text}"))


def _has_var_interp(value: Any) -> bool:
    return isinstance(value, str) and bool(VAR_INTERP_RE.search(value))


def _check_var_interp(value: Any, label: str, declared_names: set[str], issues: list[dict[str, str]]) -> None:
    if not isinstance(value, str) or not value:
        return
    names = [item.strip() for item in VAR_INTERP_RE.findall(value)]
    if "@{" in value and not names:
        issues.append(_err(f"{label}: interpolated variable must look like @{{name}}"))
        return
    for name in names:
        if not name or name not in declared_names:
            issues.append(_err(f"{label}: undeclared interpolated variable {name!r}"))


def _check_no_var_interp(value: Any, label: str, issues: list[dict[str, str]]) -> None:
    if _has_var_interp(value) or (isinstance(value, str) and "@{" in value):
        issues.append(_err(f"{label}: this field does not interpolate @{{name}}"))


def _check_node_interp(node: dict[str, Any], label: str, declared_names: set[str], issues: list[dict[str, str]]) -> None:
    for key in ("packageName", "nodeClass", "nodeId", "nodeText"):
        _check_var_interp(node.get(key), f"{label}.{key}", declared_names, issues)
    _check_no_var_interp(node.get("nodeDesc"), f"{label}.nodeDesc", issues)
    depth = node.get("nodeDepth")
    if isinstance(depth, str):
        _check_var_interp(depth, f"{label}.nodeDepth", declared_names, issues)


def _check_action_interp(node: dict[str, Any], declared_names: set[str], issues: list[dict[str, str]]) -> None:
    nid = str(node.get("id"))
    action_type = node.get("actionType")
    if action_type in ("inputText", "toast", "clickText"):
        _check_var_interp(node.get("text"), f"{nid}.text", declared_names, issues)
    elif action_type == "clickNode":
        _check_node_interp(node, nid, declared_names, issues)
    elif action_type == "extract":
        if node.get("mode") == "node":
            _check_node_interp(node, nid, declared_names, issues)
        else:
            _check_no_var_interp(node.get("text"), f"{nid}.text", issues)
    elif action_type == "http":
        _check_var_interp(node.get("url"), f"{nid}.url", declared_names, issues)
        for map_key in ("headers", "params"):
            mapping = node.get(map_key)
            if isinstance(mapping, dict):
                for key, value in mapping.items():
                    _check_var_interp(value, f"{nid}.{map_key}.{key}", declared_names, issues)
        _check_var_interp(node.get("body"), f"{nid}.body", declared_names, issues)
    elif action_type == "variable" and isinstance(node.get("value"), str):
        if node.get("op") == "set":
            _check_var_interp(node.get("value"), f"{nid}.value", declared_names, issues)
        else:
            _check_no_var_interp(node.get("value"), f"{nid}.value", issues)
    elif action_type == "openWeb":
        _check_no_var_interp(node.get("url"), f"{nid}.url", issues)
    elif action_type == "scrollRow":
        for key in ("packageName", "nodeClass", "nodeId"):
            _check_no_var_interp(node.get(key), f"{nid}.{key}", issues)


def _check_package_name(
    value: Any,
    label: str,
    issues: list[dict[str, str]],
    allow_interp: bool = False,
    declared_names: set[str] | None = None,
) -> None:
    if not isinstance(value, str) or not value.strip():
        issues.append(_err(f"{label}: packageName required"))
        return
    if allow_interp and _has_var_interp(value):
        _check_var_interp(value, f"{label}.packageName", declared_names or set(), issues)
        return


def _check_http_url(value: Any, label: str, issues: list[dict[str, str]]) -> None:
    if not isinstance(value, str) or not value.strip():
        issues.append(_err(f"{label}: url required"))
        return


def _check_loop(
    value: Any,
    nid: str,
    issues: list[dict[str, str]],
    declared_vars: dict[str, str] | None = None,
    declared_values: dict[str, Any] | None = None,
) -> None:
    if not isinstance(value, dict):
        issues.append(_err(f"{nid}.loop must be object"))
        return
    extra = sorted(set(value) - {"count", "min", "max", "varId"})
    if extra:
        issues.append(_err(f"{nid}.loop unknown fields {extra}"))
    has_count = "count" in value
    has_range = "min" in value or "max" in value
    has_var = "varId" in value
    if sum((has_count, has_range, has_var)) != 1:
        issues.append(_err(f"{nid}.loop: use only one of count, min+max, or varId"))
        return
    if has_var:
        _check_int_var(value.get("varId"), f"{nid}.loop.varId", declared_vars or {}, declared_values or {}, issues)
        return
    if has_count:
        if not isinstance(value["count"], int) or isinstance(value["count"], bool) or value["count"] < 1:
            issues.append(_err(f"{nid}.loop.count must be integer >= 1"))
        return
    if "min" not in value or "max" not in value:
        issues.append(_err(f"{nid}.loop requires count or min+max"))
        return
    if not isinstance(value["min"], int) or not isinstance(value["max"], int) or isinstance(value["min"], bool) or isinstance(value["max"], bool):
        issues.append(_err(f"{nid}.loop.min/max must be integers"))
        return
    if value["min"] < 0 or value["max"] <= value["min"]:
        issues.append(_err(f"{nid}.loop.min/max invalid"))


def collect_nodes(items: list[dict[str, Any]], in_group: bool = False) -> list[tuple[dict[str, Any], bool]]:
    out: list[tuple[dict[str, Any], bool]] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        out.append((item, in_group))
        if item.get("itemType") == "group" or (item.get("actions") is not None and not item.get("actionType")):
            children = item.get("actions") or []
            if isinstance(children, list):
                out.extend(collect_nodes(children, True))
    return out


def _xy_in_screen(x: Any, y: Any, width: int, height: int, label: str, issues: list[dict[str, str]]) -> None:
    if not _is_number(x) or not _is_number(y):
        issues.append(_err(f"{label} x/y must be numbers"))
        return
    if not (0 <= x <= width and 0 <= y <= height):
        issues.append(_err(f"{label} ({x},{y}) out of resolution {width}x{height}"))


def _check_region(region: Any, width: int, height: int, label: str, issues: list[dict[str, str]]) -> None:
    if region is None:
        issues.append(_err(f"{label} required as [left,top,right,bottom]"))
        return
    if not (isinstance(region, list) and len(region) == 4 and all(_is_number(v) for v in region)):
        issues.append(_err(f"{label} must be [left,top,right,bottom]"))
        return
    left, top, right, bottom = region
    if left > right or top > bottom:
        issues.append(_err(f"{label} left<=right and top<=bottom required"))
    if left < 0 or top < 0 or right > width or bottom > height:
        issues.append(_err(f"{label} out of resolution {width}x{height}"))


def _check_retry(node: dict[str, Any], nid: str, issues: list[dict[str, str]]) -> None:
    if "checkCount" in node and (not isinstance(node.get("checkCount"), int) or isinstance(node.get("checkCount"), bool)):
        issues.append(_err(f"{nid}.checkCount must be integer"))
    if "checkIntervalMs" in node and not _is_number(node["checkIntervalMs"]):
        issues.append(_err(f"{nid}.checkIntervalMs must be number"))
    if "duration" in node:
        _check_delay_or_duration(node.get("duration"), f"{nid}.duration", issues, min_ms=0, max_ms=MAX_GESTURE_MS)
        # Recognition clicks keep interval on the native action, but the public
        # protocol does not carry intervalMs. Do not invent a 100ms comparison.


def _require_str(node: dict[str, Any], key: str, nid: str, issues: list[dict[str, str]]) -> str | None:
    value = node.get(key)
    if not isinstance(value, str) or not value.strip():
        issues.append(_err(f"{nid}: {key} required"))
        return None
    return value


def _check_node_fields(
    node: dict[str, Any],
    nid: str,
    issues: list[dict[str, str]],
    require_pkg_class: bool,
    allow_interp: bool = False,
    declared_names: set[str] | None = None,
    declared_vars: dict[str, str] | None = None,
    declared_values: dict[str, Any] | None = None,
) -> None:
    if require_pkg_class:
        if not isinstance(node.get("packageName"), str) or not str(node.get("packageName")).strip():
            issues.append(_warn(f"{nid}: packageName empty; native clickNode editor only requires nodeClass"))
        else:
            _check_package_name(node.get("packageName"), nid, issues, allow_interp, declared_names)
        _require_str(node, "nodeClass", nid, issues)
    elif "packageName" in node:
        _check_package_name(node.get("packageName"), nid, issues, allow_interp, declared_names)
    if "textMatch" in node and node.get("textMatch") not in ("exact", "contains"):
        issues.append(_err(f"{nid}.textMatch must be exact|contains"))
    if "textMatch" in node and not (isinstance(node.get("nodeText"), str) and node.get("nodeText").strip()):
        issues.append(_warn(f"{nid}: textMatch has no effect without nodeText"))
    if "nodeIndex" in node:
        _check_match_index(
            node.get("nodeIndex"),
            f"{nid}.nodeIndex",
            issues,
            declared_vars,
            declared_values,
        )
    if "nodeDepth" in node:
        depth = node.get("nodeDepth")
        if isinstance(depth, int) and not isinstance(depth, bool):
            if depth < 0:
                issues.append(_err(f"{nid}.nodeDepth must be >= 0"))
        elif isinstance(depth, str) and NODE_DEPTH_RE.match(depth.strip()):
            raw = depth.strip()
            if "-" in raw:
                start_s, end_s = raw.split("-", 1)
                if int(start_s) > int(end_s):
                    issues.append(_warn(f"{nid}.nodeDepth range start > end; native node editor only checks format"))
        elif allow_interp and _has_var_interp(depth):
            _check_var_interp(depth, f"{nid}.nodeDepth", declared_names or set(), issues)
        else:
            issues.append(_err(f"{nid}.nodeDepth must be int >= 0 or range string like 10-15"))


def _check_when(
    when: Any,
    nid: str,
    width: int,
    height: int,
    bundle: Path,
    referenced_images: set[str],
    issues: list[dict[str, str]],
    declared_names: set[str] | None = None,
    declared_vars: dict[str, str] | None = None,
    declared_values: dict[str, Any] | None = None,
    base: str | None = None,
    owner_keys: frozenset[str] = frozenset(),
    item_extra_keys: frozenset[str] = frozenset(),
) -> None:
    """`{match, items, expr?}`：when、全局监听项共用；multiJump 的条件项额外允许 then。"""
    base = base or f"{nid}.when"
    if not isinstance(when, dict):
        issues.append(_err(f"{base} must be object"))
        return
    extra = sorted(set(when) - {"match", "items", "expr"} - owner_keys)
    if extra:
        issues.append(_err(f"{base} unknown fields {extra}"))
    match = when.get("match")
    if match not in (None, "all", "any", "expr"):
        issues.append(_err(f"{base}.match must be all|any|expr"))
    items = when.get("items")
    if not isinstance(items, list):
        issues.append(_err(f"{base}.items must be array"))
        return
    if not items:
        issues.append(_warn(f"{base}.items empty; native condition list can be saved empty"))
    if match == "expr":
        problem = _check_expr(when.get("expr"), len(items))
        if problem:
            issues.append(_err(f"{base}.expr {problem}"))
    elif "expr" in when:
        issues.append(_err(f"{base}.expr only allowed when match=expr"))
    for idx, raw_item in enumerate(items):
        label = f"{base}.items[{idx}]"
        if not isinstance(raw_item, dict):
            issues.append(_err(f"{label} must be object"))
            continue
        item = {k: v for k, v in raw_item.items() if k not in item_extra_keys}
        typ = item.get("type")
        if typ == "image":
            extra_i = sorted(
                set(item) - {"type", "imagePath", "varId", "threshold", "searchRegion", "searchRegionVar", "invert", "matchIndex", "checkCount", "checkIntervalMs"}
            )
            if extra_i:
                issues.append(_err(f"{label} unknown fields {extra_i}"))
            _check_image_or_var(item, label, bundle, referenced_images, declared_vars or {}, issues)
            _check_search_region(item, label, width, height, declared_vars or {}, issues)
            if "matchIndex" in item:
                _check_match_index(item.get("matchIndex"), f"{label}.matchIndex", issues, declared_vars, declared_values)
        elif typ == "text":
            extra_i = sorted(
                set(item) - {"type", "text", "varId", "source", "matchMode", "searchRegion", "searchRegionVar", "invert", "matchIndex", "checkCount", "checkIntervalMs", "ocrMode"}
            )
            if extra_i:
                issues.append(_err(f"{label} unknown fields {extra_i}"))
            has_var = _is_var_id(item.get("varId"))
            has_text = isinstance(item.get("text"), str) and bool(item.get("text"))
            if item.get("text") == "" and not has_var:
                issues.append(_err(f"{label}.text must be non-empty"))
            elif has_var == has_text:
                issues.append(_err(f"{label}: use only one of text or varId"))
            if has_var:
                _check_declared_var(
                    item.get("varId"),
                    f"{label}.varId",
                    declared_vars or {},
                    issues,
                    allowed={"text", "number", "textArray", "numberArray"},
                )
                if "source" in item and item.get("source") != "ocr":
                    issues.append(_err(f"{label}: varId still uses OCR; do not write source=node"))
            else:
                _check_var_interp(item.get("text"), f"{label}.text", declared_names or set(), issues)
            if not has_var and item.get("source") not in (None, "ocr", "node"):
                issues.append(_err(f"{label}.source must be ocr|node"))
            if item.get("matchMode") not in (None, "exact", "contains", "similar"):
                issues.append(_err(f"{label}.matchMode must be exact|contains|similar"))
            _check_search_region(item, label, width, height, declared_vars or {}, issues)
            if "matchIndex" in item:
                _check_match_index(item.get("matchIndex"), f"{label}.matchIndex", issues, declared_vars, declared_values)
            _check_ocr_mode(
                item,
                label,
                issues,
                ocr_path=has_var or item.get("source") in (None, "ocr"),
                allowed=OCR_MODE_TEXT,
            )
        elif typ == "color":
            extra_i = sorted(
                set(item) - {"type", "color", "threshold", "searchRegion", "searchRegionVar", "x", "y", "invert", "checkCount", "checkIntervalMs"}
            )
            if extra_i:
                issues.append(_err(f"{label} unknown fields {extra_i}"))
            if not isinstance(item.get("color"), str) or not COLOR_RE.match(item.get("color") or ""):
                issues.append(_err(f"{label}.color must be #RRGGBB"))
            if "x" in item or "y" in item:
                if "x" not in item or "y" not in item:
                    issues.append(_err(f"{label}: x and y must be set together"))
                else:
                    _xy_in_screen(item.get("x"), item.get("y"), width, height, label, issues)
            _check_search_region(item, label, width, height, declared_vars or {}, issues)
            _check_color_target(item, label, issues)
        elif typ == "node":
            extra_i = sorted(
                set(item)
                - {
                    "type",
                    "packageName",
                    "nodeClass",
                    "nodeId",
                    "nodeText",
                    "textMatch",
                    "nodeDesc",
                    "nodeDepth",
                    "nodeIndex",
                    "searchRegion",
                    "searchRegionVar",
                    "invert",
                    "checkCount",
                    "checkIntervalMs",
                }
            )
            if extra_i:
                issues.append(_err(f"{label} unknown fields {extra_i}"))
            _check_node_fields(
                item,
                label,
                issues,
                True,
                allow_interp=True,
                declared_names=declared_names,
                declared_vars=declared_vars,
                declared_values=declared_values,
            )
            if not isinstance(item.get("packageName"), str) or not str(item.get("packageName")).strip():
                issues.append(_err(f"{label}: packageName required"))
            _check_node_interp(item, label, declared_names or set(), issues)
            if not any(isinstance(item.get(k), str) and str(item.get(k)).strip() for k in ("nodeId", "nodeText", "nodeDesc")):
                issues.append(_warn(f"{label}: node condition has no nodeId/nodeText/nodeDesc; native editor only requires package and class"))
            if "nodeDepth" not in item:
                issues.append(_warn(f"{label}: nodeDepth omitted; native node editor allows empty depth"))
            if item.get("nodeText") and item.get("nodeDesc"):
                issues.append(_warn(f"{label}: nodeText and nodeDesc are exclusive; nodeText wins"))
            _check_search_region(item, label, width, height, declared_vars or {}, issues)
        else:
            issues.append(_err(f"{label}.type must be image|text|color|node"))
        if typ in ("image", "text", "color", "node"):
            _check_retry(item, label, issues)
        if "invert" in item and not isinstance(item.get("invert"), bool):
            issues.append(_err(f"{label}.invert must be boolean"))
        if "threshold" in item:
            thr = item.get("threshold")
            if not _is_number(thr) or not (0.5 <= float(thr) <= 1.0):
                issues.append(_err(f"{label}.threshold must be 0.5~1.0"))


def _check_expr(expr: Any, count: int) -> str | None:
    """条件公式：数字是 items 序号（从 1 开始），& 并且，| 或者，括号分组。返回错误或 None。"""
    if not isinstance(expr, str) or not expr.strip():
        return 'required when match=expr, e.g. "1&(2|3)"'
    tokens: list[str] = []
    i = 0
    while i < len(expr):
        c = expr[i]
        if c.isspace():
            i += 1
        elif c in "()&|":
            tokens.append(c)
            i += 1
        elif c.isdigit():
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            num = int(expr[i:j])
            if not 1 <= num <= count:
                return f"refers to {num}, but there are only {count} items"
            tokens.append("n")
            i = j
        else:
            return f"may only contain numbers, &, |, parentheses; got {c!r}"
    pos = 0

    def primary() -> bool:
        nonlocal pos
        if pos >= len(tokens):
            return False
        if tokens[pos] == "n":
            pos += 1
            return True
        if tokens[pos] == "(":
            pos += 1
            if not disj() or pos >= len(tokens) or tokens[pos] != ")":
                return False
            pos += 1
            return True
        return False

    def conj() -> bool:
        nonlocal pos
        if not primary():
            return False
        while pos < len(tokens) and tokens[pos] == "&":
            pos += 1
            if not primary():
                return False
        return True

    def disj() -> bool:
        nonlocal pos
        if not conj():
            return False
        while pos < len(tokens) and tokens[pos] == "|":
            pos += 1
            if not conj():
                return False
        return True

    if not disj() or pos != len(tokens):
        return "is not a complete formula (check operators and parentheses)"
    return None


def _check_ms_pair(node: dict[str, Any], key: str, label: str, issues: list[dict[str, str]], min_ms: float = 0) -> None:
    if key in node:
        _check_delay_or_duration(node.get(key), f"{label}.{key}", issues, min_ms=min_ms, max_ms=MAX_GESTURE_MS)


def _check_bool(node: dict[str, Any], key: str, label: str, issues: list[dict[str, str]]) -> None:
    if key in node and not isinstance(node.get(key), bool):
        issues.append(_err(f"{label}.{key} must be boolean"))


def _check_pos_int(node: dict[str, Any], key: str, label: str, issues: list[dict[str, str]]) -> None:
    if key not in node:
        return
    value = node.get(key)
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        issues.append(_err(f"{label}.{key} must be integer >= 1"))


def _check_parses(raw: Any, label: str, declared_vars: dict[str, str], issues: list[dict[str, str]]) -> None:
    if raw is None:
        return
    if not isinstance(raw, list):
        issues.append(_err(f"{label} must be array"))
        return
    for idx, item in enumerate(raw):
        item_label = f"{label}[{idx}]"
        if not isinstance(item, dict):
            issues.append(_err(f"{item_label} must be object"))
            continue
        extra = sorted(set(item) - {"path", "saveTo", "mode", "urlDecode"})
        if extra:
            issues.append(_err(f"{item_label} unknown fields {extra}"))
        if not isinstance(item.get("path"), str):
            issues.append(_err(f"{item_label}.path required (JSON path like data.list[0].name; \"\" for whole body)"))
        _check_declared_var(item.get("saveTo"), f"{item_label}.saveTo", declared_vars, issues, allowed={"text", "number", "textArray", "numberArray"})
        if item.get("mode") not in (None, "replace", "append"):
            issues.append(_err(f"{item_label}.mode must be replace|append"))
        _check_bool(item, "urlDecode", item_label, issues)


def _check_rel_path(node: dict[str, Any], label: str, issues: list[dict[str, str]]) -> None:
    path = node.get("path")
    if not isinstance(path, str) or not path.strip():
        issues.append(_err(f"{label}.path required (relative to phone storage root, e.g. Download/data.xlsx)"))
    elif path.startswith("/") or ".." in path:
        issues.append(_err(f"{label}.path must be relative to phone storage root, no leading / or .."))


def click_node_draft(node: dict[str, Any]) -> dict[str, Any] | None:
    package = str(node.get("packageName") or "").strip()
    node_class = str(node.get("nodeClass") or "").strip()
    node_id = str(node.get("nodeId") or "").strip()
    node_text = str(node.get("nodeText") or "").strip()
    node_desc = str(node.get("nodeDesc") or "").strip()
    if not package or not node_class:
        return None
    if not (node_id or node_text or node_desc):
        return None
    draft: dict[str, Any] = {
        "actionType": "clickNode",
        "packageName": package,
        "nodeClass": node_class,
        "nodeDepth": node.get("depth") or node.get("nodeDepth"),
        "clickMode": "gesture",
        "nodeIndex": 1,
        "checkCount": 5,
        "checkIntervalMs": 500,
        "duration": 80,
    }
    if node_id:
        draft["nodeId"] = node_id
    if node_text:
        draft["nodeText"] = node_text
        draft["textMatch"] = "exact"
    elif node_desc:
        draft["nodeDesc"] = node_desc
    return draft


def _check_gesture_points(
    points: list[Any],
    width: int,
    height: int,
    label: str,
    issues: list[dict[str, str]],
) -> None:
    total = 0.0
    for idx, point in enumerate(points):
        point_label = f"{label}.points[{idx}]"
        if not isinstance(point, dict):
            issues.append(_err(f"{point_label} must be object"))
            continue
        extra = sorted(set(point) - {"x", "y", "durationMs"})
        if extra:
            issues.append(_err(f"{point_label} unknown fields {extra}"))
        _xy_in_screen(point.get("x"), point.get("y"), width, height, point_label, issues)
        if "durationMs" in point:
            duration = point.get("durationMs")
            if not _is_number(duration) or duration < 0:
                issues.append(_err(f"{point_label}.durationMs must be number >= 0"))
            elif duration > MAX_GESTURE_MS:
                issues.append(_err(f"{point_label}.durationMs must be <= {MAX_GESTURE_MS}"))
            else:
                total += float(duration)
    if total > MAX_GESTURE_MS:
        issues.append(_err(f"{label}: gesture total duration {total:g} exceeds {MAX_GESTURE_MS}"))


def _check_template_image(
    path: Path,
    rel: str,
    issues: list[dict[str, str]],
    screen_w: int | None = None,
    screen_h: int | None = None,
) -> None:
    size = path.stat().st_size
    dims = png_size(path)
    if dims is None:
        issues.append(_err(f"not a valid png: {rel}"))
        return
    if size > WARN_IMAGE_BYTES:
        issues.append(_warn(f"template larger than 2MB: {rel}"))
    if screen_w and screen_h and dims[0] >= screen_w and dims[1] >= screen_h:
        issues.append(_warn(f"template is close to full screen: {rel}"))


def _check_text_file(path: Path, rel: str, issues: list[dict[str, str]], script_file: bool = False) -> None:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        issues.append(_err(f"{rel} must be UTF-8 text"))
        return
    if script_file and len(text) > MAX_SCRIPT_CHARS:
        issues.append(_err(f"script file exceeds {MAX_SCRIPT_CHARS} characters: {rel}"))


def png_size(path: Path) -> tuple[int, int] | None:
    try:
        header = path.read_bytes()[:24]
    except OSError:
        return None
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    if width < 1 or height < 1:
        return None
    return width, height


def parse_ui_dump(xml_text: str) -> list[dict[str, Any]]:
    root = ET.fromstring(xml_text)
    nodes: list[dict[str, Any]] = []

    def walk(elem: ET.Element, depth: int) -> None:
        bounds_raw = elem.attrib.get("bounds", "")
        match = BOUNDS_RE.fullmatch(bounds_raw)
        bounds = [int(match.group(i)) for i in range(1, 5)] if match else None
        item = {
            "depth": depth,
            "nodeDepth": depth,
            "packageName": elem.attrib.get("package", ""),
            "nodeClass": elem.attrib.get("class", ""),
            "nodeId": elem.attrib.get("resource-id", ""),
            "nodeText": elem.attrib.get("text", ""),
            "nodeDesc": elem.attrib.get("content-desc", ""),
            "clickable": elem.attrib.get("clickable") == "true",
            "scrollable": elem.attrib.get("scrollable") == "true",
            "bounds": bounds,
        }
        draft = click_node_draft(item)
        if draft:
            item["clickNodeDraft"] = draft
        if item["scrollable"] and item["packageName"] and item["nodeClass"]:
            item["scrollRowDraft"] = {
                "actionType": "scrollRow",
                "packageName": item["packageName"],
                "nodeClass": item["nodeClass"],
                "nodeDepth": depth,
                **({"nodeId": item["nodeId"]} if item["nodeId"] else {}),
                "scrollType": "row",
                "direction": "down",
            }
        if item["nodeId"] and item["packageName"] and item["nodeClass"]:
            item["extractNodeDraft"] = {
                "actionType": "extract",
                "mode": "node",
                "packageName": item["packageName"],
                "nodeClass": item["nodeClass"],
                "nodeId": item["nodeId"],
                "nodeDepth": depth,
            }
        if item["nodeClass"] or item["nodeText"] or item["nodeId"] or item["nodeDesc"]:
            nodes.append(item)
        for child in list(elem):
            walk(child, depth + 1)

    start = root if root.tag == "node" else (root.find("node") if root.find("node") is not None else root)
    walk(start, 1)
    return nodes


def _schema_issues(manifest: dict[str, Any] | None, script: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    try:
        if manifest is not None:
            for message in validate_schema(manifest, load_schema("manifest.schema.json"), "manifest"):
                issues.append(_err(f"schema: {message}"))
        for message in validate_schema(script, load_schema("ir.schema.json"), "script"):
            issues.append(_err(f"schema: {message}"))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        issues.append(_err(f"schema load failed: {exc}"))
    return issues


def _text_matches(expected: str, actual: str, match_mode: str) -> bool:
    if match_mode == "contains":
        return expected in actual
    return expected == actual


def parse_foreground_package(text: str) -> str:
    match = FOCUS_RE.search(text) or FOCUSED_APP_RE.search(text)
    return match.group(1) if match else ""


def find_bundle_root(path: Path) -> Path | None:
    current = path if path.is_dir() else path.parent
    for candidate in [current, *current.parents]:
        if (candidate / "manifest.json").is_file() and (candidate / "script.json").is_file():
            return candidate
    return None


def sync_bundle_resolution(bundle: Path, width: int, height: int) -> dict[str, Any]:
    if width < 1 or height < 1:
        raise ValueError("screenshot width/height must be >= 1")
    rewritten = False
    orientation = "portrait" if height >= width else "landscape"
    for name in ("manifest.json", "script.json"):
        path = bundle / name
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            continue
        current = data.get("resolution") if isinstance(data.get("resolution"), dict) else {}
        if current.get("width") != width or current.get("height") != height:
            data["resolution"] = {"width": width, "height": height}
            rewritten = True
        if name == "manifest.json" and data.get("orientation") != orientation:
            data["orientation"] = orientation
            rewritten = True
        if rewritten:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"rewritten": rewritten, "resolution": {"width": width, "height": height}, "orientation": orientation}


def _load_script(bundle: Path) -> dict[str, Any]:
    script_path = bundle / "script.json"
    data = json.loads(script_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("script.json must be object")
    return data


def _write_script(bundle: Path, script: dict[str, Any]) -> None:
    (bundle / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _find_node_slot(items: list[Any], node_id: str) -> tuple[list[Any], int] | None:
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        if item.get("id") == node_id:
            return items, idx
        children = item.get("actions")
        if isinstance(children, list):
            found = _find_node_slot(children, node_id)
            if found:
                return found
    return None


# App 能保存、导入时只警告的值。只在 App 导出包（taskId > 0）里降级为 warning，
# 避免二次编辑时 Agent 被迫改动用户在 App 里手调、但没让 Agent 动的步骤。
# 会让 App 导入失败的问题（closed 动作、缺图、悬空引用、未知字段、类型错）不在此列。
APP_TOLERATED_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(p)
    for p in (
        r"\.points: fewer than minItems 2$",
        r"gesture requires at least 2 points",
        r": missing required field (region|stepX|stepY)$",
        r"\.text: shorter than minLength 1$",
        r"text must be non-empty$",
        r"duration must be <= intervalMs",
        r"duration must be < intervalMs",
        r"requires searchRegion, searchRegionVar, or x\+y",
        r"clickArea requires step[XY]",
        r"\.step[XY] must be number >= ",
        r"\.region required as \[left,top,right,bottom\]$",
        r"out of resolution \d+x\d+$",
        # App 导出包不带 .capture/；旧节点常在别的页面，当前 dump 对不上也正常。
        r"\.capture/nodes\.json missing",
        r"node fields not found in \.capture/nodes\.json",
    )
)

APP_TOLERATED_NOTE = "App 导出原值，已降为 warning"
APP_TOLERATED_HINT = "App 能保存的原值：用户没点名的步骤原样保留；新写或改动的步骤仍按 constraints.md 写。"


def is_app_export(script: Any) -> bool:
    task_id = script.get("taskId") if isinstance(script, dict) else None
    return isinstance(task_id, int) and not isinstance(task_id, bool) and task_id > 0


def _downgrade_app_tolerated(issues: list[dict[str, str]]) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for item in issues:
        message = item.get("message", "")
        if item.get("level") == "error" and any(p.search(message) for p in APP_TOLERATED_PATTERNS):
            out.append({
                "level": "warning",
                "message": f"{message}（{APP_TOLERATED_NOTE}）",
                "code": "APP_VALUE",
                "hint": APP_TOLERATED_HINT,
                "doc": "references/playbooks/edit-existing.md",
            })
        else:
            out.append(item)
    return out


def validate_bundle(bundle: Path, strict: bool = False) -> list[dict[str, str]]:
    """校验 bundle。App 导出包（taskId > 0）默认按 App 兼容模式；strict=True 一律按写作规范。"""
    issues = _validate_bundle_strict(bundle)
    if strict:
        return issues
    try:
        script = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
    except Exception:
        return issues
    if not is_app_export(script):
        return issues
    return _downgrade_app_tolerated(issues)


def _validate_bundle_strict(bundle: Path) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    manifest_path = bundle / "manifest.json"
    script_path = bundle / "script.json"
    if not bundle.is_dir():
        return [_err(f"bundle dir not found: {bundle}")]
    if not manifest_path.is_file():
        issues.append(_err("missing manifest.json"))
    if not script_path.is_file():
        issues.append(_err("missing script.json"))
        return issues

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
        script = json.loads(script_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [_err(f"invalid json: {exc}")]

    if not isinstance(manifest, dict):
        issues.append(_err("manifest.json must be object"))
        manifest = {}
    if not isinstance(script, dict):
        return issues + [_err("script.json must be object")]

    issues.extend(_schema_issues(manifest if manifest_path.is_file() else None, script))

    extra_manifest = sorted(set(manifest) - MANIFEST_KEYS)
    if extra_manifest:
        issues.append(_err(f"manifest unknown fields {extra_manifest}"))
    extra_script = sorted(set(script) - SCRIPT_KEYS)
    if extra_script:
        issues.append(_err(f"script unknown fields {extra_script}"))

    if manifest_path.is_file() and manifest.get("protocolVersion") != PROTOCOL_VERSION:
        issues.append(_err('manifest.protocolVersion must be "1.1"'))
    if script.get("protocolVersion") != PROTOCOL_VERSION:
        issues.append(_err('script.protocolVersion must be "1.1"'))
    man_protocol = manifest.get("protocolVersion")
    script_protocol = script.get("protocolVersion")
    if man_protocol == PROTOCOL_VERSION and script_protocol == PROTOCOL_VERSION and man_protocol != script_protocol:
        issues.append(_err("manifest.protocolVersion must match script.protocolVersion"))
    task_name = script.get("taskName")
    if not task_name:
        issues.append(_err("script.taskName required"))
    elif isinstance(task_name, str) and ("/" in task_name or "\\" in task_name):
        issues.append(_err("script.taskName must not contain slash"))
    if "taskId" in script:
        task_id = script.get("taskId")
        if not isinstance(task_id, int) or isinstance(task_id, bool) or task_id < 0:
            issues.append(_err("script.taskId must be an integer >= 0"))
    launch = script.get("launchType")
    if launch is not None and launch not in ("immediate", "homeFirst"):
        issues.append(_err("script.launchType must be immediate|homeFirst"))

    script_res = script.get("resolution")
    man_res = manifest.get("resolution")
    if not isinstance(man_res, dict) or not isinstance(man_res.get("width"), int) or not isinstance(man_res.get("height"), int):
        issues.append(_err("manifest.resolution.width/height required as integers"))
    if not isinstance(script_res, dict) or not isinstance(script_res.get("width"), int) or not isinstance(script_res.get("height"), int):
        issues.append(_err("script.resolution.width/height required as integers"))
        return issues
    width, height = script_res["width"], script_res["height"]
    if width < 1 or height < 1:
        issues.append(_err("resolution width/height must be >= 1"))
    if width > MAX_RESOLUTION_WIDTH or height > MAX_RESOLUTION_HEIGHT:
        issues.append(_err(f"resolution width/height must be <= {MAX_RESOLUTION_WIDTH}"))
    if isinstance(man_res, dict) and (
        man_res.get("width") != script_res.get("width") or man_res.get("height") != script_res.get("height")
    ):
        issues.append(_err("script.resolution must match manifest.resolution"))
    man_dpi = manifest.get("dpi")
    script_dpi = script.get("dpi")
    if man_dpi is not None and script_dpi is not None and man_dpi != script_dpi:
        issues.append(_err("script.dpi must match manifest.dpi"))

    raw = json.dumps(script, ensure_ascii=False)
    for marker in FORBIDDEN_MARKERS:
        if marker in raw:
            issues.append(_err(f"forbidden marker in script.json: {marker}"))

    items = script.get("items")
    if not isinstance(items, list):
        issues.append(_err("script.items must be an array"))
        return issues

    declared_vars: dict[str, str] = {}
    declared_var_values: dict[str, Any] = {}
    declared_var_names: set[str] = set()
    referenced_images: set[str] = set()
    variables = script.get("variables")
    if variables is not None:
        if not isinstance(variables, list):
            issues.append(_err("script.variables must be array"))
        else:
            for idx, var in enumerate(variables):
                if not isinstance(var, dict):
                    issues.append(_err(f"variables[{idx}] must be object"))
                    continue
                extra = sorted(set(var) - {"id", "name", "type", "value", "scope", "x", "y", "region", "imagePath", "items"})
                if extra:
                    issues.append(_err(f"variables[{idx}] unknown fields {extra}"))
                vid = var.get("id")
                if not isinstance(vid, str) or not VAR_ID_RE.match(vid):
                    issues.append(_err(f"invalid variable id: {vid!r}"))
                    continue
                if vid in declared_vars:
                    issues.append(_err(f"duplicate variable id: {vid}"))
                vtype = var.get("type")
                if vtype not in VAR_TYPES:
                    issues.append(_err(f"{vid}.type must be text|number|position|area|picture|textArray|numberArray|time|timeNow"))
                else:
                    declared_vars[vid] = str(vtype)
                    if "value" in var:
                        declared_var_values[vid] = var.get("value")
                if vtype == "number" and "value" in var and not _is_number(var.get("value")):
                    issues.append(_err(f"{vid}.value must be a JSON number when type=number"))
                elif vtype == "text" and "value" in var and not isinstance(var.get("value"), str):
                    issues.append(_err(f"{vid}.value must be string when type=text"))
                elif vtype == "position":
                    has_xy = "x" in var or "y" in var
                    has_region = "region" in var
                    if has_xy == has_region:
                        issues.append(_err(f"{vid}: position use only one of x+y or region"))
                    elif has_xy:
                        if "x" not in var or "y" not in var:
                            issues.append(_err(f"{vid}: position x and y must appear together"))
                        else:
                            _xy_in_screen(var.get("x"), var.get("y"), width, height, vid, issues)
                    else:
                        _check_region(var.get("region"), width, height, f"{vid}.region", issues)
                elif vtype == "area":
                    _check_region(var.get("region"), width, height, f"{vid}.region", issues)
                elif vtype == "picture":
                    if "imagePath" in var:
                        image_path = var.get("imagePath")
                        if not isinstance(image_path, str) or not IMAGE_PATH_RE.match(image_path) or ".." in image_path:
                            issues.append(_err(f"{vid}: bad imagePath"))
                        else:
                            referenced_images.add(image_path)
                            if not (bundle / image_path).is_file():
                                issues.append(_err(f"missing image file: {image_path}"))
                elif vtype == "textArray":
                    var_items = var.get("items", [])
                    if not isinstance(var_items, list) or any(not isinstance(item, str) for item in var_items):
                        issues.append(_err(f"{vid}.items must be string array"))
                elif vtype == "numberArray":
                    var_items = var.get("items", [])
                    if not isinstance(var_items, list) or any(not _is_number(item) for item in var_items):
                        issues.append(_err(f"{vid}.items must be number array"))
                elif vtype == "time":
                    if not _is_time_text(var.get("value")):
                        issues.append(_err(f"{vid}.value must be yyyy-MM-dd HH:mm:ss, yyyy-MM-dd, or HH:mm:ss"))
                elif vtype == "timeNow" and "value" in var:
                    issues.append(_err(f"{vid}: timeNow must not write value"))
                if "scope" in var and var.get("scope") not in ("job", "global"):
                    issues.append(_err(f"{vid}.scope must be job|global"))
                name = var.get("name")
                if name is not None and (not isinstance(name, str) or not name.strip()):
                    issues.append(_err(f"{vid}.name must be a non-empty string"))
                else:
                    resolved_name = name.strip() if isinstance(name, str) and name.strip() else vid
                    if resolved_name in declared_var_names:
                        issues.append(_err(f"duplicate variable name: {resolved_name}"))
                    declared_var_names.add(resolved_name)

    declared_groups: set[str] = set()
    referenced_files: set[str] = set()
    text_groups = script.get("textGroups")
    if text_groups is not None:
        if not isinstance(text_groups, list):
            issues.append(_err("script.textGroups must be array"))
        else:
            for idx, group in enumerate(text_groups):
                if not isinstance(group, dict):
                    issues.append(_err(f"textGroups[{idx}] must be object"))
                    continue
                extra = sorted(set(group) - {"id", "name", "file"})
                if extra:
                    issues.append(_err(f"textGroups[{idx}] unknown fields {extra}"))
                gid = group.get("id")
                if not isinstance(gid, str) or not TG_ID_RE.match(gid):
                    issues.append(_err(f"invalid textGroup id: {gid!r}"))
                    continue
                if gid in declared_groups:
                    issues.append(_err(f"duplicate textGroup id: {gid}"))
                declared_groups.add(gid)
                file_path = group.get("file")
                if not isinstance(file_path, str) or not FILE_PATH_RE.match(file_path) or ".." in file_path:
                    issues.append(_err(f"{gid}.file must be files/..."))
                else:
                    referenced_files.add(file_path)
                    if not (bundle / file_path).is_file():
                        issues.append(_err(f"missing file: {file_path}"))

    nodes = collect_nodes(items)
    ids: set[str] = set()
    script_files: set[str] = set()

    for node, in_group in nodes:
        nid = node.get("id")
        if not isinstance(nid, str) or not ID_RE.match(nid):
            issues.append(_err(f"invalid id: {nid!r}"))
            continue
        is_group = node.get("itemType") == "group" or (
            node.get("actions") is not None and not node.get("actionType")
        )
        if is_group:
            if not GRP_ID_RE.match(nid):
                issues.append(_err(f"{nid}: group id must be grp_*"))
        elif not ACT_ID_RE.match(nid):
            issues.append(_err(f"{nid}: action id must be act_*"))
        if nid in ids:
            issues.append(_err(f"duplicate id: {nid}"))
        ids.add(nid)

    def check_flow(node: dict[str, Any], key: str) -> None:
        val = node.get(key)
        if val is None:
            return
        nid = node.get("id")
        if isinstance(val, str):
            issues.append(
                _err(f'{nid}.{key} must be object e.g. {{"type":"goto","target":"act_x"}}, got string')
            )
            return
        if not isinstance(val, dict):
            issues.append(_err(f"{nid}.{key} must be object"))
            return
        extra = sorted(set(val) - {"type", "target"})
        if extra:
            issues.append(_err(f"{nid}.{key} unknown fields {extra}"))
        typ = val.get("type")
        if typ not in FLOW_TYPES:
            issues.append(_err(f"{nid}.{key}.type invalid: {typ!r}"))
            return
        if typ == "goto":
            target = val.get("target")
            if not isinstance(target, str) or target not in ids:
                issues.append(_err(f"{nid}.{key}.target dangling: {target!r}"))
        elif "target" in val:
            issues.append(_err(f"{nid}.{key}: target only allowed when type=goto"))

    def check_nested_flow(val: Any, label: str, allowed: frozenset[str]) -> None:
        if not isinstance(val, dict):
            issues.append(_err(f'{label} must be object e.g. {{"type":"next"}}'))
            return
        extra = sorted(set(val) - {"type", "target"})
        if extra:
            issues.append(_err(f"{label} unknown fields {extra}"))
        typ = val.get("type")
        if typ not in allowed:
            issues.append(_err(f"{label}.type must be {'|'.join(sorted(allowed))}"))
            return
        if typ == "goto":
            target = val.get("target")
            if not isinstance(target, str) or target not in ids:
                issues.append(_err(f"{label}.target dangling: {target!r}"))
        elif "target" in val:
            issues.append(_err(f"{label}: target only allowed when type=goto"))

    def check_conditions(owner: dict[str, Any], nid: str, base: str, owner_keys: frozenset[str] = frozenset(), item_extra: frozenset[str] = frozenset()) -> None:
        _check_when(
            owner, nid, width, height, bundle, referenced_images, issues,
            declared_var_names, declared_vars, declared_var_values,
            base=base, owner_keys=owner_keys, item_extra_keys=item_extra,
        )

    def check_point(raw: Any, label: str, allowed: frozenset[str]) -> None:
        if not isinstance(raw, dict):
            issues.append(_err(f'{label} must be a point object e.g. {{"type":"fixed","x":100,"y":200}}'))
            return
        typ = raw.get("type")
        if typ not in allowed:
            issues.append(_err(f"{label}.type must be {'|'.join(sorted(allowed))}"))
            return
        common = {"type", "holdMs"} if typ == "move" else {"type", "holdMs", "offsetX", "offsetY"}
        keys_by_type = {
            "fixed": {"x", "y"},
            "var": {"varId"},
            "move": {"dx", "dy"},
            "image": {"imagePath", "varId", "threshold"} | SEARCH_REGION_KEYS,
            "text": {"text", "varId", "matchMode", "matchIndex", "ocrMode"} | SEARCH_REGION_KEYS,
            "color": {"color", "threshold", "x", "y"} | SEARCH_REGION_KEYS,
            "node": set(NODE_KEYS),
        }
        extra = sorted(set(raw) - common - keys_by_type[typ])
        if extra:
            issues.append(_err(f"{label} unknown fields {extra}"))
        if typ == "fixed":
            _xy_in_screen(raw.get("x"), raw.get("y"), width, height, label, issues)
        elif typ == "var":
            _check_declared_var(raw.get("varId"), f"{label}.varId", declared_vars, issues, expect="position")
        elif typ == "move":
            if not _is_number(raw.get("dx")) or not _is_number(raw.get("dy")):
                issues.append(_err(f"{label}: move requires dx and dy (pixels relative to previous point)"))
        elif typ == "image":
            _check_image_or_var(raw, label, bundle, referenced_images, declared_vars, issues)
            _check_search_region(raw, label, width, height, declared_vars, issues)
        elif typ == "text":
            has_var = _is_var_id(raw.get("varId"))
            has_text = isinstance(raw.get("text"), str) and bool(raw.get("text"))
            if has_var == has_text:
                issues.append(_err(f"{label}: use only one of text or varId"))
            if has_var:
                _check_declared_var(raw.get("varId"), f"{label}.varId", declared_vars, issues, allowed={"text", "number"})
            else:
                _check_var_interp(raw.get("text"), f"{label}.text", declared_var_names, issues)
            if raw.get("matchMode") not in (None, "exact", "contains", "similar"):
                issues.append(_err(f"{label}.matchMode must be exact|contains|similar"))
            if "matchIndex" in raw and (not isinstance(raw.get("matchIndex"), int) or isinstance(raw.get("matchIndex"), bool)):
                issues.append(_err(f"{label}.matchIndex must be integer"))
            _check_search_region(raw, label, width, height, declared_vars, issues)
            _check_ocr_mode(raw, label, issues, ocr_path=True, allowed=OCR_MODE_EXTRACT)
        elif typ == "color":
            if not isinstance(raw.get("color"), str) or not COLOR_RE.match(raw.get("color") or ""):
                issues.append(_err(f"{label}.color must be #RRGGBB"))
            if "x" in raw or "y" in raw:
                _xy_in_screen(raw.get("x"), raw.get("y"), width, height, label, issues)
            _check_search_region(raw, label, width, height, declared_vars, issues)
            _check_color_target(raw, label, issues)
        elif typ == "node":
            _check_node_fields(
                raw, label, issues, True, allow_interp=True, declared_names=declared_var_names,
                declared_vars=declared_vars, declared_values=declared_var_values,
            )
            _check_node_interp(raw, label, declared_var_names, issues)
        if "threshold" in raw:
            thr = raw.get("threshold")
            if not _is_number(thr) or not (0.5 <= float(thr) <= 1.0):
                issues.append(_err(f"{label}.threshold must be 0.5~1.0"))
        _check_ms_pair(raw, "holdMs", label, issues)
        for key in ("offsetX", "offsetY"):
            if key in raw and not _is_number(raw.get(key)):
                issues.append(_err(f"{label}.{key} must be pixels"))

    def check_ext_action(node: dict[str, Any], nid: str, action_type: str) -> None:
        if action_type == "slide":
            check_point(node.get("start"), f"{nid}.start", POINT_TYPES - {"move"})
            via = node.get("via")
            if via is not None:
                if not isinstance(via, list):
                    issues.append(_err(f"{nid}.via must be array of points"))
                else:
                    for idx, point in enumerate(via):
                        check_point(point, f"{nid}.via[{idx}]", POINT_TYPES)
            check_point(node.get("end"), f"{nid}.end", POINT_TYPES)
            _check_ms_pair(node, "duration", nid, issues, min_ms=1)
            _check_retry(node, nid, issues)
        elif action_type == "mergeSlide":
            check_point(node.get("target"), f"{nid}.target", frozenset({"image", "text", "node"}))
            _check_ms_pair(node, "duration", nid, issues, min_ms=1)
            _check_ms_pair(node, "startHoldMs", nid, issues)
            _check_ms_pair(node, "endHoldMs", nid, issues)
            _check_retry(node, nid, issues)
        elif action_type == "clickFeature":
            _check_image_or_var(node, nid, bundle, referenced_images, declared_vars, issues)
            _check_search_region(node, nid, width, height, declared_vars, issues)
            if "threshold" in node:
                thr = node.get("threshold")
                if not _is_number(thr) or not (0.5 <= float(thr) <= 1.0):
                    issues.append(_err(f"{nid}.threshold must be 0.5~1.0"))
            _check_retry(node, nid, issues)
            if "duration" in node:
                _check_delay_or_duration(node.get("duration"), f"{nid}.duration", issues, max_ms=MAX_GESTURE_MS)
        elif action_type == "gestureGroup":
            if node.get("mode") not in (None, "sequence", "random"):
                issues.append(_err(f"{nid}.mode must be sequence|random"))
            sub = node.get("items")
            if not isinstance(sub, list) or not sub:
                issues.append(_err(f"{nid}.items must be non-empty array"))
                return
            _check_pos_int(node, "count", nid, issues)
            for idx, item in enumerate(sub):
                label = f"{nid}.items[{idx}]"
                if not isinstance(item, dict):
                    issues.append(_err(f"{label} must be object"))
                    continue
                base = {"type", "name", "delayMs"}
                kind = item.get("type")
                if kind == "click":
                    _check_unknown_keys(item, frozenset(base | {"x", "y", "varId", "duration"}), label, issues)
                    if _is_var_id(item.get("varId")):
                        if "x" in item or "y" in item:
                            issues.append(_err(f"{label}: use only one of x+y or varId"))
                        _check_declared_var(item.get("varId"), f"{label}.varId", declared_vars, issues, expect="position")
                    else:
                        _xy_in_screen(item.get("x"), item.get("y"), width, height, label, issues)
                    if "duration" in item:
                        _check_delay_or_duration(item.get("duration"), f"{label}.duration", issues, max_ms=MAX_GESTURE_MS)
                elif kind == "swipe":
                    _check_unknown_keys(item, frozenset(base | {"startX", "startY", "endX", "endY", "duration", "startHoldMs", "endHoldMs"}), label, issues)
                    _xy_in_screen(item.get("startX"), item.get("startY"), width, height, f"{label}.start", issues)
                    _xy_in_screen(item.get("endX"), item.get("endY"), width, height, f"{label}.end", issues)
                    if "duration" in item and not _is_number(item.get("duration")):
                        issues.append(_err(f"{label}.duration must be number"))
                    for hold_key in ("startHoldMs", "endHoldMs"):
                        if hold_key in item:
                            _check_delay_or_duration(item.get(hold_key), f"{label}.{hold_key}", issues, min_ms=0, max_ms=MAX_GESTURE_MS)
                elif kind == "gesture":
                    _check_unknown_keys(item, frozenset(base | {"points", "duration"}), label, issues)
                    pts = item.get("points")
                    if not isinstance(pts, list) or len(pts) < 2:
                        issues.append(_err(f"{label}.points must be array with >= 2 points"))
                    else:
                        _check_gesture_points(pts, width, height, label, issues)
                else:
                    issues.append(_err(f"{label}.type must be click|swipe|gesture"))
                if "delayMs" in item:
                    _check_delay_or_duration(item.get("delayMs"), f"{label}.delayMs", issues)
        elif action_type == "globalMonitor":
            mode = node.get("mode", "start")
            if mode not in ("start", "stop"):
                issues.append(_err(f"{nid}.mode must be start|stop"))
            _check_bool(node, "sync", nid, issues)
            if "checkIntervalMs" in node and not _is_number(node.get("checkIntervalMs")):
                issues.append(_err(f"{nid}.checkIntervalMs must be number"))
            monitors = node.get("monitors")
            if mode == "stop":
                if monitors is not None:
                    issues.append(_err(f"{nid}: mode=stop must not have monitors"))
                return
            if not isinstance(monitors, list) or not monitors:
                issues.append(_err(f"{nid}.monitors must be non-empty array when mode=start"))
                return
            for idx, monitor in enumerate(monitors):
                label = f"{nid}.monitors[{idx}]"
                if not isinstance(monitor, dict):
                    issues.append(_err(f"{label} must be object"))
                    continue
                _check_bool(monitor, "enabled", label, issues)
                check_conditions(monitor, nid, label, owner_keys=frozenset({"name", "enabled", "then"}))
                if "then" not in monitor:
                    issues.append(_err(f"{label}.then required (what to do when matched)"))
                else:
                    check_nested_flow(monitor.get("then"), f"{label}.then", MONITOR_FLOW_TYPES)
        elif action_type == "listenNotify":
            source = node.get("source", "text")
            if source == "text":
                has_var = _is_var_id(node.get("varId"))
                has_text = isinstance(node.get("text"), str) and bool(node.get("text"))
                if has_var == has_text:
                    issues.append(_err(f"{nid}: use only one of text or varId"))
                if has_var:
                    _check_declared_var(node.get("varId"), f"{nid}.varId", declared_vars, issues, allowed={"text", "number"})
            elif source == "clipboard":
                if "text" in node or "varId" in node:
                    issues.append(_err(f"{nid}: source=clipboard must not have text/varId"))
            else:
                issues.append(_err(f"{nid}.source must be text|clipboard"))
            if node.get("matchMode") not in (None, "contains", "exact"):
                issues.append(_err(f"{nid}.matchMode must be contains|exact"))
            _check_pos_int(node, "timeoutSec", nid, issues)
            _check_bool(node, "clickNotify", nid, issues)
        elif action_type == "countdown":
            has_var = "varId" in node
            has_ms = "durationMs" in node
            if has_var == has_ms:
                issues.append(_err(f"{nid}: use only one of durationMs or varId"))
            if has_var:
                _check_declared_var(node.get("varId"), f"{nid}.varId", declared_vars, issues, expect="time")
            if has_ms and (not isinstance(node.get("durationMs"), int) or isinstance(node.get("durationMs"), bool) or node["durationMs"] < 0):
                issues.append(_err(f"{nid}.durationMs must be integer >= 0"))
            if "then" in node:
                check_nested_flow(node.get("then"), f"{nid}.then", frozenset({"pause", "stop", "goto"}))
            _check_bool(node, "showUi", nid, issues)
        elif action_type == "multiJump":
            sub = node.get("items")
            if not isinstance(sub, list) or not sub:
                issues.append(_err(f"{nid}.items must be non-empty array of conditions with then"))
            else:
                check_conditions({"items": sub}, nid, f"{nid}", item_extra=frozenset({"then"}))
                for idx, item in enumerate(sub):
                    if isinstance(item, dict):
                        if "then" not in item:
                            issues.append(_err(f"{nid}.items[{idx}].then required"))
                        else:
                            check_nested_flow(item.get("then"), f"{nid}.items[{idx}].then", FLOW_TYPES)
            _check_retry(node, nid, issues)
        elif action_type == "dialogTip":
            has_content = "content" in node
            tabs = node.get("tabs")
            if has_content == (tabs is not None):
                issues.append(_err(f"{nid}: use only one of content (plain text) or tabs (form)"))
            if "autoCloseMs" in node and (not _is_number(node.get("autoCloseMs")) or node["autoCloseMs"] < 0):
                issues.append(_err(f"{nid}.autoCloseMs must be number >= 0"))
            if has_content:
                _check_var_interp(node.get("content"), f"{nid}.content", declared_var_names, issues)
            if tabs is None:
                return
            if not isinstance(tabs, list) or not tabs:
                issues.append(_err(f"{nid}.tabs must be non-empty array"))
                return
            for t_idx, tab in enumerate(tabs):
                t_label = f"{nid}.tabs[{t_idx}]"
                if not isinstance(tab, dict):
                    issues.append(_err(f"{t_label} must be object"))
                    continue
                _check_unknown_keys(tab, frozenset({"name", "fields"}), t_label, issues)
                fields = tab.get("fields")
                if not isinstance(fields, list) or not fields:
                    issues.append(_err(f"{t_label}.fields must be non-empty array"))
                    continue
                for f_idx, field in enumerate(fields):
                    f_label = f"{t_label}.fields[{f_idx}]"
                    if not isinstance(field, dict):
                        issues.append(_err(f"{f_label} must be object"))
                        continue
                    kind = field.get("type")
                    if kind == "input":
                        _check_unknown_keys(field, frozenset({"type", "title", "varId", "showDefault", "singleLine"}), f_label, issues)
                        _check_declared_var(field.get("varId"), f"{f_label}.varId", declared_vars, issues, allowed={"text", "number"})
                    elif kind == "single":
                        _check_unknown_keys(field, frozenset({"type", "title", "varId", "options", "style", "singleLine"}), f_label, issues)
                        _check_declared_var(field.get("varId"), f"{f_label}.varId", declared_vars, issues, allowed={"text", "number"})
                        if field.get("style") not in (None, "tiled", "dropdown"):
                            issues.append(_err(f"{f_label}.style must be tiled|dropdown"))
                    elif kind == "multi":
                        _check_unknown_keys(field, frozenset({"type", "title", "options"}), f_label, issues)
                    elif kind == "text":
                        _check_unknown_keys(field, frozenset({"type", "title"}), f_label, issues)
                    elif kind == "line":
                        _check_unknown_keys(field, frozenset({"type"}), f_label, issues)
                    else:
                        issues.append(_err(f"{f_label}.type must be input|single|multi|text|line"))
                    for key in ("showDefault", "singleLine"):
                        _check_bool(field, key, f_label, issues)
                    if kind in ("single", "multi"):
                        options = field.get("options")
                        if not isinstance(options, list) or not options:
                            issues.append(_err(f"{f_label}.options must be non-empty array"))
                            continue
                        for o_idx, opt in enumerate(options):
                            o_label = f"{f_label}.options[{o_idx}]"
                            if not isinstance(opt, dict):
                                issues.append(_err(f"{o_label} must be object"))
                                continue
                            allowed_opt = {"title", "value", "selected"} | ({"varId"} if kind == "multi" else set())
                            _check_unknown_keys(opt, frozenset(allowed_opt), o_label, issues)
                            if kind == "multi":
                                _check_declared_var(opt.get("varId"), f"{o_label}.varId", declared_vars, issues, allowed={"text", "number"})
                            _check_bool(opt, "selected", o_label, issues)
        elif action_type in ("excelRead", "excelWrite"):
            _check_rel_path(node, nid, issues)
            _check_var_interp(node.get("path"), f"{nid}.path", declared_var_names, issues)
            if node.get("format") not in (None, "xls", "xlsx"):
                issues.append(_err(f"{nid}.format must be xls|xlsx"))
            row_modes = ("fixed", "increment") if action_type == "excelRead" else ("fixed", "append")
            row_mode = node.get("rowMode", "fixed")
            if row_mode not in row_modes:
                issues.append(_err(f"{nid}.rowMode must be {'|'.join(row_modes)}"))
            if row_mode == "append":
                if "row" in node:
                    issues.append(_err(f"{nid}: rowMode=append must not have row"))
            else:
                row = node.get("row")
                if isinstance(row, str) and _has_var_interp(row):
                    _check_var_interp(row, f"{nid}.row", declared_var_names, issues)
                elif not isinstance(row, int) or isinstance(row, bool):
                    issues.append(_err(f"{nid}.row required: integer (1 = first row, negative from end) or @{{name}}"))
            cols = node.get("cols")
            if not isinstance(cols, list) or not cols:
                issues.append(_err(f"{nid}.cols must be non-empty array"))
                return
            for idx, col in enumerate(cols):
                c_label = f"{nid}.cols[{idx}]"
                if not isinstance(col, dict):
                    issues.append(_err(f"{c_label} must be object"))
                    continue
                index = col.get("col")
                if isinstance(index, str) and _has_var_interp(index):
                    _check_var_interp(index, f"{c_label}.col", declared_var_names, issues)
                elif not isinstance(index, int) or isinstance(index, bool) or index < 1:
                    issues.append(_err(f"{c_label}.col required: integer >= 1 or @{{name}}"))
                if action_type == "excelRead":
                    _check_unknown_keys(col, frozenset({"col", "saveTo"}), c_label, issues)
                    _check_declared_var(col.get("saveTo"), f"{c_label}.saveTo", declared_vars, issues, allowed={"text", "number"})
                else:
                    _check_unknown_keys(col, frozenset({"col", "value"}), c_label, issues)
                    value = col.get("value")
                    if not isinstance(value, (str, int, float)) or isinstance(value, bool):
                        issues.append(_err(f"{c_label}.value must be text (may contain @{{name}})"))
                    else:
                        _check_var_interp(value, f"{c_label}.value", declared_var_names, issues)
        elif action_type == "email":
            for key in ("from", "smtpHost", "to", "subject", "content"):
                if not isinstance(node.get(key), str) or not node.get(key):
                    issues.append(_err(f"{nid}.{key} required"))
            if "authCode" in node and not isinstance(node.get("authCode"), str):
                issues.append(_err(f"{nid}.authCode must be string"))
            elif not node.get("authCode"):
                issues.append(_warn(f"{nid}.authCode empty; user fills the SMTP auth code in the App"))
            port = node.get("smtpPort")
            if port is not None and (not isinstance(port, int) or isinstance(port, bool) or not 1 <= port <= 65535):
                issues.append(_err(f"{nid}.smtpPort must be 1~65535"))
            _check_bool(node, "ssl", nid, issues)
            for key in ("to", "subject", "content"):
                _check_var_interp(node.get(key), f"{nid}.{key}", declared_var_names, issues)
        elif action_type == "shareFile":
            _check_rel_path(node, nid, issues)
            _check_var_interp(node.get("path"), f"{nid}.path", declared_var_names, issues)
        elif action_type == "playSound":
            source = node.get("source", "preset")
            if source == "preset":
                sound = node.get("sound")
                if sound is not None and (not isinstance(sound, int) or isinstance(sound, bool) or not 1 <= sound <= MAX_PLAY_SOUND_PRESET):
                    issues.append(_err(f"{nid}.sound must be preset number 1~{MAX_PLAY_SOUND_PRESET}"))
            elif source == "url":
                _check_http_url(node.get("url"), nid, issues)
                _check_var_interp(node.get("url"), f"{nid}.url", declared_var_names, issues)
            elif source == "tts":
                if not isinstance(node.get("text"), str) or not node.get("text"):
                    issues.append(_err(f"{nid}: source=tts requires text"))
                _check_var_interp(node.get("text"), f"{nid}.text", declared_var_names, issues)
            else:
                issues.append(_err(f"{nid}.source must be preset|url|tts"))
            _check_pos_int(node, "count", nid, issues)
            if "intervalMs" in node and (not _is_number(node.get("intervalMs")) or node["intervalMs"] < 0):
                issues.append(_err(f"{nid}.intervalMs must be number >= 0"))
            _check_bool(node, "waitFinish", nid, issues)
        elif action_type == "ai":
            provider = node.get("provider", "deepseek")
            if provider not in AI_PROVIDERS:
                issues.append(_err(f"{nid}.provider must be {'|'.join(AI_PROVIDERS)}"))
            if provider == "custom":
                if not isinstance(node.get("customUrl"), str) or not node.get("customUrl"):
                    issues.append(_err(f"{nid}: provider=custom requires customUrl"))
            elif "customUrl" in node or "apiFormat" in node:
                issues.append(_err(f"{nid}: customUrl/apiFormat only when provider=custom"))
            if node.get("apiFormat") not in (None,) + AI_FORMATS:
                issues.append(_err(f"{nid}.apiFormat must be {'|'.join(AI_FORMATS)}"))
            if not node.get("apiKey"):
                issues.append(_warn(f"{nid}.apiKey empty; user fills it in the App"))
            mode = node.get("mode", "text")
            if mode not in ("text", "action"):
                issues.append(_err(f"{nid}.mode must be text|action"))
            if not isinstance(node.get("question"), str) or not node.get("question"):
                issues.append(_err(f"{nid}.question required"))
            _check_var_interp(node.get("question"), f"{nid}.question", declared_var_names, issues)
            images = node.get("images")
            if images is not None:
                if not isinstance(images, list):
                    issues.append(_err(f"{nid}.images must be array of picture var ids"))
                else:
                    for idx, vid in enumerate(images):
                        _check_declared_var(vid, f"{nid}.images[{idx}]", declared_vars, issues, expect="picture")
            if mode == "action" and ("saveTo" in node or "parses" in node):
                issues.append(_err(f"{nid}: mode=action does not save text; remove saveTo/parses"))
            if "saveTo" in node:
                _check_declared_var(node.get("saveTo"), f"{nid}.saveTo", declared_vars, issues, allowed={"text", "number"})
            _check_parses(node.get("parses"), f"{nid}.parses", declared_vars, issues)
            _check_bool(node, "compress", nid, issues)
            headers = node.get("headers")
            if headers is not None and not isinstance(headers, dict):
                issues.append(_err(f"{nid}.headers must be object"))

    def walk_action(node: dict[str, Any], in_group: bool) -> None:
        nid = str(node.get("id"))
        if "delayMs" in node:
            _check_delay_ms(node.get("delayMs"), f"{nid}.delayMs", declared_vars, declared_var_values, issues)
        if "loop" in node:
            _check_loop(node.get("loop"), nid, issues, declared_vars, declared_var_values)
        if "enabled" in node and not isinstance(node.get("enabled"), bool):
            issues.append(_err(f"{nid}.enabled must be boolean"))
        if "name" in node and not isinstance(node.get("name"), str):
            issues.append(_err(f"{nid}.name must be string"))
        if "when" in node:
            _check_when(
                node.get("when"),
                nid,
                width,
                height,
                bundle,
                referenced_images,
                issues,
                declared_var_names,
                declared_vars,
                declared_var_values,
            )

        if node.get("itemType") == "group" or (
            node.get("actions") is not None and not node.get("actionType")
        ):
            if node.get("itemType") != "group":
                issues.append(_err(f"{nid}: group must set itemType=group"))
            _check_unknown_keys(node, COMMON_KEYS | {"actions"}, nid, issues)
            if "actions" not in node or not isinstance(node.get("actions"), list):
                issues.append(_err(f"{nid}: group.actions required"))
            if node.get("actionType"):
                issues.append(_err(f"{nid}: group must not have actionType"))
            for child in node.get("actions") or []:
                if not isinstance(child, dict):
                    issues.append(_err(f"{nid}: group child must be object"))
                    continue
                walk_action(child, True)
            check_flow(node, "onSuccess")
            check_flow(node, "onFail")
            return

        if not in_group and node.get("itemType") != "action":
            issues.append(_err(f"{nid}: top-level action must set itemType=action"))
        action_type = node.get("actionType")
        if action_type not in OPEN_ACTION_TYPES:
            issues.append(_err(f"{nid}: actionType not open: {action_type}"))
            return
        allowed = COMMON_KEYS | {"actionType"} | ACTION_KEYS[action_type]
        _check_unknown_keys(node, allowed, nid, issues)
        if "items" in node and action_type not in ("gestureGroup", "multiJump"):
            issues.append(_err(f"{nid}: use actions not items inside group"))
        if "actions" in node:
            issues.append(_err(f"{nid}: action node should not have actions"))

        if action_type == "click":
            has_var = _is_var_id(node.get("varId"))
            has_xy = "x" in node or "y" in node
            if has_var == has_xy:
                issues.append(_err(f"{nid}: click use only one of x,y or varId"))
            elif has_var:
                _check_declared_var(node.get("varId"), f"{nid}.varId", declared_vars, issues, expect="position")
            elif "x" not in node or "y" not in node:
                issues.append(_err(f"{nid}: click requires x,y"))
            else:
                _xy_in_screen(node.get("x"), node.get("y"), width, height, f"{nid}.click", issues)
            if "duration" in node:
                _check_delay_or_duration(node.get("duration"), f"{nid}.duration", issues, max_ms=MAX_GESTURE_MS)
        elif action_type == "swipe":
            start_var = _is_var_id(node.get("startVarId"))
            end_var = _is_var_id(node.get("endVarId"))
            start_xy = "startX" in node or "startY" in node
            end_xy = "endX" in node or "endY" in node
            if start_var == start_xy:
                issues.append(_err(f"{nid}: swipe start use only one of startX,startY or startVarId"))
            elif start_var:
                _check_declared_var(node.get("startVarId"), f"{nid}.startVarId", declared_vars, issues, expect="position")
            elif "startX" not in node or "startY" not in node:
                issues.append(_err(f"{nid}: swipe requires startX,startY"))
            else:
                _xy_in_screen(node.get("startX"), node.get("startY"), width, height, f"{nid}.start", issues)
            if end_var == end_xy:
                issues.append(_err(f"{nid}: swipe end use only one of endX,endY or endVarId"))
            elif end_var:
                _check_declared_var(node.get("endVarId"), f"{nid}.endVarId", declared_vars, issues, expect="position")
            elif "endX" not in node or "endY" not in node:
                issues.append(_err(f"{nid}: swipe requires endX,endY"))
            else:
                _xy_in_screen(node.get("endX"), node.get("endY"), width, height, f"{nid}.end", issues)
            if "duration" in node and not _is_number(node["duration"]):
                issues.append(_err(f"{nid}.duration must be number"))
            elif "duration" in node and (node["duration"] < 1 or node["duration"] > MAX_GESTURE_MS):
                issues.append(_warn(f"{nid}.duration outside 1~{MAX_GESTURE_MS}; native swipe editor only requires a filled number, runtime clamps"))
            for hold in ("startHoldMs", "endHoldMs"):
                if hold in node and not _is_number(node[hold]):
                    issues.append(_err(f"{nid}.{hold} must be number"))
                elif hold in node and (node[hold] < 0 or node[hold] > MAX_GESTURE_MS):
                    issues.append(_warn(f"{nid}.{hold} outside 0~{MAX_GESTURE_MS}; native swipe editor only rejects values above 60000"))
        elif action_type == "gesture":
            points = node.get("points")
            if not isinstance(points, list) or len(points) < 2:
                issues.append(_err(f"{nid}: gesture requires at least 2 points"))
            else:
                _check_gesture_points(points, width, height, nid, issues)
                first = points[0] if isinstance(points[0], dict) else {}
                if _is_number(first.get("durationMs")) and first.get("durationMs"):
                    issues.append(_warn(f"{nid}: first gesture point durationMs is ignored; timing starts from the second point"))
            if "duration" in node and (not _is_number(node["duration"]) or node["duration"] < 1):
                issues.append(_err(f"{nid}.duration must be number >= 1"))
            elif "duration" in node and node["duration"] > MAX_GESTURE_MS:
                issues.append(_err(f"{nid}.duration must be <= {MAX_GESTURE_MS}"))
            if "reverse" in node and not isinstance(node.get("reverse"), bool):
                issues.append(_err(f"{nid}.reverse must be boolean"))
        elif action_type == "inputText":
            has_text = isinstance(node.get("text"), str) and bool(str(node.get("text")))
            group_id = node.get("textGroup")
            has_var = _is_var_id(node.get("varId"))
            chosen = sum((has_text, bool(group_id), has_var))
            empty_text = node.get("text") == ""
            if chosen > 1 or (chosen == 0 and not empty_text):
                issues.append(_err(f"{nid}: inputText use only one of text, textGroup, or varId"))
            if empty_text:
                issues.append(_err(f"{nid}: inputText.text must be non-empty"))
            if group_id:
                if not isinstance(group_id, str) or group_id not in declared_groups:
                    issues.append(_err(f"{nid}.textGroup dangling: {group_id!r}"))
            if has_var:
                _check_declared_var(
                    node.get("varId"),
                    f"{nid}.varId",
                    declared_vars,
                    issues,
                    allowed={"text", "number", "textArray", "numberArray"},
                )
                _check_array_index(
                    node,
                    nid,
                    declared_vars,
                    declared_var_values,
                    issues,
                    needed=declared_vars.get(node.get("varId")) in {"textArray", "numberArray"},
                )
            elif "varId" in node:
                issues.append(_err(f"{nid}.varId invalid: {node.get('varId')!r}"))
            else:
                _check_array_index(node, nid, declared_vars, declared_var_values, issues, needed=False)
            if "replace" in node and not isinstance(node.get("replace"), bool):
                issues.append(_err(f"{nid}.replace must be boolean"))
        elif action_type in ("openApp", "closeApp"):
            _check_package_name(node.get("packageName"), nid, issues)
        elif action_type == "key":
            if node.get("keyCode") not in KEY_CODES:
                issues.append(_err(f"{nid}: keyCode invalid: {node.get('keyCode')!r}"))
            count = node.get("count")
            if count is not None:
                if isinstance(count, str) and _has_var_interp(count):
                    _check_var_interp(count, f"{nid}.count", declared_var_names, issues)
                elif not isinstance(count, int) or isinstance(count, bool) or count < 1:
                    issues.append(_err(f"{nid}.count must be integer >= 1 or @{{name}}"))
            if "intervalMs" in node and (not _is_number(node.get("intervalMs")) or node["intervalMs"] < 0):
                issues.append(_err(f"{nid}.intervalMs must be number >= 0"))
        elif action_type == "toast":
            if not isinstance(node.get("text"), str) or not node.get("text"):
                issues.append(_err(f"{nid}: toast requires text"))
            if "durationMs" in node and (not _is_number(node["durationMs"]) or node["durationMs"] < 1):
                issues.append(_err(f"{nid}.durationMs must be number >= 1"))
            elif "durationMs" in node and node["durationMs"] > MAX_TOAST_MS:
                issues.append(_err(f"{nid}.durationMs must be <= {MAX_TOAST_MS}"))
            if "waitFinish" in node and not isinstance(node.get("waitFinish"), bool):
                issues.append(_err(f"{nid}.waitFinish must be boolean"))
        elif action_type == "clickImage":
            _check_image_or_var(node, nid, bundle, referenced_images, declared_vars, issues)
            _check_search_region(node, nid, width, height, declared_vars, issues)
            if "threshold" in node:
                thr = node.get("threshold")
                if not _is_number(thr) or not (0.5 <= float(thr) <= 1.0):
                    issues.append(_err(f"{nid}.threshold must be 0.5~1.0"))
            _check_retry(node, nid, issues)
        elif action_type == "clickContinue":
            has_var = _is_var_id(node.get("varId"))
            has_xy = "x" in node or "y" in node
            if has_var == has_xy:
                issues.append(_err(f"{nid}: clickContinue use only one of x,y or varId"))
            elif has_var:
                _check_declared_var(node.get("varId"), f"{nid}.varId", declared_vars, issues, expect="position")
            elif "x" not in node or "y" not in node:
                issues.append(_err(f"{nid}: clickContinue requires x,y"))
            else:
                _xy_in_screen(node.get("x"), node.get("y"), width, height, f"{nid}.clickContinue", issues)
            if not isinstance(node.get("clickCount"), int) or isinstance(node.get("clickCount"), bool):
                issues.append(_err(f"{nid}.clickCount must be integer"))
            if "intervalMs" in node and (not _is_number(node["intervalMs"]) or node["intervalMs"] < 1):
                issues.append(_err(f"{nid}.intervalMs must be number >= 1"))
            if "duration" in node:
                _check_delay_or_duration(node.get("duration"), f"{nid}.duration", issues, max_ms=MAX_GESTURE_MS)
            _check_press_lt_interval(node.get("duration"), node.get("intervalMs"), nid, issues)
        elif action_type in ("clickArea", "clickAreaRandom"):
            if action_type == "clickAreaRandom":
                has_var = _is_var_id(node.get("varId"))
                has_region = "region" in node
                if has_var == has_region:
                    issues.append(_err(f"{nid}: clickAreaRandom use only one of region or varId"))
                elif has_var:
                    _check_declared_var(node.get("varId"), f"{nid}.varId", declared_vars, issues, expect="area")
                else:
                    _check_region(node.get("region"), width, height, f"{nid}.region", issues)
            else:
                _check_region(node.get("region"), width, height, f"{nid}.region", issues)
            if action_type == "clickArea":
                for key in ("stepX", "stepY"):
                    if key not in node:
                        issues.append(_err(f"{nid}: clickArea requires {key} (runtime fails when grid step is missing)"))
                    elif not _is_number(node[key]) or node[key] < MIN_AREA_STEP:
                        issues.append(_err(f"{nid}.{key} must be number >= {MIN_AREA_STEP}"))
            elif not isinstance(node.get("clickCount"), int) or isinstance(node.get("clickCount"), bool):
                issues.append(_err(f"{nid}.clickCount must be integer"))
            if "intervalMs" in node and (not _is_number(node["intervalMs"]) or node["intervalMs"] < 1):
                issues.append(_err(f"{nid}.intervalMs must be number >= 1"))
            if "duration" in node:
                _check_delay_or_duration(node.get("duration"), f"{nid}.duration", issues, max_ms=MAX_GESTURE_MS)
            _check_press_lt_interval(node.get("duration"), node.get("intervalMs"), nid, issues)
        elif action_type == "gestureMulti":
            fingers = node.get("fingers")
            if not isinstance(fingers, list) or len(fingers) < 1:
                issues.append(_err(f"{nid}: gestureMulti requires at least 1 finger"))
            else:
                for idx, finger in enumerate(fingers):
                    label = f"{nid}.fingers[{idx}]"
                    if not isinstance(finger, dict):
                        issues.append(_err(f"{label} must be object"))
                        continue
                    ftype = finger.get("type")
                    if "delayMs" in finger:
                        delay = finger.get("delayMs")
                        if not _is_number(delay):
                            issues.append(_err(f"{label}.delayMs must be number"))
                        elif delay < 0:
                            issues.append(_warn(f"{label}.delayMs < 0; native finger delay editor can save any integer"))
                    if "duration" in finger and finger.get("type") == "swipe":
                        duration = finger.get("duration")
                        if not _is_number(duration):
                            issues.append(_err(f"{label}.duration must be number"))
                        elif duration < 1 or duration > MAX_GESTURE_MS:
                            issues.append(_warn(f"{label}.duration outside 1~{MAX_GESTURE_MS}; native swipe editor only requires a filled number"))
                    elif "duration" in finger:
                        _check_delay_or_duration(finger.get("duration"), f"{label}.duration", issues, max_ms=MAX_GESTURE_MS)
                    if ftype == "click":
                        extra = sorted(set(finger) - {"type", "x", "y", "duration", "delayMs"})
                        if extra:
                            issues.append(_err(f"{label} unknown fields {extra}"))
                        _xy_in_screen(finger.get("x"), finger.get("y"), width, height, label, issues)
                    elif ftype == "swipe":
                        extra = sorted(set(finger) - {"type", "startX", "startY", "endX", "endY", "duration", "delayMs"})
                        if extra:
                            issues.append(_err(f"{label} unknown fields {extra}"))
                        _xy_in_screen(finger.get("startX"), finger.get("startY"), width, height, f"{label}.start", issues)
                        _xy_in_screen(finger.get("endX"), finger.get("endY"), width, height, f"{label}.end", issues)
                    elif ftype == "gesture":
                        extra = sorted(set(finger) - {"type", "points", "duration", "delayMs"})
                        if extra:
                            issues.append(_err(f"{label} unknown fields {extra}"))
                        points = finger.get("points")
                        if not isinstance(points, list) or len(points) < 2:
                            issues.append(_err(f"{label}: gesture finger requires >=2 points"))
                        else:
                            _check_gesture_points(points, width, height, label, issues)
                    elif ftype == "clickContinue":
                        extra = sorted(set(finger) - {"type", "x", "y", "clickCount", "intervalMs", "duration", "delayMs"})
                        if extra:
                            issues.append(_err(f"{label} unknown fields {extra}"))
                        _xy_in_screen(finger.get("x"), finger.get("y"), width, height, label, issues)
                        if not isinstance(finger.get("clickCount"), int) or finger.get("clickCount") < 1:
                            issues.append(_err(f"{label}.clickCount must be integer >= 1"))
                        if "intervalMs" in finger and (not _is_number(finger["intervalMs"]) or finger["intervalMs"] < 1):
                            issues.append(_err(f"{label}.intervalMs must be number >= 1"))
                        _check_press_lt_interval(
                            finger.get("duration"),
                            finger.get("intervalMs"),
                            label,
                            issues,
                            allow_equal=False,
                        )
                    else:
                        issues.append(_err(f"{label}.type must be click|swipe|gesture|clickContinue"))
        elif action_type == "clickText":
            has_var = _is_var_id(node.get("varId"))
            has_text = isinstance(node.get("text"), str) and bool(node.get("text"))
            if node.get("text") == "" and not has_var:
                issues.append(_err(f"{nid}: clickText.text must be non-empty"))
            elif has_var == has_text:
                issues.append(_err(f"{nid}: clickText use only one of text or varId"))
            if has_var:
                _check_declared_var(
                    node.get("varId"),
                    f"{nid}.varId",
                    declared_vars,
                    issues,
                    allowed={"text", "number"},
                )
                if "source" in node and node.get("source") != "ocr":
                    issues.append(_err(f"{nid}: clickText varId still uses OCR; do not write source=node"))
            elif node.get("source") not in (None, "ocr", "node"):
                issues.append(_err(f"{nid}.source must be ocr|node"))
            if node.get("matchMode") not in (None, "exact", "contains", "similar"):
                issues.append(_err(f"{nid}.matchMode must be exact|contains|similar"))
            if "matchIndex" in node:
                _check_match_index(node.get("matchIndex"), f"{nid}.matchIndex", issues, declared_vars, declared_var_values)
            _check_search_region(node, nid, width, height, declared_vars, issues)
            _check_ocr_mode(
                node,
                nid,
                issues,
                ocr_path=has_var or node.get("source") in (None, "ocr"),
                allowed=OCR_MODE_TEXT,
            )
            _check_retry(node, nid, issues)
        elif action_type == "clickColor":
            if not isinstance(node.get("color"), str) or not COLOR_RE.match(node.get("color") or ""):
                issues.append(_err(f"{nid}.color must be #RRGGBB"))
            _check_search_region(node, nid, width, height, declared_vars, issues)
            if "x" in node or "y" in node:
                if "x" not in node or "y" not in node:
                    issues.append(_err(f"{nid}: clickColor x and y must be set together"))
                else:
                    _xy_in_screen(node.get("x"), node.get("y"), width, height, nid, issues)
            _check_color_target(node, nid, issues)
            if "threshold" in node:
                thr = node.get("threshold")
                if not _is_number(thr) or not (0.5 <= float(thr) <= 1.0):
                    issues.append(_err(f"{nid}.threshold must be 0.5~1.0"))
            _check_retry(node, nid, issues)
        elif action_type == "clickNode":
            _check_node_fields(
                node,
                nid,
                issues,
                True,
                allow_interp=True,
                declared_names=declared_var_names,
                declared_vars=declared_vars,
                declared_values=declared_var_values,
            )
            if not any(isinstance(node.get(k), str) and str(node.get(k)).strip() for k in ("nodeId", "nodeText", "nodeDesc")):
                issues.append(_warn(f"{nid}: clickNode has no nodeId/nodeText/nodeDesc; native editor only requires nodeClass"))
            if "nodeDepth" not in node:
                issues.append(_warn(f"{nid}: nodeDepth omitted; native clickNode editor allows empty depth"))
            if node.get("nodeText") and node.get("nodeDesc"):
                issues.append(_warn(f"{nid}: nodeText and nodeDesc are exclusive at runtime; nodeText wins, leave nodeDesc empty"))
            if node.get("nodeText") and node.get("textMatch") not in (None, "exact", "contains"):
                issues.append(_err(f"{nid}.textMatch must be exact|contains"))
            if node.get("clickMode") not in (None, "gesture", "node"):
                issues.append(_err(f"{nid}.clickMode must be gesture|node"))
            _check_search_region(node, nid, width, height, declared_vars, issues)
            _check_retry(node, nid, issues)
        elif action_type == "scrollRow":
            if not isinstance(node.get("packageName"), str) or not str(node.get("packageName")).strip():
                issues.append(_warn(f"{nid}: packageName empty; native scrollRow editor only requires nodeClass"))
            _require_str(node, "nodeClass", nid, issues)
            if "nodeDepth" not in node:
                issues.append(_warn(f"{nid}: nodeDepth omitted; native scrollRow default depth is 1"))
            elif not isinstance(node.get("nodeDepth"), int) or isinstance(node.get("nodeDepth"), bool) or node.get("nodeDepth") < 0:
                issues.append(_err(f"{nid}.nodeDepth must be integer >= 0 for scrollRow"))
            if "nodeIndex" in node and (not isinstance(node.get("nodeIndex"), int) or isinstance(node.get("nodeIndex"), bool) or node["nodeIndex"] < 0):
                issues.append(_err(f"{nid}.nodeIndex must be integer >= 0 for scrollRow; 0 means the first match"))
            if node.get("scrollType") not in (None, "row", "page"):
                issues.append(_err(f"{nid}.scrollType must be row|page"))
            if node.get("direction") not in (None, "up", "down", "left", "right"):
                issues.append(_err(f"{nid}.direction must be up|down|left|right"))
            if node.get("scrollType") in (None, "row"):
                has_var = _is_var_id(node.get("varId"))
                has_row = isinstance(node.get("row"), int) and not isinstance(node.get("row"), bool)
                if has_var == has_row:
                    issues.append(_err(f"{nid}: scrollType=row use only one of row or varId"))
                if has_var:
                    _check_int_var(node.get("varId"), f"{nid}.varId", declared_vars, declared_var_values, issues)
                elif "varId" in node:
                    issues.append(_err(f"{nid}.varId invalid: {node.get('varId')!r}"))
            elif "varId" in node:
                issues.append(_err(f"{nid}: scrollType=page must not write varId"))
            if "row" in node and (not isinstance(node.get("row"), int) or isinstance(node.get("row"), bool) or node["row"] < 0):
                issues.append(_err(f"{nid}.row must be integer >= 0"))
            if "scrollInterval" in node and (not isinstance(node.get("scrollInterval"), int) or isinstance(node.get("scrollInterval"), bool)):
                issues.append(_err(f"{nid}.scrollInterval must be integer"))
        elif action_type == "openWeb":
            has_var = _is_var_id(node.get("varId"))
            has_url = isinstance(node.get("url"), str) and bool(str(node.get("url")).strip())
            if has_var == has_url:
                issues.append(_err(f"{nid}: openWeb use only one of url or varId"))
            if has_var:
                _check_declared_var(
                    node.get("varId"),
                    f"{nid}.varId",
                    declared_vars,
                    issues,
                    allowed={"text", "textArray", "numberArray"},
                )
                _check_array_index(
                    node,
                    nid,
                    declared_vars,
                    declared_var_values,
                    issues,
                    needed=declared_vars.get(node.get("varId")) in {"textArray", "numberArray"},
                )
            elif has_url:
                _check_http_url(node.get("url"), nid, issues)
                _check_array_index(node, nid, declared_vars, declared_var_values, issues, needed=False)
            if has_url:
                _check_no_var_interp(node.get("url"), f"{nid}.url", issues)
        elif action_type == "openWeMiniApp":
            _require_str(node, "appId", nid, issues)
        elif action_type == "volume":
            if node.get("mode") not in ("mute", "set"):
                issues.append(_err(f"{nid}.mode must be mute|set"))
            if node.get("mode") == "set" and (
                not isinstance(node.get("percent"), int) or not (0 <= node.get("percent") <= 100)
            ):
                issues.append(_err(f"{nid}.percent must be integer 0~100"))
        elif action_type == "vibrate":
            if "durationMs" in node and not _is_number(node["durationMs"]):
                issues.append(_err(f"{nid}.durationMs must be number"))
            if "count" in node and (not isinstance(node.get("count"), int) or isinstance(node.get("count"), bool)):
                issues.append(_err(f"{nid}.count must be integer"))
            if "intervalMs" in node and not _is_number(node["intervalMs"]):
                issues.append(_err(f"{nid}.intervalMs must be number"))
        elif action_type == "variable":
            var_id = node.get("varId")
            var_type = declared_vars.get(var_id) if isinstance(var_id, str) else None
            op = node.get("op")
            if not isinstance(var_id, str) or var_type is None:
                issues.append(_err(f"{nid}.varId dangling: {var_id!r}"))
            if op not in ("set", "add", "sub", "mul", "div", "judge", "append", "capture"):
                issues.append(_err(f"{nid}.op must be set|add|sub|mul|div|judge|append|capture"))
            if var_type in ("text", "number") and "value" not in node:
                issues.append(_err(f"{nid}: variable requires value"))
            if op in ("add", "sub", "mul", "div"):
                if var_type != "number":
                    issues.append(_err(f"{nid}: {op} only works on number variables"))
                if not _is_number(node.get("value")):
                    issues.append(_err(f"{nid}: {op} requires numeric value"))
            if op == "div" and _is_number(node.get("value")) and float(node.get("value")) == 0:
                issues.append(_err(f"{nid}: division by zero"))
            if op == "append":
                if var_type not in ("textArray", "numberArray"):
                    issues.append(_err(f"{nid}: append only works on array variables"))
                elif var_type == "textArray" and not isinstance(node.get("value"), str):
                    issues.append(_err(f"{nid}: append on textArray requires string value"))
                elif var_type == "numberArray" and not _is_number(node.get("value")):
                    issues.append(_err(f"{nid}: append on numberArray requires numeric value"))
            if op == "capture":
                if var_type != "picture":
                    issues.append(_err(f"{nid}: capture only works on picture variables"))
                _check_search_region(node, nid, width, height, declared_vars, issues)
            if op == "set":
                if var_type == "number" and "value" in node and not _is_number(node.get("value")):
                    issues.append(_err(f"{nid}: set on number variable requires numeric value"))
                elif var_type == "text" and "value" in node and not isinstance(node.get("value"), str):
                    issues.append(_err(f"{nid}: set on text variable requires string value"))
                elif var_type == "position":
                    _check_point_value(node.get("value"), width, height, f"{nid}.value", issues)
                elif var_type == "area":
                    _check_region(node.get("region"), width, height, f"{nid}.region", issues)
                elif var_type == "time":
                    if node.get("value") != "now" and not _is_time_text(node.get("value")):
                        if _is_var_id(node.get("targetVarId")):
                            _check_declared_var(
                                node.get("targetVarId"),
                                f"{nid}.targetVarId",
                                declared_vars,
                                issues,
                                allowed={"time", "timeNow"},
                            )
                        else:
                            issues.append(_err(f"{nid}: set on time variable requires time value, now, or targetVarId"))
                elif var_type == "timeNow":
                    issues.append(_err(f"{nid}: timeNow cannot be set"))
                elif var_type == "picture":
                    issues.append(_err(f"{nid}: picture set is not open; declare imagePath or use capture"))
                elif var_type in ("textArray", "numberArray"):
                    if var_type == "textArray" and not isinstance(node.get("value"), str):
                        issues.append(_err(f"{nid}: set on textArray requires string value"))
                    if var_type == "numberArray" and not _is_number(node.get("value")):
                        issues.append(_err(f"{nid}: set on numberArray requires numeric value"))
                    _check_array_index(node, nid, declared_vars, declared_var_values, issues, needed=True)
            if op == "judge":
                judge = node.get("judge")
                if var_type == "number" and judge not in ("eq", "ne", "gt", "gte", "lt", "lte"):
                    issues.append(_err(f"{nid}.judge must be eq|ne|gt|gte|lt|lte"))
                elif var_type == "text" and judge not in ("eq", "ne"):
                    issues.append(_err(f"{nid}.judge must be eq|ne for text variables"))
                elif var_type == "position":
                    if "searchRegionVar" in node:
                        issues.append(_err(f"{nid}: position judge only supports fixed searchRegion"))
                    elif "searchRegion" not in node:
                        issues.append(_err(f"{nid}: position judge requires searchRegion"))
                    else:
                        _check_region(node.get("searchRegion"), width, height, f"{nid}.searchRegion", issues)
                elif var_type == "area":
                    if judge not in ("left", "top", "right", "bottom"):
                        issues.append(_err(f"{nid}.judge must be left|top|right|bottom for area variables"))
                    if not _is_number(node.get("value")):
                        issues.append(_err(f"{nid}: area judge value must be a pixel number"))
                elif var_type in ("time", "timeNow"):
                    if judge not in ("eq", "gt", "lt"):
                        issues.append(_err(f"{nid}.judge must be eq|gt|lt for time variables"))
                    has_target = _is_var_id(node.get("targetVarId"))
                    if has_target:
                        _check_declared_var(
                            node.get("targetVarId"),
                            f"{nid}.targetVarId",
                            declared_vars,
                            issues,
                            allowed={"time", "timeNow"},
                        )
                    elif node.get("value") != "now" and not _is_time_text(node.get("value")):
                        issues.append(_err(f"{nid}: time judge requires time value, now, or targetVarId"))
                elif var_type in ("textArray", "numberArray"):
                    if judge != "contains":
                        issues.append(_err(f"{nid}.judge must be contains for array variables"))
                    if var_type == "textArray" and not isinstance(node.get("value"), str):
                        issues.append(_err(f"{nid}: array contains requires string value"))
                    if var_type == "numberArray" and not _is_number(node.get("value")):
                        issues.append(_err(f"{nid}: array contains requires numeric value"))
                elif var_type == "picture":
                    issues.append(_err(f"{nid}: picture judge is not open"))
                elif var_type is None and judge not in ("eq", "ne", "gt", "gte", "lt", "lte"):
                    issues.append(_err(f"{nid}.judge must be eq|ne|gt|gte|lt|lte"))
        elif action_type == "extract":
            mode = node.get("mode")
            if mode not in ("ocr", "node", "fixed"):
                issues.append(_err(f"{nid}.mode must be ocr|node|fixed"))
            save_to = node.get("saveTo")
            if not isinstance(save_to, str) or save_to not in declared_vars:
                issues.append(_err(f"{nid}.saveTo dangling: {save_to!r}"))
            else:
                _check_declared_var(
                    save_to,
                    f"{nid}.saveTo",
                    declared_vars,
                    issues,
                    allowed={"text", "number", "time", "timeNow", "textArray", "numberArray"},
                )
                _check_array_index(
                    node,
                    nid,
                    declared_vars,
                    declared_var_values,
                    issues,
                    needed=declared_vars.get(save_to) in {"textArray", "numberArray"},
                )
                if declared_vars.get(save_to) in {"time", "timeNow"} and "timeFormat" in node and not isinstance(node.get("timeFormat"), str):
                    issues.append(_err(f"{nid}.timeFormat must be string"))
            if mode == "fixed" and not isinstance(node.get("text"), str):
                issues.append(_err(f"{nid}: extract mode=fixed requires text"))
            if mode == "ocr":
                _check_search_region(node, nid, width, height, declared_vars, issues)
            elif "searchRegion" in node or "searchRegionVar" in node:
                issues.append(_err(f"{nid}: searchRegion only allowed when mode=ocr"))
            _check_ocr_mode(
                node,
                nid,
                issues,
                ocr_path=mode == "ocr",
                allowed=OCR_MODE_EXTRACT,
            )
            if mode == "node":
                _check_package_name(
                    node.get("packageName"),
                    nid,
                    issues,
                    allow_interp=True,
                    declared_names=declared_var_names,
                )
                _require_str(node, "nodeClass", nid, issues)
                if not isinstance(node.get("nodeId"), str) or not str(node.get("nodeId")).strip():
                    issues.append(_warn(f"{nid}: extract mode=node has empty nodeId; native editor only requires package and class"))
                if "nodeDepth" not in node:
                    issues.append(_warn(f"{nid}: nodeDepth omitted; native extract node editor allows empty depth"))
                elif "nodeDepth" in node:
                    depth = node.get("nodeDepth")
                    if isinstance(depth, int) and not isinstance(depth, bool):
                        if depth < 0:
                            issues.append(_err(f"{nid}.nodeDepth must be >= 0"))
                    elif isinstance(depth, str) and NODE_DEPTH_RE.match(depth.strip()):
                        raw = depth.strip()
                        if "-" in raw:
                            start_s, end_s = raw.split("-", 1)
                            if int(start_s) > int(end_s):
                                issues.append(_warn(f"{nid}.nodeDepth range start > end; native node editor only checks format"))
                    elif _has_var_interp(depth):
                        _check_var_interp(depth, f"{nid}.nodeDepth", declared_var_names, issues)
                    else:
                        issues.append(_err(f"{nid}.nodeDepth must be int >= 0 or range string like 10-15"))
                if "nodeIndex" in node:
                    _check_match_index(
                        node.get("nodeIndex"),
                        f"{nid}.nodeIndex",
                        issues,
                        declared_vars,
                        declared_var_values,
                    )
        elif action_type == "http":
            if node.get("method") not in ("get", "post"):
                issues.append(_err(f"{nid}.method must be get|post"))
            _check_http_url(node.get("url"), nid, issues)
            if node.get("method") == "get" and "body" in node:
                issues.append(_err(f"{nid}: GET cannot have body"))
            if "saveTo" in node:
                _check_declared_var(
                    node.get("saveTo"),
                    f"{nid}.saveTo",
                    declared_vars,
                    issues,
                    allowed={"text", "number"},
                )
            if "contentType" in node and node.get("contentType") not in ("json", "form"):
                issues.append(_err(f"{nid}.contentType must be json|form"))
            if "timeoutMs" in node and (
                not _is_number(node["timeoutMs"]) or node["timeoutMs"] < 0 or node["timeoutMs"] > MAX_HTTP_TIMEOUT_MS
            ):
                issues.append(_err(f"{nid}.timeoutMs must be number 0~{MAX_HTTP_TIMEOUT_MS}"))
            body = node.get("body")
            if "body" in node and not isinstance(body, (str, dict)):
                issues.append(_err(f"{nid}.body must be object or string"))
            if isinstance(body, str):
                _check_var_interp(body, f"{nid}.body", declared_var_names, issues)
                if node.get("contentType") == "form":
                    issues.append(_err(f"{nid}: form body must be object"))
                if "params" in node:
                    issues.append(_err(f"{nid}: string body cannot be combined with params"))
                try:
                    parsed = json.loads(body)
                except (TypeError, ValueError, json.JSONDecodeError):
                    parsed = None
                if not isinstance(parsed, dict):
                    issues.append(_err(f"{nid}.body string must be a JSON object"))
            elif isinstance(body, dict):
                for key, value in body.items():
                    if not isinstance(value, (str, int, float, bool)):
                        issues.append(_err(f"{nid}.body.{key} must be string|number|boolean"))
                    elif isinstance(value, str):
                        _check_var_interp(value, f"{nid}.body.{key}", declared_var_names, issues)
            for map_key in ("headers", "params"):
                if map_key in node:
                    mapping = node.get(map_key)
                    if not isinstance(mapping, dict):
                        issues.append(_err(f"{nid}.{map_key} must be object"))
                    else:
                        for key, value in mapping.items():
                            if not isinstance(value, (str, int, float)):
                                issues.append(_err(f"{nid}.{map_key}.{key} must be string|number|boolean"))
            _check_parses(node.get("parses"), f"{nid}.parses", declared_vars, issues)
            _check_bool(node, "raw", nid, issues)
            if "retryCount" in node and (not isinstance(node.get("retryCount"), int) or isinstance(node.get("retryCount"), bool) or node["retryCount"] < 0):
                issues.append(_err(f"{nid}.retryCount must be integer >= 0"))
        elif action_type == "script":
            code = node.get("code")
            path = node.get("scriptPath")
            if not code and not path:
                issues.append(_err(f"{nid}: script requires code or scriptPath"))
            if code and path:
                issues.append(_err(f"{nid}: script use code OR scriptPath, not both"))
            if isinstance(code, str) and len(code) > MAX_SCRIPT_CHARS:
                issues.append(_err(f"{nid}.code must be <= {MAX_SCRIPT_CHARS} characters"))
            if "timeoutMs" in node and (not _is_number(node["timeoutMs"]) or node["timeoutMs"] < 1):
                issues.append(_err(f"{nid}.timeoutMs must be number >= 1"))
            if path:
                if not isinstance(path, str) or not FILE_PATH_RE.match(path) or ".." in path:
                    issues.append(_err(f"{nid}.scriptPath must be files/..."))
                else:
                    referenced_files.add(path)
                    if not (bundle / path).is_file():
                        issues.append(_err(f"missing file: {path}"))
                    else:
                        script_files.add(path)
        else:
            check_ext_action(node, nid, action_type)

        if node.get("actionType"):
            _check_action_interp(node, declared_var_names, issues)
        check_flow(node, "onSuccess")
        check_flow(node, "onFail")

    for item in items:
        if not isinstance(item, dict):
            issues.append(_err("top-level items must be objects"))
            continue
        if "actions" in item and item.get("itemType") != "group" and item.get("actionType"):
            issues.append(_err(f"{item.get('id')}: action node should not have actions"))
        walk_action(item, False)

    images_dir = bundle / "images"
    if images_dir.exists() and not images_dir.is_dir():
        issues.append(_err("images must be a directory"))
    elif images_dir.is_dir():
        for path in images_dir.rglob("*"):
            if not path.is_file() or path.name == ".gitkeep":
                continue
            rel = path.relative_to(bundle).as_posix()
            if path.suffix.lower() != ".png":
                issues.append(_err(f"images must be .png: {rel}"))
                continue
            _check_template_image(path, rel, issues, width, height)
            if rel not in referenced_images:
                issues.append(_warn(f"unreferenced image: {rel}"))

    files_dir = bundle / "files"
    if files_dir.exists() and not files_dir.is_dir():
        issues.append(_err("files must be a directory"))
    elif files_dir.is_dir():
        for path in files_dir.rglob("*"):
            if not path.is_file() or path.name == ".gitkeep":
                continue
            rel = path.relative_to(bundle).as_posix()
            _check_text_file(path, rel, issues, script_file=rel in script_files)
            if rel not in referenced_files:
                issues.append(_warn(f"unreferenced file: {rel}"))

    allowed_roots = {"manifest.json", "script.json", "images", "files", ".capture"}
    for path in bundle.iterdir():
        if path.name in {".DS_Store"}:
            continue
        if path.name not in allowed_roots:
            issues.append(_warn(f"extra bundle entry will not be packed: {path.name}"))
    needs_dump = False

    def ext_node_targets(node: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
        """新开放动作里的控件定位：分流 / 监听的 node 条件，拖拽的 node 点。"""
        out: list[tuple[str, dict[str, Any]]] = []
        action_type = node.get("actionType")
        if action_type == "multiJump":
            for idx, cond in enumerate(node.get("items") or []):
                if isinstance(cond, dict) and cond.get("type") == "node":
                    out.append((f"items[{idx}]", cond))
        elif action_type == "globalMonitor":
            for m_idx, monitor in enumerate(node.get("monitors") or []):
                if isinstance(monitor, dict):
                    for idx, cond in enumerate(monitor.get("items") or []):
                        if isinstance(cond, dict) and cond.get("type") == "node":
                            out.append((f"monitors[{m_idx}].items[{idx}]", cond))
        elif action_type in ("slide", "mergeSlide"):
            points = [("start", node.get("start")), ("end", node.get("end")), ("target", node.get("target"))]
            points += [(f"via[{i}]", p) for i, p in enumerate(node.get("via") or [])]
            for label, point in points:
                if isinstance(point, dict) and point.get("type") == "node":
                    out.append((label, point))
        return out

    def mark_dump(node: dict[str, Any]) -> None:
        nonlocal needs_dump
        if ext_node_targets(node):
            needs_dump = True
        if node.get("actionType") in {"clickNode", "scrollRow"}:
            needs_dump = True
        if node.get("actionType") == "extract" and node.get("mode") == "node":
            needs_dump = True
        when = node.get("when")
        if isinstance(when, dict):
            for cond in when.get("items") or []:
                if isinstance(cond, dict) and cond.get("type") == "node":
                    needs_dump = True
        if node.get("itemType") == "group":
            for child in node.get("actions") or []:
                if isinstance(child, dict):
                    mark_dump(child)

    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict):
                mark_dump(item)
    dump_nodes: list[dict[str, Any]] = []
    dump_path = bundle / ".capture" / "nodes.json"
    if dump_path.is_file():
        try:
            dump_payload = json.loads(dump_path.read_text(encoding="utf-8"))
            raw_nodes = dump_payload.get("nodes") if isinstance(dump_payload, dict) else dump_payload
            if isinstance(raw_nodes, list):
                dump_nodes = [n for n in raw_nodes if isinstance(n, dict)]
        except (OSError, json.JSONDecodeError):
            issues.append(_err(".capture/nodes.json is unreadable; dump-ui again"))
    elif needs_dump:
        issues.append(
            _err("clickNode/scrollRow/node condition or node point present but .capture/nodes.json missing; dump-ui before trusting node fields")
        )
    if needs_dump and dump_path.is_file() and not dump_nodes:
        issues.append(_err(".capture/nodes.json has no nodes; dump-ui again or switch to clickImage/clickText"))

    def depth_matches(expected: Any, actual: Any) -> bool:
        if expected == actual:
            return True
        if isinstance(expected, str) and "-" in expected and isinstance(actual, int):
            start_s, end_s = expected.split("-", 1)
            try:
                return int(start_s) <= actual <= int(end_s)
            except ValueError:
                return False
        return False

    def node_in_dump(node: dict[str, Any]) -> bool:
        for dumped in dump_nodes:
            if not _has_var_interp(node.get("packageName")) and dumped.get("packageName") != node.get("packageName"):
                continue
            if not _has_var_interp(node.get("nodeClass")) and dumped.get("nodeClass") != node.get("nodeClass"):
                continue
            if (
                "nodeDepth" in node
                and not _has_var_interp(node.get("nodeDepth"))
                and not depth_matches(node.get("nodeDepth"), dumped.get("nodeDepth", dumped.get("depth")))
            ):
                continue
            if node.get("nodeId") and not _has_var_interp(node.get("nodeId")) and dumped.get("nodeId") != node.get("nodeId"):
                continue
            if node.get("nodeText") and not _has_var_interp(node.get("nodeText")) and not _text_matches(
                str(node.get("nodeText")),
                str(dumped.get("nodeText") or ""),
                str(node.get("textMatch") or "exact"),
            ):
                continue
            if node.get("nodeDesc") and not node.get("nodeText") and not _text_matches(
                str(node.get("nodeDesc")),
                str(dumped.get("nodeDesc") or ""),
                str(node.get("textMatch") or "exact"),
            ):
                continue
            return True
        return False

    def check_against_dump(node: dict[str, Any], nid: str) -> None:
        if not dump_nodes:
            return
        action_type = node.get("actionType")
        targets: list[tuple[str, dict[str, Any]]] = []
        if action_type in {"clickNode", "scrollRow"} or (action_type == "extract" and node.get("mode") == "node"):
            targets.append((nid, node))
        when = node.get("when")
        if isinstance(when, dict):
            for idx, cond in enumerate(when.get("items") or []):
                if isinstance(cond, dict) and cond.get("type") == "node":
                    targets.append((f"{nid}.when[{idx}]", cond))
        targets.extend((f"{nid}.{label}", target) for label, target in ext_node_targets(node))
        for label, target in targets:
            if target.get("packageName") and target.get("nodeClass") and not node_in_dump(target):
                issues.append(
                    _err(f"{label}: node fields not found in .capture/nodes.json; dump-ui again and copy clickNodeDraft")
                )
        if node.get("itemType") == "group":
            for child in node.get("actions") or []:
                if isinstance(child, dict):
                    check_against_dump(child, str(child.get("id") or nid))

    if dump_nodes and isinstance(items, list):
        for item in items:
            if isinstance(item, dict):
                check_against_dump(item, str(item.get("id") or "item"))

    return issues


def cmd_doctor(args: argparse.Namespace) -> int:
    skill_root = Path(__file__).resolve().parents[1]
    python_ok = sys.version_info >= (3, 10)
    pillow_ok = False
    pillow_version = ""
    try:
        from PIL import Image as _PillowImage  # noqa: F401
        import PIL

        pillow_ok = True
        pillow_version = getattr(PIL, "__version__", "")
    except ImportError:
        pillow_ok = False

    adb_path = shutil.which("adb") or ""
    devices: list[dict[str, str]] = []
    adb_error = ""
    if adb_path:
        try:
            proc = _adb(None, ["devices", "-l"])
            if proc.returncode != 0:
                adb_error = proc.stderr.strip() or "adb devices failed"
            else:
                devices = _parse_devices(proc.stdout)
        except (FileNotFoundError, RuntimeError, OSError) as exc:
            adb_error = str(exc)

    ready_devices = [item for item in devices if item.get("state") == "device"]
    cwd = Path.cwd()
    payload: dict[str, Any] = {
        "level": "ok" if python_ok else "error",
        "skillVersion": SKILL_VERSION,
        "skillRoot": str(skill_root),
        "python": {
            "ok": python_ok,
            "version": sys.version.split()[0],
            "executable": sys.executable,
            "hint": "" if python_ok else "需要 Python 3.10+",
        },
        "pillow": {
            "ok": pillow_ok,
            "version": pillow_version,
            "hint": "" if pillow_ok else "crop / color 需要 Pillow：pip install -r requirements.txt",
        },
        "adb": {
            "ok": bool(adb_path) and not adb_error,
            "path": adb_path,
            "error": adb_error,
            "hint": "" if adb_path else "真机采集需要 adb；离线 init / validate / pack 可以没有 adb",
        },
        "devices": devices,
        "deviceReady": bool(ready_devices),
        "offlineReady": python_ok,
        "captureReady": python_ok and bool(ready_devices),
        "cwd": str(cwd),
        "cwdWritable": os.access(cwd, os.W_OK),
        "skillFiles": {
            "skillMd": (skill_root / "SKILL.md").is_file(),
            "tool": (skill_root / "scripts" / "tool.py").is_file(),
            "references": (skill_root / "references").is_dir(),
        },
    }
    hints: list[str] = []
    if not python_ok:
        hints.append(payload["python"]["hint"])
    if not pillow_ok:
        hints.append(payload["pillow"]["hint"])
    if not adb_path:
        hints.append(payload["adb"]["hint"])
    elif not ready_devices:
        hints.append("当前没有已授权设备；离线任务可继续，采集前先连接手机并授权 USB 调试")
    if not payload["cwdWritable"]:
        hints.append("当前工作区不可写，换到用户项目目录再生成 ./task_bundle/")
    if hints:
        payload["hints"] = hints
    print(json.dumps(payload, ensure_ascii=False))
    if not python_ok:
        return 1
    if args.need_device and not ready_devices:
        return 1
    return 0


def cmd_devices(args: argparse.Namespace) -> int:
    try:
        proc = _adb(None, ["devices", "-l"])
    except FileNotFoundError as exc:
        _print_issues([_err(str(exc))])
        return 1
    if proc.returncode != 0:
        _print_issues([_err(proc.stderr.strip() or "adb devices failed")])
        return 1
    devices = _parse_devices(proc.stdout)
    print(json.dumps({"level": "ok", "devices": devices}, ensure_ascii=False))
    if not devices:
        print(json.dumps(_err("no devices; authorize USB debugging"), ensure_ascii=False))
        return 1
    unauthorized = [d for d in devices if d["state"] != "device"]
    if unauthorized and not any(d["state"] == "device" for d in devices):
        return 1
    return 0


def cmd_current_app(args: argparse.Namespace) -> int:
    try:
        serial, _ = resolve_serial(args.serial)
        assert serial is not None
        proc = _adb(serial, ["shell", "dumpsys", "window"], timeout=40)
    except (FileNotFoundError, RuntimeError) as exc:
        _print_issues([_err(str(exc))])
        return 1
    if proc.returncode != 0:
        _print_issues([_err(proc.stderr.strip() or "dumpsys window failed")])
        return 1
    text = proc.stdout or ""
    package = parse_foreground_package(text)
    payload: dict[str, Any] = {"level": "ok", "packageName": package, "serial": serial}
    if not package:
        payload["warning"] = "cannot parse foreground package; use packages <keyword>"
    print(json.dumps(payload, ensure_ascii=False))
    return 0


def cmd_info(args: argparse.Namespace) -> int:
    try:
        serial, _ = resolve_serial(args.serial)
        assert serial is not None
        info = read_display(serial)
    except (FileNotFoundError, RuntimeError) as exc:
        _print_issues([_err(str(exc))])
        return 1
    print(json.dumps({"level": "ok", **info}, ensure_ascii=False))
    return 0


def cmd_packages(args: argparse.Namespace) -> int:
    try:
        serial, _ = resolve_serial(args.serial)
        assert serial is not None
        proc = _adb(serial, ["shell", "pm", "list", "packages"])
    except (FileNotFoundError, RuntimeError) as exc:
        _print_issues([_err(str(exc))])
        return 1
    if proc.returncode != 0:
        _print_issues([_err(proc.stderr.strip() or "pm list packages failed")])
        return 1
    keyword = (args.keyword or "").lower()
    packages = []
    for line in proc.stdout.splitlines():
        name = line.replace("package:", "").strip()
        if name and (not keyword or keyword in name.lower()):
            packages.append(name)
    print(json.dumps({"level": "ok", "count": len(packages), "packages": packages[:200]}, ensure_ascii=False))
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    if isinstance(args.task_name, str) and ("/" in args.task_name or "\\" in args.task_name):
        _print_issues([_err("script.taskName must not contain slash")])
        return 1
    bundle = Path(args.bundle).resolve()
    bundle.mkdir(parents=True, exist_ok=True)
    (bundle / "images").mkdir(exist_ok=True)
    (bundle / "files").mkdir(exist_ok=True)

    display: dict[str, Any] | None = None
    if args.width and args.height:
        if (
            args.width < 1
            or args.height < 1
            or args.width > MAX_RESOLUTION_WIDTH
            or args.height > MAX_RESOLUTION_HEIGHT
        ):
            _print_issues([_err(
                f"resolution width/height must be 1..{MAX_RESOLUTION_WIDTH}"
            )])
            return 1
        display = {
            "serial": args.serial or "",
            "model": "",
            "resolution": {"width": args.width, "height": args.height},
            "dpi": args.dpi,
            "orientation": "portrait" if args.height >= args.width else "landscape",
        }
    else:
        try:
            serial, _ = resolve_serial(args.serial)
            assert serial is not None
            display = read_display(serial)
        except (FileNotFoundError, RuntimeError) as exc:
            _print_issues([_err(str(exc))])
            _print_issues([_err("or pass --width --height when no device is available")])
            return 1

    assert display is not None
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    manifest = {
        "protocolVersion": PROTOCOL_VERSION,
        "skillVersion": SKILL_VERSION,
        "createdAt": now,
        "generator": "auto-touch-skill",
        "device": {"serial": display.get("serial") or "", "model": display.get("model") or ""},
        "resolution": display["resolution"],
        "dpi": display.get("dpi"),
        "orientation": display.get("orientation"),
    }
    script_path = bundle / "script.json"
    if script_path.exists() and not args.force:
        _print_issues([_err(f"{script_path} exists; pass --force to rewrite manifest/script skeleton")])
        return 1
    script = {
        "protocolVersion": PROTOCOL_VERSION,
        "taskId": 0,
        "taskName": args.task_name,
        "description": args.description or "",
        "launchType": args.launch_type,
        "resolution": display["resolution"],
        "dpi": display.get("dpi"),
        "items": [
            {
                "itemType": "action",
                "id": "act_placeholder",
                "actionType": "empty",
                "name": "待填写",
                "delayMs": 500,
                "onSuccess": {"type": "next"},
                "onFail": {"type": "stop"},
            }
        ],
    }
    (bundle / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    script_path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"level": "ok", "message": f"initialized {bundle}", "resolution": display["resolution"]}, ensure_ascii=False))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    issues = validate_bundle(bundle, strict=getattr(args, "strict", False))
    errors = [i for i in issues if i["level"] == "error"]
    _print_issues(issues)
    if errors:
        print(f"FAIL ({len(errors)} errors)", file=sys.stderr)
        return 1
    print(json.dumps({"level": "ok", "message": "validate passed"}, ensure_ascii=False))
    return 0


_ZIP_UNSAFE = re.compile(r'[\\/:*?"<>|\x00-\x1f]+')


def default_pack_filename(task_name: str | None, fallback: str = "task_bundle") -> str:
    raw = (task_name or "").strip() or fallback
    cleaned = _ZIP_UNSAFE.sub("_", raw).strip(" ._")
    if not cleaned:
        cleaned = fallback
    if len(cleaned) > 80:
        cleaned = cleaned[:80].rstrip(" ._") or fallback
    return f"{cleaned}.zip"


def resolve_pack_output(bundle: Path, output: str | None) -> Path:
    if output:
        return Path(output).resolve()
    task_name = ""
    script_path = bundle / "script.json"
    if script_path.is_file():
        try:
            script = json.loads(script_path.read_text(encoding="utf-8"))
            if isinstance(script, dict):
                task_name = str(script.get("taskName") or "")
        except (OSError, json.JSONDecodeError):
            task_name = ""
    return (bundle.parent / default_pack_filename(task_name, bundle.name or "task_bundle")).resolve()


def _setdefault(node: dict[str, Any], key: str, value: Any) -> None:
    if key not in node:
        node[key] = value


def _fill_retry_defaults(node: dict[str, Any], *, duration: bool = True) -> None:
    _setdefault(node, "checkCount", DEFAULT_CHECK_COUNT)
    _setdefault(node, "checkIntervalMs", DEFAULT_CHECK_INTERVAL_MS)
    if duration:
        _setdefault(node, "duration", DEFAULT_CLICK_DURATION_MS)


def _fill_when_item_defaults(item: dict[str, Any]) -> None:
    kind = item.get("type")
    if kind == "image":
        _setdefault(item, "threshold", DEFAULT_IMAGE_THRESHOLD)
        _setdefault(item, "matchIndex", 0)
    elif kind == "text":
        _setdefault(item, "matchIndex", 0)
        _setdefault(item, "matchMode", "contains")
        if "varId" not in item:
            _setdefault(item, "source", "ocr")
    elif kind == "color":
        _setdefault(item, "threshold", DEFAULT_CONDITION_COLOR_THRESHOLD)
    elif kind == "node":
        _setdefault(item, "nodeIndex", 1)
        if item.get("nodeText"):
            _setdefault(item, "textMatch", "exact")
    _fill_retry_defaults(item, duration=False)


def _fill_action_defaults(node: dict[str, Any]) -> None:
    _setdefault(node, "delayMs", 0)
    action_type = node.get("actionType")
    if action_type == "click":
        _setdefault(node, "duration", DEFAULT_CLICK_DURATION_MS)
    elif action_type == "clickContinue":
        _setdefault(node, "intervalMs", DEFAULT_CLICK_INTERVAL_MS)
        _setdefault(node, "duration", DEFAULT_CLICK_DURATION_MS)
    elif action_type == "clickArea":
        _setdefault(node, "intervalMs", DEFAULT_CLICK_INTERVAL_MS)
        _setdefault(node, "duration", DEFAULT_CLICK_DURATION_MS)
    elif action_type == "clickAreaRandom":
        _setdefault(node, "intervalMs", DEFAULT_CLICK_INTERVAL_MS)
        _setdefault(node, "duration", DEFAULT_CLICK_DURATION_MS)
    elif action_type == "swipe":
        _setdefault(node, "duration", DEFAULT_SWIPE_DURATION_MS)
        _setdefault(node, "startHoldMs", 0)
        _setdefault(node, "endHoldMs", 0)
    elif action_type == "gesture":
        _setdefault(node, "duration", DEFAULT_GESTURE_DURATION_MS)
        _setdefault(node, "reverse", False)
    elif action_type == "gestureMulti":
        fingers = node.get("fingers")
        if isinstance(fingers, list):
            for finger in fingers:
                if isinstance(finger, dict):
                    _fill_finger_defaults(finger)
    elif action_type == "clickImage":
        _setdefault(node, "threshold", DEFAULT_IMAGE_THRESHOLD)
        _fill_retry_defaults(node)
    elif action_type == "clickText":
        _setdefault(node, "matchIndex", 1)
        _setdefault(node, "matchMode", "contains")
        if "varId" not in node:
            _setdefault(node, "source", "ocr")
        _fill_retry_defaults(node)
    elif action_type == "clickColor":
        _setdefault(node, "threshold", DEFAULT_CLICK_COLOR_THRESHOLD)
        _fill_retry_defaults(node)
    elif action_type == "clickNode":
        _setdefault(node, "nodeIndex", 1)
        _setdefault(node, "clickMode", "gesture")
        if node.get("nodeText"):
            _setdefault(node, "textMatch", "exact")
        _fill_retry_defaults(node)
    elif action_type == "scrollRow":
        _setdefault(node, "nodeIndex", 0)
        _setdefault(node, "scrollType", "row")
        _setdefault(node, "direction", "down")
        _setdefault(node, "scrollInterval", 1)
    elif action_type == "inputText":
        _setdefault(node, "replace", True)
    elif action_type == "toast":
        _setdefault(node, "waitFinish", False)
    elif action_type == "vibrate":
        _setdefault(node, "durationMs", DEFAULT_VIBRATE_DURATION_MS)
        _setdefault(node, "count", DEFAULT_VIBRATE_COUNT)
        _setdefault(node, "intervalMs", DEFAULT_VIBRATE_INTERVAL_MS)
    elif action_type == "http":
        _setdefault(node, "timeoutMs", 0)
        if str(node.get("method") or "").lower() == "post":
            _setdefault(node, "contentType", "json")
    elif action_type == "script":
        _setdefault(node, "timeoutMs", DEFAULT_SCRIPT_TIMEOUT_MS)
    elif action_type in ("slide", "mergeSlide"):
        _setdefault(node, "duration", 800)
        _setdefault(node, "checkCount", DEFAULT_CHECK_COUNT)
        _setdefault(node, "checkIntervalMs", DEFAULT_CHECK_INTERVAL_MS)
        if action_type == "slide":
            _fill_point_defaults(node.get("start"))
            _fill_point_defaults(node.get("end"))
            for point in node.get("via") or []:
                _fill_point_defaults(point)
        if action_type == "mergeSlide":
            _fill_point_defaults(node.get("target"))
            _setdefault(node, "startHoldMs", 80)
            _setdefault(node, "endHoldMs", 80)
    elif action_type == "clickFeature":
        _setdefault(node, "threshold", DEFAULT_IMAGE_THRESHOLD)
        _fill_retry_defaults(node)
    elif action_type == "gestureGroup":
        _setdefault(node, "mode", "sequence")
    elif action_type == "globalMonitor":
        _setdefault(node, "mode", "start")
        if node.get("mode") == "start":
            _setdefault(node, "sync", False)
            _setdefault(node, "checkIntervalMs", 1500)
            for monitor in node.get("monitors") or []:
                if isinstance(monitor, dict):
                    _setdefault(monitor, "match", "all")
                    for item in monitor.get("items") or []:
                        if isinstance(item, dict):
                            _fill_when_item_defaults(item)
    elif action_type == "listenNotify":
        _setdefault(node, "matchMode", "contains")
        _setdefault(node, "timeoutSec", 180)
        _setdefault(node, "clickNotify", False)
    elif action_type == "countdown":
        _setdefault(node, "then", {"type": "pause"})
        _setdefault(node, "showUi", True)
    elif action_type == "multiJump":
        _setdefault(node, "checkCount", DEFAULT_CHECK_COUNT)
        _setdefault(node, "checkIntervalMs", DEFAULT_CHECK_INTERVAL_MS)
        for item in node.get("items") or []:
            if isinstance(item, dict):
                _fill_when_item_defaults(item)
    elif action_type in ("excelRead", "excelWrite"):
        _setdefault(node, "format", "xls")
        _setdefault(node, "rowMode", "fixed")
    elif action_type == "email":
        _setdefault(node, "smtpPort", 465)
        _setdefault(node, "ssl", True)
    elif action_type == "playSound":
        _setdefault(node, "source", "preset")
        if node.get("source") == "preset":
            _setdefault(node, "sound", 1)
        _setdefault(node, "count", 1)
        _setdefault(node, "intervalMs", 500)
        _setdefault(node, "waitFinish", True)
    elif action_type == "ai":
        _setdefault(node, "provider", "deepseek")
        _setdefault(node, "mode", "text")
    when = node.get("when")
    if isinstance(when, dict):
        _setdefault(when, "match", "all")
        items = when.get("items")
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict):
                    _fill_when_item_defaults(item)


def _fill_point_defaults(point: Any) -> None:
    if not isinstance(point, dict):
        return
    kind = point.get("type")
    if kind != "move":
        _setdefault(point, "holdMs", 80)
    if kind == "image":
        _setdefault(point, "threshold", DEFAULT_IMAGE_THRESHOLD)
    elif kind == "text":
        _setdefault(point, "matchMode", "contains")
        _setdefault(point, "matchIndex", 1)
    elif kind == "color":
        _setdefault(point, "threshold", DEFAULT_CLICK_COLOR_THRESHOLD)


def _fill_finger_defaults(finger: dict[str, Any]) -> None:
    kind = finger.get("type")
    _setdefault(finger, "delayMs", 0)
    if kind == "click":
        _setdefault(finger, "duration", DEFAULT_CLICK_DURATION_MS)
    elif kind == "swipe":
        _setdefault(finger, "duration", DEFAULT_SWIPE_DURATION_MS)
    elif kind == "clickContinue":
        _setdefault(finger, "intervalMs", DEFAULT_CLICK_INTERVAL_MS)
        _setdefault(finger, "duration", DEFAULT_CLICK_DURATION_MS)
    elif kind == "gesture":
        # reverse 只属于独立 gesture 动作。多指 MultiGesture 没有反向回放。
        _setdefault(finger, "duration", DEFAULT_GESTURE_DURATION_MS)


def _fill_item_defaults(node: Any) -> None:
    if not isinstance(node, dict):
        return
    if node.get("itemType") == "group" or (
        isinstance(node.get("actions"), list) and node.get("actionType") is None
    ):
        _setdefault(node, "delayMs", 0)
        when = node.get("when")
        if isinstance(when, dict):
            _setdefault(when, "match", "all")
            items = when.get("items")
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict):
                        _fill_when_item_defaults(item)
        for child in node.get("actions") or []:
            _fill_item_defaults(child)
        return
    _fill_action_defaults(node)


def fill_app_defaults(script: dict[str, Any]) -> dict[str, Any]:
    """Write App defaults for omitted mapping fields. User-specified values stay."""
    _setdefault(script, "launchType", "immediate")
    items = script.get("items")
    if isinstance(items, list):
        for item in items:
            _fill_item_defaults(item)
    return script


def apply_bundle_defaults(bundle: Path) -> None:
    script_path = bundle / "script.json"
    if not script_path.is_file():
        return
    script = json.loads(script_path.read_text(encoding="utf-8"))
    if not isinstance(script, dict):
        return
    fill_app_defaults(script)
    script_path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cmd_pack(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    issues = validate_bundle(bundle, strict=getattr(args, "strict", False))
    errors = [i for i in issues if i["level"] == "error"]
    if issues:
        _print_issues(issues)
    if errors and not args.force:
        print("refusing to pack; use --force to override", file=sys.stderr)
        return 1
    apply_bundle_defaults(bundle)
    filled_issues = validate_bundle(bundle, strict=getattr(args, "strict", False))
    filled_errors = [i for i in filled_issues if i["level"] == "error"]
    if filled_errors and not args.force:
        _print_issues(filled_errors)
        print("refusing to pack; filled defaults failed validation", file=sys.stderr)
        return 1
    out = resolve_pack_output(bundle, args.output)
    if out.suffix.lower() != ".zip":
        _print_issues([_err(f"pack output must end with .zip: {out}")])
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    skip_names = {".DS_Store", ".gitkeep"}
    allowed_roots = {"manifest.json", "script.json", "images", "files"}
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(bundle.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(bundle)
            if path.name in skip_names or rel.parts[0] not in allowed_roots:
                continue
            zf.write(path, arcname=rel.as_posix())
    print(json.dumps({"level": "ok", "message": f"wrote {out}"}, ensure_ascii=False))
    return 0


def cmd_capture(args: argparse.Namespace) -> int:
    out = Path(args.output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    remote = "/sdcard/autotouch_skill_cap.png"
    try:
        serial, _ = resolve_serial(args.serial)
        prefix = _adb_prefix(serial)
        cap = _run(prefix + ["shell", "screencap", "-p", remote])
        if cap.returncode != 0:
            raise RuntimeError(cap.stderr.strip() or "screencap failed")
        pull = _run(prefix + ["pull", remote, str(out)])
        _run(prefix + ["shell", "rm", remote])
        if pull.returncode != 0:
            raise RuntimeError(pull.stderr.strip() or "adb pull failed")
        display = read_display(serial) if serial else None
    except (FileNotFoundError, RuntimeError) as exc:
        _print_issues([_err(str(exc))])
        return 1
    size = png_size(out)
    payload: dict[str, Any] = {"level": "ok", "message": f"saved {out}", "path": str(out)}
    if size:
        payload["screenshot"] = {"width": size[0], "height": size[1]}
    if display:
        payload["resolution"] = display["resolution"]
        payload["orientation"] = display["orientation"]
        payload["dpi"] = display.get("dpi")
        if size and (
            size[0] != display["resolution"]["width"] or size[1] != display["resolution"]["height"]
        ):
            payload["warning"] = (
                "screenshot size differs from wm size; rewrite manifest/script resolution "
                "to the screenshot pixels before writing coordinates"
            )
    bundle = Path(args.bundle).resolve() if args.bundle else find_bundle_root(out)
    if size and bundle is not None:
        synced = sync_bundle_resolution(bundle, size[0], size[1])
        payload["bundle"] = str(bundle)
        payload["rewritten"] = synced["rewritten"]
        payload["resolution"] = {"width": size[0], "height": size[1]}
        if synced["rewritten"]:
            payload.pop("warning", None)
            payload["message"] = f"saved {out}; resolution aligned to screenshot pixels"
    print(json.dumps(payload, ensure_ascii=False))
    return 0


def cmd_crop(args: argparse.Namespace) -> int:
    try:
        from PIL import Image
    except ImportError:
        print(
            json.dumps(
                {"level": "error", "message": "Pillow required: pip install -r requirements.txt"},
                ensure_ascii=False,
            )
        )
        return 1
    src = Path(args.input).resolve()
    out = Path(args.output).resolve()
    if not src.is_file():
        _print_issues([_err(f"input not found: {src}")])
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    img = Image.open(src)
    box = (args.left, args.top, args.right, args.bottom)
    if box[0] >= box[2] or box[1] >= box[3]:
        print(json.dumps({"level": "error", "message": "invalid crop box"}, ensure_ascii=False))
        return 1
    if box[0] < 0 or box[1] < 0 or box[2] > img.width or box[3] > img.height:
        _print_issues([_err(f"crop box {box} exceeds image {img.width}x{img.height}")])
        return 1
    cropped = img.crop(box)
    cropped.save(out, format="PNG")
    warn = None
    if cropped.width * cropped.height > img.width * img.height * 0.4:
        warn = "template is large; crop a small stable icon, not the full screen"
    payload = {
        "level": "ok",
        "message": f"saved {out}",
        "imagePath": f"images/{out.name}" if out.parent.name == "images" else str(out),
        "searchRegion": [args.left, args.top, args.right, args.bottom],
        "size": {"width": cropped.width, "height": cropped.height},
    }
    if warn:
        payload["warning"] = warn
    print(json.dumps(payload, ensure_ascii=False))
    return 0


def cmd_dump_ui(args: argparse.Namespace) -> int:
    out = Path(args.output).resolve() if args.output else None
    xml_path = Path(args.input).resolve() if args.input else None
    try:
        if xml_path is None:
            serial, _ = resolve_serial(args.serial)
            prefix = _adb_prefix(serial)
            remote = "/sdcard/autotouch_skill_uidump.xml"
            dumped = _run(prefix + ["shell", "uiautomator", "dump", remote], timeout=40)
            if dumped.returncode != 0:
                raise RuntimeError(dumped.stderr.strip() or dumped.stdout.strip() or "uiautomator dump failed")
            if args.xml_out:
                xml_path = Path(args.xml_out).resolve()
            elif args.output:
                xml_path = Path(args.output).resolve().parent / "uidump.xml"
            else:
                xml_path = Path(".adb-tmp/uidump.xml")
            xml_path.parent.mkdir(parents=True, exist_ok=True)
            pulled = _run(prefix + ["pull", remote, str(xml_path)])
            _run(prefix + ["shell", "rm", remote])
            if pulled.returncode != 0:
                raise RuntimeError(pulled.stderr.strip() or "adb pull dump failed")
        xml_text = xml_path.read_text(encoding="utf-8")
        nodes = parse_ui_dump(xml_text)
    except (FileNotFoundError, RuntimeError, ET.ParseError, OSError) as exc:
        _print_issues([_err(str(exc))])
        return 1

    keyword = (args.query or "").strip().lower()
    filtered = []
    for node in nodes:
        if args.clickable and not node.get("clickable"):
            continue
        blob = " ".join(
            str(node.get(k) or "") for k in ("packageName", "nodeClass", "nodeId", "nodeText", "nodeDesc")
        ).lower()
        if keyword and keyword not in blob:
            continue
        filtered.append(node)
    shown = filtered[: args.limit]
    query_note = (
        "depth/nodeDepth root=1. Paste clickNodeDraft from matched stdout nodes. "
        "Do not read the full nodes.json into chat. If dump is empty, fall back to clickImage/clickText."
    )
    if out:
        saved = {
            "level": "ok",
            "count": len(nodes),
            "matchedCount": len(filtered),
            "fullCount": len(nodes),
            "query": args.query or "",
            "clickableOnly": bool(args.clickable),
            "note": query_note + " File keeps the full unfiltered tree for validate.",
            "nodes": nodes,
        }
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(saved, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        summary = {
            "level": "ok",
            "message": f"saved {out}",
            "count": saved["count"],
            "matchedCount": saved["matchedCount"],
            "shownCount": len(shown) if keyword else 0,
        }
        if not keyword:
            summary["hint"] = "saved full tree for validate; rerun with --query to print matching nodes"
        print(json.dumps(summary, ensure_ascii=False))
        if keyword and shown:
            print(json.dumps({"level": "ok", "matched": shown}, ensure_ascii=False))
    elif not keyword:
        print(
            json.dumps(
                {
                    "level": "ok",
                    "count": 0,
                    "matchedCount": len(filtered),
                    "fullCount": len(nodes),
                    "hint": "pass --query to print matching nodes; use -o to save the full tree for validate",
                    "note": query_note,
                },
                ensure_ascii=False,
            )
        )
    else:
        payload = {
            "level": "ok",
            "count": len(shown),
            "matchedCount": len(filtered),
            "fullCount": len(nodes),
            "note": query_note,
            "nodes": shown,
        }
        print(json.dumps(payload, ensure_ascii=False))
    if keyword and not filtered:
        print(json.dumps(_warn("no matching nodes; page may not expose accessibility tree"), ensure_ascii=False))
    elif not nodes:
        print(json.dumps(_warn("no matching nodes; page may not expose accessibility tree"), ensure_ascii=False))
    return 0


def cmd_color(args: argparse.Namespace) -> int:
    try:
        from PIL import Image
    except ImportError:
        print(json.dumps({"level": "error", "message": "Pillow required: pip install -r requirements.txt"}, ensure_ascii=False))
        return 1
    src = Path(args.input).resolve()
    if not src.is_file():
        _print_issues([_err(f"input not found: {src}")])
        return 1
    img = Image.open(src).convert("RGB")
    if not (0 <= args.x < img.width and 0 <= args.y < img.height):
        _print_issues([_err(f"point ({args.x},{args.y}) out of image {img.width}x{img.height}")])
        return 1
    r, g, b = img.getpixel((args.x, args.y))
    print(json.dumps({"level": "ok", "x": args.x, "y": args.y, "color": f"#{r:02X}{g:02X}{b:02X}"}, ensure_ascii=False))
    return 0


def cmd_patch(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).resolve()
    if not (bundle / "script.json").is_file():
        _print_issues([_err(f"missing script.json in {bundle}")])
        return 1
    try:
        script = _load_script(bundle)
        items = script.get("items")
        if not isinstance(items, list):
            raise ValueError("script.items must be array")
        if args.merge_script:
            payload = json.loads(args.merge_script)
            if not isinstance(payload, dict):
                raise ValueError("--merge-script must be a JSON object")
            allowed = {"taskName", "description", "launchType", "resolution", "dpi"}
            extra = sorted(set(payload) - allowed)
            if extra:
                raise ValueError(f"--merge-script unknown fields {extra}")
            script.update(payload)
        if args.delete:
            slot = _find_node_slot(items, args.delete)
            if slot is None:
                raise ValueError(f"id not found: {args.delete}")
            owner, idx = slot
            del owner[idx]
            if not owner:
                raise ValueError(f"cannot delete {args.delete}: parent would have no actions")
        if args.replace:
            if not args.id:
                raise ValueError("--replace requires --id")
            payload = json.loads(args.replace)
            if not isinstance(payload, dict):
                raise ValueError("--replace must be a JSON object")
            if payload.get("id") not in (None, args.id):
                raise ValueError("--replace cannot change id")
            payload["id"] = args.id
            slot = _find_node_slot(items, args.id)
            if slot is None:
                raise ValueError(f"id not found: {args.id}")
            owner, idx = slot
            owner[idx] = payload
        elif args.merge:
            if not args.id:
                raise ValueError("--merge requires --id")
            payload = json.loads(args.merge)
            if not isinstance(payload, dict):
                raise ValueError("--merge must be a JSON object")
            if "id" in payload and payload.get("id") != args.id:
                raise ValueError("--merge cannot change id")
            if "actions" in payload:
                raise ValueError("use --replace to rewrite group actions")
            slot = _find_node_slot(items, args.id)
            if slot is None:
                raise ValueError(f"id not found: {args.id}")
            owner, idx = slot
            current = owner[idx]
            if not isinstance(current, dict):
                raise ValueError(f"{args.id} is not an object")
            current.update(payload)
        if args.append:
            payload = json.loads(args.append)
            if not isinstance(payload, dict):
                raise ValueError("--append must be a JSON object")
            if args.after:
                slot = _find_node_slot(items, args.after)
                if slot is None:
                    raise ValueError(f"id not found: {args.after}")
                owner, idx = slot
                owner.insert(idx + 1, payload)
            else:
                items.append(payload)
        if not any([args.merge_script, args.delete, args.replace, args.merge, args.append]):
            raise ValueError("patch needs --merge / --replace / --delete / --append / --merge-script")
        _write_script(bundle, script)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        _print_issues([_err(str(exc))])
        return 1
    print(json.dumps({"level": "ok", "message": f"patched {bundle / 'script.json'}"}, ensure_ascii=False))
    if args.no_validate:
        return 0
    return cmd_validate(argparse.Namespace(bundle=str(bundle)))


def cmd_gesture(args: argparse.Namespace) -> int:
    raw_points = [p.strip() for p in args.points.split(";") if p.strip()]
    points: list[dict[str, Any]] = []
    try:
        for item in raw_points:
            parts = [x.strip() for x in item.split(",")]
            if len(parts) not in (2, 3):
                raise ValueError(f"bad point: {item}")
            point: dict[str, Any] = {"x": float(parts[0]), "y": float(parts[1])}
            if len(parts) == 3:
                point["durationMs"] = float(parts[2])
            points.append(point)
    except ValueError as exc:
        _print_issues([_err(str(exc))])
        return 1
    if len(points) < 2:
        _print_issues([_err("gesture requires at least 2 points")])
        return 1
    payload = {"actionType": "gesture", "points": points}
    if args.duration:
        payload["duration"] = args.duration
    print(json.dumps({"level": "ok", "gesture": payload}, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="自动按键点击 Skill 工具")
    parser.add_argument("--serial", default=os.environ.get("ADB_SERIAL"), help="adb serial")
    sub = parser.add_subparsers(dest="cmd", required=True)

    doctor = sub.add_parser("doctor", help="check Python / Pillow / adb / devices before a task")
    doctor.add_argument("--need-device", action="store_true", help="fail if no authorized device is connected")
    doctor.set_defaults(func=cmd_doctor)

    devices = sub.add_parser("devices", help="list adb devices with diagnostics")
    devices.set_defaults(func=cmd_devices)

    info = sub.add_parser("info", help="read resolution / dpi / orientation")
    info.set_defaults(func=cmd_info)

    packages = sub.add_parser("packages", help="list installed package names")
    packages.add_argument("keyword", nargs="?", default="")
    packages.set_defaults(func=cmd_packages)

    current_app = sub.add_parser("current-app", help="read foreground package name")
    current_app.set_defaults(func=cmd_current_app)

    init = sub.add_parser("init", help="create task_bundle skeleton from device or given size")
    init.add_argument("bundle")
    init.add_argument("--task-name", default="未命名任务")
    init.add_argument("--description", default="")
    init.add_argument("--launch-type", default="immediate", choices=["immediate", "homeFirst"])
    init.add_argument("--width", type=int)
    init.add_argument("--height", type=int)
    init.add_argument("--dpi", type=int)
    init.add_argument("--force", action="store_true")
    init.set_defaults(func=cmd_init)

    validate = sub.add_parser("validate", help="validate task_bundle directory")
    validate.add_argument("bundle")
    validate.add_argument(
        "--strict",
        action="store_true",
        help="always apply Skill writing rules, even for App-exported bundles (taskId > 0)",
    )
    validate.set_defaults(func=cmd_validate)

    pack = sub.add_parser("pack", help="zip plaintext bundle (no encryption)")
    pack.add_argument("bundle")
    pack.add_argument("-o", "--output", help="zip path; default is <taskName>.zip next to the bundle")
    pack.add_argument("--force", action="store_true")
    pack.add_argument("--strict", action="store_true", help="same as validate --strict")
    pack.set_defaults(func=cmd_pack)

    capture = sub.add_parser("capture", help="adb screencap to file")
    capture.add_argument("-o", "--output", default="screen.png")
    capture.add_argument("--bundle", help="rewrite this bundle resolution to screenshot pixels")
    capture.set_defaults(func=cmd_capture)

    crop = sub.add_parser("crop", help="crop template png")
    crop.add_argument("-i", "--input", required=True)
    crop.add_argument("-o", "--output", required=True)
    crop.add_argument("--left", type=int, required=True)
    crop.add_argument("--top", type=int, required=True)
    crop.add_argument("--right", type=int, required=True)
    crop.add_argument("--bottom", type=int, required=True)
    crop.set_defaults(func=cmd_crop)

    gesture = sub.add_parser("gesture", help="build gesture points json from x,y[;x,y...]")
    gesture.add_argument("--points", required=True, help='e.g. "100,200;140,260;180,300"')
    gesture.add_argument("--duration", type=int, default=0)
    gesture.set_defaults(func=cmd_gesture)

    dump_ui = sub.add_parser("dump-ui", help="dump accessibility nodes for clickNode/scrollRow")
    dump_ui.add_argument("-i", "--input", help="existing uiautomator xml; skip adb if set")
    dump_ui.add_argument("-o", "--output", help="write json to file")
    dump_ui.add_argument("--xml-out", help="save pulled xml path")
    dump_ui.add_argument("--query", default="", help="filter by text/id/class/desc/package")
    dump_ui.add_argument("--clickable", action="store_true", help="only clickable nodes")
    dump_ui.add_argument("--limit", type=int, default=12)
    dump_ui.set_defaults(func=cmd_dump_ui)

    patch = sub.add_parser("patch", help="incrementally edit script.json by node id")
    patch.add_argument("bundle")
    patch.add_argument("--id", help="target node id")
    patch.add_argument("--merge", help="JSON object of fields to merge into the node")
    patch.add_argument("--replace", help="JSON object replacing the whole node")
    patch.add_argument("--delete", help="delete node by id")
    patch.add_argument("--append", help="JSON object appended to items, or after --after")
    patch.add_argument("--after", help="insert --append after this id")
    patch.add_argument("--merge-script", help="JSON object of top-level script fields")
    patch.add_argument("--no-validate", action="store_true")
    patch.set_defaults(func=cmd_patch)

    color = sub.add_parser("color", help="read #RRGGBB from screenshot pixel")
    color.add_argument("-i", "--input", required=True)
    color.add_argument("--x", type=int, required=True)
    color.add_argument("--y", type=int, required=True)
    color.set_defaults(func=cmd_color)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
