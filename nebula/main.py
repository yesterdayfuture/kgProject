'''
当前nebula 项目 基于
python = 3.10 ✅
nebula3-python = 3.8.3 ✅
ollama  =  0.5.3 ✅
llama-index-embeddings-huggingface = 0.6.1 ✅
langchain    =   0.3.27 ✅
langchain-community  =   0.3.29 ✅
langchain-core  =  0.3.76 ✅
langchain-ollama  =  0.3.8 ✅
llama-index  = 0.14.0 ✅
fastapi uvicorn ✅
'''

from fastapi import FastAPI
from response import *
import uvicorn
from typing import List, Dict, Union, Tuple
from DataFromNebulaToVec import query_similar, dataFromNebulaToVec
from GetDataFromNebula import get_neighbors, getSimilar, getAllVids, getAllEdges
from GetPathFromNebula import getAllPath, to_df, parse_path_records
from ChangeDataDim.DataDimReduce import getPCA
from ReasonBaseOnRule.ReasonBaseOnRuleMain import ReasonBaseOnRule_main
from UseOllama.GetRelationFromOllama import getOllamaOutput
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
import numpy as np
import pandas as pd

app = FastAPI(title="kg", version="__v1.0.0__", description="从知识图谱中获取信息，挖掘隐藏知识，推理隐含关系")

@app.get("/api/v1/hello", response_model=R[str])
def hello():
    return response_success(data="Hello FastAPI")

@app.get("/api/v1/users", response_model=R[List[Dict]])
def users():
    return response_success(data=[{"id": 1, "name": "Alice"}])

@app.get("/api/v1/fail", response_model=R[str])
def users():
    return response_fail(data="调用失败")


@app.post("/api/v1/query_similar", response_model=Union[R[Dict],R[str]], description="需要传入要查询的 实体id 和 返回的相似数量")
def getDistributeStudyResult(vid:str, topK:int=10):
    retrieved_nodes, node_text, node_score = query_similar(vid, topK+1)

    embed_model = HuggingFaceEmbedding(model_name="embedding_model/Qwen3-Embedding-0.6B")
    embed = embed_model.get_text_embedding_batch(node_text)
    embed = np.array(embed)
    print(type(embed))
    print(embed.shape)

    embed_pca = getPCA(embed)
    print(type(embed_pca))
    print(embed_pca.shape)

    result = {}
    for t,score,xy in zip(node_text, node_score, embed_pca):
        if t != vid:
            result[t] = {"x": xy[0], "y": xy[1], "score": score}

    return response_success(data=result)


@app.post("/api/v1/analyse_similar", response_model=Union[R[Dict],R[str]], description="需要传入要分析的 实体id1 和 实体id2,获取相似原因")
def getSimilarReason(vid1:str, vid2:str):
    # 获取实体的邻居
    set1 = get_neighbors(vid1)
    set2 = get_neighbors(vid2)

    result = getSimilar(set1, set2)

    return response_success(data=result)


@app.post("/api/v1/getReasonResultByRule", response_model=Union[R[Dict],R[str]], description="需要传入要推理的 实体id1 和 实体id2,获取基于规则的推理结果")
def getReasonResultByRule(vid1:str, vid2:str):

    result = ReasonBaseOnRule_main(vid1, vid2)

    print(result)
    print(type(result))
    return response_success(data={"vertex":[vid1,vid2],"edge":result})



@app.post("/api/v1/getReasonResultByNN", response_model=Union[R[Dict],R[str]], description="需要传入要推理的 实体id1 和 实体id2,获取基于规则的推理结果")
def getReasonResultByNN(start_vid:str, end_vid:str):

    all_paths = getAllPath(start_vid, end_vid)
    all_paths_parse = parse_path_records(all_paths)
    all_paths_df = to_df(all_paths_parse)

    all_edges = getAllEdges()

    # text =f'开始实体{start_vid} 与 结束实体{end_vid} 之间的所有路径为 {all_paths_df["full_path"].to_list()} '\
    #     f'图谱中目前所有的关系如下：{all_edges}, 请你推测开始实体{start_vid} 与 结束实体{end_vid}直接相连，会有哪些隐含的关系'

    text = f'开始实体{start_vid} 与 结束实体{end_vid} 之间的所有路径为 {all_paths_df["full_path"].to_list()} ' \
           f'图谱中目前所有的关系如下：{all_edges}, 请你推测开始实体{start_vid} 与 结束实体{end_vid}直接正向相连，会有哪些隐含的，目前图谱中不存在的关系，限定最少2个关系，最多4个关系，同类型关系只举一个，例如：collaborate, cooperate，只取collaborate'

    result = getOllamaOutput(text)

    if type(result) == dict:
        return response_success(data={"vertex": [start_vid, end_vid], "edge": [result]})

    return response_success(data={"vertex":[start_vid, end_vid],"edge":result})



if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

