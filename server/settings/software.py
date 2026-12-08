import logging
from typing import Any

from ayon_server.addons import AddonLibrary

log = logging.getLogger(__name__)


def _applications_addon() -> Any:
    definition = AddonLibrary.getinstance().data.get("applications")
    if definition is None or definition.latest is None:
        log.warning("Project Software requires the Applications addon")
        return None
    return definition.latest


async def applications_enum(
    project_name: str | None = None,
    addon: Any = None,
    settings_variant: str | None = None,
) -> list[dict[str, str]]:
    applications = _applications_addon()
    if applications is None:
        return []
    if not hasattr(applications, "get_applications_settings_enum"):
        log.warning("Applications addon does not support the Project Software dropdown")
        return []
    return await applications.get_applications_settings_enum(
        project_name=project_name, settings_variant=settings_variant
    )


async def resolve_project_software(
    project_name: str, selected: list[str], variant: str
) -> list[dict[str, str | None]]:
    if not selected:
        return []

    applications = _applications_addon()
    labels: dict[str, str] = {}
    icons: dict[str, str] = {}
    hosts: dict[str, str] = {}
    if applications is not None:
        if hasattr(applications, "get_applications_settings_enum"):
            choices = await applications.get_applications_settings_enum(
                project_name=project_name, settings_variant=variant
            )
            labels = {item["value"]: item["label"] for item in choices}
        else:
            log.warning("Applications addon cannot resolve Project Software labels")
        if hasattr(applications, "get_application_items"):
            items = await applications.get_application_items(project_name, variant)
            for item in items:
                if item.host_name:
                    hosts[item.full_name] = item.host_name
                if item.icon and item.icon.get("type") == "url":
                    url = item.icon.get("url", "")
                    if url.startswith("/api/"):
                        icons[item.full_name] = url
        else:
            log.warning("Applications addon cannot resolve Project Software icons")

    return [
        {
            "name": name,
            "label": labels.get(name, name),
            "icon_url": icons.get(name),
            "host_name": hosts.get(name),
        }
        for name in selected
        if name.strip()
    ]
