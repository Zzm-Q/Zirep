"""配置管理 —— 加载 settings.json + 暴露常量"""
import json
import sys
from pathlib import Path

# 兼容 PyInstaller 打包（onefile 模式下资源解压到 sys._MEIPASS）
if getattr(sys, '_MEIPASS', False):
    ROOT_DIR = Path(sys._MEIPASS)
else:
    ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT_DIR / "config" / "settings.json"
PROMPTS_DIR = ROOT_DIR / "prompts"

# 加载 JSON 配置
_settings = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))

DEFAULT_BASE_URL = _settings["default_base_url"]
DEFAULT_MODEL = _settings["default_model"]
TEMPERATURE = _settings["temperature"]
TIMEOUT = _settings["timeout"]
MAX_RETRIES = _settings["max_retries"]
OUTPUT_DIR = ROOT_DIR / _settings["output_dir"]
FILE_PREFIX = _settings["file_prefix"]

# 确保输出目录存在
OUTPUT_DIR.mkdir(exist_ok=True)


def load_prompt(name: str) -> str:
    """加载 prompts/<name>.txt，返回完整文本内容"""
    return (PROMPTS_DIR / f"{name}.txt").read_text(encoding="utf-8")
