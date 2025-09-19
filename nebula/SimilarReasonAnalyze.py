'''
本文 对两个实体进行 相似度进行原因分析
pip install nebula3-python node2vec numpy pandas scikit-learn ✅
'''

from nebula3.data.ResultSet import ResultSet
from node2vec import Node2Vec
import networkx as nx
from sklearn.metrics.pairwise import cosine_similarity
from difflib import SequenceMatcher
from UtilsConn import session


# ---------- 工具 ----------
# 执行 ngql 语句
def q(stmt: str) -> ResultSet:
    sess = session()
    resp = sess.execute(stmt)
    if not resp.is_succeeded():
        raise RuntimeError(resp.error_msg())

    #释放 当前会话
    sess.release()
    return resp

# 1. 属性相似度 -------------------------------------------------
def attr_sim(v1: str, v2: str) -> float:
    # 拉属性
    stmt = f'''
        FETCH PROP ON * "{v1}" YIELD vertex AS v
    '''
    row = q(stmt).rows()[0]
    # print(row)
    v1_tags_name = [tag.name.decode() for tag in row.values[0].value.tags]
    print(v1_tags_name)
    v1_props = [v.value for tag in row.values[0].value.tags for k,v in tag.props.items()]
    print(v1_props)

    stmt = f'''
        FETCH PROP ON * "{v2}" YIELD vertex AS v
    '''
    row = q(stmt).rows()[0]
    v2_tags_name = [tag.name.decode() for tag in row.values[0].value.tags]
    print(v2_tags_name)
    v2_props = [v.value for tag in row.values[0].value.tags for k, v in tag.props.items()]
    print(v2_props)

    # 计算两个字符串的 "相似比例"，基于 Gestalt Pattern Matching（一种改进的编辑距离算法）
    name_score = SequenceMatcher(None, v1_tags_name, v2_tags_name).ratio()
    # price_score = SequenceMatcher(None, v1_props, v2_props).ratio()

    return name_score, set(v1_tags_name), set(v2_tags_name)

# 2. 关系相似度（Jaccard） ---------------------------------------
def rel_sim(v1: str, v2: str) -> float:
    stmt = f'''
        GO FROM "{v1}" OVER * BIDIRECT YIELD DISTINCT dst(edge) AS n
    '''
    s1 = {r.values[0].get_sVal().decode() for r in q(stmt).rows()}

    stmt = f'''
        GO FROM "{v2}" OVER * BIDIRECT YIELD DISTINCT dst(edge) AS n
    '''
    s2 = {r.values[0].get_sVal().decode() for r in q(stmt).rows()}
    inter = s1 & s2
    union = s1 | s2
    return len(inter) / len(union) if union else 0.0, inter, union

# 3. 图结构相似度（Node2Vec） ----------------------------------
def build_nx() -> nx.Graph:
    # 把全图拖回来（边表）
    stmt = f'MATCH ()-[e]->() RETURN src(e) as s, dst(e) as d'
    resp = q(stmt)
    G = nx.Graph()
    for r in resp.rows():
        s = r.values[0].get_sVal().decode()
        d = r.values[1].get_sVal().decode()
        G.add_edge(s, d)
    return G

def struct_sim(G: nx.Graph, v1: str, v2: str, dim=128) -> float:
    # 训练 Node2Vec
    node2vec = Node2Vec(G, dimensions=dim, walk_length=80, num_walks=80, workers=4)
    model = node2vec.fit(window=20, min_count=4)
    if v1 not in model.wv or v2 not in model.wv:
        return 0.0
    v1_vec = model.wv[v1].reshape(1, -1)
    v2_vec = model.wv[v2].reshape(1, -1)
    return cosine_similarity(v1_vec, v2_vec)[0][0]

# ---------- 主流程 ----------
def SimilarAnalyze_main(vid1, vid2):
    G = build_nx()
    s1, v1_tag ,v2_tag = attr_sim(vid1, vid2)
    s2, inter, union = rel_sim(vid1, vid2)
    s3 = struct_sim(G, vid1, vid2)
    final = 0.3 * s1 + 0.3 * s2 + 0.4 * s3

    print(f"实体 1 的tags : {v1_tag}   实体 2 的tags : {v2_tag}   实体共有的tags : {v1_tag&v2_tag}")
    print(f"属性相似度 : {s1:.3f}")

    print(f"邻居的并集 : {union} 邻居的交集 : {inter}")
    print(f"邻居关系相似度 : {s2:.3f}")
    print(f"结构相似度 : {s3:.3f}")
    print(f"综合相似度 : {final:.3f}")

    # ---------- 解释 ----------
    if final > 0.7:
        why = "属性、关系、图结构三方面都高度接近，可判定为同一类/可合并实体。"
    elif final > 0.4:
        why = "部分维度相似，属于潜在相关实体，可加入候选集待人工确认。"
    else:
        why = "各维度差异较大，视为不同实体。"
    print("判定说明:", why)



if __name__ == '__main__':
    # SimilarAnalyze_main("player100","player102")

    resp = q("MATCH (v)-[e]-(v2) RETURN id(v),type(e),id(v2)")
    for row in resp.rows():
        for v in row.values:
            print(v.value.decode())
        break