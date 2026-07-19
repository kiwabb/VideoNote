import logging
import os
import sys
from pathlib import Path

# 日志目录：打包(frozen)场景 cwd 可能是只读目录（macOS sidecar），
# 与 static/uploads 一样用 exe 所在目录做基准，避免 import 时 mkdir 直接崩溃
if getattr(sys, "frozen", False):
    LOG_DIR = Path(os.path.dirname(sys.executable)) / "logs"
else:
    LOG_DIR = Path("logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

# 日志格式
formatter = logging.Formatter(
    fmt="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# 控制台输出
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(formatter)

# 文件输出
file_handler = logging.FileHandler(LOG_DIR / "app.log", encoding="utf-8")
file_handler.setFormatter(formatter)

# 获取日志器

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        logger.propagate = False
    return logger
