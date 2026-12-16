# 智慧养老服务平台 · 接口自动化测试

> 被测系统：community-elderly-care-system（Spring Boot 3.3 + JDK17 + MySQL 5.7 + Redis）；本仓库为测试工程，不含业务代码。
> 业务代码如下：https://github.com/jerdingbenavente-del/community-elderly-care-system

## 测试内容

- 本批聚焦智慧养老服务平台（管理员 / 护理员 / 家属 三种角色）的**主流程**：登录鉴权、老人档案增删改查、家属-老人绑定、健康记录录入与预警处理、照护服务订单生命周期、开户与改密等核心链路；
- 过程：针对主流程设计 41 条用例（含正向、负向、越权三类），全部由本仓库自动化框架执行；
- 结果：**41 条回归用例全绿、可重复执行**（每轮跑前自动重置数据库基线）。

## 框架怎么工作

Excel 一行 = 一条用例，runner 对每条用例走六步：

1. 读请求六列（method / path / headers / params / json / files）；
2. `${变量}` 渲染（token、上游提取的业务变量）；
3. 发请求；
4. 断言状态码 + 业务字段（check 列留空 = 只断状态码，兼容 401 空响应体）；
5. 提取变量入池（如 order_id），供下游用例渲染；
6. 查数据库核对（L4 断言）。

目录职责：

```
data/       用例表（19 列 schema；run 列开关）
data/sql/   基线重置脚本（cleanup / seed，每轮跑前自动执行）
utils/      工具层（读 Excel / 配置 / 日志 / 数据库 / 断言与渲染 / Allure 元信息）
testcases/  runner（六步编排）
conftest.py 夹具（配置 / 数据库 / 日志 / 三角色预登录变量池 / 每轮基线重置）
run.py      入口（跑全量 + 生成 Allure 报告）
```

## 快速开始

前置：启动被测后端（8080）、MySQL、Redis。

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy config\config.example.yaml config\config.yaml   # 填真实账号密码（该文件已 gitignore）
python run.py
```

报告：`report/report.html` 双击即开；`report/html_report` 为 Allure 报告（需静态服务打开）。

## 运行结果

41 passed，连跑多遍结果一致：

![Allure 总览](docs/images/allure-overview.png)

![用例树与单条详情](docs/images/allure-case-detail.png)

![用例表](docs/images/测试用例.png)

![终端输出](docs/images/terminal-passed.png)

## 设计要点

- 单元格解析用 `json.loads` 不用 `eval`（不执行任意表达式）；
- 三角色 token 由 session 级 fixture 预登录注入变量池，不依赖用例行序；
- autouse 基线重置（cleanup → seed 两个幂等脚本），状态机用例（确认/支付/处理）可重复执行；
- check 列留空只断状态码，兼容 Security 层 401 空响应体形态；
- extract 变量池支撑用例内串联（下单→支付、绑定→解绑）。

