import sys
from tqdm import tqdm
import pandas as pd
import csv
sys.path.append('/opt/notebooks/notebooks/')
from IData.scene.common.check_hp_address import *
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
def init_chunk_(check_hp_address,path,is_csv,sheet_name,province):
    df_source = None
    if is_csv:
        df_source = pd.read_csv(path)
    else:
        df_source = pd.read_excel(path,sheet_name=sheet_name)
    #修改文档名称
    df_source.rename(columns={"编号":"num","别名":"hospital","标准名":"hospital_std","省份":"province","城市":"city","区县":"district","地址":"address"},inplace=True)
    df_source = df_source.drop_duplicates(subset=['address'], keep='first')
    df_source = check_hp_address._init_chunk(df_source.loc[:,["num","hospital","hospital_std","province","city","district","address"]],province)
    df_source.to_csv('./lookup_error/addr2addr_check/get_chunk/医院mapping_地址_get_chunk_%s.csv'%province,index=False)
        
def get_filter_list():
    filter_list = []
    # 做过标准名判断的数据不再判断
    df_filter_hp = pd.read_excel('./lookup_error/addr2addr_check/artificial/做过行与行标准名判定的数据_北京市.xlsx',sheet_name=0)
    df_filter_hp['q+t_std'] = df_filter_hp['query_hospital']+df_filter_hp['target_hospital']
    df_filter_hp['t+q_std'] = df_filter_hp['target_hospital']+df_filter_hp['query_hospital']
    filter_list.extend(df_filter_hp['q+t_std'].tolist())
    filter_list.extend(df_filter_hp['t+q_std'].tolist())
    # 做过别名判断的数据不再判断
    df_filter_hp = pd.read_excel('./lookup_error/addr2addr_check/artificial/做过行与行别名判定的数据_北京市.xlsx',sheet_name=0)
    df_filter_hp['q+t_alias'] = df_filter_hp['query_hospital']+df_filter_hp['target_hospital']
    df_filter_hp['t+q_alias'] = df_filter_hp['target_hospital']+df_filter_hp['query_hospital']
    filter_list.extend(df_filter_hp['q+t_alias'].tolist())
    filter_list.extend(df_filter_hp['t+q_alias'].tolist())
    filter_list = list(set(filter_list))
    return filter_list

def get_recall_hp_address(check_hp_address,province,TopN):   
#     path = './lookup_error/addr2addr_check/addr2addr_%s.xlsx'%province
#     init_chunk_(check_hp_address,path,is_csv=False,sheet_name=0,province=province)
    df_source = pd.read_csv('./lookup_error/addr2addr_check/get_chunk/医院mapping_地址_get_chunk_%s.csv'%province)
    df_source.fillna('',inplace=True)
    df_source = df_source.query("village!='' or road_no !='' or floor_no !='' or house_no !='' or cell_no !=''")
    df_query = df_source
    
    filter_list = get_filter_list()

    for i,r in tqdm(df_query.iterrows()):
       try:
        hospital_index = r['num']
        province = r['province']
        city = r['city']
        district = r['district']
        address = r['address']
        hospital_std=r['hospital_std']
        check_hp_address.get_recall_address(df_source = df_source,query_address=address,query_province=province,query_city=city,query_district=district,query_hospital_index=hospital_index,hospital_std=hospital_std)
       except Exception as err:
            print("Exception:%s"%err)
            print(address)

    df_result = pd.DataFrame({"query_address_index":check_hp_address.hospital_query_indexs,
                              "query_address":check_hp_address.hospital_querys,
                              "target_address_index":check_hp_address.hospital_target_indexs,
                              "target_address":check_hp_address.hospital_targets, 
                              "sim_val":check_hp_address.sim_vals})

    df_result= df_result[~df_result['target_address_index'].isin([''])]
    df_result['target_address_index'] = df_result['target_address_index'].astype(int)
    df_result = df_result.merge(df_source[['num','hospital','hospital_std']], left_on="query_address_index",right_on="num",how='inner', suffixes=('', '_query'))
    df_result = df_result.merge(df_source[['num','hospital','hospital_std']],left_on="target_address_index",right_on="num",how='inner', suffixes=('', '_target'))
#     print(df_result)
    df_result['q+t_std'] = df_result['hospital_std'] + df_result['hospital_std_target']
    df_result['t+q_std'] = df_result['hospital_std_target'] + df_result['hospital_std']
    df_result =  df_result[~df_result['q+t_std'].isin(filter_list)]
    df_result =  df_result[~df_result['t+q_std'].isin(filter_list)]
    df_result['q+t'] = df_result['hospital'] + df_result['hospital_target']
    df_result['t+q'] = df_result['hospital_target'] + df_result['hospital']
    df_result =  df_result[~df_result['q+t'].isin(filter_list)]
    df_result =  df_result[~df_result['t+q'].isin(filter_list)] 

    # TEST 20211204_jxx 设置辅助列去重A-B B-A
    df_result['sorted_row'] = df_result.apply(lambda row: ''.join(sorted([row['query_address'], row['target_address']])),axis=1)
    df_result.drop_duplicates(subset=['sorted_row'], inplace=True)
    # TEST 20211217_jxx 只取相似度为1的数据; 暂不排序
#     df_result.sort_values(['query_address','sim_val'],ascending=[1,0],inplace=True)
    df_result = df_result.query('sim_val==1')

    grouped = df_result.groupby(['q+t']).head(TopN)
    grouped = grouped.drop_duplicates(subset=['query_address_index','hospital','hospital_std','query_address','target_address_index','hospital_target','hospital_std_target','target_address','sim_val'], keep='first')
    grouped = grouped.loc[:,['query_address_index','hospital','hospital_std','query_address','target_address_index','hospital_target','hospital_std_target','target_address','sim_val']]
    grouped.to_csv('./lookup_error/addr2addr_check/result/医院mapping_结果_地址_%s.csv'%province,index=False)
    print("处理完成")


if __name__ == '__main__':   
    # 20211217_jxx_测试31省份
    for i,province in enumerate(provinces):
        if i == 27:
            check_hp_address = CheckHosptialAddress()
            print("省份:%s"%province)
            get_recall_hp_address(check_hp_address,province,TopN=1)
#     for province in provinces:
#         df_source = pd.read_excel('./lookup_error/std2std_check/std2std_%s.xlsx'%province,sheet_name=0)
#         province = df_source["省份"].values
#         get_recall_hp_alias(checkhp,province,TopN=1,is_init_chunk=is_init_chunk,df_source=df_source)

