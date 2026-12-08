import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch


addons = types.ModuleType("ayon_server.addons")
addons.AddonLibrary = type("AddonLibrary", (), {})
with patch.dict(sys.modules, {"ayon_server": types.ModuleType("ayon_server"),
                             "ayon_server.addons": addons}):
    spec = importlib.util.spec_from_file_location(
        "dashboard_software", Path(__file__).parents[1] / "server" / "settings" / "software.py"
    )
    software = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(software)


class SoftwareTests(unittest.IsolatedAsyncioTestCase):
    async def test_enum_uses_project_and_settings_variant(self):
        app = types.SimpleNamespace(
            get_applications_settings_enum=AsyncMock(
                return_value=[{"value": "maya/2025", "label": "Maya 2025"}]
            )
        )
        with patch.object(software, "_applications_addon", return_value=app):
            choices = await software.applications_enum("Project", settings_variant="staging")
        self.assertEqual(choices[0]["value"], "maya/2025")
        app.get_applications_settings_enum.assert_awaited_once_with(
            project_name="Project", settings_variant="staging"
        )

    async def test_resolve_labels_icons_and_missing_selection(self):
        app = types.SimpleNamespace(
            get_applications_settings_enum=AsyncMock(return_value=[
                {"value": "maya/2025", "label": "Maya 2025"},
                {"value": "custom/v1", "label": "Custom 1"},
            ]),
            get_application_items=AsyncMock(return_value=[
                types.SimpleNamespace(
                    full_name="maya/2025",
                    host_name="maya",
                    icon={"type": "url", "url": "/api/addons/applications/1/icons/maya.png"},
                ),
                types.SimpleNamespace(
                    full_name="custom/v1",
                    host_name="",
                    icon={"type": "url", "url": "https://example.com/icon.png"},
                ),
            ]),
        )
        with patch.object(software, "_applications_addon", return_value=app):
            result = await software.resolve_project_software(
                "Project", ["maya/2025", "custom/v1", "removed/1", ""], "staging"
            )
        self.assertEqual(result, [
            {"name": "maya/2025", "label": "Maya 2025",
             "icon_url": "/api/addons/applications/1/icons/maya.png", "host_name": "maya"},
            {"name": "custom/v1", "label": "Custom 1", "icon_url": None, "host_name": None},
            {"name": "removed/1", "label": "removed/1", "icon_url": None, "host_name": None},
        ])
        app.get_applications_settings_enum.assert_awaited_once_with(
            project_name="Project", settings_variant="staging"
        )
        app.get_application_items.assert_awaited_once_with("Project", "staging")

    async def test_no_selection_does_not_require_applications_addon(self):
        with patch.object(software, "_applications_addon") as addon:
            self.assertEqual(await software.resolve_project_software("Project", [], "production"), [])
            addon.assert_not_called()

    async def test_missing_addon_preserves_selection(self):
        with patch.object(software, "_applications_addon", return_value=None):
            result = await software.resolve_project_software("Project", ["maya/2025"], "production")
        self.assertEqual(result, [
            {"name": "maya/2025", "label": "maya/2025", "icon_url": None, "host_name": None}
        ])


if __name__ == "__main__":
    unittest.main()
