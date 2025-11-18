import sys
from tqdm import tqdm
import pandas as pd
import csv
sys.path.append('/opt/notebooks/notebooks')
from IData.scene.common.check_hp_project import *
from IData.utils.db_util import *
from IData.utils.common_tools import *

class RunLookupProject():
    def __init__(self):
        self.provinces = [
        '山西省','河南省','云南省','上海市','贵州省','湖北省',
        '山东省','江西省','浙江省','四川省','江苏省',
        '辽宁省','湖南省','陕西省','新疆维吾尔自治区','海南省',
        '黑龙江省','内蒙古自治区','安徽省','福建省','甘肃省',
        '广西壮族自治区','吉林省','天津市','宁夏回族自治区','重庆市', 
        '河北省','北京市','广东省','青海省','西藏自治区']
        
        self.TopN = 3
        self.isDelta = True
        self.company = 'GE'
        self.data_type = '新建医院项目'
        self.sysdate_str = get_sysdate('%Y-%m-%d')
        self.preprocess_table = 'AI_TEXT_SIM_LOOKUP_PRE'
        self.process_table = 'AI_TEXT_SIM_LOOKUP_PROCESS'
        self.result_table = 'AI_TEXT_SIM_LOOKUP_RESULT'
        self.db_tools = DataBaseTools()
        self.condition_str = 'where `status` is null and data_type = "%s" and company = "%s" '% (self.data_type,self.company)
#         self.condition_str = 'where `key_word` = "RCC" and data_type = "%s" and company = "%s" '% (self.data_type,self.company)
        self.condition_str_ = 'where `status` = 1 and data_type = "%s" and company = "%s" '% (self.data_type,self.company)

    def get_recall_hp_project(self,check_hp_project,df_source,province):   
        # TEST_蒋湘欣_20220302 新增项目测试
        path = '/opt/notebooks/notebooks/IData/run'
        df_source = df_source.loc[:,["relation_id","content","province","city","hospital"]]
        if self.isDelta:
            df_source_chunk = pd.read_csv("%s/lookup_error/project_check_tmp/新建医院_标题_get_chunk_%s.csv"%(path,province))
            df_query = df_source
        else:
            df_source = check_hp_project._init_chunk(df_source,province)
            df_source.to_csv('%s/lookup_error/project_check_tmp/新建医院_标题_get_chunk_%s.csv'%(path,province),index=False)
            df_source_chunk = pd.read_csv("%s/lookup_error/project_check_tmp/新建医院_标题_get_chunk_%s.csv"%(path,province))  
            df_query = df_source_chunk
        df_source_chunk.fillna('',inplace=True)

        for i,r in tqdm(df_query.iterrows()):
           try:
            project_index = r['relation_id']
            project = r['content']
            province = r['province']
            city = r['city']
            hospital=r['hospital']
            check_hp_project.get_recall_project(df_source = df_source_chunk,query_project=project,query_province=province,query_city=city,query_project_index=project_index,hospital=hospital)
           except Exception as err:
                print("Exception:%s"%err)
                print(project)

        df_result = pd.DataFrame({"query_project_index":check_hp_project.project_query_indexs,
                                  "query_project":check_hp_project.project_querys,
                                  "target_project_index":check_hp_project.project_target_indexs,
                                  "target_project":check_hp_project.project_targets, 
                                  "sim_val":check_hp_project.sim_vals})

        # TEST 20211204_jxx 设置辅助列去重A-B B-A
        if not df_result.empty:
            df_result['sorted_row'] = df_result.apply(lambda row: ''.join(sorted([row['query_project'], row['target_project']])),axis=1)
            df_result.drop_duplicates(subset=['sorted_row'], inplace=True)
        df_result.sort_values(['query_project','sim_val'],ascending=[1,0],inplace=True)
        grouped = df_result.groupby(['query_project']).head(self.TopN)
        grouped = grouped.drop_duplicates(subset=['query_project_index','query_project','target_project_index','target_project','sim_val'], keep='first')
        grouped.drop_duplicates(subset=None,keep="first",inplace=True)
        grouped = grouped.loc[:,['query_project_index','query_project','target_project_index','target_project','sim_val']]
        df_result = grouped
        return df_result

    def run_info_main(self):  
        row_process_table = self.preprocess_table if self.isDelta else self.process_table
        condition_str = self.condition_str if self.isDelta else self.condition_str_
        sql = 'select * from %s %s '%(row_process_table,condition_str)
        df_delta =  self.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=sql)
        df_query = df_delta
        df_query.fillna('',inplace=True)
        provinces = list(set(df_query.province.tolist()))
        df_result_list = []
        for i,province in enumerate(provinces):
            if province not in [''] and province in self.provinces:
                print(province)
                lookuphp = CheckProject()
    #             lookuphp = CheckHosptialProject()
                df_result =  self.get_recall_hp_project(lookuphp,df_query.query(' province==@province'),province)
                if not df_result.empty:
                    df_result_list.append(df_result)
        df_result = pd.concat(df_result_list)
        _ids = '"%s"'%'","'.join(df_delta["relation_id"].astype(str).tolist())
        self.db_tools.save_data2mysql_from_df(df_result,  self.result_table,if_exists='replace')
        if self.isDelta:
            self.db_tools.update2mysql('update %s set `status` = %s, `update_time` = "%s" where `status` is null and `relation_id` in (%s) ' % ( self.preprocess_table, '1' , self.sysdate_str, _ids)) 
        
if __name__ == '__main__':
    rp = RunLookupProject()
    rp.run_info_main()
