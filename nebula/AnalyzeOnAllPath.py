'''
本文  根据  文件得到的路径进行分析，生成假设
pip install networkx plotly ✅
pip install python-louvain ✅
pip install pyvis --force-reinstall ✅
pip install --upgrade pyvis pyvis-network ✅
'''
import pandas as pd
import networkx as nx
from pyvis.network import Network  # 交互图
import pyvis
import community
import plotly.express as px
from itertools import combinations
from GetPathFromNebula import getAllPath, parse_path_records, to_df
# print(pyvis.network.check_html("nebula_path_analysis.html"))

# 显示所有列（默认最多显示20列）
pd.set_option('display.max_columns', None)

# 1. 沿用上一章的 df_all（已过滤）
#    需要字段：full_path（链式字符串）、relations、middle_ids
#    先拆成「点表」+「边表」

all_result = getAllPath(start_vid="player147", end_vid="player136", reverse=True)
all_paths = parse_path_records(all_result)  # List[ (vid_list, edge_list) ]
df_all = to_df(all_paths)        # 所有满足条件的路径


nodes_set, edges_list = set(), []
for _, row in df_all.iterrows():
    # 解析链式字符串  player100-[serve]->team204-[serve]->player101
    chain = row['full_path']
    parts = chain.replace('->', '-').split('-')  # [p100, '[serve]', 't204', '[serve]', p101]
    vids = parts[::2]          # 点
    rels = parts[1::2]         # 关系
    nodes_set.update(vids)
    for u, r, v in zip(vids, rels, vids[1:]):
        edges_list.append((u, v, r.strip('[]')))  # 去括号

print(f'实体的集合 nodes_set: {nodes_set}')
print(f'边的列表 edges_list: {edges_list}')



nodes_df = pd.DataFrame({'id': list(nodes_set)})
edges_df = pd.DataFrame(edges_list, columns=['source', 'target', 'rel'])

# print(f'nodes_df: {nodes_df.head()}')
# print(f'edges_df: {edges_df.head()}')



# 2. 建 NetworkX 图
G = nx.from_pandas_edgelist(edges_df, 'source', 'target', edge_attr='rel')
# print(f'G is {G["player147"]["player136"]}')

# 3. 计算指标
'''
节点介数定义为网络中所有最短路径中经过该节点的路径的数目占最短路径数的比例。
边介数定义为网络中所有最短路径中经过该边的路径的数目占最短路径数的比例。
介数反映了相应的节点或者边在整个网络中的作用和影响力，是一个重要的全局几何量，具有很强的现实意义。
'''
btw = nx.betweenness_centrality(G)  # 中介中心性
# print(f'BTW is {btw}')

deg = dict(G.degree())              # 度
# print(f'deg is {deg}')

# 社区
partition = community.best_partition(G.to_undirected())
# print(f'partition is {partition}')

nodes_df['betweenness'] = nodes_df['id'].map(btw)
nodes_df['degree']      = nodes_df['id'].map(deg)
nodes_df['community']   = nodes_df['id'].map(partition)

# print(f'nodes_df: {nodes_df.head()}')

# 4. 交互式可视化（PyVis）
net = Network(height='600px', width='100%', bgcolor='#ffffff', font_color='black')
# 加节点
for _, n in nodes_df.iterrows():
    net.add_node(n['id'], label=n['id'],
                 value=n['betweenness']*100,  # 大小反映中心性
                 group=int(n['community']),
                 title=f"deg:{n['degree']} btw:{n['betweenness']:.2f}")
# 加边
for _, e in edges_df.iterrows():
    net.add_edge(e['source'], e['target'], title=e['rel'], label=e['rel'])
net.show_buttons(filter_=['physics'])

html_content = net.generate_html()
with open('nebula_path_analysis.html', 'w') as f:
    f.write(html_content)
print("已生成HTML文件 nebula_path_analysis.html，请手动用浏览器打开")

# net.show('nebula_path_analysis.html')   # 浏览器打开即可拖拽

# 5. 自动生成假设
hypotheses = []

# 5.1 高中介节点假设
'''
快速获取DataFrame中指定列的最大值对应的前n行数据的高效方法，
其功能等价于df.sort_values(columns, ascending=False).head(n)，但性能更优
'''
top_btw = nodes_df.nlargest(3, 'betweenness')['id'].tolist()
hypotheses.append(f"H1-关键中介：{','.join(top_btw)} 在 {len(df_all)} 条路径中充当桥梁，"
                  f"移除后可能影响过大，建议优先监控。")

# 5.2 社区割裂假设
# value_counts 函数：返回各个值的数量
com_counts = nodes_df['community'].value_counts()

print(f'com_counts: {com_counts}')

if len(com_counts) > 1:
    # 安全计算跨社区边数量
    cross_edges = sum(
        1 for u, v, d in G.edges(data=True)
        if partition.get(u, -1) != partition.get(v, -1)  # 使用get方法避免KeyError
    )
    hypotheses.append(
        f"H2-社区割裂：图被划分为 {len(com_counts)} 个社区，"
        f"最大社区占比 {com_counts.iloc[0]/len(nodes_df):.1%}，"
        f"跨社区边仅 {cross_edges} 条，"
        f"可能存在「中间节点」把控关键节点。"
    )


# 5.3 关系单一风险
rel_cnt = edges_df['rel'].value_counts()
if rel_cnt.iloc[0] / len(edges_df) > 0.7:
    hypotheses.append(f"H3-关系单一：{rel_cnt.index[0]} 占比过高（{rel_cnt.iloc[0]/len(edges_df):.1%}），"
                      f"一旦该关系失效，网络将极度脆弱。")

# 5.4 必经路径假设
#  用边 Betweenness 找「必经边」
edge_btw = nx.edge_betweenness_centrality(G)
critical_edges = sorted(edge_btw.items(), key=lambda x: -x[1])[:3]
for (u, v), score in critical_edges:
    hypotheses.append(f"H4-必经边：{u}-{v} 边中心性={score:.2f}，"
                      f"大量最短路径必须经过此边，建议重点布控。")


for i in hypotheses:
    print(i)

# 6. 打印/导出
# hyp_df = pd.DataFrame({'hypothesis': hypotheses})
# print(hyp_df)
# 可选：写 Word
# hyp_df.to_csv('hypotheses.csv', index=False)