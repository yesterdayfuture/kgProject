'''

创建 有向图

'''

import networkx as nx
import matplotlib.pyplot as plt

# 创建有向图
DG = nx.DiGraph()

# 添加节点和边
DG.add_edges_from([(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 1)])


# 绘制有向图
plt.figure(figsize=(8, 6))
pos = nx.spring_layout(DG)
nx.draw(DG, pos, with_labels=True, node_color='lightgreen',
        node_size=500, font_size=14, font_weight='bold',
        arrows=True, arrowsize=20)
plt.title("有向图示例")
plt.savefig("DiGraph.png")

# 计算图的度量
print("入度:", dict(DG.in_degree()))
print("出度:", dict(DG.out_degree()))

# 强连通是指‌有向图‌中任意两个顶点（节点）之间均存在双向路径的特性
print("是否强连通:", nx.is_strongly_connected(DG))