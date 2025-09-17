'''
从文件中获取 自定义规则，执行规则
pip install openpyxl
pip install openpyxl

'''
import os
import sys
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
current_dir = os.path.dirname(__file__)

import pandas as pd
import numpy as np
import json

def get_rule_from_excel(excel_file=None):

    #指定 各列 的数据类型
    cols = ['规则ID', '隐含关系名称', '开始实体Tag', '结束实体Tag', '中间实体Tag', '边类型', '方向', '属性过滤', '备注']
    dtype_dict = {col: str for col in cols}

    cols2 = ['深度', '阈值', '置信度']
    dtype_dict2 = {col: float for col in cols2}

    dtype_dict.update(dtype_dict2)

    if excel_file is None:
        df = pd.read_excel(os.path.join(current_dir, 'rule.xlsx'), sheet_name=0, dtype=dtype_dict)
    else:
        df = pd.read_excel(excel_file, sheet_name=0, dtype=dtype_dict)

    df['深度'] = df['深度'].astype(int)
    return df


def get_FunctionByRule(config_file=None):
    if config_file is None:
        config_file = os.path.join(current_dir, 'RuleToFunctionDict.config')
    with open(config_file, 'r') as f:
        config = json.load(f)


    ruleToFunctionDict = {}
    for key in config.keys():
        newConfig = {}
        with open(os.path.join(current_dir, config[key]), 'r') as curf:
            # print(''.join(curf.readlines()))
            exec(''.join(curf.readlines()), newConfig)
        for func_key in newConfig.keys():
            ruleToFunctionDict[key] = newConfig[func_key]

    return ruleToFunctionDict






if __name__ == '__main__':
    print(get_rule_from_excel())

    func_dict = get_FunctionByRule()
    print(func_dict)
    for key in func_dict.keys():
        print(func_dict[key]())


