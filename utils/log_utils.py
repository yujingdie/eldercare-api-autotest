# ./utils/log_utils.py
"""日志：控制台 + log/run_时间戳.log 双输出，请求/响应全过程留痕。"""
import logging
import os
from datetime import datetime

from utils.config_utils import PROJECT_ROOT

LOG_DIR = os.path.join(PROJECT_ROOT, "log")


def get_logger(name="autotest"):
    """同名 logger 只装一次 handler，避免重复打印。"""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s")

    os.makedirs(LOG_DIR, exist_ok=True)
    fname = "run_%s.log" % datetime.now().strftime("%Y%m%d_%H%M%S")
    fh = logging.FileHandler(os.path.join(LOG_DIR, fname), encoding="utf-8")
    fh.setFormatter(fmt)
    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger
