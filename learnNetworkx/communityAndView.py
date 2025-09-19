'''

社区检测与可视化

'''
import networkx as nx
import matplotlib.pyplot as plt
from networkx.algorithms import community
import numpy as np

# 创建一个具有社区结构的图
G = nx.karate_club_graph()

# 使用Louvain方法检测社区
communities = community.greedy_modularity_communities(G)

# 为每个节点分配社区ID
node_community = {}
for i, comm in enumerate(communities):
    for node in comm:
        node_community[node] = i

# 绘制图，按社区着色
plt.figure(figsize=(12, 8))
pos = nx.spring_layout(G, seed=42)  # 为了可重复性设置随机种子

# 为每个社区分配一个颜色
colors = plt.cm.tab10(np.linspace(0, 1, len(communities)))

# 绘制节点
for i, comm in enumerate(communities):
    nx.draw_networkx_nodes(G, pos, nodelist=list(comm),
                           node_color=[colors[i]],
                           node_size=100, alpha=0.8)

# 绘制边
nx.draw_networkx_edges(G, pos, alpha=0.5)

plt.title("Karate Club 网络社区检测")
plt.axis('off')
plt.savefig("communities.png")

# 输出社区信息
print(f"检测到 {len(communities)} 个社区:")
for i, comm in enumerate(communities):
    print(f"社区 {i}: {sorted(comm)}")

# 计算模块度
'''
模块度取值范围为[-0.5,1]，数值越大表明社区划分越优。其物理含义为：

‌实际边数‌：社区内部实际存在的连接数
‌期望边数‌：假设边随机分布时社区内部的理论连接数
'''
modularity = community.modularity(G, communities)
print(f"模块度: {modularity:.4f}")