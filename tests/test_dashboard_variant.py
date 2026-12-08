import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch


class Router:
    def __init__(self, **kwargs):
        self.routes = {}

    def _route(self, path, **kwargs):
        def register(func):
            self.routes[func.__name__] = func
            return func
        return register

    get = post = delete = _route


def load_dashboard():
    fastapi = types.ModuleType("fastapi")
    fastapi.APIRouter = Router
    fastapi.HTTPException = type("HTTPException", (Exception,), {})
    fastapi.UploadFile = type("UploadFile", (), {})
    responses = types.ModuleType("fastapi.responses")
    responses.Response = type("Response", (), {})
    dependencies = types.ModuleType("ayon_server.api.dependencies")
    dependencies.CurrentUser = object
    exceptions = types.ModuleType("ayon_server.exceptions")
    exceptions.ForbiddenException = type("ForbiddenException", (Exception,), {})
    exceptions.NotFoundException = type("NotFoundException", (Exception,), {})
    files = types.ModuleType("ayon_server.files")
    files.Storages = types.SimpleNamespace(project=AsyncMock(return_value=object()))
    software = types.ModuleType("dashboard_test.settings.software")
    software.resolve_project_software = AsyncMock(return_value=[])
    modules = {
        "fastapi": fastapi,
        "fastapi.responses": responses,
        "ayon_server": types.ModuleType("ayon_server"),
        "ayon_server.api": types.ModuleType("ayon_server.api"),
        "ayon_server.api.dependencies": dependencies,
        "ayon_server.exceptions": exceptions,
        "ayon_server.files": files,
        "dashboard_test": types.ModuleType("dashboard_test"),
        "dashboard_test.api": types.ModuleType("dashboard_test.api"),
        "dashboard_test.settings": types.ModuleType("dashboard_test.settings"),
        "dashboard_test.settings.software": software,
    }
    spec = importlib.util.spec_from_file_location(
        "dashboard_test.api.dashboard",
        Path(__file__).parents[1] / "server" / "api" / "dashboard.py",
    )
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module


class DashboardVariantTests(unittest.IsolatedAsyncioTestCase):
    async def test_dashboard_uses_active_variant_for_settings_and_software(self):
        module = load_dashboard()
        for preferences, developer, expected in [
            (None, False, "production"),
            ({"stagingMode": False}, False, "production"),
            ({"stagingMode": True}, False, "staging"),
            ({"stagingMode": True}, True, "production"),
        ]:
            with self.subTest(preferences=preferences, developer=developer):
                def settings_for_variant(project_name, variant):
                    selected = ["nuke/15"] if variant == "staging" else ["maya/2025"]
                    return types.SimpleNamespace(
                        dict=lambda: {"project_software": selected, "header": {}}
                    )

                addon = types.SimpleNamespace(
                    get_project_settings=AsyncMock(side_effect=settings_for_variant)
                )
                user = types.SimpleNamespace(
                    data={"frontendPreferences": preferences},
                    attrib=types.SimpleNamespace(developerMode=developer),
                )
                module.resolve_project_software.reset_mock()
                with patch.object(
                    module, "_load_manifest",
                    new=AsyncMock(return_value={"banner_mime": None}),
                ):
                    result = await module.create_router(addon).routes["get_dashboard_data"](
                        project_name="Project", user=user
                    )
                addon.get_project_settings.assert_awaited_once_with(
                    "Project", variant=expected
                )
                selected = ["nuke/15"] if expected == "staging" else ["maya/2025"]
                module.resolve_project_software.assert_awaited_once_with(
                    "Project", selected, variant=expected
                )
                self.assertEqual(result["project_software"], selected)


if __name__ == "__main__":
    unittest.main()
