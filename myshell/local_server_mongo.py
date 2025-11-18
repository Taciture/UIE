"""
创建人：   蒋湘欣
创建时间： 2020/9/1 18:19
模块说明： 

"""
import pymongo

# 服务器mongoo地址
uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
    'dbuser', '!qaz2wsx', '221.215.48.85', 'Doctor_Medicine_Related_DB', 'Doctor_Medicine_Related_DB')
mongo_server35 = pymongo.MongoClient(uri)
db_server35 = mongo_server35.get_database("Doctor_Medicine_Related_DB")

# 本地mongo地址
mongo_local = pymongo.MongoClient("localhost", 27017)
db_local = mongo_local["db_fzw"]

# 拿到本地mongo的数据
# local_collection_data = db_server35['meeting_hwt'].find({'doctor_department': ''})
local_collection_data = db_local['doctor_fzw'].find()
# 将本地数据插入到服务器
db_server35['doctor_fzw'].insert(local_collection_data)

# 拿到数据库数据
# server_collection_data = db_server35['WanFang_Articles_info'].find()
# #将数据插入本地数据库
# db_local['WanFang_Articles_info_all'].insert(server_collection_data)
print('end')
#