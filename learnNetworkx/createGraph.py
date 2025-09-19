'''
NetworkX 是一个用于创建、操作和研究复杂网络结构、动态和功能的 Python 库
图(Graph): 由节点(顶点)和边组成的数据结构
    Graph: 无向图

    DiGraph: 有向图

    MultiGraph: 多重无向图（允许重复边）

    MultiDiGraph: 多重有向图

节点(Node): 图的基本元素，表示实体

边(Edge): 连接两个节点的线，表示关系



pip install networkx
pip install matplotlib
'''

import networkx as nx
import matplotlib.pyplot as plt


# 创建无向图
G = nx.Graph()
# =========== 添加 节点 ====================
# 如果是字符串，就会 分隔成 单个字符，并自动去重
G.add_nodes_from("hello")
G.add_nodes_from(["1","2","3","4"])
# 字符串 作为节点 使用 add_node 函数
G.add_node("hello")


# =========== 添加 边 ====================
# 添加单个 边
G.add_edge("h", "o")

#添加边时，如果节点不存在，会自动添加节点
G.add_edge("h", "k")

# 添加 多条 边
G.add_edges_from([("1","2"), ("3","4"), ("4","5")])


# 查看 节点
print(G.nodes)
# 查看 边
print(G.edges)



# 绘制图
plt.figure(figsize=(8, 6))
nx.draw(G, with_labels=True, node_color='lightblue',
        node_size=500, font_size=14, font_weight='bold')
plt.title("无向图示例")
# plt.savefig("graph.png")

# 图的基本信息
print("节点数量:", G.number_of_nodes())
print("边数量:", G.number_of_edges())
print("节点列表:", list(G.nodes()))
print("边列表:", list(G.edges()))
print("节点1的邻居:", list(G.neighbors("1")))


# 使用 库 中自带的图
k = nx.karate_club_graph()
# 图的基本信息
print("节点数量:", k.number_of_nodes())
print("边数量:", k.number_of_edges())
print("节点列表:", list(k.nodes()))
print("边列表:", list(k.edges()))


