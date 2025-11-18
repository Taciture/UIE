# from detail_flow.server_mongo import connect_server,connect_local
import xlrd
import pandas as pd
import fool,re,pymongo

def connect_server():
    uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
        'dbuser', '!qaz2wsx', '192.168.1.135', 'Doctor_Medicine_Related_DB', 'Doctor_Medicine_Related_DB')
    client = pymongo.MongoClient(uri)
    db = client.get_database("Doctor_Medicine_Related_DB")
    return db

def connect_local():
    client = pymongo.MongoClient("localhost", 27017)
    db = client["Doctor_Medicine_Related_DB"]
    return db

"提取医院"
def deal_bidding(sign = 0,table = "",middle_table = ""):

    if sign == 0:
        db = connect_local()
    else:
        db = connect_server()

    df = db[table].find()
    data_list = []
    for item in df:
        bidding_content = item['bidding_title']
        words, ners = fool.analysis(str(bidding_content))
#         print(ners[0])
        org_list = []
        for s in (ners[0]):
            # print(s)
            if s[2] == 'org' :
                org = str(s[3])
                org_list.append(org)
        print("/".join(org_list))
        item['hospital'] = "/".join(org_list)
        data_list.append(item)
    db[middle_table].insert_many(data_list)

"分多条存储"
def deal_data(sign = 0,middle_table = "",result_table = ""):
    if sign == 0:
        db = connect_local()
    else:
        db = connect_server()
    # data = pd.read_excel(io, sheet_name=1)
    df = db[middle_table].find()
    list_data = []
    for x in df:
        # print(x[0])
        consult_content = x['bidding_content']
        url = x['url']
        bidding_title = x['bidding_title']
        
        person = list(set(str(x['hospital']).split("/")))
        # print(x[1])
        for i in person:
            # print(i)
            dict = {}
            dict['consult_content'] = consult_content
            dict['url'] = url
            dict['bidding_title'] = bidding_title
            dict['hospital'] = i
            list_data.append(dict)
    db[result_table].insert_many(list_data)
    "清除中间表"
    db[middle_table].drop()



if __name__ == '__main__':
    """
    参数 sign 0 ：本地连接 （默认值）  其它 ：服务器连接
         table : 输入表
         middle_table : 中间表 （不保留）
         result_table : 结果表
    """

    table = "bidding"
    middle_table = "md_bidding_hospital_bak"
    result_table = "md_bidding_hospital"
    deal_bidding(1,table,middle_table)
    deal_data(1,middle_table,result_table)
