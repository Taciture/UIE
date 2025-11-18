"""
@encoding : utf-8
@Author   : BarryZow
@Time     : 2019/8/6 14:04
@Notes    : 将mongo数据导出到redis

"""
from WanFang.utils.GetMongoConn import get_mongo_table
from WanFang.utils.GetRedisConn import getRedisClient


# 连接mongo数据库
t = get_mongo_table(False, 'paper_wf_detail_500W')
datas = t.find({}, {'_id': 0, 'url': 1})
i = 0
# 连接redis数据库
r = getRedisClient()
# redis_key名称
redis_key_name = 'WanFang:WanFang_author_articles_detail'
# 将数据存入到redis
for data in datas:
    i += 1
    r.lpush(redis_key_name, data['url'])
print(i)
count = r.llen(redis_key_name)
print("存入数据量为：", count)