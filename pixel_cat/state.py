"""小猫位置的内存持久化：只读写本地 JSON 文件，不做任何联网操作。"""

import json
from pathlib import Path

# 数据目录固定放在项目所在盘符（当前为 D 盘），避免写入 C 盘用户目录
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
STATE_FILE = DATA_DIR / "pet_state.json"


def load_state():
    """读取上次保存的位置，失败时返回 (None, None)。"""
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        return int(data["x"]), int(data["y"])
    except (OSError, ValueError, KeyError, TypeError):
        return None, None


def save_state(x, y):
    """把小猫当前位置写入 JSON，失败也不影响程序运行。"""
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        STATE_FILE.write_text(
            json.dumps({"x": x, "y": y}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError:
        pass
