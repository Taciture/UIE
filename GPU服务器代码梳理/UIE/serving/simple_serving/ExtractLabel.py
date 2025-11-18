# Copyright (c) 2022 PaddlePaddle Authors. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
import requests
import sys
import math
import time
sys.path.append("/home/jupyterhub_project/UIE")
from common.db_util import *
from utils_ import mapping_dict

class ExtractLabel(object):

    def __init__(self,**kwargs):  
        self.db_tools = DataBaseTools()
        self.status = None
        self.schema = None 
        self.input_table = "AI_doctor_info"
        self.output_table = "AI_tag_result"
        self.batch_num = 500
        self.update_time = kwargs.get("update_time",'2023-10-01')
        self.url = f"http://192.168.1.111:8189/taskflow/UIE_extract_label"
        self.label_type = kwargs.get("label_type",None)
        self.rename_col = {
            '学术头衔':'academic_name',
            '行政职务':'admin_position',
            '奖项':'award_name','奖项等级':'award_grade','获奖时间':'award_time',
            '医院':'hospital','科室':'department','工作年份':'work_time','职务':'position','职称':'title',
            '毕业院校':'graduate_academy','毕业时间':'graduate_year','毕业状态':'graduate_state','学位':'graduate_degree','专业':'education_major',
            '所属协会':'association_name','协会任职':'association_title',
            '期刊':'periodical_name','期刊任职':'periodical_title'
            }

        # 临时的多标签筛选逻辑由传参类型判断
        condition = '1=1'
        if self.label_type and isinstance(self.label_type,str):
            self.status = mapping_dict[self.label_type]['status']
            self.schema = mapping_dict[self.label_type]['schema']
            self.tag = mapping_dict[self.label_type]['tag']
            condition = f"{self.status} is null and tag regexp '{self.tag}'"
        elif self.label_type and isinstance(self.label_type,list):
            status_list = []
            self.schema = []
            for label in self.label_type:
                status_list.append(mapping_dict[label]['status'])
                self.schema.append(mapping_dict[label]['schema'])
            condition = " is null or ".join(status_list) + " is null"
        self.query = f"select distinct id,pract_experien,update_time from {self.input_table} where update_time = '{self.update_time}' and ({condition})"
        # self.query = f"select distinct id,pract_experien,update_time from {self.input_table} where update_time = '{self.update_time}' and ({condition}) limit 1000"

    def save_table_update_status(self,label_type,df_source,df_result):
        '''
            1）删除结果表数据
            2）插入新数据
            3）修改主数据表的提取状态
            Params:
                label_type : 标签名称
                df_source : 数据库中的结果表
                df_result : 当前批次的提取结果
        '''
        status = mapping_dict[label_type]['status']
        output_table = mapping_dict[label_type]['output_table']
        source_ids = df_source["id"].drop_duplicates().astype(str).tolist()
        result_ids = df_result["id"].drop_duplicates().astype(str).tolist()
        diff_ids = list(set(source_ids).difference(set(result_ids)))
        self.db_tools.update2mysql('delete from %s where id in (%s)' % (output_table, '"%s"'%'","'.join(result_ids)))
        self.db_tools.save_data2mysql_from_df(df_result, output_table)
        self.db_tools.update2mysql('update %s set %s = %s where id in (%s)' % (self.input_table, status,'1' , '"%s"'%'","'.join(result_ids)))
        self.db_tools.update2mysql('update %s set %s = %s where id in (%s)' % (self.input_table, status,'-1', '"%s"'%'","'.join(diff_ids)))
        print(f"{label_type}: This batch({self.batch_num}) has been completed, {len(result_ids)} rows were extracted.")

    def run_predict(self):
        ''' 分批次调用uie接口返回结果并入库
        '''
        df_process = self.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=self.query)

        total_batch = math.ceil(len(df_process)/self.batch_num)
        print('总数据量', len(df_process), '总批次',total_batch,'query',str(self.query))
        if not df_process.empty:
            list_df = [df_process[i:i+self.batch_num] for i in range(0, len(df_process), self.batch_num)]
            for index,df_source in enumerate(list_df):
                print(f"总批次{total_batch},正在处理第{index+1}批...")
                data_list = df_source[['id','pract_experien','update_time']].values.tolist()
                if data_list:
                    headers = {"Content-Type": "application/json"}
                    data = {
                        "data": {
                            "text": [data[1] for data in data_list]
                        },
                        "parameters": {
                            "schema": self.schema
                        }
                    }
                    try:
                        time1 = time.time()
                        r = requests.post(url=self.url, headers=headers, data=json.dumps(data))
                        time2 = time.time()
                        print("模型计算运行时间为" + str(time2 - time1) + "s")
                        datas = json.loads(r.text)
                        result_list = []
                        if "result" in datas and datas['result']:
                            for data, item in zip(data_list, datas["result"]):
                                schema_dict = self.get_info(item)
                                schema_dict['id'] = data[0]
                                schema_dict['pract_experien'] = data[1]
                                schema_dict['update_time'] = data[2]
                                result_list.append(schema_dict)
                        df_total = pd.DataFrame(result_list)
                        # save data to mysql
                        self.divide_df2table(df_source,df_total)
                        # self.db_tools.save_data2mysql_from_df(df_total.astype(str), self.output_table)
                    except Exception as e:
                        print(e)
                else:
                    raise ValueError("Missing inference data")
        return {'resutl':'success','total_batch':total_batch}

    def get_info(self, data):
        ''' 解析UIE返回的数据, 转成入库的字典
            Params:
                data : 模型返回字典
            Returns:
                schema_dict(dict): 入库字典
        '''
        schema_dict = {}
        schema = self.schema if isinstance(self.schema,list) else [self.schema]
        for i in schema:
            column = [k for k, v in mapping_dict.items() if v['schema'] == i][0]
            if isinstance(i,str):
                schema_dict[column] = []
                if i in data:
                    for d in data[i]:
                        dic_tmp={}
                        dic_tmp[i] = d['text']
                        schema_dict[column].append(dic_tmp)
            elif isinstance(i,dict):
                for k,vs in i.items():
                    schema_dict[column] = []
                    if k in data:
                        for d in data[k]:
                            dic_tmp = {}
                            dic_tmp[k] = d['text']
                            for v in vs:
                                if 'relations' in d and v in d['relations']: 
                                    tmp = []
                                    for dd in d['relations'][v]:
                                        tmp.append(dd['text'])
                                    # TODO UIE训练数据集中对同名实体的关系标注是一对多, 因此推理结果也是一对多, 暂时取其中一条处理
                                    dic_tmp[v] = sorted(set(tmp), key=tmp.index)[0]
                                else:
                                    dic_tmp[v] = ''
                            schema_dict[column].append(dic_tmp)
        return schema_dict
    
    def divide_df2table(self,df_source,df_total):
        ''' 将数据按标签拆分成多个表
            Params:
                df_source : 数据库中的结果表
                df_total : 当前批次的提取结果
        '''
        label_type = self.label_type if isinstance(self.label_type,list) else [self.label_type]
        for label in label_type:
            df_tmp = df_total.loc[:, ['id','pract_experien','update_time',label]]
            df_tmp = df_tmp[df_tmp[label].astype(bool)]
            df_explode = df_tmp.explode(label)
            df_explode = df_explode.reset_index(drop=True)
            normalized_data = pd.json_normalize(df_explode[label]).rename(columns=self.rename_col)
            df_result = pd.concat([df_explode, normalized_data], axis=1)
            df_result = df_result.drop(columns=[label])
            df_result = df_result.reset_index(drop=True)
            # print(df_result)
            if not normalized_data.empty:
                self.save_table_update_status(label,df_source,df_result)


# if __name__ == '__main__':
#     label_list = []
#     try:
#         labels = "期刊,学术头衔,所属协会,行政职务"
#         label_list = labels.split(',')
#     except Exception as e:
#         raise "参数错误"

#     # label_list = ["期刊","学术头衔","所属协会","行政职务"]

#     # 全量跑全部标签数据
#     # cli = Client(label_type = label_list)
#     # cli.run_predict()

#     # 按 tag 字段过滤简历，只跑筛选后的数据
#     for label_type in label_list:
#         print(f"Filter data by tag, deal with {label_type} now!")
#         cli = ExtractLabel(label_type=label_type)
#         result = cli.run_predict()


    # # 测试
    # from paddlenlp import SimpleServer, Taskflow
    # # schema =  {"头衔名称":"头衔职称"}
    # # schema = [{'奖项':['时间','等级']}]
    # # schema = ['姓名','行政职务',{"头衔名称":"头衔职称"},{"毕业院校":["毕业状态",'毕业时间','学位','专业']},{"医院":["科室",'工作年份','职务','职称']}]
    # # schema =  {"毕业院校":["毕业状态",'毕业时间','学位','专业']}
    # schema =  [{"医院":["科室",'工作年份','职务','职称']},{"毕业院校":["毕业状态",'毕业时间','学位','专业']}]
    # # uie = Taskflow("information_extraction", schema=schema, max_seq_len=512, batch_size=8, task_path="../../checkpoint/all_label/model_best/")
    # uie = Taskflow("information_extraction", schema=schema, max_seq_len=512, batch_size=8)
    # # texts = ['蒋湘欣，于2021年获得北京市健康卫生三等奖，昆明医科大学硕士研究生毕业，硕士学位，在国内期刊发表综述及论文多篇，参与发表SCI两篇。参与四川省卫健委科研一项。主要从事泌尿系结石、上尿路肿瘤、肾上腺疾病、泌尿系结构畸形的诊治及泌尿系腔镜微创手术。在男科、性功能障碍、慢性前列腺炎、前列腺增生症及小儿外科等诊治方面也有着丰富经验。', '目前本人工作于三甲医院十年，长期致力于脑外伤，脑出血和脑肿瘤的诊治，积累了丰富的临床经验，在国家级及省级专业期刊第一作者发表神经外科相关论文多篇。1、中华神经外科杂志2017年10月（颅骨修补术后钛板外露原因分析及并发症防治）。2、中华神经医学杂志2016年2月（弯曲可拆卸带电凝多用途吸引器在神经内镜下垂体瘤切除术的应用。3、中国临床神经外科杂志2016年10月（神经导航辅助下显微切除血管母细胞瘤）。4、国际神经病学神经外科杂志2016年10月(应用DTi评估钻孔引流及小骨窗治疗中等量基底节区脑出血的预后情况)。5、临床军医杂志2014年9月(锥颅置管引流治疗慢性硬膜下血肿疗效分析及并发症防治)2015年2月(简易头皮定位联合ct引导下微创治疗基底节区脑出血)', '学习经历： 1989.9-1994.7 苏州医学院（学士） 1997.9-2000.7 首都医科大学附属北京天坛医院（硕士） 2002.9-2005.7 首都医科大学北京神经外科研究所（博士） 2008.12-2009.1 美国Cleveland Clinic神经外科中心学习 工作经历： 1994.8-1997.8 北京潞河医院神经外科 2000.8-2002.8 北京潞河医院神经外科 2005.8-至今 首都医科大学附属北京天坛医院神经外科 主任医师，医学博士，副教授、硕士生导师，从事神经外科的临床与基础研究。曾参加国自然项目《儿童和成人脑干胶质瘤细胞侵袭性差异的比较研究》（号30772237）。国家863重大专项《癌症基因组研究》，是&ldquo;中国肿瘤基因组研究协作组（CCGC）&rdquo;成员，病理质控专家，在与美国国家癌症研究所（NCI）的脑肿瘤合作研究项目中担任中方课题组执行负责人。现主持国自然项目《经胼胝体－穹窿间入路切除儿童三脑室内肿瘤对认知功能影响的关键因素研究》，以主要成员身份参加863课题《重大疾病的基因组技术》、《胰腺癌和脑胶质瘤的组学研究》；是《中国医疗前沿》杂志编委，《中华神经外科学杂志》审稿专家。共参与发表论文30余篇，参编书籍3部。', '1965年毕业于上海中医学院（六年制医疗系），毕业分配进上海龙华医院内科，参加病房、门诊、急诊及教学工作。1979年晋升主治医师，80年分科到肝科搞临床科研，1988年晋升副主任医师。临床主要从事内科疑难杂症及肝胆胃肠等消化系统疾病的诊治，对慢性病调理、脂肪肝、肝硬化、慢性胆囊炎胆石症、胃肠上皮化生及慢性肠胃炎的治疗有较丰富经验。曾发表论文十余篇，参加中意年鉴传染病编写工作。曾发表论文十余篇。慢活肝、肝硬化、脂肪肝、高球蛋白血症。', '袁勇，主治医生，硕士研究生，从事泌尿外科及男科临床工作6年，擅长泌尿系结石、肿瘤，男科疾病的诊断及治疗，国内外发表论文数篇，发表Asian Journal of Andrology论文一篇。']  
    # texts = ['蒋湘欣，于2021年获得北京市健康卫生三等奖，昆明医科大学硕士研究生毕业，硕士学位，在国内期刊发表综述及论文多篇，参与发表SCI两篇。参与四川省卫健委科研一项。主要从事泌尿系结石、上尿路肿瘤、肾上腺疾病、泌尿系结构畸形的诊治及泌尿系腔镜微创手术。在男科、性功能障碍、慢性前列腺炎、前列腺增生症及小儿外科等诊治方面也有着丰富经验。']  
    # for text in texts:
    #     print('###################################')
    #     # print(text)
    #     output = uie(text)
    #     # print(output)
    #     # print('-----------------------------')
    #     cli.get_info(output)
    