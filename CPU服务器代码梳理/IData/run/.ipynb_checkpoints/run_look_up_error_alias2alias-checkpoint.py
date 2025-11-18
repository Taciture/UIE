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
    
def get_filter_list(province):
    df_filter_hp = pd.read_excel('./lookup_error/alias2alias_check/artificial/医院mapping_标准名_30省_整合_20211202.xlsx',sheet_name=0)
    df_filter_hp.rename(columns={"省份":"province"},inplace=True)
    df_filter_hp = df_filter_hp.query(' province==@province ')
    df_filter_hp = df_filter_hp[df_filter_hp['sim_val'].notnull()]
    df_filter_hp['q+t'] = df_filter_hp['query_hospital']+df_filter_hp['target_hospital']
    df_filter_hp['t+q'] = df_filter_hp['target_hospital']+df_filter_hp['query_hospital']
    filter_list = list(set(df_filter_hp['q+t'].tolist()))
    filter_list.extend(list(set(df_filter_hp['t+q'].tolist())))
    return filter_list

def get_recall_hp_alias(checkhp,province,TopN,is_init_chunk,df_source):
    if is_init_chunk:
#         df_source = pd.read_excel('./lookup_error/医院mapping验证思路(3)(1).xlsx',sheet_name='16K结果清单A (二次剔除)')
         # 20211130_jxx_修改初始化表
         #修改文档名称
        df_source.rename(columns={"编号":"num","别名":"hospital","标准名":"hospital_std","省份":"province","城市":"city","区县":"district"},inplace=True)
        df_source = df_source.query(" province==@province")
         #初始化source
        df_source = checkhp._init_chunk(df_source.loc[:,["num","hospital","hospital_std","province","city","district"]],province)
        df_source.to_csv('./lookup_error/alias2alias_check/get_chunk/医院mapping_别名_get_chunk_%s.csv'%province,index=False)
     #读取 初始化 文件   
    df_source = pd.read_csv('./lookup_error/alias2alias_check/get_chunk/医院mapping_别名_get_chunk_%s.csv'%province)
    df_query = df_source
    
    filter_list = get_filter_list(province)
    
#      df_filter_hp = pd.read_excel('./lookup_error/北京_标准名_人工确认正确清单_原始.xlsx',sheet_name=0)
#      df_filter_hp = df_filter_hp[df_filter_hp['sim_val'].notnull()]
     #df_filter_hp = pd.read_excel("./lookup_error/北京_标准名_人工确认正确清单.xlsx",sheet_name=0)
     #df_query =  df_query[~df_query['hospital_std'].isin(df_filter_hp['hospital_std'].tolist())]
     #df_query = df_query.query(" hospital=='中国航天科技集团公司第五研究院第五○二研究所门诊部' ")
#     if query:
#         df_query = df_query.query(" %s "%query)
    for i,r in tqdm(df_query.iterrows()):
       try:
        hospital_index = r['num']
        hospital = r['hospital']
        hospital_std=r['hospital_std']
        province = r['province']
        city = r['city']
        district = r['district']
        checkhp.get_recall_hospital_alias(df_source = df_source,query_hospital=hospital,query_province=province,query_city=city,query_district=district,hp_std=hospital_std,query_hospital_index=hospital_index)
       except Exception as err:
            print("Exception:%s"%err)
            print(hospital)
    df_result = pd.DataFrame({"query_hospital_index":checkhp.hospital_query_indexs,
                              "query_hospital":checkhp.hospital_querys,
                               "query_hospital_std":checkhp.hospital_std_,
                              "target_hospital_index":checkhp.hospital_target_indexs,
                              "target_hospital":checkhp.hospital_targets,
                              "target_hospital_std":checkhp.hospital_target_std,
                               "sim_val":checkhp.sim_vals})
    df_result['q+t'] = df_result['query_hospital_std'] + df_result['target_hospital_std']
    df_result['t+q'] = df_result['target_hospital_std'] + df_result['query_hospital_std']
    df_result =  df_result[~df_result['q+t'].isin(filter_list)]
    df_result =  df_result[~df_result['t+q'].isin(filter_list)]   
    df_source = df_source.loc[:,['num','hospital_std']]
    df_result.sort_values(['q+t','sim_val'],ascending=[1,0],inplace=True)
#     df_result.to_csv('./lookup_error/北京测试数据__16k结果_别名_前.csv',index=False)
#     df_result = pd.merge(df_result,df_source,left_on='query_hospital_index',right_on='num',how='inner')
#      df_result.sort_values(['query_hospital','sim_val'],ascending=[1,0],inplace=True)
#      grouped = df_result.groupby(['query_hospital']).head(TopN)
    
#     print(df_result)
#      grouped = df_result.groupby(['query_hospital']).head(TopN)
#      grouped = df_result.groupby(['hospital_std','target_hospital']).head(TopN)
    grouped = df_result.groupby(['q+t']).head(TopN)
    grouped = grouped.loc[:,['query_hospital_index',"query_hospital","query_hospital_std",'target_hospital_index',"target_hospital","target_hospital_std","sim_val"]]

    grouped.to_csv('./lookup_error/alias2alias_check/result/医院mapping_结果_别名_%s.csv'%province,index=False)
     #内存变量清除
    for x in locals().keys():
        del locals()[x]
    gc.collect()   
    print("处理完成")
    


if __name__ == '__main__':
    # 20211130_jxx_测试30省份
    for i,province in enumerate(provinces):
        if i == 22:
            checkhp = CheckHosptial()
            #是否初始化 拆分成分
            is_init_chunk = False
            df_source = pd.read_excel('./lookup_error/alias2alias_check/alias2alias_%s.xlsx'%province,sheet_name=0)
            province = df_source["省份"].values[0]
            print("省份:%s"%province)
            get_recall_hp_alias(checkhp,province,TopN=1,is_init_chunk=is_init_chunk,df_source=df_source)

#     df_source = pd.read_excel('./lookup_error/std2std_check/mapping_新疆维吾尔自治区.xlsx',sheet_name=0)
#     province = df_source["省份"].values[0]
#     get_recall_hp_alias(checkhp,province,TopN=1,is_init_chunk=is_init_chunk,df_source=df_source)

