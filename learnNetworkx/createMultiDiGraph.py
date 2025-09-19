'''

创建 MultiDiGraph（有向多重图）

'''

import networkx as nx

# 创建空的有向多重图
MDG = nx.MultiDiGraph(name="有向多重图示例")

# 添加节点
MDG.add_nodes_from([1, 2, 3, 4])

# 添加有向边：注意方向性
MDG.add_edge(1, 2, weight=1.0, traffic="高速")
MDG.add_edge(1, 2, weight=2.0, traffic="普通")  # 第二条平行边
MDG.add_edge(2, 1, weight=0.5, traffic="返程")  # 反向边
MDG.add_edge(2, 3, weight=1.5, traffic="高速")
MDG.add_edge(3, 4, weight=2.0, traffic="普通")
MDG.add_edge(4, 2, weight=1.2, traffic="高速")

# 查看图信息
print("节点列表:", list(MDG.nodes(data=True)))
print("边列表:", list(MDG.edges(data=True, keys=True)))
print("节点2的入度:", MDG.in_degree(2))
print("节点2的出度:", MDG.out_degree(2))
print("节点1到2的所有边:", list(MDG[1][2].values()))

