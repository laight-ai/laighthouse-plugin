"""laighthouse-analytics-gpt/skills/가 Claude Code판 스킬과 맞는지 — sync_from_claude.py --check."""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SYNC = os.path.join(ROOT, "laighthouse-analytics-gpt", "sync_from_claude.py")
GPT_SKILLS = os.path.join(ROOT, "laighthouse-analytics-gpt", "skills")


def test_gpt_copies_match_claude_skills():
    r = subprocess.run([sys.executable, SYNC, "--check"], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, ("GPT판 사본이 어긋났다 — python3 laighthouse-analytics-gpt/sync_from_claude.py 를 실행한다\n"
                               + r.stdout + r.stderr)


def test_gpt_note_only_on_external_skills_right_under_title():
    # 외부 요인 스킬에만 ChatGPT/Codex 안내가 한 번, 앞머리 뒤 첫 제목 바로 아래에 들어간다
    for name in sorted(os.listdir(GPT_SKILLS)):
        with open(os.path.join(GPT_SKILLS, name, "SKILL.md"), encoding="utf-8") as f:
            text = f.read().replace("\r\n", "\n")
        count = text.count("ChatGPT/Codex 환경")
        external = name in ("naver-blog", "naver-news", "naver-search", "weather-impact")
        assert count == (1 if external else 0), name
        if external:
            body = text.split("\n---\n", 1)[1].lstrip("\n")
            first = body.split("\n", 1)[0]
            after_title = body.split("\n", 1)[1].lstrip("\n") if first.startswith("# ") else body
            assert after_title.startswith("> 🧩 **ChatGPT/Codex 환경**"), name
            assert "대신 이 방법을 따른다" in after_title, name   # 본문의 재호출·멈춤 절차보다 우선함을 밝힌다


def save_matchers(hooks_json):
    with open(hooks_json, encoding="utf-8") as f:
        hooks = json.load(f)["hooks"]["PostToolUse"]
    return [e["matcher"] for e in hooks if any("save_responses.py" in h["command"] for h in e["hooks"])]


def test_save_hook_stores_what_remaining_skills_read_in_both_editions():
    # 외부 요인 스킬은 저장 훅이 남긴 get_external_context(날씨는 get_ad_performance도) 응답을 prepare.py로 읽는다.
    # 예산안 백테스트 점검은 get_ad_performance · get_media_mix_plan · list_promotions · get_media_mix_reward_curves 응답을 읽는다
    for hooks_json in (os.path.join(ROOT, "plugins", "laighthouse-analytics-prod", "hooks", "hooks.json"),
                       os.path.join(ROOT, "laighthouse-analytics-gpt", "hooks", "hooks.json")):
        matchers = save_matchers(hooks_json)
        for tool in ("mcp__laighthouse__get_external_context", "mcp__laighthouse__get_ad_performance",
                     "mcp__laighthouse__get_media_mix_plan", "mcp__laighthouse__list_promotions",
                     "mcp__laighthouse__get_media_mix_reward_curves"):
            assert any(re.search(m, tool) for m in matchers), (hooks_json, tool)


def test_gpt_plugin_icons_exist():
    # 경로가 틀리면 오류 없이 ChatGPT 기본 아이콘이 보인다
    gpt = os.path.join(ROOT, "laighthouse-analytics-gpt")
    with open(os.path.join(gpt, ".codex-plugin", "plugin.json"), encoding="utf-8") as f:
        interface = json.load(f)["interface"]
    for key in ("logo", "composerIcon"):
        assert interface[key].startswith("./"), key
        with open(os.path.join(gpt, interface[key]), "rb") as f:
            assert f.read(8) == b"\x89PNG\r\n\x1a\n", key
