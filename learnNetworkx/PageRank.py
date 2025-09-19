'''
PageRank 算法

网页链接图与PageRank值
'''

import networkx as nx
import matplotlib.pyplot as plt
import numpy as np

# 创建一个有向图模拟网页链接
web_graph = nx.DiGraph()

# 添加网页节点和链接关系
web_pages = range(1, 7)
web_graph.add_nodes_from(web_pages)

# 添加链接关系
links = [(1, 2), (1, 3), (2, 3), (2, 4), (3, 1), (3, 5),
         (4, 5), (4, 6), (5, 4), (5, 6), (6, 4)]
web_graph.add_edges_from(links)

# 计算PageRank
pagerank = nx.pagerank(web_graph, alpha=0.85)

# 绘制图
plt.figure(figsize=(12, 8))
pos = nx.spring_layout(web_graph, seed=42)
nx.draw(web_graph, pos, with_labels=True, node_color='lightblue',
        node_size=[v * 5000 for v in pagerank.values()],
        font_size=12, font_weight='bold', arrows=True, arrowsize=20)

# 添加PageRank值作为标签
labels = {node: f"{node}\n({pagerank[node]:.3f})" for node in web_graph.nodes()}
nx.draw_networkx_labels(web_graph, pos, labels=labels, font_size=10)

plt.title("网页链接图与PageRank值")
plt.savefig("PageRank.png")

# 输出PageRank值
print("PageRank值:")
for node, score in sorted(pagerank.items(), key=lambda x: x[1], reverse=True):
    print(f"节点 {node}: {score:.4f}")