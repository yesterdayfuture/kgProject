'''
本文  根据  文件得到的路径进行分析，生成假设
pip install networkx pyvis plotly
pip install python-louvain

'''
import pandas as pd
import networkx as nx
from pyvis.network import Network  # 交互图
import community
import plotly.express as px
from itertools import combinations

# 1. 沿用上一章的 df_all（已过滤）
#    需要字段：full_path（链式字符串）、relations、middle_ids
#    先拆成「点表」+「边表」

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

nodes_df = pd.DataFrame({'id': list(nodes_set)})
edges_df = pd.DataFrame(edges_list, columns=['source', 'target', 'rel'])

# 2. 建 NetworkX 图
G = nx.from_pandas_edgelist(edges_df, 'source', 'target', edge_attr='rel')

# 3. 计算指标
btw = nx.betweenness_centrality(G)  # 中介中心性
deg = dict(G.degree())              # 度
# 社区
partition = community.best_partition(G.to_undirected())

nodes_df['betweenness'] = nodes_df['id'].map(btw)
nodes_df['degree']      = nodes_df['id'].map(deg)
nodes_df['community']   = nodes_df['id'].map(partition)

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
net.show('nebula_path_analysis.html')   # 浏览器打开即可拖拽

# 5. 自动生成假设
hypotheses = []

# 5.1 高中介节点假设
top_btw = nodes_df.nlargest(3, 'betweenness')['id'].tolist()
hypotheses.append(f"H1-关键中介：{','.join(top_btw)} 在 {len(df_all)} 条路径中充当桥梁，"
                  f"移除后可能阻断大量信息流/资金流动，建议优先监控。")

# 5.2 社区割裂假设
com_counts = nodes_df['community'].value_counts()
if len(com_counts) > 1:
    hypotheses.append(f"H2-社区割裂：图被划分为 {len(com_counts)} 个社区，"
                      f"最大社区占比 {com_counts.iloc[0]/len(nodes_df):.1%}，"
                      f"跨社区边仅 {sum(1 for _,_,d in G.edges(data=True) if partition[_[0]]!=partition[_[1]])} 条，"
                      f"可能存在「中间人」操控信息。")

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

# 6. 打印/导出
hyp_df = pd.DataFrame({'hypothesis': hypotheses})
print(hyp_df)
# 可选：写 Word
# hyp_df.to_csv('hypotheses.csv', index=False)