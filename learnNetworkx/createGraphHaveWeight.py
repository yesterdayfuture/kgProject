'''

加权图与最短路径

'''

import networkx as nx
import matplotlib.pyplot as plt

# 创建加权图
WG = nx.Graph()

# 添加带权重的边
WG.add_weighted_edges_from([
    (1, 2, 4.0),
    (1, 3, 1.0),
    (2, 3, 2.0),
    (2, 4, 1.5),
    (3, 4, 3.0),
    (3, 5, 2.5),
    (4, 5, 2.0)
])

# 绘制加权图
plt.figure(figsize=(10, 8))
pos = nx.spring_layout(WG)
nx.draw(WG, pos, with_labels=True, node_color='lightcoral',
        node_size=500, font_size=14, font_weight='bold')

# 绘制边权重
edge_labels = nx.get_edge_attributes(WG, 'weight')
nx.draw_networkx_edge_labels(WG, pos, edge_labels=edge_labels)

plt.title("加权图示例")
plt.savefig("GraphHaveWeight.png")

# 计算最短路径
shortest_path = nx.shortest_path(WG, source=1, target=5, weight='weight')
shortest_path_length = nx.shortest_path_length(WG, source=1, target=5, weight='weight')

print(f"从节点1到节点5的最短路径: {shortest_path}")
print(f"最短路径长度: {shortest_path_length}")

# 计算所有节点对的最短路径长度
all_pairs_shortest_path_lenght = dict(nx.all_pairs_dijkstra_path_length(WG))
print("所有节点对的最短路径长度:")
for source, targets in all_pairs_shortest_path_lenght.items():
    for target, length in targets.items():
        if source < target:  # 避免重复
            print(f"{source} -> {target}: {length}")



# 计算所有节点对的最短路径
all_pairs_shortest_path = dict(nx.all_pairs_all_shortest_paths(WG))
print("所有节点对的最短路径:")
for source, targets in all_pairs_shortest_path.items():
    for target, length in targets.items():
        if source < target:  # 避免重复
            print(f"{source} -> {target}: {length}")