#!/usr/bin/env python
# coding: utf-8
from IData.utils.paddlehub_embedding import *
from IData.utils.log import logger
from IData.utils.db_util import *
from IData.utils.common_tools import *
from tqdm import tqdm
class TextSimilarityCal():
     def __init__(self): 
          logger.info(" TextSimilarityCal init start ")
          self.word2vec_emb  = Word2VecPaddleHub()
          self.word2vec_emb.init_word2vec_v1_1()
          self.db_tools = DataBaseTools()
          self.preprocessed_table = 'AI_TEXT_SIM_CAL_PRE'
          self.process_table = 'AI_TEXT_SIM_CAL_PROCESS'
          self.result_table = 'AI_TEXT_SIM_CAL_RESULT'
          self.new_hp_project_ ={"项目":"工程项目|工程",
                                 "新建":"扩建|改扩建|改建|迁建|迁址新建|迁院建设新建",
                                 "建设":"设计"}
          logger.info(" TextSimilarityCal init complete ")
        
     def load_data2df(self,sql):
         df = self.db_tools.load_data2df_from_mysql(
                connect_type='sqlalchemy', sql=sql)
         return df
     def get_cosine_sim_value(self,text1,text2):
        '''
          description：
                      save results in database table
          parameter：
                 text1(string):
                 text2(string):
          return 
                 value(float): cosine
        '''
        return self.word2vec_emb.cosine_sim(text1,text2,is_lac=True,is_only_words=False)
     
     def save_data(self,df,df_result,is_pre):
        '''
          description：
                      save results in database table
          parameter：
                  df(DataFrame)：
                    需要处理的文本数据
                  df_result(DataFrame):
                    计算文本相似度之后的结果数据
                  is_pre(Boolean):
                     1：表示预处理;0：表示非预处理
                 
        '''
        save_filed = ['key_word','_id_a','content_a',
                   '_id_b','content_b',
                   'sim_val','data_type','company','update_time']
        sysdate_str = get_sysdate('%Y-%m-%d')
        df_result['update_time'] = sysdate_str
        self.db_tools.save_data2mysql_from_df(
                df_result.loc[:, save_filed], self.result_table)
        raw_data_table = self.preprocessed_table if is_pre else self.process_table
        update_status_sql_template = 'update %s set `status` = %s, `update_time` = "%s" where `status` is null and `_id` in (%s) '
        _ids = '"%s"'%'","'.join(df["_id"].tolist())
        
        self.db_tools.update2mysql(update_status_sql_template %
                              (raw_data_table, '1',sysdate_str,_ids))
        logger.info("数据保存完成")
        
     def disambiguation(self,content,disambiguation_dict):
         for key,value in disambiguation_dict.items():
             #if re.findall(value,content):
                content = re.sub(value,key,content)
         return content
                 

     def  save_result(self,data_type,company=None):
         '''
            description：
                      calculate the text similarity without preprocessing
            parameter：
                  data_type(string):新建医院、标签
                  company(string): company(as xjp)                     
         '''
         condition_str = 'where `status` is null and data_type = "%s"'%data_type
         if company:
              condition_str += ' and company = "%s" '%company    
         sql = 'select * from %s %s '%(self.process_table,condition_str)
         df = self.load_data2df(sql)
         key_list_a = []
         id_list_a = []
         content_list_a = []
         id_list_b = []
         content_list_b = []
         data_type_list = []
         company_list = []
         sim_values = []
         for index,row in tqdm(df.iterrows()):
                _id = row['_id'] if row['_id'] else ''
                key_word = row['key_word']
                content_a = row['content_a']
                content_b = row['content_b']
                data_type = row['data_type']
                company   = row['company']
                key_list_a.append(key_word)
                id_list_a.append(_id)
                content_list_a.append(content_a)
                id_list_b.append(_id)
                content_list_b.append(content_b)
                data_type_list.append(data_type)
                company_list.append(company)
                content_a = self.disambiguation(content_a,self.new_hp_project_)
                content_b = self.disambiguation(content_b,self.new_hp_project_)
                sim_value = self.get_cosine_sim_value(content_a,content_b)
                sim_values.append(sim_value)
 
         #logger.info("处理完成key_word:%s"%(key_word))
         df_result = pd.DataFrame({'key_word':key_list_a,'_id_a':id_list_a,"content_a":content_list_a,
                         '_id_b':id_list_b,"content_b":content_list_b,                  "sim_val":sim_values,"data_type":data_type_list,"company":company_list})
         df_result.fillna("",inplace=True)
         #df_result['update_time']  =  sysdate_str
         self.save_data(df,df_result,is_pre=False)
                
                
     def save_result_preprocessed(self,data_type,company=None):
         '''
            description：需要预处理数据计算相似度
            parameter：
                  data_type(string): 如医联体、医共体
                  company(string): company(as xjp)      
            预处理数据表字段：
                _id:主键
                key_word:关键词（如医院）
                content:文本
                data_type:类型（医联体）
                company:公司（GE）
                update_time:
                status:
            
         '''
         
         
         condition_str = 'where `status` is null and data_type = "%s"'%data_type
         if company:
              condition_str += ' and company = "%s" '%company  
         sql = 'select * from %s %s '%(self.preprocessed_table,condition_str)
         df = self.load_data2df(sql)
         key_list_a = []
         id_list_a = []
         content_list_a = []
         key_list_b = []
         id_list_b = []
         content_list_b = []
         data_type_list = []
         company_list = []
         sim_values = []
         for h_index,key_word in enumerate(set(df['key_word'].tolist())):
            df_info = df[df['key_word']==key_word].loc[:,['key_word','_id','content','data_type','company']].reset_index()
            for index,row in tqdm(df_info.iterrows()):
                if len(df_info) == 1:
                        key_list_a.append(key_word)
                        id_list_a.append(row['_id'])
                        content_list_a.append(row['content'])
                        key_list_b.append(key_word)
                        id_list_b.append(row['_id'])
                        content_list_b.append(row['content'])
                        data_type_list.append(row['data_type'])
                        company_list.append(row['company'])
                        sim_values.append(1.0)
                else:
                    i_temp = index
                    while (i_temp+1) <= (len(df_info)-1):
                            key_list_a.append(key_word)
                            id_list_a.append(row['_id'])
                            content_list_a.append(row['content'])
                            next_record = df_info.loc[i_temp+1]
                            key_list_b.append(next_record['key_word'])
                            id_list_b.append(next_record['_id'])
                            content_list_b.append(next_record['content'])
                            content_a = row['content']
                            content_b = next_record['content']
                            #print("content_a:%s"%content_a)
                            #print("content_b:%s"%content_b)
                            sim_value = self.get_cosine_sim_value(content_a,content_b)
                            sim_values.append(sim_value)
                            data_type_list.append(row['data_type'])
                            company_list.append(row['company'])
                            i_temp +=1
                #print("处理%s数据完成：%s"%(hp,index))
            logger.info("处理完成key_word:%s"%(key_word))
         df_result = pd.DataFrame({'key_word':key_list_a,'_id_a':id_list_a,"content_a":content_list_a,
                         '_id_b':id_list_b,"content_b":content_list_b,                  "sim_val":sim_values,"data_type":data_type_list,"company":company_list})
         
         #df_result['update_time']  =  sysdate_str
         self.save_data(df,df_result,is_pre=True)

    