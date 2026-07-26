"""Plugin loader hot-load / unload tests."""

from __future__ import annotations

from pathlib import Path

PLUGIN_DIR = Path(__file__).parent / "fixtures" / "plugins" / "sample_l2_plugin"


def test_hot_load_and_unload(runtime) -> None:
    runtime.plugins._plugin_dirs = [PLUGIN_DIR.parent]
    plugin_id = runtime.plugins.load_plugin(PLUGIN_DIR)
    assert plugin_id == "sample_l2_plugin"
    assert runtime.registry.get_port("L2_PluginSample").id == "L2_PluginSample"
    loaded = runtime.plugins.list_loaded()
    assert any(p["plugin_id"] == plugin_id for p in loaded)

    result = runtime.plugins.unload_plugin(plugin_id)
    assert result["status"] == "UNLOADED"
    try:
        runtime.registry.get_port("L2_PluginSample")
        raise AssertionError("port should be gone")
    except Exception:
        pass
