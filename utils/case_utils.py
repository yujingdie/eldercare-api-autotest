# ./utils/case_utils.py
"""用例数据加工：单元格解析 / ${var} 渲染 / 变量提取 / 响应断言 / DB 断言。"""
import json
from string import Template

from jsonpath_ng import parse as jsonpath_parse


def parse_json_cell(cell):
    """Excel 字符串单元格 -> dict/list；空单元格 -> None。
    用 json.loads 而非教程的 eval()：单元格是严格 JSON，loads 足够且不会执行任意表达式。"""
    if cell is None or str(cell).strip() == "":
        return None
    return json.loads(cell)


def render(value, pool):
    """递归替换 str/dict/list 里的 ${变量名}；变量池没有的保持原样（safe_substitute 不抛错）。"""
    if isinstance(value, str):
        return Template(value).safe_substitute(pool)
    if isinstance(value, dict):
        return {k: render(v, pool) for k, v in value.items()}
    if isinstance(value, list):
        return [render(v, pool) for v in value]
    return value


def jsonpath_first(body, expr):
    """jsonpath 取第一个命中值；取不到直接判失败（表达式写错要暴露，不能静默）。"""
    matches = jsonpath_parse(expr).find(body)
    if not matches:
        raise AssertionError("jsonpath 未命中: %s | body=%s" % (expr, str(body)[:200]))
    return matches[0].value


def extract_vars(body, extract_cell, pool):
    """提取列格式 {"变量名": "jsonpath"}，如 {"order_id": "$.data"}，结果写入变量池供后续行渲染。"""
    spec = parse_json_cell(extract_cell)
    if not spec:
        return
    for key, expr in spec.items():
        pool[key] = jsonpath_first(body, expr)


def prepare_request(case, pool, base_url):
    """把用例行的请求六列组装成可直接 ** 给 requests.request 的 kwargs：
    parse(字符串->dict) -> render(${var}替换) -> 拼 url -> 剔空值键。"""
    headers = render(parse_json_cell(case["headers"]), pool)
    params = render(parse_json_cell(case["params"]), pool)
    body = render(parse_json_cell(case["json"]), pool)
    files = render(parse_json_cell(case["files"]), pool)
    path = render(case["path"], pool)
    request_data = {"method": case["method"], "url": base_url + path,
                    "headers": headers, "params": params, "json": body, "files": files}
    return {k: v for k, v in request_data.items() if v not in (None, "", {}, [])}


def assert_response(resp, case):
    """L1 状态码永远断言；check/expected 为空（如 401 空 body）则只断状态码；
    否则逐对 jsonpath 取值做 L2/L3 等值断言。"""
    assert resp.status_code == case["status_expected"], \
        "状态码 %s != 预期 %s | body=%s" % (resp.status_code, case["status_expected"], resp.text[:300])
    checks = parse_json_cell(case["check"])
    expected = parse_json_cell(case["expected"])
    if not checks:
        return
    body = resp.json()   # 有 check 就必须可解析；解析失败本身就是缺陷信号
    if not isinstance(checks, list):
        checks, expected = [checks], [expected]
    assert len(checks) == len(expected), "check 与 expected 数量不一致: %s vs %s" % (checks, expected)
    for expr, exp in zip(checks, expected):
        actual = jsonpath_first(body, expr)
        assert actual == exp, "%s: 实际 %r != 预期 %r" % (expr, actual, exp)


def assert_db(db, case, pool):
    """L4 数据库断言：sql_check 渲染 ${var} 后查询，第一行与 sql_expected 列表逐位比较。"""
    sql = case.get("sql_check")
    exp = parse_json_cell(case.get("sql_expected"))
    if not sql or exp is None:
        return
    sql = render(sql, pool)
    row = db.query_one(sql)
    actual = list(row) if row else []
    if not isinstance(exp, list):
        exp = [exp]
    assert actual == exp, "DB 断言失败: %s -> 实际 %s != 预期 %s" % (sql, actual, exp)
