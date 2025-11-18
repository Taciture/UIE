import pandas as pd
import os
from itertools import chain
from common.db_util import *
from utils_ import mapping_dict
from tqdm import tqdm
import json

'''
通过hive导出json格式的样本数据, 再转成doccano格式用于UIE的训练数据
select t.id,t.doctor_name,t.pract_experien,t1.academic_title,t2.administrative_post,t3.work_experience,t4.academic_experience,
map(t.id,named_struct('姓名',t.doctor_name,
                     '学术头衔',academic_title,
                     '行政经历',administrative_post,
                     '工作经历',work_experience,
                     '学业经历',academic_experience)) as json_data
from idatas.ods2_algorithm_doctor_info t      
inner join (
    SELECT
      id,collect_list(named_struct('头衔名称', academic_name, '头衔职称', academic_title)) AS academic_title
    FROM idatas.ods_algorithm_academic_title WHERE academic_name!='' AND academic_title!='' GROUP BY id
    ) t1 
on t.id=t1.id
inner join (
    SELECT
      id,collect_list(named_struct('行政职务', admin_position)) AS administrative_post
    FROM idatas.ods_algorithm_administrative_post GROUP BY id
    ) t2 
on t.id=t2.id
inner join (
    SELECT
      id,collect_list(named_struct('医院', hospital, '科室', department, '职称', title, '职务', position, '工作年份', work_time)) AS work_experience
    FROM idatas.ods_algorithm_work_experience WHERE hospital!='' AND department!='' AND work_time!='' GROUP BY id
    ) t3
on t.id=t3.id
inner join (
    SELECT
      id,collect_list(named_struct('毕业院校', graduate_academy, '毕业时间', graduate_year, '毕业状态', graduate_state, '学位', graduate_degree, '专业', education_major)) AS academic_experience
    FROM idatas.ods_algorithm_academic_experience WHERE graduate_academy!='' AND graduate_year!='' AND graduate_state!='' AND graduate_degree!='' AND education_major!='' GROUP BY id
    ) t4 
on t.id=t4.id
'''

def cut_chinese_sent(para):
    """
    Cut the Chinese sentences more precisely, reference to
    "https://blog.csdn.net/blmoistawinde/article/details/82379256".
    """
    para = re.sub(r"([。！？\?])([^”’])", r"\1\n\2", para)
    para = re.sub(r"(\.{6})([^”’])", r"\1\n\2", para)
    para = re.sub(r"(\…{2})([^”’])", r"\1\n\2", para)
    para = re.sub(r"([。！？\?][”’])([^，。！？\?])", r"\1\n\2", para)
    para = para.rstrip()
    return para.split("\n")

class DataProcess(object):

    def __init__(self,**kwargs):  
        self.db_tools = DataBaseTools()
        self.schema = {'姓名':'姓名',
                       '行政职务':'行政职务', 
                       '学术头衔':{'头衔名称':['头衔职称']},
                       '学业经历':{"毕业院校":["毕业状态",'毕业时间','学位','专业']},
                       '工作经历':{"医院":["科室",'工作年份','职务','职称']}
                       }

        self.label_type = kwargs.get("label_type")
        # self.input_path = "/home/jupyterhub_project/UIE/data/all_label/标签标注hive导出数据_20230914.xlsx"
        self.input_path = "/home/jupyterhub_project/UIE/data/all_label_small_sample/标签标注hive导出数据_20230919.xlsx"
        # self.output_path = "/home/jupyterhub_project/UIE/data/all_label/data.json"
        self.output_path = "/home/jupyterhub_project/UIE/data/all_label_small_sample/data.json"
        if self.label_type:
            self.input_table = mapping_dict[self.label_type]['input_table']
            self.data_path = "data/%s"%mapping_dict[self.label_type]['name']
            self.ext_cols = mapping_dict[self.label_type]['ext_cols']

    def replace_punctuation(self,text):
        result=str(text).replace(" ","，").replace('  ','，').replace('　　','，').replace("    ","，").replace('、','，').replace("\n","，").replace("；","，").replace(",","，").replace("：","，").replace(":","，").replace("。","，").replace(".","，").replace(";","，").replace("<br>","，").replace("<bbr>","，")
        return result
    
    def mulit_type_data_load(self,type):
        '''
        加载预训练数据所需的短语和正则提取字段
        '''
        if type == 'excel':
            # 标签训练数据处理逻辑测试
            df_source = pd.read_excel(self.input_path)
            self.process_data(df_source)
        else:
            query = "select id,pract_experien,academic_name,academic_title from %s where update_time = '2023-07-05'" % (self.input_table)
            df_source = self.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=query).fillna('')
            self.process_single_data(df_source)
        
    def process_data(self,df_source):
        id_list,text_list,entities_list,relations_list = [],[],[],[] 
        id_entities = 1
        id_relation = 1
        for index,row in tqdm(df_source.iterrows()):
            id = row['id']
            content = row['pract_experien']
            data = json.loads(row['json_data'])
            entities,relations = [],[]
            # if index <=5:
            for _id in data: 
                for key,value in self.schema.items():
                    schema_dict = {} 
                    if key in data[_id] and isinstance(value,str):
                        for i in range(len(data[_id][key])):
                            if data[_id][key][i] and content.find(data[_id][key][i]) > -1:
                                schema_dict["id"] = id_entities
                                schema_dict["text"] = data[_id][key][i]
                                schema_dict["start_offset"] = content.find(data[_id][key][i])
                                schema_dict["end_offset"] = schema_dict["start_offset"] + len(schema_dict["text"])
                                schema_dict["label"] = key
                                id_entities+=1
                                entities.append(schema_dict.copy())
                    elif key in data[_id] and isinstance(value,dict):
                        for key_,value_ in value.items():
                            for i in range(len(data[_id][key])):
                                from_id = None
                                if key_ in data[_id][key][i] and data[_id][key][i][key_] and content.find(data[_id][key][i][key_])> -1: 
                                    schema_dict["id"] = id_entities
                                    schema_dict["text"] = data[_id][key][i][key_]
                                    schema_dict["start_offset"] = content.find(data[_id][key][i][key_])
                                    schema_dict["end_offset"] = schema_dict["start_offset"] + len(schema_dict["text"])
                                    schema_dict["label"] = key_
                                    from_id = id_entities
                                    id_entities+=1
                                    entities.append(schema_dict.copy())
                                    
                                    for v in value_:
                                        if v in data[_id][key][i] and data[_id][key][i][v] and content.find(data[_id][key][i][v])> -1: 
                                            schema_dict["id"] = id_entities
                                            schema_dict["text"] = data[_id][key][i][v]
                                            schema_dict["start_offset"] = content.find(data[_id][key][i][v])
                                            schema_dict["end_offset"] = schema_dict["start_offset"] + len(schema_dict["text"])
                                            schema_dict["label"] = v
                                            entities.append(schema_dict.copy())
                                            to_id = id_entities
                                            id_entities+=1
                                            relation = {"id":id_relation,"from_id":from_id,"to_id":to_id,"type":v}
                                            relations.append(relation.copy())
                                            id_relation += 1

                id_list.append(id)
                text_list.append(content)
                entities_list.append(entities)
                relations_list.append(relations)
        df_result = pd.DataFrame({"id":id_list,"text":text_list,"entities":entities_list,"relations":relations_list})
        df_result.to_json(self.output_path,orient="records",lines="orient",force_ascii=False)
        # print(df_result)

    def process_single_data(self,df_source):
        '''
        将标签字段处理成可被doccano识别的数据格式:
        simple:
            学术头衔: 
        '''
        id_entities = 10
        _id = 1
        id_relation = 20
        id_list,text_list,entities_list,relations_list = [],[],[],[]

        for index,row in df_source.iterrows():  
            if index <= 1000:
                _id = row["id"]
                academic_name  = row["academic_name"]
                academic_title = row["academic_title"]
                pract_experien = row['pract_experien'].replace("&ldquo;","").replace('"',"").replace("(","").replace(")","").replace("（","").replace("）","")
                phrase_list = cut_chinese_sent(pract_experien)
                for content in phrase_list:
                    academic_name_entity,academic_title_entity,relations = None,None,None
                    if content.find(academic_name) > -1:
                        academic_name_pos = content.find(academic_name)
                        academic_name_pos_r = academic_name_pos+len(academic_name)
                        from_id = id_entities
                        academic_name_entity = {"id":id_entities,"label":"头衔名称","start_offset":academic_name_pos,"end_offset":academic_name_pos_r}
                        id_entities = id_entities+1

                        if academic_title and content[academic_name_pos:].find(academic_title) != -1:
                            academic_title_pos = academic_name_pos + content[academic_name_pos:].find(academic_title)
                            academic_title_pos_r = academic_title_pos + len(academic_title)

                            academic_title_entity = {"id":id_entities,"label":"头衔职称","start_offset":academic_title_pos,"end_offset":academic_title_pos_r}
                            to_id = id_entities
                            id_entities = id_entities+1
                            
                            relations = {"id":id_relation,"from_id":from_id,"to_id":to_id,"type":"职称"}
                            id_relation = id_relation+1
                        
                        id_list.append(_id)
                        text_list.append(content)
                        entities_list.append([academic_name_entity,academic_title_entity])
                        relations_list.append([relations])
                        # _id = _id+1

        # 定义一个函数，用于合并列表中的元素
        def merge_lists(lists):
            return list(filter(None,pd.Series(lists).explode()))
        df_result = pd.DataFrame({"id":id_list,"text":text_list,"entities":entities_list,"relations":relations_list})

        df_result = df_result.groupby(['id','text']).agg({'entities': merge_lists, 'relations': merge_lists})
        df_result = df_result.reset_index()
        
        if not os.path.isdir(self.data_path):
            os.mkdir(self.data_path)
        df_result.to_json(os.path.join(self.data_path,"data.json"),orient="records",_ids="orient",force_ascii=False)

if __name__ == "__main__":
    processer = DataProcess()
    processer.mulit_type_data_load("excel")










