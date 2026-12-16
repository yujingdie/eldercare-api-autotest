# ./testcases/test_runner.py
"""数据驱动 runner：Excel 一行 = 一条用例。
本文件只保留"编排"（六步流程一眼可读），细节全部下沉到 utils：
allure 元信息 -> utils/allure_utils；请求组装/断言/提取 -> utils/case_utils。"""
import allure
import pytest
import requests

from utils.allure_utils import attach_case_meta
from utils.case_utils import (assert_db, assert_response, extract_vars,
                              prepare_request)
from utils.excel_utils import read_excel

# 模块导入时读表一次；parametrize 在收集期就需要数据
DATA = read_excel()


class TestRunner:
    """普通类（不继承 unittest.TestCase）：pytest 参数化只对普通类/函数生效。"""

    @pytest.mark.parametrize("case", DATA, ids=[c["id"] for c in DATA])
    def test_case(self, case, cfg, pool, db, logger):
        # 核心步骤0：挂报告元信息（模块/场景/标题/优先级）
        attach_case_meta(case)

        # 核心步骤1+2：解析请求六列 + ${var} 渲染，组装成 requests 的 kwargs
        request_data = prepare_request(case, pool, cfg["base_url"])
        logger.info("[%s] %s %s | params=%s | json=%s", case["id"],
                    request_data["method"].upper(), request_data["url"],
                    request_data.get("params"), request_data.get("json"))

        # 核心步骤3：发起请求
        resp = requests.request(**request_data)
        logger.info("[%s] -> %s | %s", case["id"], resp.status_code, resp.text[:300])
        allure.attach(resp.text, name="response", attachment_type=allure.attachment_type.TEXT)

        # 核心步骤4：断言 L1-L3（状态码必断；check 空=只断状态码，兼容 401 空 body）
        assert_response(resp, case)

        # 核心步骤5：提取（order_id/bind_id 等入池，供下游行渲染）
        if case["extract"]:
            extract_vars(resp.json(), case["extract"], pool)

        # 核心步骤6：DB 断言 L4（sql 里也可用 ${var}）
        assert_db(db, case, pool)
