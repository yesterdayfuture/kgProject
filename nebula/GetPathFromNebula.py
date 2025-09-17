
from GetDataFromNebula import *
import pandas as pd
# from typing import List
from UtilsConn import *

# 显示所有列（默认最多显示20列）
pd.set_option('display.max_columns', None)

# ---------- 2. 查询参数 ----------
start_vid = 'player147'                # 起点
end_vid   = 'player136'                # 终点
required_edge_types = {'friend', 'work'}   # 只保留含这些关系的路径

# ---------- 3. 拉取所有路径 ----------
# 3.1 ALL PATH（含中间实体）
def getAllPath(start_vid:str, end_vid:str, reverse:bool = False):
    s = session()
    if reverse:
        all_path_stmt = f'''
                FIND ALL PATH FROM "{start_vid}" TO "{end_vid}" OVER * REVERSELY UPTO 6 STEPS YIELD path AS p;
                '''
    else:
        all_path_stmt = f'''
        FIND ALL PATH FROM "{start_vid}" TO "{end_vid}" OVER * UPTO 6 STEPS YIELD path AS p;
        '''
    all_result = s.execute(all_path_stmt)
    return all_result

# 本函数 暂不可用
# 指定 过滤出 路径中边的类型包含 condition 的某个或多个 的路径
def getAllPathCondition(start_vid:str, end_vid:str, condition: List[str], reverse:bool = False):
    s = session()
    if reverse:
        all_path_stmt = f'''
                FIND ALL PATH FROM "{start_vid}" TO "{end_vid}" OVER * REVERSELY WHERE ANY(t IN TAGS(v) WHERE t IN {condition}) YIELD path AS p;
                '''
    else:
        all_path_stmt = f'''
        FIND ALL PATH FROM "{start_vid}" TO "{end_vid}" OVER * WHERE ANY(t IN TAGS(v) WHERE t IN {condition}) YIELD path AS p;
        '''
    all_result = s.execute(all_path_stmt)
    return all_result

# 3.2 最短路径（Nebula 自动算）
def getShortPath(start_vid:str, end_vid:str, reverse:bool = False):
    s = session()
    if reverse:
        short_stmt = f'''
                FIND SHORTEST PATH FROM "{start_vid}" TO "{end_vid}" OVER * REVERSELY YIELD path AS p;
                '''
    else:
        short_stmt = f'''
        FIND SHORTEST PATH FROM "{start_vid}" TO "{end_vid}" OVER * YIELD path AS p;
        '''
    short_result = s.execute(short_stmt)

    return short_result

# 本函数 暂不可用
# 指定 过滤出 路径中边的类型包含 condition 的某个或多个 的路径
def getShortPathCondition(start_vid:str, end_vid:str, condition: List[str], reverse:bool = False):
    s = session()
    if reverse:
        short_stmt = f'''
                FIND SHORTEST PATH FROM "{start_vid}" TO "{end_vid}" OVER * REVERSELY WHERE ANY(t IN TAGS(v) WHERE t IN {condition}) YIELD path AS p;
                '''
    else:
        short_stmt = f'''
        FIND SHORTEST PATH FROM "{start_vid}" TO "{end_vid}" OVER * WHERE ANY(t IN TAGS(v) WHERE t IN {condition}) YIELD path AS p;
        '''
    short_result = s.execute(short_stmt)

    return short_result


# ---------- 4. 把 Nebula 结果解析成 Python ----------
def parse_path_records(result_set):
    """
    Nebula 返回的 path 格式：
    <("A")-[:friend@0{}]->("C")-[:work@0{}]->("B")>
    解析成 [vid_list], [edge_type_list]
    """
    if result_set.is_empty():
        return []
    rows = []
    for row in result_set.rows():
        p = row.values[0].get_pVal()      # 获取 Path 对象
        # print(p)
        # vids = [v.vid.decode() for v in p.nodes]   # 点 ID
        # edges = [e.name.decode() for e in p.edges] # 边类型
        vids = []
        edges = []

        # 解析 Vertex 对象中的 vid 的值
        def getVertexValue(obj):
            return obj.vid.value.decode('utf-8')

        # 解析 Step 对象中的 边的类型 的值
        def getStepEdgeValue(obj):
            return obj.name.decode('utf-8')

        # 添加 开始节点（实体）
        vids.append(getVertexValue(p.src))

        # 遍历 当前路径中的 每一个边和节点（开始节点除外）
        for step in p.steps:
            vids.append(getVertexValue(step.dst))
            edges.append(getStepEdgeValue(step))

        rows.append((vids, edges))
        # print(vids, edges)
        # break
    return rows


# ---------- 6. 将 解析好的路径数据 构造 DataFrame ----------
def to_df(paths):
    records = []
    for vids, edges in paths:
        records.append({
            'start_id': vids[0],
            'end_id'  : vids[-1],
            'middle_ids': vids[1:-1],
            'path_length': len(vids)-1,
            'relations': edges,
            'full_path': ''.join([vids[0]] + [f'-{e}->{v}' for v,e in zip(vids[1:], edges)]),
        })
    return pd.DataFrame(records, columns=['start_id','end_id','middle_ids',
                                         'path_length','relations','full_path'])



if __name__ == '__main__':

    all_result = getAllPath(start_vid=start_vid, end_vid=end_vid, reverse=True)
    all_paths = parse_path_records(all_result)  # List[ (vid_list, edge_list) ]

    short_result = getShortPath(start_vid=start_vid, end_vid=end_vid, reverse=True)
    short_paths = parse_path_records(short_result)


    df_all = to_df(all_paths)        # 所有满足条件的路径
    df_short = to_df(short_paths)   # 最短路径（未过滤，可再 filter）


    # ---------- 7. 收工 ----------
    print('---- 所有满足关系条件的路径 ----')
    print( df_all.head())
    print('---- 最短路径（已过滤） ----')
    print(df_short)










