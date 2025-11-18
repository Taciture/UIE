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
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
load_dotenv()
text='''建设项目环境影响登记表  填表日期：2022-07-14       项目名称   濮阳市第五人民医院传染病防治标准化建设二期项目       建设地点   河南省濮阳市经济技术开发区濮阳市第五人民医院（传染病医院）院内   占地面积 （平方米）   120       建设单位   濮阳市第五人民医 院   法定代表人   孙敬涛       联系人   王海兵   联系电话   138****8161       项目投资(万元)   4929   环保投资(万元)   537       拟投入生产运营日期   2024-06-01       建设性质   改建       备案依据    该项目属于《建设项目环境影响评价分类管理名录》中应当填报环境影响登记表的建设项目，属于第95 污水处理及其再生利用项中其他( 不含提标改造项目；不含化粪池及化粪池处理后中水处理回用；不含仅建设沉淀池处理的)。        建设内容及规模   本项目改造总面积 7390 平方米，其中：门诊楼 3635 平方米 、发热门诊 700 平方米、住院部 1505 平方米（含一部、二部、三部）、介入楼 150 平方米、皇甫社区卫生服务中心 1200 平方米、辅助用房200 平方米。院区给水、排水（雨水、 污水）、暖通，院区地面硬化，院区消防提升改造，院区道路提升改造，院区电网改造及增容设备等；购置发热门诊二期（发热门诊留观病房）所需设备；配置 1000t/d 污水处理设备一套，处理工艺为化粪池+格栅+预消毒+调节池+厌氧池+缺氧池+好氧池+二沉池+混凝沉淀池+砂滤+消毒池”。       主要环境影响     废气  噪声  废水，生活污水  固废 采取的环 保措施及排放去向               有环保措施: 污水处理站恶臭气体采取活性炭吸附装置措施后通过15m高排气筒排放至外环境              生活污水 有环保措施: 医院废水采取厂区污水处理站处理措施后通过市政管网排放至濮阳市第二污水处理厂              环保措施: 污泥脱水后用容器密闭封装置于污水处理站旁污泥暂存间贮存，定期由有资质的危废处 理单位运走处置。              有环保措施: 安装减震垫，距离隔声                                              承诺：濮阳市第五人民医院 孙敬涛承诺所填写各项内容真实、准确、完整，建设项目符合《建设项目环境影响登记表备案管理办法》的规定。如存在弄虚作假、隐瞒欺骗等情况及由此导致的一切后果由 濮阳市第五人民医院， 孙敬涛 承担全部责任。         备案回执：该项目环境影响登记表已经完成备案，备案号：20224109000100000068。'''
 

temperature=0
# llm_Azure = AzureChatOpenAI(deployment_name='gpt-35-turbo-dev',streaming=True,temperature=temperature)
llm = AzureChatOpenAI(deployment_name='gpt-35-turbo-dev',streaming=True,temperature=temperature)
print(llm)

fact_extraction_prompt = PromptTemplate(
    input_variables=["text_input"],
    template="从下面的本文中提取开工时间,竣工时间,床位数,建筑面积,占地面积,投资金额,资金来源,楼层数,建设科室等。\n\n {text_input}")

#定义chain
fact_extraction_chain = LLMChain(llm=llm, prompt=fact_extraction_prompt)
facts = fact_extraction_chain.run(text)
print(facts)
