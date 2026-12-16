# ./conftest.py
"""全局夹具（fixture）：配置 / 日志 / 数据库 / 变量池 / 数据基线重置。
对照教程：token 不再靠 Excel 首行登录+提取（行序依赖、一行崩全线崩），
改为 session 级 fixture 预登录注入变量池。"""
import pytest
import requests

from utils.config_utils import load_config
from utils.db_utils import DbHelper
from utils.log_utils import get_logger

# 账号 key -> 变量池前缀（与用例表 ${xxx_token} 命名对齐：care01 的用例写 ${care_token}）
ROLE_VAR = {"admin": "admin", "care01": "care", "care02": "care2",
            "family01": "family", "hlyb": "hlyb"}


@pytest.fixture(scope="session")
def cfg():
    """配置只读一次，全会话共享。"""
    return load_config()


@pytest.fixture(scope="session")
def logger():
    return get_logger()


@pytest.fixture(scope="session")
def db(cfg):
    """数据库连接全会话复用；会话结束关闭。"""
    helper = DbHelper(cfg["db"]).connect()
    yield helper
    helper.close()


@pytest.fixture(scope="session", autouse=True)
def data_baseline(db, cfg, logger):
    """每轮全量跑前重置基线：cleanup -> seed（幂等，只动 9001+ 段与测试账号）。
    解决状态机用例不可重复问题（如订单确认一次后不能再确认）。"""
    n1 = db.run_script(cfg["reset"]["cleanup_sql"])
    n2 = db.run_script(cfg["reset"]["seed_sql"])
    logger.info("数据基线重置完成: cleanup %d 条语句, seed %d 条语句", n1, n2)


@pytest.fixture(scope="session")
def pool(cfg, logger):
    """变量池：预置各角色密码 + 预登录 token。
    密码/账号来自 config.yaml（不进用例表，避免真实密码进仓库）。"""
    p = {}
    for role, acc in cfg["accounts"].items():
        prefix = ROLE_VAR[role]
        p["%s_password" % prefix] = acc["password"]
    for role in ("admin", "care01", "care02", "family01", "hlyb"):
        acc = cfg["accounts"].get(role) or {}
        if not acc.get("password"):
            logger.warning("账号 %s 密码未配置，跳过预登录（用到 ${%s_token} 的用例会失败）",
                           role, ROLE_VAR[role])
            continue
        r = requests.post(cfg["base_url"] + "/auth/login",
                          json={"username": acc["username"], "password": acc["password"]})
        assert r.status_code == 200, "预登录失败 %s: %s %s" % (role, r.status_code, r.text[:200])
        p["%s_token" % ROLE_VAR[role]] = r.json()["data"]["token"]
        logger.info("预登录成功: %s", role)
    return p
