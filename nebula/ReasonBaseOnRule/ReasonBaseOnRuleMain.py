
'''
根据 开始实体 和 结束实体，按照自定义规则，推理隐含存在的关系
'''

import os
import sys
import time
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# print(sys.path)

import pandas as pd
import numpy as np
import json
from ReasonBaseOnRule.GetRuleFromConfig import get_FunctionByRule,get_rule_from_excel
from UtilsConn import session
from nebula3.data.DataObject import ValueWrapper



# def get_NgqlBaseRuleC(row, head_id, tail_id):
#     """
#         对应 Excel 里  c 规则, 表示开始实体 和 结束实体同时与第三个实体存在相同关系，则满足当前规则
#     """
#
#     edges_tpye = row['边类型'].split(',')
#
#     ngql1 = f"""MATCH p=(a:{row['开始实体Tag']})"""
#
#     middle_vertex = f"""(m:{row['中间实体Tag']})"""
#
#     ngqlCondation = f"""(b:{row['结束实体Tag']})
#             WHERE id(a) == "{head_id}" AND id(b) == "{tail_id}" """
#
#     if len(edges_tpye) == 1:
#         ngql2 = f"""-[:{row['边类型']}*{row['深度']}]-"""
#     else:
#         ngql2 = f"""-[*{row['深度']}]-"""
#         ngqlCondation += ' AND ' + f"ALL(t in relationships(p) WHERE t in {edges_tpye}) "
#
#
#
#     if pd.notna(row['属性过滤']):
#         ngqlCondation += ' AND ' + "ALL(n IN nodes(p)[1..-1] WHERE n." + row['属性过滤'] + ') '
#
#     ngqlReturn = f"""RETURN true AS inferred, count(*) AS total, {row['置信度']} AS score"""
#
#     if row['方向'] == 'forward' or pd.isna(row['方向']) or row['方向'] == '':
#         ngql = ngql1 + ngql2 + '>' + middle_vertex + '<' + ngql2 + ngqlCondation + ngqlReturn
#     elif row['方向'] == 'reverse':
#         ngql = ngql1 + ngql2 + '<' + middle_vertex + '>' + ngql2 + ngqlCondation + ngqlReturn
#     else:
#         ngql = ngql1 + ngql2 + middle_vertex + ngql2 + ngqlCondation + ngqlReturn
#     return ngql

# --------- 单条规则执行 ---------
def run_rule(rule, ruleFunc, head_id: str, tail_id: str):
    '''
    判断 是否命中当前规则
    :param rule: 当前规则信息
    :param ruleFunc: 当前规则对应的函数
    :param head_id: 开始实体id
    :param tail_id: 结束实体id
    :return:
    '''
    s = session()

    if not ruleFunc:
        return False, {}
    nql = ruleFunc(rule, head_id, tail_id).strip()

    print(nql)
    resp = s.execute(nql)
    # print(type(resp.row_values(0)))

    if resp.is_succeeded() and resp.row_size() > 0:
        return True, resp.row_values(0)
    return False, {}

def ReasonBaseOnRule_main(startId, endId, rule_file = None, config_file = None):
    rules = get_rule_from_excel(rule_file)
    rulesToFuncDict = get_FunctionByRule(config_file)

    # print(rules.dtypes)
    print(rules)
    print(rulesToFuncDict)

    # 存放可能存在的隐含关系
    results = []

    for _, rule in rules.iterrows():

        # print(get_NgqlBaseRuleA(rule).strip())
        # break

        ruleFunc = rulesToFuncDict.get(list(rule['规则ID'].lower())[0],None)
        if ruleFunc:
            hit, result = run_rule(rule, ruleFunc, startId, endId)
            if hit:
                results.append({
                    "startId":startId,
                    "endId":endId,
                    "edgeType":rule['隐含关系名称'],
                    'score':result[-1].get_value().value
                })
                print(type(result[-1].get_value().value))
                print(f'满足规则 {rule["隐含关系名称"]}')
            else:
                print(f'不满足规则 {rule["隐含关系名称"]}')
        else:
            print(f'规则 {rule["隐含关系名称"]} 未找到对应实现路由，请联系开发人员进行开发...')
    return results


if __name__ == '__main__':
    results = ReasonBaseOnRule_main("player100","player102")
    print(results)









