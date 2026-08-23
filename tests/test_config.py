"""Config loading tests (no network)."""

from pathlib import Path

from svavani.config import assert_channel_allowed, load_config


def test_default_config_loads():
    cfg = load_config(Path("configs/default.yaml"))
    assert cfg["channel"]["id"].startswith("UC")
    assert cfg["ethics"]["own_voice_only"] is True


def test_channel_guard():
    cfg = load_config(Path("configs/default.yaml"))
    assert_channel_allowed(cfg, cfg["channel"]["id"], force=False)
    try:
        assert_channel_allowed(cfg, "UCsomeoneelse", force=False)
        raised = False
    except SystemExit:
        raised = True
    assert raised
