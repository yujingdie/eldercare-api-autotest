# ./utils/excel_utils.py
import os

import openpyxl

# 用例表默认路径：相对本文件自动定位到 项目根/data/自动化用例.xlsx
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CASE_FILE = os.path.join(PROJECT_ROOT, "data", "自动化用例.xlsx")


def read_excel(file_path=DEFAULT_CASE_FILE, sheet_name="cases", only_run=True):
    """读自动化用例表，返回 list[dict]：每行一个字典，key 为表第 2 行的英文 key。

    1. sheet 名是 cases；
    2. 路径默认自动定位，不依赖运行目录；
    3. only_run=True 时只收 run 列 = Y 的行（run=N 是未裁决用例，不进参数化）。
    """
    workbook = openpyxl.load_workbook(file_path)   # 打开 excel 文件
    worksheet = workbook[sheet_name]               # 选择表

    data = []                                      # 空列表，用于组装字典
    keys = [cell.value for cell in worksheet[2]]   # 拿 key 行（第 2 行），生成 key 列表
    for row in worksheet.iter_rows(min_row=3, values_only=True):   # 从第 3 行开始拿，只返回值
        dict_data = dict(zip(keys, row))           # zip 把 key 列表和 value 行打包成字典
        if only_run and dict_data.get("run") != "Y":
            continue
        data.append(dict_data)

    workbook.close()                               # 关闭 excel 文件
    return data


if __name__ == "__main__":
    cases = read_excel()
    print("case count:", len(cases))
    print(cases[0])
