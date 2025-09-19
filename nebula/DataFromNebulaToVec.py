'''
从 nebula 数据库中读取数据，放入向量库
pip install llama-index-llms-ollama llama-index-embeddings-huggingface llama-index ✅
pip install chromadb ✅
pip install llama-index-vector-stores-chroma ✅
'''
from UtilsConn import *
from llama_index.core import Document
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.graph_stores.nebula import NebulaGraphStore
from llama_index.llms.ollama import Ollama
from llama_index.core import Settings
from huggingface_hub import snapshot_download
import numpy as np

from GetDataFromNebula import *
from ChangeDataDim.DataDimReduce import getPCA
import os
# 下载模型时，需要设置 huggingface的环境变量


from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import TextNode
# 导入你选择的VectorStore，例如Chroma:
from llama_index.vector_stores.chroma import ChromaVectorStore
import chromadb



# 从 huggingface 上 下载模型
def download_EmbeddingModel(model_name, model_dir):
    return snapshot_download(repo_id=model_name, local_dir=model_dir)

# 设置 默认 嵌入模型
Settings.embed_model = HuggingFaceEmbedding(model_name="embedding_model/Qwen3-Embedding-0.6B")

# 1. 新建向量空间（只做一次）
def create_vec_space(NEW_SPACE, NEW_TAG):
    s = pool.get_session(USER, PASSWD)
    s.execute(f"""
        CREATE SPACE IF NOT EXISTS `{NEW_SPACE}`(
            vid_type=FIXED_STRING(50),
            partition_num=10,
            replica_factor=1,
            charset=utf8
        )""")
    s.execute(f"USE {NEW_SPACE}")
    s.execute(f"""
        CREATE TAG IF NOT EXISTS {NEW_TAG}(
            text string,
            embedding vector(float, 1024)
        )""")
    s.execute(f"CREATE TAG INDEX IF NOT EXISTS idx_vec ON {NEW_TAG}(embedding)")


def dataFromNebulaToVec(path="chroma_db", collection="my_custom_statements"):
    print("读取旧空间全图 vid …")
    # 获取所有vid
    all_vids = getAllVids()

    print("生成描述 & 向量 …")
    docs = []
    for vid in all_vids:
        text = build_text(vid)
        docs.append(TextNode(
            text=text,
            id_=vid,  # 可选，指定唯一ID
            # 可以添加元数据
            metadata={"source": "custom_input", "index": vid } #, "text_vec":Settings.embed_model.get_text_embedding(text)}
        ))

    print("写入新空间向量表 …")
    # 初始化Chroma客户端，指定持久化路径
    chroma_client = chromadb.PersistentClient(path=path)  # 数据将保存在本地的chroma_db目录

    # 创建一个Collection
    chroma_collection = chroma_client.get_or_create_collection(collection)

    # 将Chroma collection封装成LlamaIndex的VectorStore
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)

    # 创建存储上下文，指定向量存储
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    # 直接从Node列表构建索引
    index = VectorStoreIndex(
        nodes=docs,
        storage_context=storage_context,
        show_progress=True  # 如果需要显示进度条
    )


    print("build_vec_index() done.")


# 5. 在线：给定 vid，返回 Top-K 相似节点

# -> List[Tuple[str, float]]
def query_similar(vid: str, TOP_K, path="chroma_db", collection="my_custom_statements"):
    '''
    从向量库检索出相似的 实体
    :param vid: 实体id
    :param TOP_K: 返回前 K 个
    :param path: 持久化路径
    :param collection: 在向量库中的 集合名称
    :return:
    '''
    # 5.1 实时生成向量
    text = build_text(vid)
    print(text)

    # 1. 重新初始化向量存储和存储上下文 (与第三步类似)
    chroma_client = chromadb.PersistentClient(path=path)
    chroma_collection = chroma_client.get_collection(collection)  # 获取已存在的Collection
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    # 对于像Chroma这样已经持久化了所有必要信息的VectorStore，可以直接从VectorStore重建Index对象
    # 这通常不会重新计算嵌入，而是直接从VectorStore中读取
    index = VectorStoreIndex.from_vector_store(
        vector_store=vector_store,
        storage_context=storage_context
    )

    # 或者使用检索器获取相似节点
    retriever = index.as_retriever(similarity_top_k=TOP_K)
    retrieved_nodes = retriever.retrieve(text)

    for node in retrieved_nodes:
        print(f"Node text: {node.id_}, Score: {node.score}")

    return retrieved_nodes, [node.id_ for node in retrieved_nodes],[node.score for node in retrieved_nodes]



if __name__ == '__main__':
    # create_vec_space('vector_database','doc')

    # model_dir = download_EmbeddingModel('Qwen/Qwen3-Embedding-0.6B','embedding_model/Qwen3-Embedding-0.6B')
    # print(model_dir)

    # t = Settings.embed_model.get_text_embedding("你好吗？")
    # print(len(t))

    # dataFromNebulaToVec()

    retrieved_nodes, node_text, node_score = query_similar('player147',10)

    embed_model = HuggingFaceEmbedding(model_name="embedding_model/Qwen3-Embedding-0.6B")
    embed = embed_model.get_text_embedding_batch(node_text)
    embed = np.array(embed)
    print(type(embed))
    print(embed.shape)

    embed_pca = getPCA(embed)
    print(type(embed_pca))
    print(embed_pca.shape)
    print(embed_pca)





