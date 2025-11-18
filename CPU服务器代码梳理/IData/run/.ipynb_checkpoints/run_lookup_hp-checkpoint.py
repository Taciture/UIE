import sys
from tqdm import tqdm
import pandas as pd
import csv
import gc
sys.path.append('/opt/notebooks/notebooks/')
from IData.scene.common.check_hospital import *
from IData.utils.db_util import *
from IData.utils.common_tools import *

class RunLookupHospital():
    def __init__(self,isDelta = False, TopN = 3):
        self.provinces = [
        '山西省','河南省','云南省','上海市','贵州省','湖北省',
        '山东省','江西省','浙江省','四川省','江苏省',
        '辽宁省','湖南省','陕西省','新疆维吾尔自治区','海南省',
        '黑龙江省','内蒙古自治区','安徽省','福建省','甘肃省',
        '广西壮族自治区','吉林省','天津市','宁夏回族自治区','重庆市', 
        '河北省','北京市','广东省','青海省','西藏自治区']
        
        self.TopN = TopN
        self.isDelta = isDelta
        self.db_tools = DataBaseTools()
        self.preprocess_table= 'AI_TEXT_SIM_HOSPITAL_PRE'#Query
        self.process_table = 'AI_TEXT_SIM_HOSPITAL_PROCESS'#Target
        self.chunk_table = 'AI_TEXT_SIM_HOSPITAL_CHUNK'#
        self.result_table = 'AI_TEXT_SIM_HOSPITAL_RESULT'
        
    def _init_chunk(self,checkhp, df, province, data_type):
        df_source = checkhp._init_chunk(df,province)
        self.db_tools.save_data2mysql_from_df(df_source, self.chunk_table, if_exists = 'append')
        _ids = '"%s"'%'","'.join(df_source["_id"].astype(str).tolist())
        self.db_tools.update2mysql('update %s set `is_chunk` = %s where `data_type` = "%s" and `_id` in (%s)' % ( self.preprocess_table, '1' , data_type, _ids)) 
    
    def get_recall_hp(self,checkhp, df_source, province):
        df_query = df_source.loc[:,["_id","hospital","province","city","district","data_type","company","keywords","update_time"]]
        # 将query拆分并存入mysql以作调试
        if df_query['data_type'].values[0] == 'query':
            self._init_chunk(checkhp,df_query,province,'query')
        if not self.isDelta:
            sql_target = 'select * from %s where is_chunk is null and province = "%s" and data_type != "query"'%(self.preprocess_table, province)
            df_target =  self.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=sql_target)
            df_target = df_target.loc[:,["_id","hospital","province","city","district","data_type","company","keywords","update_time"]]
            df_target.fillna('',inplace=True)
            self._init_chunk(checkhp,df_target,province,df_query['data_type'].values[0])
        sql_target_chunk = 'select * from %s %s and province = "%s" and data_type != "query"'%(self.chunk_table,self.condition_str,province)
        df_target_chunk =  self.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=sql_target_chunk)
        df_target_chunk.fillna('',inplace=True)

        for i,r in tqdm(df_query.iterrows()):
            try:
                hospital_index = r['_id']
                hospital = r['hospital']
                province = r['province']
                city = r['city']
                district = r['district']
                checkhp.get_recall_hospital(df_source = df_target_chunk,query_hospital=hospital,query_province=province,query_city=city,query_district=district,query_hospital_index=hospital_index,query_hospital_std=None)
            except Exception as err:
                print("Exception:%s"%err)
                print(hospital)
        df_result = pd.DataFrame({"query_content_index":checkhp.hospital_query_indexs,
                              "query_content":checkhp.hospital_querys,
                              "target_content_index":checkhp.hospital_target_indexs,
                              "target_content":checkhp.hospital_targets,
                              "sim_val":checkhp.sim_vals,
                              "company":self.company,
                              "keywords":self.keywords,
                              "update_time":self.update_time,
                              "remark":checkhp.is_contained})

#         # TEST_蒋湘欣_20211204 设置辅助列去重A-B B-A
#         if not df_result.empty:
#             df_result['sorted_row'] = df_result.apply(lambda row: ''.join(sorted([row['query_content'], row['target_content']])),axis=1)
#             df_result.drop_duplicates(subset=['sorted_row'], inplace=True)
        df_result.sort_values(['query_content','sim_val'],ascending=[1,0],inplace=True)
        grouped = df_result.groupby(['query_content']).head(self.TopN)
        grouped = grouped.drop_duplicates(subset=['query_content_index','query_content','target_content_index','target_content','sim_val'], keep='first')
        grouped.drop_duplicates(subset=None,keep="first",inplace=True)
        grouped = grouped.loc[:,['query_content_index','query_content','target_content_index','target_content','sim_val','company','keywords','update_time','remark']]
        
        print("处理完成")
        #内存变量清除
        for x in locals().keys():
            del locals()[x]
        gc.collect() 
        df_result = grouped
        return df_result

    def run_info_main(self):
        # 初始化query数据集
        sql_query = 'select * from %s where `status` is null and data_type != "target"'%(self.preprocess_table)
        df_query =  self.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=sql_query)
        df_query.fillna('',inplace=True)
        # 定义类变量 (暂无多批同时跑的需求, 后续可优化)
        self.company = df_query['company'].values[0]
        self.keywords = df_query['keywords'].values[0]
        self.update_time = df_query['update_time'].values[0]
        if not self.isDelta:
            self.condition_str = 'where keywords = "%s" and company = "%s" and update_time = "%s" '% (self.keywords,self.company, self.update_time)
        else: 
            # 必要时可以通过此sql在增量情况下自行指定target集合
            self.condition_str = 'where keywords = "%s" and company = "%s" and update_time = "%s" '% (self.keywords,self.company, self.update_time)
#             self.condition_str = 'where keywords = "%s" and company = "%s" and update_time = "20230418"'% (self.keywords,self.company)
        
        provinces = list(set(df_query.province.tolist()))
        df_result_list = []
        for i,province in enumerate(provinces):
            if province not in ['']:
                print(province)
                checkhp = CheckHosptial()
                df_result = self.get_recall_hp(checkhp, df_query.query(' province==@province'), province)
                if not df_result.empty:
                    df_result_list.append(df_result)
                self.db_tools.save_data2mysql_from_df(df_result,  self.result_table, if_exists='append') 
                self.db_tools.update2mysql('update %s set `status` = %s %s and `status` is null and province ="%s"' % ( self.preprocess_table, '1' , self.condition_str, province)) 
                
#         df_result = pd.concat(df_result_list)
#         self.db_tools.update2mysql('delete from %s %s' % ( self.result_table, self.condition_str)) 
#         self.db_tools.save_data2mysql_from_df(df_result,  self.result_table, if_exists='append')
        # 最终完成修改状态
#         self.db_tools.update2mysql('update %s set `status` = %s %s and `status` is null' % ( self.preprocess_table, '1' , self.condition_str)) 
        self.db_tools.update2mysql('insert into %s select * from %s where `status` = "1"' % ( self.process_table, self.preprocess_table)) 
        self.db_tools.update2mysql('delete from %s where `status` = "1"' % (self.preprocess_table)) 
        
        '''
        测试还原表:
        insert into AI_TEXT_SIM_HOSPITAL_PRE 
        select * from AI_TEXT_SIM_HOSPITAL_PROCESS WHERE update_time = '20230303';

        update AI_TEXT_SIM_HOSPITAL_PRE set `status`= null;
        update AI_TEXT_SIM_HOSPITAL_PRE set `is_chunk`= null;

        delete from AI_TEXT_SIM_HOSPITAL_RESULT WHERE update_time = '20230303';
        delete from AI_TEXT_SIM_HOSPITAL_PROCESS WHERE update_time = '20230303';
        delete from AI_TEXT_SIM_HOSPITAL_CHUNK WHERE update_time = '20230303';
        '''
    
if __name__ == '__main__':
    rh = RunLookupHospital()
    rh.run_info_main()
    print("程序运行结束")



