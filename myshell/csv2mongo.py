"""
创建人：   蒋湘欣
创建时间： 2020/8/21 17:01
模块说明：

"""
# mongodb数据保存到excel
import pymongo
import xlrd
import json

# 连接mongodb数据库
uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
    'dbuser', '!qaz2wsx', '221.215.48.85', 'Doctor_Medicine_Related_DB', 'Doctor_Medicine_Related_DB')
client = pymongo.MongoClient(uri)
db = client["Doctor_Medicine_Related_DB"]
tableName = db['doctor_fzw']

data = xlrd.open_workbook('C:/Users/JC/Desktop/肺诊网.xlsx')
table = data.sheets()[0]
# 读取excel第一行数据作为存入mongodb的字段名
rowstag = table.row_values(0)
nrows = table.nrows
# ncols=table.ncols
# print rows
returnData = {}
for i in range(1, nrows):
    # 将字段名和excel数据存储为字典形式，并转换为json格式
    returnData[i] = json.dumps(dict(zip(rowstag, table.row_values(i))))
    # 通过编解码还原数据
    returnData[i] = json.loads(returnData[i])
    # print returnData[i]
    tableName.insert_one(returnData[i])
