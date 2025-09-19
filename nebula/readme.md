## 本文件中的知识图谱数据主要存放在 nebula 数据库中，后续的数据操作都是基于 nebula 中的知识图谱数据

* 基于nebula 数据库，实现 基于知识图谱的 路径建模、分布式表示学习、深度学习、混合推理
### 文件结构如下：
| 文件路径                              |-----| 描述                                     |
|-----------------------------------|-------|----------------------------------------|
| kgProject                         |-----| 项目主目录                                  |
| kgProject/nebula                  |-----| 基于nebula 数据库 任务的 主目录                   |
| kgProject/nebula/chroma_db        |-----| 知识图谱数据进入向量库后，持久化存放的地址                  |
| kgProject/nebula/embedding_model  |-----| 存放 从huggingface中下的模型                   |
| kgProject/nebula/ReasonBaseOnRule |-----| 存放 基于自定义规则进行的推理任务代码内容                  |
| kgProject/nebula/ChangeDataDim    |-----| 存放 数据维度变换 的任务代码内容                      |
| kgProject/nebula/UseOllama        |-----| 使用ollama部署的大模型进行关系推理                   |
| kgProject/nebula/main.py          |-----| nebula 项目的主启动文件，启动一个fastapi项目，目前包含四个接口 |
| kgProject/nebula/AnalyzeOnAllPath.py          |-----| 基于两个实体之间的所有路径进行分析，并生成假设                |
| kgProject/nebula/SimilarReasonAnalyze.py         |-----| 分析两个实体是否相似，并给出原因                       |







