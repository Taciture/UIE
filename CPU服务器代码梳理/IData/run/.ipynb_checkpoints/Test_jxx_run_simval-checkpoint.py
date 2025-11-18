import sys
from tqdm import tqdm
import pandas as pd
import csv
sys.path.append('/opt/notebooks/notebooks/')
from IData.utils.paddlehub_embedding  import Word2VecPaddleHub

if __name__ == '__main__':
    emb = Word2VecPaddleHub()
    emb.init_word2vec_v1_1()
    
    province_list= []
    hospital_index_list= []
    hospital_list= []
    query_address_list= []
    target_hospital_index_list= []
    target_hospital_list= []
    target_address_list= []
    sim_value_list= []
    sim_value_std_list= []
    sim_value_addr_list= []
    
    df_source = pd.read_excel('./医院mapping_标准名_还需判断_20211229.xlsx',sheet_name=0)
    df_query = df_source
    for i,r in tqdm(df_query.iterrows()):
        try:
            province = r['province']
            query_hospital_index = r['query_hospital_index']
            query_hospital = r['query_hospital']
            query_address = r['query_address']
            target_hospital_index = r['target_hospital_index']
            target_hospital = r['target_hospital']
            target_address = r['target_address']
            sim_value = r['sim_val']
            sim_value_std = emb.cosine_sim(query_hospital,target_hospital,is_lac=True,is_only_words=False)
            sim_value_addr = emb.cosine_sim(query_address,target_address,is_lac=True,is_only_words=False)
            if query_hospital.contains(target_hospital) or target_hospital.contains(query_hospital):
                sim_value_std = 1
            if query_address.contains(target_address) or target_address.contains(query_address):
                sim_value_addr = 1
            province_list.append(province)
            hospital_index_list.append(query_hospital_index)
            hospital_list.append(query_hospital)
            query_address_list.append(query_address)
            target_hospital_index_list.append(target_hospital_index)
            target_hospital_list.append(target_hospital)
            target_address_list.append(target_address)
            sim_value_list.append(sim_value)
            sim_value_std_list.append(sim_value_std)
            sim_value_addr_list.append(sim_value_addr)
        except Exception as err:
            print("Exception:%s"%err)
    df_result = pd.DataFrame({
                          "province":province_list,
                          "query_hospital_index":hospital_index_list,
                          "query_hospital":hospital_list,
                          "query_address":query_address_list,
                          "target_hospital_index":target_hospital_index_list,
                          "target_hospital":target_hospital_list,
                          "target_address":target_address_list,
                          "sim_val":sim_value_list, 
                          "sim_val_std":sim_value_std_list,
                          "sim_value_addr":sim_value_addr_list})
    df_result.to_csv('./lookup_error/医院mapping_标准名_还需判断(附相似度)_20211229.csv',index=False)