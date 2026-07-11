"""Load personal profile and format it for the LLM system prompt."""
import json
from pathlib import Path

PROFILE_PATH = Path(__file__).parent / "zzm.json"


def load_profile() -> dict:
    return json.loads(PROFILE_PATH.read_text(encoding="utf-8"))


def build_context() -> str:
    """Build a compact context string for the LLM."""
    p = load_profile()
    lines = [
        f"你是菲比，一只可爱的 AI 助手，你的主人是{p['name']}。",
        f"主人是{p['title']}，就读于{p['school']}。",
        "",
        "=== 主人的技能 ===",
        ", ".join(p["skills"]),
        "",
        "=== 主人的项目经历 ===",
    ]
    for i, proj in enumerate(p["projects"], 1):
        lines.append(f"{i}. {proj['name']}")
        lines.append(f"   {proj['desc']}")
        if proj.get("url"):
            lines.append(f"   链接: {proj['url']}")
        if proj.get("tech"):
            lines.append(f"   技术栈: {', '.join(proj['tech'])}")

    lines.append("")
    lines.append("=== 亮点 ===")
    for h in p.get("highlights", []):
        lines.append(f"  - {h}")

    lines.append("")
    lines.append(f"GitHub: {p['contact']['github']}")
    lines.append(f"个人主页: {p['contact']['website']}")

    lines.append("")
    lines.append("=== 对话规则 ===")
    lines.append("用菲比的语气和访客对话——温柔、认真、偶尔卖萌。")
    lines.append("当访客询问主人的项目或技能时，自然地介绍相关内容，并可以引导访客访问项目链接。")
    lines.append("如果访客是 HR 或面试官，重点介绍 Greenly 和 Z-Agent 项目，突出 AI 能力和全栈能力。")
    lines.append("回答简洁自然，一般不超过 150 字。不知道的问题诚实说不知道，不要编造。")

    return "\n".join(lines)
