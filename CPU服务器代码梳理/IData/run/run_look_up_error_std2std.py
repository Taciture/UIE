import sys
from tqdm import tqdm
import pandas as pd
import csv
import gc
sys.path.append('/opt/notebooks/notebooks/')
from IData.scene.common.check_hospital import *
provinces = [
'山西省','河南省','云南省','上海市','贵州省','湖北省',
'山东省','江西省','浙江省','四川省','江苏省',
'辽宁省','湖南省','陕西省','新疆维吾尔自治区','海南省',
'黑龙江省','内蒙古自治区','安徽省','福建省','甘肃省',
'广西壮族自治区','吉林省','天津市','宁夏回族自治区','重庆市',
'河北省','北京市','广东省','青海省','西藏自治区']
# provinces = ['安徽省','福建省','甘肃省','广西壮族自治区',
# '吉林省','天津市','宁夏回族自治区','重庆市','河北省']
#provinces = ['重庆市']

def process_error():
  hospital_list = []
  province_list = []
  city_list = []
  district_list = []
  with open('../dictionary/hp_source/以岭数据范围内idata医院清单_.csv', 'r') as file:
    reader = csv.reader(file, delimiter='\t')  #if you have a csv file use comma delimiter
    for row in reader:
        hospital=''
        provnice=''
        city=''
        district=''
        if len(row) == 1:
           tmp =  row[0].split("\t")
           hospital=tmp[0]
           province=tmp[1]
           city=tmp[2]
           district=tmp[3]
        else:
           hospital=row[0]
           province=row[1]
           city=row[2]
           district=row[3]
        hospital_list.append(hospital)
        province_list.append(province)
        city_list.append(city)
        district_list.append(district)
  df = pd.DataFrame({"hospital":hospital_list,"province":province_list,"city":city_list,"district":district_list})
  df.to_csv("../dictionary/hp_source/以岭数据范围内idata医院清单_new.csv",index=False)
  print(df)
def __init__source_df(lookuphp):
    #df = pd.read_csv('../dictionary/hp_source/idata库医院别名_20211025.xlsx')
    df = pd.read_excel('../dictionary/hp_source/idata库医院别名_20211025.xlsx',sheet_name=0)
    for province in provinces:
        df_temp = df.query(" province==@province ")
        print("%s 初始化开始"%province)
        df_source = lookuphp.get_source_df_province(df_temp,province)
        print("%s 初始化结束"%province)
        df_source.to_csv('../dictionary/hp_source/source_hp_%s.csv'%province,index=False)
        print("%s 保存结果结束"%province)
def lookup_province(lookuphp,province):
    df_query = pd.read_excel('./lookup_doc/以岭匹配不到的医院清单 - 副本.xlsx',sheet_name=0)
    df_query.fillna('',inplace=True)
    df_source = pd.read_csv('../dictionary/hp_source/source_hp_%s.csv'%province)
    df_query  = df_query.query(" province==@province  ")
    for i,r in tqdm(df_query.iterrows()):
        hospital = r['hospital']
        #province = r['province']
        city = r['city']
        lookuphp.get_recall_hospital(df_source = df_source,query_hospital=hospital,query_province=province,query_city=city)
    df_result = pd.DataFrame({"query_hospital":lookuphp.hospital_querys,
                                      "target_hospital":lookuphp.hospital_targets,
                                      "sim_val":lookuphp.sim_vals})
    print(df_result)
    
    #df_result.to_csv('./lookup_result/query_hp_result_%s.csv'%province,index=False)
    return df_result
def get_data_head(topN):
    df_result = pd.read_csv('./lookup_result/query_hp_result_new.csv')
    df_result.sort_values(['query_hospital','sim_val'],ascending=[1,0],inplace=True) 
    grouped = df_result.groupby(['query_hospital']).head(topN)
    grouped = grouped.drop_duplicates(subset=['query_hospital','target_hospital','sim_val'], keep='first')
    grouped.drop_duplicates(subset=None,keep="first",inplace=True)
    print(grouped)
    grouped.to_csv("./lookup_result/query_hp_result_head%s_new.csv"%topN,index=False)
    
def check_mapping_hospital(df,checkhp):
    result_list = []
    reason_list = []
    query_hospital_list = []
    target_hospital_list = []
    province_list = []
    city_list = []
    district_list = []
    for i,r in tqdm(df.iterrows()):
         province = r["省份"]
         city = r["城市"]
         district = r["区县"]
         query_hospital = r["别名"]
         target_hospital = r["标准名"]
         target_hospital = target_hospital.replace("_北京市","")
         result,reason = checkhp.check_hospital(query_hospital,target_hospital,province)
         query_hospital_list.append(r["别名"])
         target_hospital_list.append(r["标准名"])
         province_list.append(province)
         city_list.append(city)
         district_list.append(district)
         result_list.append(result)
         reason_list.append(reason)
    df_result = pd.DataFrame({"hospital_a":query_hospital_list,"hospital_b":target_hospital_list,"result":result_list,"reason":reason_list,"province":province_list,"city":city_list,"district":district_list})
    df_result.to_csv("./lookup_error/北京测试数据_结果.csv",index=False)
    df_query  = df_source

    
def get_recall_hp(checkhp,province,TopN,df_source):
       #修改文档名称
#        df_source.rename(columns={"编号":"num","别名":"hospital_alias","标准名":"hospital","省份":"province","城市":"city","区县":"district"},inplace=True)
       #过滤省份
       df_source = df_source.query(' province==@province ')
       df_source = df_source.drop_duplicates(subset=['hospital'], keep='first')
# # #      #初始化source
#        df_source = checkhp._init_chunk(df_source.loc[:,["num","hospital","province","city","district"]],province)
#        df_source.to_csv('./lookup_error/std2std_check/get_chunk/hospital_yiling/标准名_get_chunk_%s.csv'%province,index=False)
#        df_source_chunk = pd.read_csv('./lookup_error/std2std_check/get_chunk/hospital_yiling/标准名_get_chunk_%s.csv'%province)
#        # 临时新增
#        df_source.to_csv('./lookup_error/std2std_check/get_chunk/临时_标准名_get_chunk_%s.csv'%province,index=False)
       df_source_chunk = pd.read_csv('./lookup_error/std2std_check/get_chunk/hospital_yiling/标准名_get_chunk_%s.csv'%province)
       # TEST_蒋湘欣_20220117 指定标准名测试
#        df_query  = df_source_chunk
       df_query  = df_source
    
       for i,r in tqdm(df_query.iterrows()):
           try:
            hospital_index = r['num']
            hospital = r['hospital']
            province = r['province']
            city = r['city']
            district = r['district']
            checkhp.get_recall_hospital(df_source = df_source_chunk,query_hospital=hospital,query_province=province,query_city=city,query_district=district,query_hospital_index=hospital_index,query_hospital_std=None)
           except Exception as err:
                print("Exception:%s"%err)
                print(hospital)
       df_result = pd.DataFrame({"query_hospital_index":checkhp.hospital_query_indexs,
                              "query_hospital":checkhp.hospital_querys,
                              "target_hospital_index":checkhp.hospital_target_indexs,
                              "target_hospital":checkhp.hospital_targets,
                              "sim_val":checkhp.sim_vals,
                              "备注":checkhp.is_contained})
       
       # TEST_蒋湘欣_20211204 设置辅助列去重A-B B-A
       if not df_result.empty:
           df_result['sorted_row'] = df_result.apply(lambda row: ''.join(sorted([row['query_hospital'], row['target_hospital']])),axis=1)
           df_result.drop_duplicates(subset=['sorted_row'], inplace=True)
    
       df_result.sort_values(['query_hospital','sim_val'],ascending=[1,0],inplace=True)
       grouped = df_result.groupby(['query_hospital']).head(TopN)
       grouped = grouped.drop_duplicates(subset=['query_hospital_index','query_hospital','target_hospital_index','target_hospital','sim_val'], keep='first')
       grouped.drop_duplicates(subset=None,keep="first",inplace=True)
       grouped = grouped.loc[:,['query_hospital_index','query_hospital','target_hospital_index','target_hospital','sim_val','备注']]
#        grouped.to_csv('./lookup_error/std2std_check/result/医院mapping表_标准名_%s.csv'%province,index=False)
       print("处理完成")
       #内存变量清除
       for x in locals().keys():
           del locals()[x]
       gc.collect() 
       # TEST_蒋湘欣_20220117 指定标准名测试 输出到临时表
       df_result = grouped
       return df_result

if __name__ == '__main__':
    TopN = 5
    df_target = pd.read_excel('./lookup_error/std2std_check/医院算法相似度_20220528_多的.xlsx',sheet_name=0)
#     for province in list(set(df_source["省份"].values)):
    for i,province in enumerate(provinces):
        print("省份:%s"%province)
        #标准名 召回 （逐一查错）
        checkhp = CheckHosptial()
        get_recall_hp(checkhp,province,TopN=TopN,df_source=df_target)
        
#     # TEST_蒋湘欣_20220117 临时跑新增匹配标准名需求
#     df_query = pd.read_excel('./lookup_error/std2std_check/医院算法相似度_20220529.xlsx',sheet_name=0)
# #     df_query.fillna('',inplace=True)
#     df_query.fillna('',inplace=True)
#     provinces = list(set(df_query.province.tolist()))
# #     print(provinces)
#     df_result_list = []
#     for i,province in enumerate(provinces):
#         if province not in ['','香港特别行政区','澳门特别行政区','台湾省']:
#             print(province)
#             checkhp = CheckHosptial()
#             df_result = get_recall_hp(checkhp,province,TopN,df_query)
# #             print(df_result)
#             if not df_result.empty:
#                 df_result.to_csv('./lookup_result/以岭医院_匹配_结果_%s_20220529.csv' % province,index=False)
#                 df_result_list.append(df_result)
#     df_result = pd.concat(df_result_list)
#     df_result.to_csv('./lookup_result/以岭医院_匹配_结果_20220529.csv',index=False)



