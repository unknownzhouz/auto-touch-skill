#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
TOOL = SKILL_ROOT / "scripts" / "tool.py"
EXAMPLES = SKILL_ROOT / "examples"
DUMP_FIXTURE = Path(__file__).resolve().parent / "fixtures" / "uidump.xml"


def load_tool():
    spec = importlib.util.spec_from_file_location("autotouch_tool", TOOL)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_tool(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(TOOL), *args],
        check=False,
        capture_output=True,
        text=True,
    )


class ValidateExamplesTest(unittest.TestCase):
    def test_examples_validate(self) -> None:
        for name in (
            "minimal-click",
            "click-image-template",
            "group-loop-swipe",
            "click-node",
            "click-text",
            "click-color",
            "scroll-row",
            "when-check",
            "data-vars",
            "area-continue",
            "http-extract",
            "extract-node",
            "extract-ocr",
            "device-ops",
            "click-feature",
            "slide-drag",
            "gesture-path",
            "gesture-group",
            "flow-watch",
            "dialog-form",
            "files-mail",
            "runtime-ai",
            "ext-actions",
        ):
            with self.subTest(name=name):
                proc = run_tool("validate", str(EXAMPLES / name))
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_init_offline_and_pack(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "task_bundle"
            proc = run_tool(
                "init",
                str(bundle),
                "--task-name",
                "离线草稿",
                "--width",
                "1080",
                "--height",
                "2400",
                "--dpi",
                "480",
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["resolution"], {"width": 1080, "height": 2400})
            self.assertEqual(manifest["protocolVersion"], "1.1")
            val = run_tool("validate", str(bundle))
            self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
            (bundle / "notes.txt").write_text("do not pack", encoding="utf-8")
            out = Path(tmp) / "task_bundle.zip"
            packed = run_tool("pack", str(bundle), "-o", str(out))
            self.assertEqual(packed.returncode, 0, packed.stdout + packed.stderr)
            self.assertTrue(out.is_file())
            import zipfile

            with zipfile.ZipFile(out) as zf:
                names = set(zf.namelist())
            self.assertIn("manifest.json", names)
            self.assertIn("script.json", names)
            self.assertNotIn("notes.txt", names)

    def test_pack_defaults_to_task_name_zip(self) -> None:
        tool = load_tool()
        self.assertEqual(tool.default_pack_filename("每日:签到"), "每日_签到.zip")
        self.assertEqual(tool.default_pack_filename("  "), "task_bundle.zip")
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "task_bundle"
            proc = run_tool(
                "init",
                str(bundle),
                "--task-name",
                "微信签到",
                "--width",
                "1080",
                "--height",
                "2400",
                "--dpi",
                "480",
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            packed = run_tool("pack", str(bundle))
            self.assertEqual(packed.returncode, 0, packed.stdout + packed.stderr)
            out = Path(tmp) / "微信签到.zip"
            self.assertTrue(out.is_file(), packed.stdout)
            self.assertIn(str(out), packed.stdout)

    def test_dump_ui_fixture(self) -> None:
        proc = run_tool("dump-ui", "-i", str(DUMP_FIXTURE), "--query", "登录")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertGreaterEqual(payload["count"], 1)
        node = payload["nodes"][0]
        self.assertEqual(node["packageName"], "com.example.app")
        self.assertEqual(node["nodeClass"], "android.widget.Button")
        self.assertEqual(node["nodeId"], "com.example.app:id/login")
        self.assertEqual(node["nodeText"], "登录")
        self.assertEqual(node["depth"], 2)
        self.assertEqual(node["nodeDepth"], 2)
        self.assertTrue(node["clickable"])
        self.assertEqual(node["clickNodeDraft"]["nodeDepth"], 2)
        self.assertEqual(node["clickNodeDraft"]["nodeId"], "com.example.app:id/login")
        self.assertEqual(node["extractNodeDraft"]["actionType"], "extract")
        self.assertEqual(node["extractNodeDraft"]["nodeId"], "com.example.app:id/login")

    def test_parse_ui_dump_root_depth(self) -> None:
        tool = load_tool()
        nodes = tool.parse_ui_dump(DUMP_FIXTURE.read_text(encoding="utf-8"))
        depths = {item["nodeClass"]: item["depth"] for item in nodes}
        self.assertEqual(depths["android.widget.FrameLayout"], 1)
        self.assertEqual(depths["android.widget.Button"], 2)
        self.assertEqual(depths["androidx.recyclerview.widget.RecyclerView"], 2)
        recycler = next(item for item in nodes if item["nodeClass"] == "androidx.recyclerview.widget.RecyclerView")
        self.assertEqual(recycler["scrollRowDraft"]["nodeDepth"], 2)


class ValidateNegativeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.bundle = Path(self.tmp.name) / "bundle"
        shutil.copytree(EXAMPLES / "minimal-click", self.bundle)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _script(self) -> dict:
        return json.loads((self.bundle / "script.json").read_text(encoding="utf-8"))

    def _write_script(self, data: dict) -> None:
        (self.bundle / "script.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def _use_protocol_11(self, data: dict) -> None:
        data["protocolVersion"] = "1.1"
        self._write_script(data)
        manifest = json.loads((self.bundle / "manifest.json").read_text(encoding="utf-8"))
        manifest["protocolVersion"] = "1.1"
        (self.bundle / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def _assert_fail(self) -> str:
        proc = run_tool("validate", str(self.bundle))
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        return proc.stdout

    def test_reject_string_flow(self) -> None:
        data = self._script()
        data["items"][0]["onFail"] = "STOP"
        self._write_script(data)
        self.assertIn("must be object", self._assert_fail())

    def test_reject_unknown_field(self) -> None:
        data = self._script()
        data["items"][1]["axisX"] = 0.5
        self._write_script(data)
        self.assertIn("unknown fields", self._assert_fail())

    def test_reject_out_of_bounds(self) -> None:
        data = self._script()
        data["items"][1]["x"] = 99999
        self._write_script(data)
        self.assertIn("out of resolution", self._assert_fail())

    def test_reject_dangling_goto(self) -> None:
        data = self._script()
        data["items"][0]["onFail"] = {"type": "goto", "target": "act_missing"}
        self._write_script(data)
        self.assertIn("dangling", self._assert_fail())

    def test_reject_closed_action(self) -> None:
        data = self._script()
        data["items"][1]["actionType"] = "matchSlide"
        self._write_script(data)
        self.assertIn("not open", self._assert_fail())


    def _group_script(self, loop: dict, variables: list | None = None) -> dict:
        data = self._script()
        if variables is not None:
            data["variables"] = variables
        data["items"] = [
            {
                "itemType": "group",
                "id": "grp_browse",
                "name": "分组1",
                "loop": loop,
                "actions": [
                    {"id": "act_tap", "actionType": "click", "x": 10, "y": 20}
                ],
            }
        ]
        return data

    def test_accept_group_loop_count_random_and_var(self) -> None:
        for loop, variables in (
            ({"count": 3}, None),
            ({"min": 2, "max": 5}, None),
            (
                {"varId": "var_times"},
                [{"id": "var_times", "name": "次数", "type": "number", "value": 2}],
            ),
        ):
            with self.subTest(loop=loop):
                data = self._group_script(loop, variables)
                self._use_protocol_11(data)
                proc = run_tool("validate", str(self.bundle))
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_group_loop_mixed_or_text_var(self) -> None:
        data = self._group_script(
            {"count": 2, "varId": "var_times"},
            [{"id": "var_times", "name": "次数", "type": "number", "value": 2}],
        )
        self._use_protocol_11(data)
        self.assertIn("use only one of count, min+max, or varId", self._assert_fail())

        data = self._group_script(
            {"varId": "var_times"},
            [{"id": "var_times", "name": "次数", "type": "text", "value": "2"}],
        )
        self._use_protocol_11(data)
        self.assertIn("must be number variable", self._assert_fail())

        data = self._group_script({"varId": "次数"})
        self._use_protocol_11(data)
        fail = self._assert_fail()
        self.assertTrue("invalid var id" in fail or "does not match pattern" in fail)

        data = self._group_script({"count": 0})
        self._use_protocol_11(data)
        self._assert_fail()

        data = self._group_script({"min": 2})
        self._use_protocol_11(data)
        self._assert_fail()

    def test_nested_group_is_allowed(self) -> None:
        data = self._script()
        data["items"] = [
            {
                "itemType": "group",
                "id": "grp_outer",
                "actions": [
                    {
                        "itemType": "group",
                        "id": "grp_inner",
                        "actions": [
                            {"id": "act_tap", "actionType": "click", "x": 10, "y": 20}
                        ],
                    }
                ],
            }
        ]
        self._use_protocol_11(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_missing_image(self) -> None:
        shutil.copytree(EXAMPLES / "click-image-template", self.bundle, dirs_exist_ok=True)
        (self.bundle / "images" / "act_target.png").unlink()
        self.assertIn("missing image file", self._assert_fail())

    def test_empty_when_items_is_allowed(self) -> None:
        data = self._script()
        data["items"][1]["when"] = {"match": "all", "items": []}
        self._write_script(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_negative_delay_is_allowed(self) -> None:
        data = self._script()
        data["items"][1]["delayMs"] = -1
        self._write_script(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_swipe_duration_zero_is_allowed(self) -> None:
        shutil.copytree(EXAMPLES / "group-loop-swipe", self.bundle, dirs_exist_ok=True)
        data = json.loads((self.bundle / "script.json").read_text(encoding="utf-8"))
        data["items"][1]["actions"][0]["duration"] = 0
        (self.bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_click_color_without_region_or_point(self) -> None:
        shutil.copytree(EXAMPLES / "click-color", self.bundle, dirs_exist_ok=True)
        data = json.loads((self.bundle / "script.json").read_text(encoding="utf-8"))
        data["items"][0].pop("searchRegion", None)
        (self.bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        self.assertIn("requires searchRegion", self._assert_fail())

    def test_coord_equals_width_is_allowed(self) -> None:
        data = self._script()
        data["items"][1]["x"] = 1080
        self._write_script(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_coord_beyond_width(self) -> None:
        data = self._script()
        data["items"][1]["x"] = 1081
        self._write_script(data)
        self.assertIn("out of resolution", self._assert_fail())

    def test_reject_duration_over_gesture_cap(self) -> None:
        data = self._script()
        data["items"][1]["duration"] = 70000
        self._write_script(data)
        self.assertIn("60000", self._assert_fail())

    def test_reject_continue_press_ge_interval(self) -> None:
        data = self._script()
        data["protocolVersion"] = "1.1"
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "clickContinue",
            "x": 10,
            "y": 20,
            "clickCount": 3,
            "intervalMs": 80,
            "duration": 81,
        }
        self._write_script(data)
        manifest = json.loads((self.bundle / "manifest.json").read_text(encoding="utf-8"))
        manifest["protocolVersion"] = "1.1"
        (self.bundle / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        self.assertIn("duration must be <= intervalMs", self._assert_fail())

    def test_reject_click_area_missing_step(self) -> None:
        data = self._script()
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "clickArea",
            "region": [10, 10, 200, 200],
        }
        self._use_protocol_11(data)
        self.assertIn("requires stepX", self._assert_fail())

    def test_vibrate_count_zero_is_allowed(self) -> None:
        data = self._script()
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "vibrate",
            "count": 0,
        }
        self._use_protocol_11(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_http_url_without_scheme_is_allowed(self) -> None:
        data = self._script()
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "http",
            "method": "get",
            "url": "example.com/api",
        }
        self._use_protocol_11(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_protocol_10(self) -> None:
        data = self._script()
        data["protocolVersion"] = "1.0"
        self._write_script(data)
        manifest = json.loads((self.bundle / "manifest.json").read_text(encoding="utf-8"))
        manifest["protocolVersion"] = "1.0"
        (self.bundle / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        self.assertIn("PROTOCOL_11", self._assert_fail())

    def test_reject_fake_png(self) -> None:
        shutil.copytree(EXAMPLES / "click-image-template", self.bundle, dirs_exist_ok=True)
        (self.bundle / "images" / "act_target.png").write_bytes(b"not-a-png")
        self.assertIn("not a valid png", self._assert_fail())

    def test_reject_interval_not_positive(self) -> None:
        data = self._script()
        data["protocolVersion"] = "1.1"
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "clickContinue",
            "x": 10,
            "y": 20,
            "clickCount": 2,
            "intervalMs": 0,
            "duration": 80,
        }
        self._write_script(data)
        manifest = json.loads((self.bundle / "manifest.json").read_text(encoding="utf-8"))
        manifest["protocolVersion"] = "1.1"
        (self.bundle / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        self.assertIn("intervalMs must be number >= 1", self._assert_fail())

    def test_reject_task_name_slash(self) -> None:
        data = self._script()
        data["taskName"] = "foo/bar"
        self._write_script(data)
        self.assertIn("must not contain slash", self._assert_fail())

    def test_reject_number_var_text_value(self) -> None:
        data = self._script()
        data["protocolVersion"] = "1.1"
        data["variables"] = [{"id": "var_round", "type": "number", "value": "0"}]
        self._write_script(data)
        manifest = json.loads((self.bundle / "manifest.json").read_text(encoding="utf-8"))
        manifest["protocolVersion"] = "1.1"
        (self.bundle / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        self.assertIn("JSON number", self._assert_fail())

    def test_click_image_duration_over_default_interval_is_allowed(self) -> None:
        shutil.copytree(EXAMPLES / "click-image-template", self.bundle, dirs_exist_ok=True)
        data = self._script()
        data["items"][0]["duration"] = 120
        self._write_script(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_gesture_total_duration(self) -> None:
        data = self._script()
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "gesture",
            "points": [
                {"x": 10, "y": 20, "durationMs": 40000},
                {"x": 30, "y": 40, "durationMs": 40000},
            ],
        }
        self._write_script(data)
        self.assertIn("gesture total duration", self._assert_fail())

    def test_reject_missing_top_item_type(self) -> None:
        data = self._script()
        data["items"][1].pop("itemType", None)
        self._write_script(data)
        self.assertIn("itemType=action", self._assert_fail())

    def test_reject_power_long(self) -> None:
        data = self._script()
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "key",
            "keyCode": "powerLong",
        }
        self._write_script(data)
        self.assertIn("keyCode invalid", self._assert_fail())

    def test_reject_http_get_body(self) -> None:
        data = self._script()
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "http",
            "method": "get",
            "url": "https://example.com/api",
            "body": "{}",
        }
        self._use_protocol_11(data)
        self.assertIn("GET cannot have body", self._assert_fail())

    def test_reject_text_var_add(self) -> None:
        data = self._script()
        data["variables"] = [{"id": "var_title", "type": "text", "value": ""}]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "variable",
            "varId": "var_title",
            "op": "add",
            "value": 1,
        }
        self._use_protocol_11(data)
        self.assertIn("only works on number variables", self._assert_fail())

    def test_accept_global_variable_scope(self) -> None:
        data = self._script()
        data["variables"] = [
            {"id": "var_round", "name": "轮次", "type": "number", "value": 0},
            {"id": "var_token", "name": "口令", "type": "text", "value": "", "scope": "global"},
        ]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "variable",
            "varId": "var_token",
            "op": "set",
            "value": "ok",
        }
        self._use_protocol_11(data)
        self._write_script(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_invalid_variable_scope(self) -> None:
        data = self._script()
        data["variables"] = [
            {"id": "var_round", "name": "轮次", "type": "number", "value": 0, "scope": "shared"},
        ]
        self._use_protocol_11(data)
        self.assertIn("scope must be job|global", self._assert_fail())

    def test_reject_duplicate_variable_name(self) -> None:
        data = self._script()
        data["variables"] = [
            {"id": "var_round", "name": "次数", "type": "number", "value": 0},
            {"id": "var_count", "name": "次数", "type": "number", "value": 1, "scope": "global"},
        ]
        self._use_protocol_11(data)
        self.assertIn("duplicate variable name", self._assert_fail())

    def test_accept_variable_interpolation(self) -> None:
        data = self._script()
        data["variables"] = [
            {"id": "var_title", "name": "标题", "type": "text", "value": "登录"},
        ]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "toast",
            "text": "当前 @{标题}",
        }
        self._use_protocol_11(data)
        self._write_script(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_undeclared_interpolation(self) -> None:
        data = self._script()
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "toast",
            "text": "当前 @{标题}",
        }
        self._use_protocol_11(data)
        self.assertIn("undeclared interpolated variable", self._assert_fail())

    def test_reject_open_web_interpolation(self) -> None:
        data = self._script()
        data["variables"] = [
            {"id": "var_url", "name": "网址", "type": "text", "value": "https://example.com"},
        ]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "openWeb",
            "url": "https://example.com/@{网址}",
        }
        self._use_protocol_11(data)
        self.assertIn("does not interpolate", self._assert_fail())

    def test_accept_typed_variable_bindings(self) -> None:
        data = self._script()
        data["variables"] = [
            {"id": "var_wait", "name": "等待", "type": "number", "value": 800},
            {"id": "var_times", "name": "次数", "type": "number", "value": 2},
            {"id": "var_idx", "name": "序号", "type": "number", "value": 1},
            {"id": "var_word", "name": "关键词", "type": "text", "value": "登录"},
            {"id": "var_url", "name": "网址", "type": "text", "value": "https://example.com"},
        ]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "clickText",
            "varId": "var_word",
            "ocrMode": "A",
            "matchIndex": "var_idx",
            "delayMs": "var_wait",
            "loop": {"varId": "var_times"},
        }
        self._use_protocol_11(data)
        self._write_script(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_mixed_delay_and_loop_types(self) -> None:
        data = self._script()
        data["variables"] = [{"id": "var_wait", "name": "等待", "type": "number", "value": 500}]
        data["items"][1]["delayMs"] = "var_missing"
        self._use_protocol_11(data)
        self.assertIn("dangling variable", self._assert_fail())

        data = self._script()
        data["variables"] = [{"id": "var_wait", "name": "等待", "type": "number", "value": 500}]
        data["items"][1]["loop"] = {"count": 2, "varId": "var_wait"}
        self._use_protocol_11(data)
        self.assertIn("use only one of count, min+max, or varId", self._assert_fail())

    def test_reject_input_and_open_web_mixed_types(self) -> None:
        data = self._script()
        data["variables"] = [
            {"id": "var_word", "name": "关键词", "type": "text", "value": "登录"},
            {"id": "var_url", "name": "网址", "type": "text", "value": "https://example.com"},
        ]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "inputText",
            "text": "登录",
            "varId": "var_word",
        }
        self._use_protocol_11(data)
        self.assertIn("use only one of text, textGroup, or varId", self._assert_fail())

        data = self._script()
        data["variables"] = [
            {"id": "var_url", "name": "网址", "type": "text", "value": "https://example.com"},
        ]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "openWeb",
            "url": "https://example.com",
            "varId": "var_url",
        }
        self._use_protocol_11(data)
        self.assertIn("use only one of url or varId", self._assert_fail())

    def test_reject_decimal_var_for_delay(self) -> None:
        data = self._script()
        data["variables"] = [{"id": "var_wait", "name": "等待", "type": "number", "value": 1.5}]
        data["items"][1]["delayMs"] = "var_wait"
        self._use_protocol_11(data)
        self.assertIn("integer number variable", self._assert_fail())

    def test_reject_text_var_for_delay(self) -> None:
        data = self._script()
        data["variables"] = [{"id": "var_wait", "name": "等待", "type": "text", "value": "800"}]
        data["items"][1]["delayMs"] = "var_wait"
        self._use_protocol_11(data)
        self.assertIn("must be number variable", self._assert_fail())

    def test_reject_text_var_for_loop_and_index(self) -> None:
        data = self._script()
        data["variables"] = [
            {"id": "var_times", "name": "次数", "type": "text", "value": "2"},
            {"id": "var_idx", "name": "序号", "type": "text", "value": "1"},
        ]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "clickText",
            "text": "登录",
            "ocrMode": "A",
            "loop": {"varId": "var_times"},
            "matchIndex": "var_idx",
        }
        self._use_protocol_11(data)
        fail = self._assert_fail()
        self.assertIn("must be number variable", fail)

    def test_reject_number_var_for_open_web(self) -> None:
        data = self._script()
        data["variables"] = [{"id": "var_url", "name": "网址", "type": "number", "value": 1}]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "openWeb",
            "varId": "var_url",
        }
        self._use_protocol_11(data)
        fail = self._assert_fail()
        self.assertIn("must be", fail)
        self.assertIn("text", fail)

    def test_accept_native_variable_modes(self) -> None:
        data = self._script()
        data["variables"] = [
            {"id": "var_tap", "name": "点击点", "type": "position", "x": 540, "y": 1200},
            {"id": "var_box", "name": "搜索区", "type": "area", "region": [100, 200, 800, 900]},
            {"id": "var_tpl", "name": "模板", "type": "picture"},
            {"id": "var_words", "name": "词表", "type": "textArray", "items": ["登录", "签到"]},
            {"id": "var_nums", "name": "数列", "type": "numberArray", "items": [1, 2]},
            {"id": "var_due", "name": "截止", "type": "time", "value": "2026-12-22 09:00:00"},
            {"id": "var_now", "name": "现在", "type": "timeNow"},
            {"id": "var_idx", "name": "序号", "type": "number", "value": 1},
        ]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "click",
            "varId": "var_tap",
        }
        data["items"].extend(
            [
                {
                    "itemType": "action",
                    "id": "act_area",
                    "actionType": "clickAreaRandom",
                    "varId": "var_box",
                    "clickCount": 2,
                },
                {
                    "itemType": "action",
                    "id": "act_img",
                    "actionType": "clickImage",
                    "varId": "var_tpl",
                    "searchRegionVar": "var_box",
                },
                {
                    "itemType": "action",
                    "id": "act_input",
                    "actionType": "inputText",
                    "varId": "var_words",
                    "arrayIndexVar": "var_idx",
                },
                {
                    "itemType": "action",
                    "id": "act_pos",
                    "actionType": "variable",
                    "varId": "var_tap",
                    "op": "judge",
                    "searchRegion": [0, 0, 1080, 800],
                },
                {
                    "itemType": "action",
                    "id": "act_pic",
                    "actionType": "variable",
                    "varId": "var_tpl",
                    "op": "capture",
                    "searchRegionVar": "var_box",
                },
                {
                    "itemType": "action",
                    "id": "act_time",
                    "actionType": "variable",
                    "varId": "var_due",
                    "op": "judge",
                    "judge": "lt",
                    "targetVarId": "var_now",
                },
                {
                    "itemType": "action",
                    "id": "act_arr",
                    "actionType": "variable",
                    "varId": "var_words",
                    "op": "append",
                    "value": "首页",
                },
            ]
        )
        self._use_protocol_11(data)
        self._write_script(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_click_bound_to_text_variable(self) -> None:
        data = self._script()
        data["variables"] = [{"id": "var_tap", "name": "点", "type": "text", "value": "540,1200"}]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "click",
            "varId": "var_tap",
        }
        self._use_protocol_11(data)
        self.assertIn("must be position variable", self._assert_fail())

    def test_reject_click_mixed_point_and_var(self) -> None:
        data = self._script()
        data["variables"] = [{"id": "var_tap", "name": "点", "type": "position", "x": 10, "y": 20}]
        data["items"][1]["varId"] = "var_tap"
        self._use_protocol_11(data)
        self.assertIn("use only one of x,y or varId", self._assert_fail())

    def test_reject_position_judge_with_area_var(self) -> None:
        data = self._script()
        data["variables"] = [
            {"id": "var_tap", "name": "点", "type": "position", "x": 10, "y": 20},
            {"id": "var_box", "name": "区", "type": "area", "region": [0, 0, 100, 100]},
        ]
        data["items"][1] = {
            "itemType": "action",
            "id": "act_tap",
            "actionType": "variable",
            "varId": "var_tap",
            "op": "judge",
            "searchRegionVar": "var_box",
        }
        self._use_protocol_11(data)
        self.assertIn("position judge only supports fixed searchRegion", self._assert_fail())

    def test_reject_delay_text_and_time_now_value(self) -> None:
        data = self._script()
        data["variables"] = [{"id": "var_now", "name": "现在", "type": "timeNow", "value": "09:00:00"}]
        self._use_protocol_11(data)
        self.assertIn("timeNow must not write value", self._assert_fail())


class ValidateClickNodeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.bundle = Path(self.tmp.name) / "bundle"
        shutil.copytree(EXAMPLES / "click-node", self.bundle)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _node(self) -> dict:
        data = json.loads((self.bundle / "script.json").read_text(encoding="utf-8"))
        return data, data["items"][1]

    def _write(self, data: dict) -> None:
        (self.bundle / "script.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def _fail(self) -> str:
        proc = run_tool("validate", str(self.bundle))
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        return proc.stdout

    def test_missing_package_is_allowed(self) -> None:
        data, node = self._node()
        del node["packageName"]
        self._write(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_missing_class(self) -> None:
        data, node = self._node()
        del node["nodeClass"]
        self._write(data)
        self.assertIn("nodeClass required", self._fail())

    def test_missing_depth_is_allowed(self) -> None:
        data, node = self._node()
        del node["nodeDepth"]
        self._write(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_text_only_without_pkg_class(self) -> None:
        data, node = self._node()
        node.pop("packageName", None)
        node.pop("nodeClass", None)
        node.pop("nodeId", None)
        node["nodeText"] = "登录"
        self._write(data)
        out = self._fail()
        self.assertIn("nodeClass required", out)

    def test_pkg_class_only_is_allowed(self) -> None:
        data, node = self._node()
        node.pop("nodeText", None)
        node.pop("nodeId", None)
        node.pop("nodeDesc", None)
        self._write(data)
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_missing_text_group_file(self) -> None:
        shutil.copytree(EXAMPLES / "data-vars", self.bundle, dirs_exist_ok=True)
        (self.bundle / "files" / "reply_texts.txt").unlink()
        proc = run_tool("validate", str(self.bundle))
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("missing file", proc.stdout)

    def test_reject_missing_dump(self) -> None:
        shutil.rmtree(self.bundle / ".capture")
        out = self._fail()
        self.assertIn(".capture/nodes.json missing", out)
        self.assertIn("DUMP_REQUIRED", out)

    def test_reject_dump_mismatch(self) -> None:
        data, node = self._node()
        node["nodeText"] = "不存在的按钮"
        self._write(data)
        out = self._fail()
        self.assertIn("not found in .capture/nodes.json", out)
        self.assertIn("DUMP_MISMATCH", out)


class ValidateActionAdaptTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.bundle = Path(self.tmp.name) / "bundle"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _fail(self) -> str:
        proc = run_tool("validate", str(self.bundle))
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        return proc.stdout

    def test_extract_without_node_id_is_allowed(self) -> None:
        shutil.copytree(EXAMPLES / "extract-node", self.bundle)
        data = json.loads((self.bundle / "script.json").read_text(encoding="utf-8"))
        data["items"][0].pop("nodeId")
        (self.bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        proc = run_tool("validate", str(self.bundle))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_scroll_row_range_depth(self) -> None:
        shutil.copytree(EXAMPLES / "scroll-row", self.bundle)
        data = json.loads((self.bundle / "script.json").read_text(encoding="utf-8"))
        data["items"][0]["nodeDepth"] = "2-4"
        (self.bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        self.assertIn("nodeDepth", self._fail())

    def test_reject_scroll_row_negative_index(self) -> None:
        shutil.copytree(EXAMPLES / "scroll-row", self.bundle)
        data = json.loads((self.bundle / "script.json").read_text(encoding="utf-8"))
        data["items"][0]["nodeIndex"] = -1
        (self.bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        self.assertIn("integer >= 0 for scrollRow", self._fail())


class ToolingTest(unittest.TestCase):
    def test_dump_ui_file_keeps_full_tree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "nodes.json"
            proc = run_tool("dump-ui", "-i", str(DUMP_FIXTURE), "--query", "登录", "-o", str(out))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            saved = json.loads(out.read_text(encoding="utf-8"))
            self.assertGreater(saved["fullCount"], saved["matchedCount"])
            self.assertEqual(saved["count"], saved["fullCount"])
            classes = {item["nodeClass"] for item in saved["nodes"]}
            self.assertIn("android.widget.Button", classes)
            self.assertIn("androidx.recyclerview.widget.RecyclerView", classes)
            self.assertIn("登录", proc.stdout)
            self.assertNotIn("androidx.recyclerview.widget.RecyclerView", proc.stdout)

    def test_dump_ui_without_query_hides_nodes(self) -> None:
        proc = run_tool("dump-ui", "-i", str(DUMP_FIXTURE))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["count"], 0)
        self.assertGreaterEqual(payload["fullCount"], 1)
        self.assertNotIn("nodes", payload)
        self.assertIn("--query", payload["hint"])
        self.assertNotIn('"clickNodeDraft":', proc.stdout)

    def test_dump_ui_save_without_query_does_not_print_nodes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "nodes.json"
            proc = run_tool("dump-ui", "-i", str(DUMP_FIXTURE), "-o", str(out))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            saved = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(saved["count"], saved["fullCount"])
            self.assertGreaterEqual(saved["fullCount"], 1)
            self.assertNotIn('"clickNodeDraft":', proc.stdout)
            self.assertIn("--query", proc.stdout)

    def test_doctor_reports_environment(self) -> None:
        proc = run_tool("doctor")
        payload = json.loads(proc.stdout)
        self.assertIn("skillVersion", payload)
        self.assertEqual(payload["skillVersion"], "1.1.0")
        self.assertIn("python", payload)
        self.assertIn("offlineReady", payload)
        self.assertTrue(payload["skillFiles"]["skillMd"])
        if payload["python"]["ok"]:
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertTrue(payload["offlineReady"])
        else:
            self.assertNotEqual(proc.returncode, 0)

    def test_parse_foreground_package(self) -> None:
        tool = load_tool()
        focus = "mCurrentFocus=Window{abc u0 com.tencent.mm/com.tencent.mm.ui.LauncherUI}"
        focused = "mFocusedApp=ActivityRecord{abc u0 com.example.app/.Main t12}"
        self.assertEqual(tool.parse_foreground_package(focus), "com.tencent.mm")
        self.assertEqual(tool.parse_foreground_package(focused), "com.example.app")
        self.assertEqual(tool.parse_foreground_package("no focus"), "")

    def test_sync_bundle_resolution(self) -> None:
        tool = load_tool()
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "minimal-click", bundle)
            result = tool.sync_bundle_resolution(bundle, 720, 1600)
            self.assertTrue(result["rewritten"])
            manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
            script = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["resolution"], {"width": 720, "height": 1600})
            self.assertEqual(script["resolution"], {"width": 720, "height": 1600})
            self.assertEqual(manifest["orientation"], "portrait")
            again = tool.sync_bundle_resolution(bundle, 720, 1600)
            self.assertFalse(again["rewritten"])
            self.assertEqual(tool.find_bundle_root(bundle / ".capture" / "screen.png"), bundle)

    def test_when_retry_and_match_index_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "when-check", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0]["when"]["items"][0]["matchIndex"] = -1
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_match_index_below_minus_one_is_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "click-text", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0]["matchIndex"] = -2
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_when_image_last_index_is_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "click-image-template", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0]["when"] = {
                "match": "all",
                "items": [
                    {
                        "type": "image",
                        "imagePath": "images/act_target.png",
                        "matchIndex": -1,
                    }
                ],
            }
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_when_color_match_index(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "when-check", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0]["when"]["items"][0] = {
                "type": "color",
                "color": "#22AA66",
                "x": 120,
                "y": 340,
                "matchIndex": 1,
            }
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertNotEqual(proc.returncode, 0, proc.stdout)
            self.assertIn("unknown fields", proc.stdout)

    def test_ocr_mode_on_extract_and_click_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "extract-ocr", bundle)
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0]["ocrMode"] = "C"
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "click-text", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0]["ocrMode"] = "B"
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_click_text_ocr_mode_c(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "click-text", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0]["ocrMode"] = "C"
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertNotEqual(proc.returncode, 0, proc.stdout)
            self.assertIn("ocrMode", proc.stdout)

    def test_missing_ocr_mode_on_ocr_path_is_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "click-text", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0].pop("ocrMode", None)
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "when-check", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0]["when"]["items"][0].pop("ocrMode", None)
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "extract-ocr", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0].pop("ocrMode", None)
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_ocr_mode_on_node_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "click-text", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0]["source"] = "node"
            data["items"][0]["ocrMode"] = "A"
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertNotEqual(proc.returncode, 0, proc.stdout)
            self.assertIn("ocrMode only allowed", proc.stdout)

    def test_when_check_count_zero_is_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "when-check", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0]["when"]["items"][0]["checkCount"] = 0
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_full_screen_region_is_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "area-continue", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][2]["region"] = [0, 0, 1080, 2400]
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reject_height_above_engine_limit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            proc = run_tool(
                "init",
                str(bundle),
                "--task-name",
                "超高",
                "--width",
                "1080",
                "--height",
                "10000",
            )
            self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_patch_merge_and_delete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "minimal-click", bundle)
            merged = run_tool(
                "patch",
                str(bundle),
                "--id",
                "act_tap",
                "--merge",
                '{"delayMs": 300, "name": "点一下"}',
            )
            self.assertEqual(merged.returncode, 0, merged.stdout + merged.stderr)
            script = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            self.assertEqual(script["items"][1]["delayMs"], 300)
            self.assertEqual(script["items"][1]["name"], "点一下")
            deleted = run_tool("patch", str(bundle), "--delete", "act_open")
            self.assertEqual(deleted.returncode, 0, deleted.stdout + deleted.stderr)
            script = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            ids = [item["id"] for item in script["items"]]
            self.assertEqual(ids, ["act_tap"])

    def test_pack_fills_app_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "click-image-template", bundle)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["items"][0].pop("threshold", None)
            data["items"][0].pop("delayMs", None)
            data["items"].append(
                {
                    "itemType": "action",
                    "id": "act_color_cond",
                    "actionType": "empty",
                    "when": {
                        "items": [
                            {"type": "color", "color": "#22AA66", "searchRegion": [0, 0, 1080, 2400]},
                        ]
                    },
                }
            )
            data["items"].append(
                {
                    "itemType": "action",
                    "id": "act_click_color",
                    "actionType": "clickColor",
                    "color": "#22AA66",
                    "searchRegion": [0, 0, 1080, 2400],
                }
            )
            data["items"].append(
                {
                    "itemType": "action",
                    "id": "act_swipe",
                    "actionType": "swipe",
                    "startX": 10,
                    "startY": 20,
                    "endX": 30,
                    "endY": 40,
                }
            )
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            out = Path(tmp) / "filled.zip"
            packed = run_tool("pack", str(bundle), "-o", str(out))
            self.assertEqual(packed.returncode, 0, packed.stdout + packed.stderr)
            script = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            image = script["items"][0]
            self.assertEqual(image["threshold"], 0.85)
            self.assertEqual(image["delayMs"], 0)
            self.assertEqual(image["checkCount"], 1)
            self.assertEqual(image["checkIntervalMs"], 500)
            self.assertEqual(image["duration"], 80)
            cond = script["items"][1]["when"]
            self.assertEqual(cond["match"], "all")
            self.assertEqual(cond["items"][0]["threshold"], 0.85)
            self.assertEqual(script["items"][2]["threshold"], 0.95)
            self.assertEqual(script["items"][3]["duration"], 1000)
            self.assertTrue(out.is_file())

    def test_pack_gesture_multi_finger_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "area-continue", bundle)
            before = run_tool("validate", str(bundle))
            self.assertEqual(before.returncode, 0, before.stdout + before.stderr)
            out = Path(tmp) / "multi.zip"
            packed = run_tool("pack", str(bundle), "-o", str(out))
            self.assertEqual(packed.returncode, 0, packed.stdout + packed.stderr)
            script = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            path_action = next(item for item in script["items"] if item["id"] == "act_multi_path")
            gesture_finger = path_action["fingers"][0]
            click_finger = path_action["fingers"][1]
            self.assertEqual(gesture_finger["type"], "gesture")
            self.assertNotIn("reverse", gesture_finger)
            self.assertEqual(gesture_finger["duration"], 400)
            self.assertEqual(gesture_finger["delayMs"], 0)
            self.assertEqual(click_finger["duration"], 80)
            self.assertEqual(click_finger["delayMs"], 0)
            after = run_tool("validate", str(bundle))
            self.assertEqual(after.returncode, 0, after.stdout + after.stderr)
            self.assertTrue(out.is_file())

    def test_gesture_multi_finger_rejects_reverse(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "area-continue", bundle)
            script = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            path_action = next(item for item in script["items"] if item["id"] == "act_multi_path")
            path_action["fingers"][0]["reverse"] = False
            (bundle / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("reverse", proc.stdout + proc.stderr)


class AppExportCompatTest(unittest.TestCase):
    """App 导出包（taskId > 0）里 App 能保存的宽松值降为 warning，导入会失败的问题仍是 error。"""

    LOOSE_ITEMS = [
        {"itemType": "action", "id": "act_gesture", "actionType": "gesture", "points": [{"x": 100, "y": 200}]},
        {
            "itemType": "action", "id": "act_continue", "actionType": "clickContinue",
            "x": 10, "y": 20, "clickCount": 2, "intervalMs": 50, "duration": 80,
        },
        {"itemType": "action", "id": "act_color", "actionType": "clickColor", "color": "#22AA66"},
        {"itemType": "action", "id": "act_area", "actionType": "clickArea", "intervalMs": 80},
        {"itemType": "action", "id": "act_text", "actionType": "clickText", "text": "", "source": "ocr", "ocrMode": "A"},
        {"itemType": "action", "id": "act_input", "actionType": "inputText", "text": ""},
        {"itemType": "action", "id": "act_tap", "actionType": "click", "x": 1200, "y": 10},
    ]

    def _bundle(self, tmp: str, task_id: int, items: list[dict]) -> Path:
        bundle = Path(tmp) / "bundle"
        shutil.copytree(EXAMPLES / "minimal-click", bundle)
        data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
        data["taskId"] = task_id
        data["items"] = items
        (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return bundle

    def test_app_export_loose_values_are_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = self._bundle(tmp, 1234567890123, self.LOOSE_ITEMS)
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("APP_VALUE", proc.stdout)

    def test_strict_and_new_bundle_still_reject_loose_values(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = self._bundle(tmp, 1234567890123, self.LOOSE_ITEMS)
            self.assertNotEqual(run_tool("validate", "--strict", str(bundle)).returncode, 0)
            self.assertNotEqual(run_tool("pack", "--strict", str(bundle), "-o", str(Path(tmp) / "x.zip")).returncode, 0)
        with tempfile.TemporaryDirectory() as tmp:
            bundle = self._bundle(tmp, 0, self.LOOSE_ITEMS)
            self.assertNotEqual(run_tool("validate", str(bundle)).returncode, 0)

    def test_app_export_still_rejects_import_blockers(self) -> None:
        blockers = [
            [{"itemType": "action", "id": "act_x", "actionType": "slide"}],
            [{"itemType": "action", "id": "act_a", "actionType": "click", "x": 1, "y": 1,
              "onFail": {"type": "goto", "target": "act_missing"}}],
            [{"itemType": "action", "id": "act_a", "actionType": "click", "x": 1, "y": 1, "axisX": 0.5}],
            [{"itemType": "action", "id": "act_img", "actionType": "clickImage", "imagePath": "images/none.png"}],
        ]
        for items in blockers:
            with self.subTest(items=items), tempfile.TemporaryDirectory() as tmp:
                bundle = self._bundle(tmp, 1234567890123, items)
                proc = run_tool("validate", str(bundle))
                self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_app_export_node_action_without_dump_is_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            shutil.copytree(EXAMPLES / "click-node", bundle)
            shutil.rmtree(bundle / ".capture")
            self.assertNotEqual(run_tool("validate", str(bundle)).returncode, 0)
            data = json.loads((bundle / "script.json").read_text(encoding="utf-8"))
            data["taskId"] = 1234567890123
            (bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            proc = run_tool("validate", str(bundle))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_app_export_pack_succeeds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = self._bundle(tmp, 1234567890123, self.LOOSE_ITEMS)
            out = Path(tmp) / "roundtrip.zip"
            proc = run_tool("pack", str(bundle), "-o", str(out))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertTrue(out.is_file())


class ValidateExtActionsTest(unittest.TestCase):
    """本次开放的动作：样例通过，常见错误被拦下。"""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.bundle = Path(self.tmp.name) / "bundle"
        shutil.copytree(EXAMPLES / "ext-actions", self.bundle)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _items(self) -> tuple[dict, dict]:
        data = json.loads((self.bundle / "script.json").read_text(encoding="utf-8"))
        return data, {item["id"]: item for item in data["items"]}

    def _fail_with(self, data: dict, needle: str) -> None:
        (self.bundle / "script.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        proc = run_tool("validate", str(self.bundle))
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        self.assertIn(needle, proc.stdout)

    def test_bad_expr(self) -> None:
        data, by_id = self._items()
        by_id["act_monitor_on"]["monitors"][0]["expr"] = "1&(4"
        self._fail_with(data, "expr")

    def test_expr_without_match_expr(self) -> None:
        data, by_id = self._items()
        by_id["act_monitor_on"]["monitors"][0]["match"] = "all"
        self._fail_with(data, "expr only allowed")

    def test_dangling_nested_goto(self) -> None:
        data, by_id = self._items()
        by_id["act_jump"]["items"][0]["then"] = {"type": "goto", "target": "act_missing"}
        self._fail_with(data, "dangling")

    def test_multi_jump_requires_then(self) -> None:
        data, by_id = self._items()
        del by_id["act_jump"]["items"][0]["then"]
        self._fail_with(data, "then required")

    def test_slide_start_cannot_move(self) -> None:
        data, by_id = self._items()
        by_id["act_slide"]["start"] = {"type": "move", "dx": 0, "dy": 10}
        self._fail_with(data, "start.type")

    def test_countdown_needs_time_var(self) -> None:
        data, by_id = self._items()
        by_id["act_countdown"]["varId"] = "var_name"
        self._fail_with(data, "must be time variable")

    def test_excel_append_has_no_row(self) -> None:
        data, by_id = self._items()
        by_id["act_write"]["row"] = 3
        self._fail_with(data, "rowMode=append")

    def test_ai_images_must_be_picture(self) -> None:
        data, by_id = self._items()
        by_id["act_ai"]["images"] = ["var_name"]
        self._fail_with(data, "must be picture variable")

    def test_stop_monitor_only_inside_monitor(self) -> None:
        data, by_id = self._items()
        by_id["act_countdown"]["then"] = {"type": "stopMonitor"}
        self._fail_with(data, "then.type")

    def test_http_string_body_rejects_params(self) -> None:
        data, by_id = self._items()
        by_id["act_http"]["params"] = {"x": 1}
        self._fail_with(data, "string body cannot be combined with params")

    def test_http_form_body_must_be_object(self) -> None:
        data, by_id = self._items()
        by_id["act_http"]["contentType"] = "form"
        self._fail_with(data, "form body must be object")

    def test_http_string_body_must_be_json_object(self) -> None:
        data, by_id = self._items()
        by_id["act_http"]["body"] = "[1,2]"
        self._fail_with(data, "body string must be a JSON object")

    def test_pack_fills_ext_defaults(self) -> None:
        tool = load_tool()
        data, _ = self._items()
        filled = tool.fill_app_defaults(data)
        by_id = {item["id"]: item for item in filled["items"]}
        self.assertEqual(by_id["act_merge"]["startHoldMs"], 80)
        self.assertEqual(by_id["act_notify"]["timeoutSec"], 180)
        self.assertEqual(by_id["act_beep"]["waitFinish"], True)
        self.assertEqual(by_id["act_monitor_on"]["sync"], False)


if __name__ == "__main__":
    unittest.main()
