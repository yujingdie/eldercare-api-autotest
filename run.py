# ./run.py
"""运行入口：全量跑 -> Allure 原始数据 -> HTML 报告（保留 history 出趋势图）。"""
import os
import shutil
import subprocess
import sys

import pytest

from utils.config_utils import PROJECT_ROOT, load_config

RESULTS = os.path.join(PROJECT_ROOT, "report", "allure-results")
HTML = os.path.join(PROJECT_ROOT, "report", "html_report")


def generate_html():
    """allure-pytest 只写原始数据；HTML 由 Allure CLI(Java) generate 出来，两层分工。"""
    cfg = load_config()
    allure_bin = cfg.get("allure_bin")
    if not allure_bin or not os.path.exists(allure_bin):
        print("未配置 allure_bin 或路径不存在，跳过 HTML 生成（原始数据在 report/allure-results）")
        return False
    # 趋势图连续性：把上一轮 html_report/history 拷回 results，generate 会合并进新报告
    hist_src = os.path.join(HTML, "history")
    if os.path.isdir(hist_src):
        shutil.copytree(hist_src, os.path.join(RESULTS, "history"), dirs_exist_ok=True)
    subprocess.run([allure_bin, "generate", RESULTS, "-o", HTML, "--clean"], check=True)
    print("HTML 报告已生成: report/html_report/index.html")
    return True


if __name__ == "__main__":
    code = pytest.main(["--alluredir=report/allure-results", "--clean-alluredir"])
    generate_html()
    print("\n查看: python -m http.server 8899 -d report/html_report 后开 http://127.0.0.1:8899")
    sys.exit(code)
