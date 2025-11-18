import pymongo

mongodb_host = "192.168.1.135"
mongodb_db = "Doctor_Medicine_Related_DB"
mongodb_user = "dbuser"
mongodb_pwd = "!qaz2wsx"
uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
    mongodb_user, mongodb_pwd, mongodb_host, mongodb_db, mongodb_db)
mongodb_conn = pymongo.MongoClient(uri)
db = mongodb_conn['Doctor_Medicine_Related_DB']
df = db['md_bidding_person'].find().limit(1000)
data_list = []
for item in df:
    data_dict = {}
    consult_content = item['consult_content']
    data_dict['bidding_content'] = consult_content
    data_dict['url'] = ""
    data_dict['bidding_title'] = ""
    data_list.append(data_dict)
db['bidding'].insert_many(data_list)
    