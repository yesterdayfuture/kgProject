
'''
调用 ollama 模型，输出指定 json 格式数据
输入 为 两个点之间的路径 和 当前图谱中的所有关系 relations
输出 为 两个点最直接的关系可能是什么（关系类型为 relations 中的一个或多个）
pip install langchain ollama ✅
pip install langchain-ollama langchain_community ✅
'''

import os
import sys
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# print(os.getcwd())

from langchain_community.llms.ollama import Ollama
from langchain_core.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List, Union
from langchain_ollama import OllamaLLM
import json


from GetPathFromNebula import getAllPath, parse_path_records, to_df
from GetDataFromNebula import getAllEdges




# 定义预期的数据结构
class InferInfo(BaseModel):
    startId: str = Field(description="开始实体")
    endId: str = Field(description="结束实体")
    edgeType: str = Field(description="开始实体与结束实体直接相连时最可能的关系")
    score: float = Field(description="这种关系的置信度，在0-1之间，最大为1")


'''
严格按照以下示例格式输出:
    {{
      "startId": "开始实体名称",
      "dst": "结束实体名称",
      "relations": ["关系1", "关系2", ..., "关系n"],
    }}
'''
def getOllamaOutput(text) -> Union[InferInfo, str]:
    start_time = time.time()

    # 创建输出解析器
    parser = PydanticOutputParser(pydantic_object=InferInfo)

    # print(parser.get_format_instructions())

    # 更新提示模板以包含格式指令
    pydantic_prompt = ChatPromptTemplate.from_template(
        """请回答下面问题，并将结果转为JSON格式:
    {input_text}
    
    {format_instructions}
    只输出JSON，不要有任何解释或额外文本"""
    )


    # 初始化Ollama模型
    llm = Ollama(base_url="http://localhost:11434", model="qwen3:8b", temperature=0.2)


    # 创建处理链
    pydantic_chain = (
        {"input_text": lambda x: x, "format_instructions": lambda _: parser.get_format_instructions()}
        | pydantic_prompt
        | llm
        # | parser
    )

    # 调用并解析
    parsed_output = None
    try:
        parsed_output = pydantic_chain.invoke(text)
        print(parsed_output)
        print(parsed_output.json(indent=2))
        return parsed_output
    except Exception as e:
        print(f"解析错误: {e}")
        # print(f"解析错误: {str(parsed_output).split('</think>')[-1]}")

        print(f'共用时: {time.time() - start_time} s')
        return json.loads(str(parsed_output).split('</think>')[-1].replace("```json","").replace("```",""))



if __name__ == '__main__':

    start_vid = 'player147'
    end_vid = 'player136'

    all_paths = getAllPath(start_vid, end_vid)
    all_paths_parse = parse_path_records(all_paths)
    all_paths_df = to_df(all_paths_parse)

    all_edges = getAllEdges()

    # text =f'开始实体{start_vid} 与 结束实体{end_vid} 之间的所有路径为 {all_paths_df["full_path"].to_list()} '\
    #     f'图谱中目前所有的关系如下：{all_edges}, 请你推测开始实体{start_vid} 与 结束实体{end_vid}直接相连，会有哪些隐含的关系'

    text = f'开始实体{start_vid} 与 结束实体{end_vid} 之间的所有路径为 {all_paths_df["full_path"].to_list()} ' \
           f'图谱中目前所有的关系如下：{all_edges}, 请你推测开始实体{start_vid} 与 结束实体{end_vid}直接正向相连，会有哪些隐含的，目前图谱中不存在的关系，限定最少2个关系，最多4个关系，同类型关系只举一个，例如：collaborate, cooperate，只取collaborate'

    print(text)

    print(getOllamaOutput(text))






