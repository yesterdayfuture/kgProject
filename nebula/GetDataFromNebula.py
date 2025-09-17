import json, math
from typing import List, Tuple, Dict, Any, Set
from UtilsConn import *



# 3. 工具：生成子图文本
def build_text(vid: str) -> str:
    '''
    根据传入的 vid，获取当前实体的属性，以及 1 跳的邻居实体及属性

    :param vid:
    :return:
    '''
    s = session()
    # 3.1 自身属性
    resp = s.execute(f'FETCH PROP ON * "{vid}" YIELD vertex AS v')

    # print(resp.row_values(0)[0])
    node = resp.row_values(0)[0].as_node()
    self_kv = [f"{k}={v}" for k, v in node.properties().items()]
    pieces = [f"目标实体为{vid} ,蕴含属性为 {';'.join(self_kv)}"]
    # 3.2 一跳邻居
    resp = s.execute(
        f"""MATCH (n)-[e]-(m)
            WHERE id(n) == "{vid}"
            RETURN type(e) as rel, id(m) as nb_vid, m as nb_node"""
    )
    for c, row in enumerate(resp.rows(), 1):
        # print(row.values)
        rel, nb_vid, nb_node = row.values[0].value.decode('utf-8'), row.values[1].value.decode('utf-8'), row.values[2].value
        # print(nb_node)
        nb_kv = []
        for i, tag in enumerate(nb_node.tags,1):
            curTagProps = []
            # print(tag)
            for k,v in tag.props.items():
                v_str = str(v.value).replace("b\'","").replace("\'","")
                curTagProps.append(f'{k.decode("utf-8")}={v_str}')
            nb_kv.append(f"第{i}个标签的信息为 {','.join(curTagProps)}")
        pieces.append(f"与第{c}个邻居关系为{rel}，第{c}个邻居详细信息为{nb_node.vid.value.decode('utf-8')}({'|'.join(nb_kv)});")
    return " ;".join(pieces)




# 根据某个 id ，获取与当前id实体直接相连，且tag为指定类型的 相关实体
def getVidsContainSomeTagByVids(vid, tag: List[str]) -> List[str]:
    '''
    根据某个 id ，获取与当前id实体直接相连，且tag为指定类型的 相关实体
    :return:
    '''

    ngsql = f"""MATCH (n)-[e]->(v) WHERE any(t in TAGS(v) WHERE t in {tag}) AND id(n)=="{vid}" RETURN id(v) LIMIT 10"""

    print("获取与当前id实体直接相连，且tag为指定类型的 相关实体 …")
    s = session()
    resp = s.execute(ngsql)
    all_vids = [r.values[0].value.decode('utf-8') for r in resp.rows()]
    return all_vids



# 获取所有 节点
def getAllVids(node_type=None) -> List[str]:
    '''
    获取所有 节点
    :return:
    '''
    if node_type is None:
        ngsql = f"MATCH (n) RETURN id(n)"
    else:
        ngsql = f"MATCH (n:{node_type}) RETURN id(n)"

    print("读取旧空间全图 vid …")
    s = session()
    resp = s.execute(ngsql)
    all_vids = [r.values[0].value.decode('utf-8') for r in resp.rows()]
    return all_vids

# 获取 所以 边的类型
def getAllEdges() -> List[str]:
    '''
    获取 所以 边的类型
    :return:
    '''
    print("读取旧空间全图 Edges …")
    s = session()
    ngsql = f'show Edges;'
    resp = s.execute(ngsql)
    all_edges = [edge.values[0].value.decode('utf-8') for edge in resp.rows()]
    return all_edges


# 获取 所有的 Tag 类型
def getAllTags() -> List[str]:
    '''
    获取 所有的 Tag 类型
    :return:
    '''
    print("读取旧空间全图 Tags …")
    s = session()
    ngsql = f'show Tags;'
    resp = s.execute(ngsql)
    all_tags = [tag.values[0].value.decode('utf-8') for tag in resp.rows()]
    return all_tags


# 获取Nebula Graph中指定节点的所有属性和属性值
def get_vertex_properties(space_name: str, vertex_id: str) -> Dict[str, Any]:
    """
    获取Nebula Graph中指定节点的所有属性和属性值

    参数:
        space_name: 图空间名称
        vertex_id: 顶点ID

    返回:
        包含所有属性名和属性值的字典
    """

    properties_dict = {}
    try:
        # 获取连接
        s = session(space_name)
        # 查询顶点所有Tag
        tag_query = f'FETCH PROP ON * "{vertex_id}" YIELD TAGS(vertex)'
        tag_result: ResultSet = s.execute(tag_query)

        if not tag_result.is_succeeded():
            raise Exception(f"查询Tag失败: {tag_result.error_msg()}")

        # 获取顶点所有Tag
        tags = []
        if tag_result.row_size() > 0:
            tags = tag_result.row_values(0)[0].as_list()


        # 查询每个Tag的属性
        for tag in tags:
            # print(type(tag))
            # print(tag.as_string())
            prop_query = f'FETCH PROP ON {tag.as_string()} "{vertex_id}" YIELD properties(vertex)'
            # print(prop_query)

            prop_result: ResultSet = s.execute(prop_query)
            # print(prop_result)

            if prop_result.is_succeeded() and prop_result.row_size() > 0:
                # 获取属性字典
                props = prop_result.row_values(0)[0].as_map()
                # print(props)
                # 将属性添加到结果字典
                properties_dict.update({tag.as_string():props})

        return properties_dict

    except Exception as e:
        print(f"发生错误: {str(e)}")
        return {}


# 输入 tag 或 edge 的id，获取对应的 属性名 和 属性类型
def get_tagOrEdge_properties(id: str, isTag= True) -> Dict[str, Any]:
    '''
     输入 tag 或 edge 的id，获取对应的 属性名 和 属性类型
    :param id:
    :param isTag:
    :return:
    '''
    s = session()
    # 获取Tag或Edge的schema
    if isTag:
        query = f'DESC TAG {id}'
    else:
        query = f'DESC EDGE {id}'


    result = s.execute(query)
    if not result.is_succeeded():
        raise Exception(f"Query failed: {result.error_msg()}")

    # 解析结果构建字典
    properties_dict = {}

    for row in result.rows():
        # print(row.values[0].value.decode('utf-8'))
        properties_dict[row.values[0].value.decode('utf-8')] = row.values[1].value.decode('utf-8')

    return properties_dict

# ---------- 取一阶邻居 ----------
def get_neighbors(vid: str, edge_type = None) -> Set[str]:
    s = session()
    # GO 语句沿任意方向取一端另一端 VID
    if edge_type is not None:
        stmt = f"""
            GO FROM "{vid}" OVER {edge_type} BIDIRECT
            YIELD DISTINCT dst(edge) AS nbr
        """
    else:
        stmt = f"""
                GO FROM "{vid}" OVER * BIDIRECT
                YIELD DISTINCT dst(edge) AS nbr
            """
    resp = s.execute(stmt)
    if not resp.is_succeeded():
        raise Exception(resp.error_msg())
    return {row.values[0].get_sVal().decode() for row in resp.rows()}


def getSimilar(set1,set2):
    '''
    分析 两个实体相似的原因（从实体的邻居方向分析）
    :param set1: 第一个实体的邻居
    :param set2: 第二个实体的邻居
    :return:
    '''
    # ---------- Jaccard 相似度 ----------
    inter = set1 & set2
    union = set1 | set2
    jaccard = len(inter) / len(union) if union else 0.0

    # ---------- 结果 ----------
    print(f"实体 A 邻居数: {len(set1)}")
    print(f"实体 B 邻居数: {len(set2)}")
    print(f"共同邻居数 : {len(inter)}")
    print(f"Jaccard 相似度: {jaccard:.4f}")
    print("共同邻居示例:", list(inter)[:10])

    # ---------- 解释 ----------
    if jaccard > 0.6:
        why = "二者拥有大量共同邻居，说明在图中处于同一簇/社区，结构角色相近。"
    elif jaccard > 0.2:
        why = "二者有部分共同邻居，可能属于同一主题或领域。"
    else:
        why = "二者邻居集合差异大，图谱中处于不同区域，相似度低。"
    print("原因:", why)

    return {
        "v1_nbor":set1,
        "v2_nbor":set2,
        "inter":inter,
        "score":f"{jaccard:.4f}",
        "reason":why
    }


if __name__ == "__main__":
    all_vids = getAllVids()
    print(all_vids)

    all_edges = getAllEdges()

    print(all_edges)

    all_tags = getAllTags()
    print(all_tags)

    text = build_text(all_vids[0])
    print(text)

    vertex_properties = get_vertex_properties(None, all_vids[0])
    print(vertex_properties)

    print(get_tagOrEdge_properties("follow", False))

    ByVid = getVidsContainSomeTagByVids(all_vids[0], all_tags)
    print(ByVid)

    set1 = get_neighbors("player147")
    set2 = get_neighbors("player136")
    print(f'player147 的 1 跳邻居是 {set1}')
    print(f'player147 的 1 跳邻居是 {set2}')
    getSimilar(set1,set2)





