'''

交通网络建模（MultiDiGraph）

'''

import networkx as nx

def create_transport_network():
    """创建城市交通网络的有向多重图模型"""
    transport = nx.MultiDiGraph(name="城市交通网络")

    # 添加城市节点
    cities = ['A', 'B', 'C', 'D']
    transport.add_nodes_from(cities)

    # 添加交通连接（有向边）
    # 城市A到B有两条道路：高速公路和普通公路
    transport.add_edge('A', 'B', road_type="高速", distance=100, time=1.0)
    transport.add_edge('A', 'B', road_type="普通", distance=120, time=2.5)

    # 城市B到A有一条道路
    transport.add_edge('B', 'A', road_type="普通", distance=120, time=2.5)

    # 其他连接
    transport.add_edge('B', 'C', road_type="高速", distance=150, time=1.5)
    transport.add_edge('C', 'D', road_type="普通", distance=80, time=1.2)
    transport.add_edge('D', 'A', road_type="高速", distance=200, time=2.0)
    transport.add_edge('A', 'D', road_type="高速", distance=200, time=2.0)

    return transport


# 创建交通网络
transport_net = create_transport_network()

# 分析网络
print("城市列表:", list(transport_net.nodes()))
print("A到B的所有道路:", list(transport_net['A']['B'].values()))

# 查找最短路径（按时间）
shortest_path_by_time = nx.shortest_path(transport_net, source='A', target='D', weight='time')
shortest_time = nx.shortest_path_length(transport_net, source='A', target='D', weight='time')
print(f"A到D的最短时间路径: {shortest_path_by_time}, 时间: {shortest_time}小时")

# 查找最短路径（按距离）
shortest_path_by_distance = nx.shortest_path(transport_net, source='A', target='D', weight='distance')
shortest_distance = nx.shortest_path_length(transport_net, source='A', target='D', weight='distance')
print(f"A到D的最短距离路径: {shortest_path_by_distance}, 距离: {shortest_distance}公里")


