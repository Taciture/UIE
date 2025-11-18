#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time : 2021/1/4 9:42
# @Author ：name
# @File : doctor_title.py

import pymongo
import pandas as pd
from pandas import ExcelWriter
import re
import random
import logging
import logging.config
from tqdm import tqdm
#import fool


"""
规则 -- 新 2019.12.12

inf = [u'外籍院士',u'院士', u'长江学者', u'千人计划',u'杰出青年', u'百人计划',u'国务院政府特殊津贴',u'首席科学家',
               u'国务院特殊津贴',u'政府特殊津贴',u'特殊政府津贴',u'突出贡献政府津贴',u'国务院津贴',u'军队特殊人才津贴',
               u'院院长',u'所所长',u'终身教授',u'评审专家',u'领军人才']

学术头衔 判断学术能力是否满分的依据之一，具体判断规则及相关关键词如下：
一、简介中包含以下关键词的医生，学术能力为满分
（1）外籍院士：提取包含“外籍院士”关键词的短语；
（2）国家院士：提取包含“院士”关键词的短语；
（3）长江学者：提取包含“长江学者”关键词的短语；
（4）千人计划：提取包含“千人计划”关键词的短语；
（5）杰出青年：提取包含“杰出青年”关键词的短语；
 “973”首席科学家：提取包含“首席科学家”关键词的短语；/////
（6）院长/所长/终身教授：提取包含“院院长/所所长/终身教授/评审专家/领军人才/”关键词的短语；  ///////
（8）百人计划：提取包含“百人计划”关键词的短语；
（9）国务院政府特殊津贴（国务院特殊津贴/政府特殊津贴）：提取包含“国务院政府特殊津贴/国务院特殊津贴/政府特殊津贴/特殊政府津贴/突出贡献政府津贴/国务院津贴/军队特殊人才津贴”关键词的短语；
（7）省级：提取同时包含省级标志词和“骨干/人才/带头人/学者/特殊津贴/开拓者”的短语 以及 国家；
省级标志词：省、山东、江苏、上海、浙江、安徽、福建、江西、广东、广西、海南、河南、湖南、湖北', u'北京、天津、河北、山西、内蒙古、宁夏、青海、陕西、甘肃、新疆、四川、贵州、云南、重庆、西藏、辽宁、吉林、黑龙江、香港、澳门、台湾
排除包含关键词的短语：项目、分会、人才引进、委员会、学习、擅长、从事、毕业、主治、兼职、课题、师从（需要判断和关键词的前后顺序）

"""

"""
保留‘骨干/人才/带头人/学者/开拓者’结尾的词
去掉院长、所长（行政职务里有的）
 --20211021
"""

class DoctorTitle(object):
    mongodb_host = "192.168.1.135"
    mongodb_db = "Doctor_Medicine_Related_DB"
    mongodb_user = "dbuser"
    mongodb_pwd = "!qaz2wsx"

    # 外籍标志词
    internation = ['世界', '亚太', '亚洲', '国际', u'日本', '新加坡', '印尼', '韩国', '澳大利亚', '美国',
                   '法国', '英国', '德国', '比利时', '瑞士', '瑞典',
                   '加拿大', '墨西哥', '荷兰']
    # 国家标志词
    national = [u'中国', u'中华', u'全国', u'国家', u'华夏', u'中央']
    # 省标志词
    province = [u'市', u'省', u'山东', u'江苏', u'上海', u'浙江', u'安徽', u'福建', u'江西', u'广东', u'广西', u'海南', u'河南',
                u'湖南', u'湖北', u'北京', u'天津', u'河北', u'山西', u'内蒙古', u'宁夏', u'青海', u'陕西', u'甘肃',
                u'新疆', u'四川', u'贵州', u'云南', u'重庆', u'西藏', u'辽宁', u'吉林', u'黑龙江', u'香港', u'澳门', u'台湾']
   
    def get_mongo_conn(self):
        uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1"%(self.mongodb_user,self.mongodb_pwd,self.mongodb_host,self.mongodb_db,self.mongodb_db)
        mongodb_conn = pymongo.MongoClient(uri)
        return mongodb_conn

    def random_int_list(self,start=0, stop=80000, length=1000):
        start, stop = (int(start), int(stop)) if start <= stop else (int(stop), int(start))
        length = int(abs(length)) if length else 0
        random_list = []
        for i in range(length):
            random_list.append(random.randint(start, stop))
        return random_list

    def read_mongo_for_view(self,col='doctor_academic_yiling_title_20210106_test',query={},count = 0):
        mongodb_conn = self.get_mongo_conn()
        #print('return mongo_conn')
        db = mongodb_conn['Doctor_Medicine_Related_DB']
        #print('return db')
        for i in db[col].find():
            if len(i['label_words'])==0:
                continue
            # print(i['pract_experien_all'])
            #print(i['doctor_name'],' :',i['label_words'])
        # df = pd.DataFrame(list(db[col].find({'update_time':'20201113'})))
        mongodb_conn.close()
        # return df

    def read_mongo_academic2df(self,col='doc_yiling_main_info',query={},db = "",limit_num=0,skip_num=0):
        df = pd.DataFrame(list(db[col].find(query).limit(limit_num).skip(skip_num)))
        return df

#     def read_mongo_academic2excel(self,start=0,stop=80000,length=10000,col='doctor_academic_yiling_title_20210106_test',excel_path='./doctor_title.xlsx'):
#         mongodb_conn = self.get_mongo_conn()
#         #print('return mongo_conn')
#         db = mongodb_conn['Doctor_Medicine_Related_DB']
#         int_list = self.random_int_list(start,stop,length)
#         temp = list(db[col].find())
#         temp_list = []
#         for i in int_list:
#             temp_list.append(temp[i])
#         df = pd.DataFrame(temp_list)
#         mongodb_conn.close()
#         with ExcelWriter(excel_path) as writer:
#             df.to_excel(writer)
        #print('excel finished')

    def replace_punctuation(self,str_):
        result=str(str_).replace(" ","，").replace('  ','，').replace('　　','，').replace("    ","，").replace('、','，').replace("\n","，").replace("；","，").replace(",","，").replace("：","，").replace(":","，").replace("。","，").replace(".","，").replace(";","，").replace("<br>","，").replace("<bbr>","，").replace("&#34","").replace('/','￥')
        return result

    def words_join(self,list=['']):
        return "|".join(list)

    def deal_phrase(self,str,doctor_name):
        # TODO "百千万人才工程" 舍
        # TODO 排除包含关键词的短语：项目、分会、人才引进、委员会、学习、擅长、从事、毕业、主治、兼职、课题、师从
        #TODO 国务院政府特殊津贴 加项
        #TODO inf 3 已修改


        #infex = ['项目','分会','人才引进','委员会','学习','擅长','从事','毕业','主治','兼职','课题','院长助理']
        "需要排除的词"
        infex = ['项目', '分会', '人才引进', '学习', '擅长', '从事', '毕业', '主治', '兼职', '课题', '院长助理','所长助理','带头人助理','科研助理' ]
        infex_re = self.infex_re
        "包含的词"
        inf = [u'外籍院士', u'院士', u'长江学者', u'千人计划', u'百人计划', u'首席科学家', u'国务院政府特殊津贴',
               u'国务院特殊津贴', u'政府特殊津贴', u'特殊政府津贴', u'突出贡献政府津贴', u'国务院津贴', u'国务院特殊贡献津贴',
               u'军队特殊人才津贴',  u'终身教授', u'评审专家', u'领军人才', u'突出贡献专家', u'专家库专家',
               u'命审题专家', u'命题专家', u'国家自然基金评委', u'国家教委学位评委', u'资格认定专家', u'国家专利', u'奖评委',
               u'名医', u'数据库专家', u'授课专家', u'委员会专家', u'委员会医疗专家', u'函审专家', u'鉴定专家', u'保健专家',
               u'继承人', u'评议专家', u'审评专家', u'高评专家', u'科技专家']

        inf_re = self.words_join(inf)
        

        "适用于 省、市"
        inf3 = [u'骨干',u'人才',u'带头人',u'学者',u'特殊津贴',u'开拓者','先进个人',u'杰出青年']
        inf3_re = self.words_join(inf3)

        "适用于 国家"
        inf4 = [u'骨干', u'人才', u'带头人', u'学者', u'开拓者',u'杰出青年']
        inf4_re = self.words_join(inf4)

        "需要以这些词结尾"
        inf5 = ['骨干', '人才', '带头人', '学者', '开拓者']
        inf5_re = self.words_join(inf5)

        internation_re = self.words_join(self.internation)
        national_re = self.words_join(self.national)
        province_re = self.words_join(self.province)

        inf_s = []

        str_temp = str.split("，")
        "去重"
        contents = dict()
        for str_ in str_temp:
            str_ = str_.replace('$%', ' ')
            contents[str_] = str_
        for s_ in contents:
             s_ = s_.strip()
            #短语需要排除掉一些词
             if not re.findall(infex_re,s_):
                 is_index = s_.find('师从')
                 if re.findall(inf_re,s_):
                     word = re.findall(inf_re,s_)
                     word_index = s_.find(word[0])
                     # 不包含 师从
                     if is_index == -1:
                         inf_s.append(s_)
                     else:
                         if is_index > word_index:
                            inf_s.append(s_)
                 if re.findall(inf4_re,s_) and re.findall(national_re,s_):
                     word_4 = re.findall(inf4_re, s_)
                     word_index_4 = s_.find(word_4[0])
                     if (re.findall(inf5_re, s_) and s_.endswith(word_4[0])) or not re.findall(inf5_re, s_):
                         if is_index == -1:
                             inf_s.append(s_)
                         else:
                             if is_index > word_index_4:
                                inf_s.append(s_)


                 if re.findall(inf3_re,s_) and re.findall(province_re,s_):
                     word_3 = re.findall(inf3_re, s_)
                     word_index_3 = s_.find(word_3[0])
                     if (re.findall(inf5_re, s_) and s_.endswith(word_3[0])) or not re.findall(inf5_re, s_):
                         if is_index == -1:
                             inf_s.append(s_)
                         else:
                             if is_index > word_index_3:
                                inf_s.append(s_)

        inf_s = list(set(inf_s))
        label_result = []
        for i in inf_s:
            if '院士' in i and len(i) > 2:
                continue
            if '教授' in i and '师承' in i:
                continue
            if '教授' in i and '拜' in i and '师' in i:
                continue
            if '教授' in i and '从师' in i:
                continue
            if '教授' in i and '恩师' in i:
                continue
            if '教授' in i and '指导' in i:
                continue
            if '名医' in i and '知名医院' in i:
                continue
            if '教授' in i:
                if '特聘' in i or '终身' in i:
                    i = i
                elif doctor_name in i:
                    i = i
                else:
                    continue
            if '学者' in i and len(i) == 2:
                continue
            if '取得了' in i:
                continue
            if '培养' in i:
                continue
            if '培训' in i:
                continue
            if '导师' in i:
                continue
            if '认可' in i:
                continue
            if '尖端的' in i:
                continue
            if '辈出' in i:
                continue
            if '愈合' in i:
                continue
            if '终身教授' in i:
                i = i.replace('男','')
                i = i.replace('女','')
            if '是' in i and i.index("是") == 0:
                i = i[1:]
            if '骨干骨折' in i:
                continue
            if "为" in i and i.index("为") == 0:
                i = i[1:]
            if '和' in i and i.index('和') == 0:
                i = i[1:]
            if "被评为" in i:
                index = i.index('被评为')
                i = i[index+3:]
            if '评选为' in i:
                index = i.index('评选为')
                i = i[index+3:]
            if "担任" in i:
                index = i.index('担任')
                i = i[index+2:]
            if '作为' in i and i.index('作为') == 0:
                index = i.index('作为')
                i = i[index+2:]
            if '做为' in i and i.index('做为') == 0:
                index = i.index('做为')
                i = i[index+2:]
            if '成为' in i:
                index = i.index('成为')
                i = i[index+2:]
            if "并" in i and i.index('并') == 0:
                i = i[1:]
            if '获' in i and i.index('获') == 0:
                if '获得' in i and i.index("获得") == 0:
                    i = i[2:]
                else:
                    i = i[1:]
            if '《' in i or '》' in i:
                if '评审专家' not in i:
                    continue
            if '人才' in i:
                if '人才' != i[-2:]:
                    continue
            if '名医' in i:
                if '全国' not in i:
                    continue
            if '继承人' in i:
                if '全国' not in i:
                    continue
            if '院长' in i:
                continue
            if '所长' in i:
                continue
            if '先进个人' in i:
                continue
            if '访问学者' in i:
                continue
            i = i.replace('代表性论著','')
            i.strip()
            label_result.append(i)


        label_ = "/".join(label_result)
        #print(label_)
        return label_


    def process(self,input_table="",query = {},output_table = "",db="",limit_num=0,skip_num=0):

        #主数据表
        df = self.read_mongo_academic2df(col=input_table,query=query,db=db,limit_num=limit_num,skip_num=skip_num)
        record_list = []
        count = 1
        for index, row in tqdm(df.iterrows()):
            record = dict()
            doctor_id = row['doctor_id']
            doctor_name = row['doctor_name']
            doctor_hospital = row['doctor_hospital']
            doctor_department = row['doctor_department']
            pract_experien = row['pract_experien']
            pract_experien_all = row['pract_experien_all']
            update_time = row['update_time']
            type = row['type']
            str = self.replace_punctuation(pract_experien_all)
            #获取关键词短语
            label_words = self.deal_phrase(str,doctor_name)
            #print(count)
            count += 1

            record['doctor_id'] = doctor_id
            record['doctor_name'] = doctor_name
            record['doctor_hospital'] = doctor_hospital
            record['doctor_department'] = doctor_department
            record['pract_experien'] = pract_experien 
            record['pract_experien_all'] = pract_experien_all
            record['academic_title'] = label_words
            record['update_time'] = update_time
            record['type'] = type
            record_list.append(record)

#         print("学术头衔开始保存")

        if record_list:
            #print(record_list)
            #
            # db['doctor_academic_yiling_title_20210113_test'].insert_many(record_list)
            db[output_table].insert_many(record_list)
#             print("学术头衔保存成功")


if __name__ == '__main__':
    DAE = DoctorTitle()
    # "数据从mongo 存入 excel中 "
    # DAE.read_mongo_for_view(col='doctor_academic_yiling_title_20210113_test')
    mongodb_host = "192.168.1.135"
    mongodb_db = "Doctor_Medicine_Related_DB"
    mongodb_user = "dbuser"
    mongodb_pwd = "!qaz2wsx"
    uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
        mongodb_user, mongodb_pwd, mongodb_host, mongodb_db, mongodb_db)
    mongodb_conn = pymongo.MongoClient(uri)
    db = mongodb_conn['Doctor_Medicine_Related_DB']
    
    "处理程序 存入mongo中"
    input_table = "AI_doctor_intro"
    query = {'update_time':'20210715'}
    output_table = "AI_tag_academic_title"
    DAE.process(input_table=input_table,query = query,output_table = output_table
                                           ,db=db)


