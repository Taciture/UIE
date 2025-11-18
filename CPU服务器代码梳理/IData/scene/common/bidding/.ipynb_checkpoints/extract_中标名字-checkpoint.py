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

"提取人名"
def read_excel(sign = 0,table = "",middle_table = ""):
    if sign == 0:
        db = connect_local()
    else:
        db = connect_server()

    # filename = "E:\必联网招标数据.xlsx"
    # workbook = xlrd.open_workbook(filename=filename)
    # # 用索引取第一个工作薄
    # booksheet = workbook.sheet_by_index(0)
    # # 返回的结果集
    # for i in range(booksheet.nrows):
    #   print(booksheet.row_values(i)['会议内容'])
    # io = "E:\必联网招标数据_中标结果公告.xlsx"
    # data = pd.read_excel(io, sheet_name = 1)

    df = db[table].find()
#     print(df.count())
    reg = "[^\\u4e00-\\u9fa5]"
    data_list = []
    # for x in data['招标内容']:  //
    for item in df:
        # print(x)
        x = item['bidding_content']
        words, ners = fool.analysis(str(x))
        print(ners[0])
        person_list = []
        for s in (ners[0]):
            # print(s)
            if s[2] == 'person' :
                person = str(s[3])
                person =  re.sub(reg, "", person) #除杂
                if len(person) > 1:
                    person_list.append(person)
        item['bidding_content'] = str(x)
        item['person'] = "/".join(person_list)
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

        person = list(set(str(x['person']).split("/")))
        # print(x[1])
        for i in person:
            # print(i)
            dict = {}
            dict['consult_content'] = consult_content
            dict['url'] = url
            dict['bidding_title'] = bidding_title
            dict['person'] = i
            list_data.append(dict)
    db[result_table].insert_many(list_data)
    "清除中间表"
    db[middle_table].drop()



if __name__ == '__main__':
    """
    参数 sign 0 ：本地连接 （默认值） 其它 ：服务器连接
         table : 输入表
         middle_table : 中间表 （不保留）
         result_table : 结果表
    """

    table = "bidding"
    middle_table = "md_bidding_person_bak"
    result_table = "md_bidding_person_ceshi"

    read_excel(sign = 1,table = table,middle_table = middle_table)
    deal_data(sign = 1,middle_table = middle_table,result_table = result_table)