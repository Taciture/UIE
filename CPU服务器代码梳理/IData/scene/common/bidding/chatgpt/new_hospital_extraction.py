'''
 标识说明
   a1 -> product
   a2 -> brand   
   a3 -> model   
   a4 -> amount  
   a5 -> unit_quantity   
   a6 -> unit_price  
   a7 -> 中标单位    
   a8 -> 采购单位    
   a9 -> 项目编号    
   a10 -> 投标金额    
   a11 -> 招标代理机构  
   a12 -> 代理服务费
'''

import os
# from langchain.chat_a3s import ChatOpenAI
from kor.extraction import create_extraction_chain
from kor.nodes import Object, Text ,Number
import json
import time
from tqdm import tqdm
# from openpyxl import Workbook
from dotenv import load_dotenv
from langchain.chat_models import AzureChatOpenAI
import pandas as pd
import tiktoken
load_dotenv()


# def json_dump(json_object):
#     json_formattend_str = json.dumps(json_object,indent=2,ensure_ascii=False)
#     print(json_formattend_str)

def num_tokens_from_string(string: str, encoding_name: str) -> int:
    encoding = tiktoken.get_encoding(encoding_name)
    num_tokens = len(encoding.encode(string))
    return num_tokens

temperature=0
# llm_Azure = AzureChatOpenAI(deployment_name='gpt-35-turbo-dev',streaming=True,temperature=temperature)
llm = AzureChatOpenAI(deployment_name='gpt-35-turbo-dev',streaming=True,temperature=temperature)
print(llm)
club_schema = Object(
    id = "a",
    description= '从以下文本中提取全部相关数据，提取数据应全部来源于文本，保证数据的真实性可靠性',

    attributes=[
        Text(
            id = 'a1',
            description='此字段为机构名称（可以为医院、学校、服务中心、卫生室、卫生院、医院的某个院区等），若存在某院区名称则医院和院区名称全部存放，保证字段信息全部来源于文本的前提下尽可能提取全部地域医院名称'
        ),
        Text(
            id = 'a2',
            description='此字段为医院（可以为医院、机构、服务中心、门诊、学校等）项目名称或工程名称'
        ),

    ],

    examples=[
        (
        #    1、关于审查类文件提取
            '''
            济南市生态环境局市中分局关于对《山东中医药大学第二附属医院中西医结合老年医学综合楼建设项目环境影响评价文件》拟审查的公示
            ''',
            [
              {"a1": "山东中医药大学第二附属医院", 
               "a2": "山东中医药大学第二附属医院中西医结合老年医学综合楼建设项目", 
              }, 
            ]

        ),    

    #     (
    #     #    2、 # 正常提取
    #         '''
    #         济源济水区老中医院-H7H
    #         ''',
    #         [
    #           {"a1": "济源济水区老中医院", 
    #            "a2": "济源济水区老中医院",
    #           }, 
    #         ]

    #     ), 
        
    #     (
    #     #    3、有关title项目的提取
    #         '''
    #         浮梁正骨医院DR机房改建（更换DR设备）项目
    #         ''',
    #         [
    #           {"a1": "浮梁正骨医院", 
    #            "a2": "浮梁正骨医院DR机房改建项目", 
    #           }, 
    #         ]

    #     ), 

    #     (
    #     #    4、有关title合同公告的提取
    #         '''
    #         温宿县人民医院的合同公告
    #         ''',
    #         [
    #           {"a1": "温宿县人民医院", 
    #            "a2": "温宿县人民医院的合同公告", 
    #           }, 
    #         ]

    #     ), 

    #     (
    #     #    5、有关title受理公告的提取
    #         '''
    #         湖南医药学院总医院直线加速器机房改建项目环境影响报告表受理公示
    #         ''',
    #         [
    #           {"a1": "湖南医药学院", 
    #            "a2": "湖南医药学院总医院直线加速器机房改建项目", 
    #           }, 
    #         ]

    #     ),

    #    (
    #     #    6、有关title中存在第几批的提取
    #         '''
    #         武汉市黄陂区卫生健康局黄陂区人民医院(中心院区)建设项目第一批医疗设备采购项目中标（成交）结果公告
    #         武汉市黄陂区卫生健康局黄陂区人民医院(中心院区)建设项目第三批医疗设备采购项目中标（成交）结果公告
    #         ''',
    #         [
    #           {"a1": "武汉市黄陂区人民医院(中心院区)", 
    #            "a2": "武汉市黄陂区人民医院(中心院区)建设项目", 
    #           }, 

    #           {"a1": "武汉市黄陂区人民医院(中心院区)", 
    #            "a2": "武汉市黄陂区人民医院(中心院区)建设项目", 
    #           },
    #         ]

    #     ),

    #     (
    #     #    7、有关title中存在省县提取不全数据，医院的某个院区
    #         '''
    #         河北省唐县人民医院新建医用射线装置应用项目
    #         ''',
    #         [
    #           {"a1": "河北省唐县人民医院", 
    #            "a2": "河北省唐县人民医院新建医用射线装置应用项目", 
    #           }, 
    #         ]

    #     ),

    #      (
    #     #    8、有关title中存在学校或其他机构名称
    #         '''
    #         江西财经职业学院新校区建设项目
    #         ''',
    #         [
    #           {"a1": "江西财经职业学院", 
    #            "a2": "江西财经职业学院新校区建设项目", 
    #           }, 
    #         ]

    #     ),

    #     (
    #     #    9、有关title中存医院名称后加门诊部的，加院区
    #         '''
    #         武汉瑞华中医医院阳光中医门诊部
    #         河南省洛阳正骨医院（河南省骨科医院）东花坛院区消毒供应中心改造提升监理项目
    #         ''',
    #         [
    #           {"a1": "武汉瑞华中医医院", 
    #            "a2": "武汉瑞华中医医院阳光中医门诊部", 
    #           }, 
    #           {"a1": "河南省洛阳正骨医院（河南省骨科医院）东花坛院区", 
    #            "a2": "河南省洛阳正骨医院（河南省骨科医院）东花坛院区消毒供应中心改造提升项目", 
    #           }, 
    #         ]

    #     ),

    #     (
    #     #    10、有关title中存医院名称后公司名称
    #         '''
    #         武陟济民医院有限责任公司新建医用射线装置应用项目
    #         ''',
    #         [
    #           {"a1": "武陟济民医院", 
    #            "a2": "武汉瑞华中医医院阳光中医门诊部", 
    #           }, 
    #         ]

    #     ),

    #     (
    #     #    11、有关title中未提取到数据
    #         '''
    #         江阳区黄舣中心卫生院（泸州市江阳区第二中医医院）泸州市江阳区第二中医医院业务综合楼建设项目
    #         武汉市江夏区妇幼保健院江夏区妇幼保健院托育服务中心建设项目
    #         ''',
    #         [
    #           {"a1": "江阳泸州市江阳区第二中医医院", 
    #            "a2": "江阳泸州市江阳区第二中医医院业务综合楼建设项目", 
    #           }, 

    #           {"a1": "武汉市江夏区妇幼保健院", 
    #            "a2": "武汉市江夏区妇幼保健院托育服务中心建设项目", 
    #           }, 
    #         ]
            
            

    #     ),

        
        ]
    

)


is_null = 0
too_long = 0

text1 = ''
for i in club_schema.examples:   
    text2 = ''
    for j in i[1]:
        text2 = text2 + str(j)
    text1 = text1 + i[0]+ text2

# try:
extraction_chain = create_extraction_chain(llm, club_schema)
# print(extraction_chain)
a1_list,a2_list,title_list = [],[],[]
not_title_list = [] # 未提取到的数据id
df = pd.read_excel('./提取文档/新建医院项目名称&amp;医院提取示例数据.xlsx', sheet_name="Sheet4")
# df2 = pd.read_excel(r"E:\JVISA数据\chatgpt\data\新建医院标题提取_20230626_V1.0.xlsx",sheet_name="Sheet1")
# df = df[~df['title'].isin(df2['title'])]
df=df.fillna('')
pbar = tqdm(df['title'])

for i in pbar:
    time.sleep(0.1)
    text = i
    if num_tokens_from_string(text, "cl100k_base") > 4096:
        too_long += 1
        not_title_list.append(text + '文本超长')
        continue
    else:
        output = extraction_chain.predict_and_parse(text=text)
        # 未提取到产品名称的数据。记录改id后跳过
        if len(output['data']) == 0:
            not_title_list.append(text + '未提取到数据')
            is_null += 1   
            continue
        else:
            output = output['data']
            # print(output)
            for result in output.get("a"):
                if result.get("a1") =='' or result.get("a1") not in result.get("a2"):
                    not_title_list.append(text + '未提取到医院名称数据')
                    continue
                else:
                    title_list.append(text)
                    a1_list.append(result.get("a1"))
                    a2_list.append(result.get("a2"))
# except Exception as e:
#     print("\033[31;20;1m", e, "\033[0m")

result_df = pd.DataFrame({"title":title_list,"a1":a1_list,"a2":a2_list})    
not_result_df = pd.DataFrame({"title":not_title_list})


result_df.to_excel("./data/新建医院标题提取_20230712_V1.0.xlsx", index=False)
not_result_df.to_excel("./data/未提取新建医院标题_20230712_V1.0.xlsx", index=False)
print(is_null)
print(too_long)
print(not_result_df)
print("提取完成")

