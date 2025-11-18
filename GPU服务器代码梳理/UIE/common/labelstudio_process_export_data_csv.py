import pandas as pd
import json

if __name__ == '__main__':
    source_file = './labelstudio标注导出结果.csv'
    df_source = pd.read_csv(source_file)
    df_tmp = df_source.loc[:,['id','doctor_name','text','label','annotator','updated_at']]
    df_tmp.rename(columns={'text':'content','label':'values'},inplace=True)
    df_tmp = df_tmp[~df_tmp["values"].isnull()]
    df_tmp['values'] = df_tmp["values"].apply(json.loads)
    df_explode = df_tmp.explode("values")
    df_explode = df_explode.reset_index(drop=True)
    normalized_data = pd.json_normalize(df_explode["values"])
    df_result = pd.concat([df_explode, normalized_data], axis=1)
    df_result = df_result.drop(columns=["values"])
    df_result['labels'] = df_result['labels'].apply(lambda x : x[0])
    df_result = df_result.drop_duplicates()
    df_result = df_result.reset_index(drop=True)
    print(df_result)
    df_pivot = pd.pivot(df_result, index=['id','doctor_name','content','annotator','updated_at','start','end'], columns =['labels'], values="text")
    print(df_pivot)
    df_pivot.to_csv("./labelstudio标注转化结果.csv")