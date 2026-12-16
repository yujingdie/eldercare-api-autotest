# ./utils/db_utils.py
"""MySQL 辅助：L4 数据库断言 + 基线重置脚本执行（pymysql）。"""
import os

import pymysql

from utils.config_utils import PROJECT_ROOT


class DbHelper:
    def __init__(self, db_cfg):
        self.cfg = db_cfg
        self.conn = None

    def connect(self):
        self.conn = pymysql.connect(
            host=self.cfg["host"],
            port=self.cfg["port"],
            user=self.cfg["user"],
            password=self.cfg["password"],
            database=self.cfg["database"],
            charset=self.cfg.get("charset", "utf8mb4"),
            autocommit=True,          # 重置脚本/查询无需手动 commit
        )
        return self

    def query_one(self, sql):
        """执行查询，返回第一行 tuple；无结果返回 None。"""
        with self.conn.cursor() as cur:
            cur.execute(sql)
            return cur.fetchone()

    def run_script(self, path):
        """执行 .sql 脚本：去注释行后按 ';' 切分逐条执行（脚本内无存储过程，可安全切分）。
        相对路径以项目根为基准——保证仓库 clone 到任何机器都能跑（自包含）。"""
        if not os.path.isabs(path):
            path = os.path.join(PROJECT_ROOT, path)
        with open(path, encoding="utf-8") as f:
            lines = [ln for ln in f.read().splitlines() if not ln.strip().startswith("--")]
        statements = [s.strip() for s in "\n".join(lines).split(";") if s.strip()]
        with self.conn.cursor() as cur:
            for stmt in statements:
                cur.execute(stmt)
        return len(statements)

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None
