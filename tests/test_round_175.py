"""Round 175 (1.1.12b10): Ollama's cloud models are paid per token (ollama.com/pricing, checked 06.12.2026: the
cheapest plan is "Pay as you go", no free allowance, no spending cap). The user's choice: «Не додавати». Lanterna
never spends money, so a cloud model that shows up in the user's own Ollama is never taken for a local one."""
from pathlib import Path

import httpx
import pytest

from lanterna import discovery, local

ROOT = Path(__file__).parents[1]
TAGS = {"models": [
    {"name": "qwen3:8b", "size": 5_200_000_000},
    {"name": "gpt-oss:120b-cloud", "size": 384, "remote_model": "gpt-oss:120b", "remote_host": "https://ollama.com:443"},
    {"name": "kimi-k3:cloud", "size": 300},
    {"name": "deepseek-v4-pro:latest", "size": 400, "remote_host": "https://ollama.com:443"},
]}


@pytest.fixture
def ollama(monkeypatch):
    def handle(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/api/tags":
            return httpx.Response(200, json=TAGS)
        if r.url.path == "/api/show":
            return httpx.Response(200, json={"capabilities": ["completion", "tools"]})
        return httpx.Response(404)
    real = httpx.Client
    monkeypatch.setattr(local, "_client", lambda timeout=5.0: real(base_url=local.OLLAMA_URL,
                                                                     transport=httpx.MockTransport(handle)))


@pytest.mark.parametrize("name,item,cloud", [
    ("gpt-oss:120b-cloud", None, True), ("kimi-k3:cloud", None, True), ("Qwen3-Coder:480B-Cloud", None, True),
    ("x:latest", {"remote_host": "https://ollama.com:443"}, True), ("x:latest", {"remote_model": "x"}, True),
    ("qwen3:8b", None, False), ("hf.co/user/cloudy-model:Q4_K_M", None, False), ("cloud-llama:7b", None, False),
])
def test_what_is_a_cloud_model(name, item, cloud):
    assert local.is_cloud(name, item) is cloud


def test_cloud_models_are_not_local_ones(ollama):
    assert [m.name for m in local.installed()] == ["qwen3:8b"]
    assert [c.model for c in discovery.local_models({"chat": "gpt-oss:120b-cloud"})] == ["qwen3:8b"]


def test_lanterna_never_downloads_a_cloud_model(tmp_path, monkeypatch):
    from test_round_172 import _api
    a = _api(tmp_path, monkeypatch)
    started = []
    monkeypatch.setattr(local, "version", lambda: "0.40")
    monkeypatch.setattr(a._downloads, "start", started.append)
    assert a.pull_model("gpt-oss:120b-cloud") == {"ok": False, "error": "name"} and started == []
    assert a.pull_model("qwen3:8b")["ok"] and started == ["qwen3:8b"]


def test_the_readme_says_why():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "**Not Ollama's cloud models.**" in readme and "Lanterna never spends money" in readme
