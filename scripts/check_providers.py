#!/usr/bin/env python3
"""Check DeepSeek and Alibaba Cloud Bailian connectivity.

Uses only the Python standard library. Reads keys from the environment or a
local .env file. Never prints API keys.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


def load_dotenv(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip("\"'")
    return values


def request_json(url: str, api_key: str, model: str) -> tuple[int, float, dict]:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a connectivity check. Reply briefly."},
            {"role": "user", "content": "Reply with exactly: pong"},
        ],
        "stream": False,
        "max_tokens": 32,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "insightbase-provider-check/0.1",
        },
        method="POST",
    )
    started = time.perf_counter()
    with urllib.request.urlopen(req, timeout=40) as response:
        body = json.loads(response.read().decode("utf-8"))
        return response.status, time.perf_counter() - started, body


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    env_path = Path(os.environ.get("ENV_FILE", root / ".env"))
    env = load_dotenv(env_path)
    env.update(os.environ)

    providers = [
        {
            "name": "DeepSeek",
            "key": env.get("DEEPSEEK_API_KEY", ""),
            "base": env.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
            "model": env.get("DEEPSEEK_MODEL", "deepseek-flash"),
        },
        {
            "name": "Alibaba Bailian",
            "key": env.get("DASHSCOPE_API_KEY", ""),
            "base": env.get("DASHSCOPE_BASE_URL", ""),
            "model": env.get("BAILIAN_MODEL", ""),
        },
    ]

    ok = True
    for provider in providers:
        name = provider["name"]
        if not provider["key"] or provider["key"].startswith("replace_with_"):
            print(f"[{name}] SKIP: API key is not set")
            ok = False
            continue
        if not provider["base"] or provider["base"].startswith("https://YOUR_"):
            print(f"[{name}] SKIP: base URL is not set")
            ok = False
            continue
        if not provider["model"] or provider["model"].startswith("replace_with_"):
            print(f"[{name}] SKIP: model is not set")
            ok = False
            continue
        if provider["model"].isdigit():
            print(f"[{name}] SKIP: numeric value {provider['model']} looks like a model code, not a model ID; use a string such as qwen4-max")
            ok = False
            continue
        if "cn-beijing.maas.aliyuncs.com" in provider["base"] and "<" in provider["base"]:
            print(f"[{name}] SKIP: replace <WorkspaceId> in base URL")
            ok = False
            continue

        url = provider["base"].rstrip("/") + "/chat/completions"
        try:
            status, elapsed, body = request_json(url, provider["key"], provider["model"])
            content = ""
            try:
                content = body["choices"][0]["message"]["content"] or ""
            except (KeyError, IndexError, TypeError):
                pass
            print(f"[{name}] OK {status} in {elapsed:.2f}s | model={provider['model']} | reply={content.strip()[:60]!r}")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:300]
            print(f"[{name}] FAIL HTTP {exc.code}: {detail}")
            if exc.code == 404 and "model_not_found" in detail:
                print(f"[{name}] Hint: use the model string ID from the provider's model list (for example qwen4-max), not a numeric model code.")
            ok = False
        except Exception as exc:  # network / JSON / timeout
            print(f"[{name}] FAIL {type(exc).__name__}: {str(exc)[:200]}")
            ok = False

    if not ok:
        print("\nCheck .env, region-specific endpoint/key, model ID, network or quota, then retry.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
