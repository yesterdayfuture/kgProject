'''

社交网络 分析

'''

import networkx as nx


def create_social_network():
    """创建社交网络的多重图模型，表示多种关系类型"""
    social = nx.MultiGraph(name="社交网络")

    # 添加人物节点
    people = ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve']
    social.add_nodes_from(people)

    # 添加多种关系（平行边）
    # Alice和Bob既是同事又是朋友
    social.add_edge('Alice', 'Bob', relation="同事", since=2020, strength=0.7)
    social.add_edge('Alice', 'Bob', relation="朋友", since=2018, strength=0.9)

    # 其他关系
    social.add_edge('Bob', 'Charlie', relation="家人", since=2010, strength=1.0)
    social.add_edge('Charlie', 'Diana', relation="同事", since=2021, strength=0.6)
    social.add_edge('Diana', 'Eve', relation="朋友", since=2019, strength=0.8)
    social.add_edge('Eve', 'Alice', relation="同事", since=2022, strength=0.5)
    social.add_edge('Eve', 'Alice', relation="朋友", since=2020, strength=0.8)

    return social


# 创建社交网络
social_net = create_social_network()

# 分析网络
print("人物列表:", list(social_net.nodes()))
print("Alice和Bob的所有关系:", list(social_net['Alice']['Bob'].values()))
print("Alice和Bob的所有关系:", social_net['Alice']['Bob'])


# 计算基于关系强度的最短路径
def relationship_strength(graph, node1, node2):
    """计算两个节点间的最强关系强度"""
    if graph.has_edge(node1, node2):
        all_relations = graph[node1][node2].values()
        return max(rel['strength'] for rel in all_relations)
    return 0


# 查找最强关系路径
def strongest_relationship_path(graph, source, target):
    """查找关系强度最强的路径"""
    # 创建临时图，边权重转换为"负强度"以便使用最短路径算法
    temp_graph = nx.Graph()
    for u, v, key, data in graph.edges(keys=True, data=True):
        # print(u,v,key,data)
        strength = data['strength']
        # 使用负强度，这样"最短路径"实际上是强度最大的路径
        if temp_graph.has_edge(u, v):
            print(temp_graph[u][v]['weight'])
            if strength > temp_graph[u][v]['weight']:
                temp_graph[u][v]['weight'] = -strength
        else:
            temp_graph.add_edge(u, v, weight=-strength)

    print(temp_graph['Alice']['Bob'])

    try:
        path = nx.shortest_path(temp_graph, source, target, weight='weight')
        strength = -nx.shortest_path_length(temp_graph, source, target, weight='weight')
        return path, strength
    except Exception:
        return None, 0


# 查找Alice到Charlie的最强关系路径
path, strength = strongest_relationship_path(social_net, 'Alice', 'Charlie')
print(f"Alice到Charlie的最强关系路径: {path}, 强度: {strength}")



