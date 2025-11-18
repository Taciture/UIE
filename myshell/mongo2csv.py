"""
创建人：   蒋湘欣
创建时间： 2020/8/21 17:01
模块说明： 

"""
# mongodb数据保存到excel
import pymongo
import pandas as pd
import sys
import time

# 连接mongodb数据库
uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
    'dbuser', '!qaz2wsx', '221.215.48.85', 'Doctor_Medicine_Related_DB', 'Doctor_Medicine_Related_DB')
client = pymongo.MongoClient(uri)
db = client["Doctor_Medicine_Related_DB"]
table = db['ydsjy_article_info']

# article_title = ["酒后真言",
#                  "微访谈??渐冻人呼吸问题的防治与护理",
#                  "十大常见的草药以及建议用途",
#                  "各位朋友，请问我在哪里能买到无创通气呼吸机啊？",
#                  "电脑版笔画输入法和九宫格输入法",
#                  "我们需要什么？",
#                  "咳痰机呼吸机转让",
#                  "2019年9月6日签到记录贴",
#                  "硝烟弥漫的ALs",
#                  "全新吸痰器捐赠公示",
#                  "春天到了",
#                  "中医上体内湿气重怎样祛除？58养生论坛推荐",
#                  "大家好，我想知道......",
#                  "润肺止咳",
#                  "《慈母》",
#                  "2019年6月10日签到记录贴",
#                  "便宜转让飞利浦avaps呼吸机",
#                  "治疗咽痒咳嗽的小方法",
#                  "我用的缓解便秘的方法",
#                  "某电视剧中，诗人朗诵的诗",
#                  "2020年5月24日签到记录贴",
#                  "转",
#                  "清明时节悼故人",
#                  "2018年12月17日签到记录贴",
#                  "2019年11月9日签到记录贴",
#                  "2020年5月28日签到记录贴",
#                  "家用吸痰器的选择与使用",
#                  "2019年9月11日签到记录贴",
#                  "家园微博转发步骤",
#                  "PNAS:发现蛋白TDP-43位置异常",
#                  "比快",
#                  "谁有支持飞利浦dorma500的数据分析软件？",
#                  "伤心难过之后要坚强",
#                  "大鹏治疗护理随笔-4",
#                  "有太阳就有希望",
#                  "医改大幕拉开 12类大病纳入救助试点",
#                  "坚强的小草??送给长春的病友",
#                  "请教大家西安哪家医院给ALS病人做胃造瘘手术有经验？"]
# 加载数据到pandas  随机取
df = pd.DataFrame(list(table.aggregate([{'$sample': {'size': 500}}])))
# 截取
# lst = []
# for title in article_title:
#     data = list(table.find({'article_title': title}))
#     try:
#         for d in data:
#             lst.append(d)
#     except Exception as e:
#         print(e)
# df = pd.DataFrame(lst)
xls = sys.argv[2]
if str(xls).endswith('.xls'):
    pass
else:
    xls = str(xls) + '.xls'

df.to_excel('ydsjy_user_info_0901.xls', encoding='utf-8',index=False)
