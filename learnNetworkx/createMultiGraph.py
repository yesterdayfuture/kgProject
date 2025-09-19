'''
创建 无向多重图

'''

import networkx as nx
import matplotlib.pyplot as plt

# 创建空的无向多重图
MG = nx.MultiGraph()

# 添加节点（也可以同时添加属性）
MG.add_node(1, name="节点1", weight=0.5)
MG.add_nodes_from([2, 3, 4])

# 添加边：节点1和2之间有两条边，具有不同的属性和权重
MG.add_edge(1, 2, weight=1.0, relation="类型A", color='red')
MG.add_edge(1, 2, weight=2.0, relation="类型B", color='blue')  # 第二条边
MG.add_edge(2, 3, weight=1.5, relation="类型C")
MG.add_edge(3, 4, weight=2.5, relation="类型A")

# 批量添加带权重的边
MG.add_weighted_edges_from([(1, 3, 0.7), (2, 4, 1.8)])

# 查看图的基本信息
print("节点列表:", list(MG.nodes(data=True)))
print("边列表:", list(MG.edges(data=True, keys=True)))  # 使用keys=True显示边的键
print("节点1和2之间的所有边:", list(MG[1][2].values()))  # 查看节点1和2之间的所有边
print("边数量:", MG.number_of_edges())

