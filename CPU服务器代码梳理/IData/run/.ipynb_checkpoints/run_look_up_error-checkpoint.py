import sys
from tqdm import tqdm
import pandas as pd
import csv
sys.path.append('/opt/notebooks/notebooks/')
from IData.scene.common.check_hospital import *
provinces = [
'山西省','河南省','云南省','上海市','贵州省','湖北省','山东省','江西省',
'浙江省','四川省','江苏省','辽宁省','湖南省','陕西省','新疆维吾尔自治区',
'海南省','黑龙江省','内蒙古自治区','安徽省','福建省','甘肃省','广西壮族自治区',
'吉林省','天津市','宁夏回族自治区','重庆市','河北省']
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
    province_ = ''
    for i,r in tqdm(df.iterrows()):
         province = r["省份"]
         province_ = province  
         city = r["城市"]
         district = r["区县"]
         query_hospital = r["别名"]
         target_hospital = r["标准名"]
         target_hospital = target_hospital.replace("_%s"%city,"")
         result,reason = checkhp.check_hospital(query_hospital,target_hospital,province)
         query_hospital_list.append(r["别名"])
         target_hospital_list.append(r["标准名"])
         result_list.append(result)
         reason_list.append(reason)
    df_result = pd.DataFrame({"别名":query_hospital_list,"标准名":target_hospital_list,"结果":result_list,"原因":reason_list})
    df_result.to_csv("./lookup_error/alias2std_check/医院mapping表数据_结果_%s.csv"%province_,index=False)
    
if __name__ == '__main__':
    checkhp = CheckHosptial()

#     for hosptial in hospitals:
#        print("hp:%s"%hosptial)
#        print(checkhp.check_hospital(hosptial[0],hosptial[1],"北京市"))
#        print("") 
    df_query = pd.read_excel('./lookup_error/alias2std_check/医院mapping表_上海市.xlsx',sheet_name=0)
    #print(list(set(df_query["省份"].values)))
    for province in list(set(df_query["省份"].values)):
    #for province in ['黑龙江省']:
           check_mapping_hospital(df_query.query(" 省份==@province "),checkhp) 
          
#     check_mapping_hospital(df_query,checkhp)
    #__init__source_df(lookuphp)
