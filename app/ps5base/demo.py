"""Partie propre à l'application de démonstration.

Pour une nouvelle app, remplace ce fichier par sa logique : ses réglages
(section « application »), ses actions et son état. Le reste de la base ne
change pas.
"""

from __future__ import annotations

from . import i18n, paths

SAMPLE_URL = f"{paths.RAW_BASE}/app/icons/256/{paths.APP_SLUG}.png"

DEMO_SCHEMA = [
    {
        "key": "demo_message",
        "type": "string",
        "section": "application",
        "title": "demo.setting.message",
        "subtitle": "demo.setting.message.sub",
        "apply": "none",
    },
    {
        "key": "demo_quality",
        "type": "choice",
        "section": "application",
        "title": "demo.setting.quality",
        "subtitle": "demo.setting.quality.sub",
        "choices": [
            ("low", "demo.quality.low"),
            ("medium", "demo.quality.medium"),
            ("high", "demo.quality.high"),
        ],
        "apply": "none",
    },
    {
        "key": "demo_counter",
        "type": "int",
        "section": "application",
        "title": "demo.setting.counter",
        "subtitle": "demo.setting.counter.sub",
        "min": 0,
        "max": 99999,
        "step": 1,
        "apply": "none",
    },
    {
        "key": "demo_autoplay",
        "type": "bool",
        "section": "application",
        "title": "demo.setting.autoplay",
        "subtitle": "demo.setting.autoplay.sub",
        "apply": "none",
    },
]

DEMO_DEFAULTS = {
    "demo_message": "Bonjour PS5 Fedora",
    "demo_quality": "medium",
    "demo_counter": 0,
    "demo_autoplay": False,
}


def register(controller) -> None:
    """Inscrit les actions et l'état de l'app de démonstration."""

    def greet(ctrl, **_kwargs):
        message = str(ctrl.config.get("demo_message") or "")
        text = i18n.T("demo.greet.result", message=message)
        ctrl.log(text, "ok")
        return {"ok": True, "message": text}

    def add(ctrl, **_kwargs):
        value = int(ctrl.config.get("demo_counter") or 0) + 1
        ctrl.set_setting("demo_counter", value)
        return {"ok": True, "message": str(value), "counter": value}

    def reset(ctrl, **_kwargs):
        ctrl.set_setting("demo_counter", 0)
        return {"ok": True, "message": "0"}

    def download(ctrl, **_kwargs):
        item = ctrl.downloads.add(SAMPLE_URL, name=f"{paths.APP_SLUG}-demo.png")
        return {"ok": True, "message": i18n.T("demo.download.added", name=item.name)}

    controller.register_action("demo.greet", "demo.action.greet", greet)
    controller.register_action("demo.add", "demo.action.add", add)
    controller.register_action("demo.reset", "demo.action.reset", reset, danger=True)
    controller.register_action("demo.download", "demo.action.download", download)

    def state() -> dict:
        quality = str(controller.config.get("demo_quality") or "medium")
        return {
            "message": str(controller.config.get("demo_message") or ""),
            "quality": i18n.T(f"demo.quality.{quality}"),
            "counter": controller.config.get("demo_counter"),
            "autoplay": bool(controller.config.get("demo_autoplay")),
        }

    controller.register_state(state)
