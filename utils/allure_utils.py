# ./utils/allure_utils.py
"""Allure 报告元信息：用例表 -> 报告分组/优先级的映射与挂载，runner 一行调用。"""
import allure

# 用例优先级 -> Allure 严重级别（报告里可按级别过滤/排序）
SEVERITY = {"P0": allure.severity_level.CRITICAL,
            "P1": allure.severity_level.NORMAL,
            "P2": allure.severity_level.MINOR}


def attach_case_meta(case):
    """把一条用例的 模块/场景/标题/优先级 写进 Allure 报告。
    必须用 dynamic：数据驱动用例的元信息运行时才知道，装饰器写死不了。"""
    allure.dynamic.feature(case["feature"])
    allure.dynamic.story(case["story"])
    allure.dynamic.title("%s %s" % (case["id"], case["title"]))
    allure.dynamic.severity(SEVERITY.get(case["priority"], allure.severity_level.NORMAL))
