# -*- coding:utf8 -*-
import pandas as pd
import json
import fool
import re
import pymongo
from tqdm import tqdm

"""
20211021：曾任/原
          时间段所在短语不要
"""
"年1月一2008年9月南昌大学第一临床医学院"
"""
'理事长', '科负责人', '工作室负责人',  '副科长', '科长' 这几个加上 --
"""
"""
测试问题：1.职务是否需要根据时间取最新或者取最高级别  --神经外科主任  和副主任 肯定不会是一个人 同一个时间  --需要确认
2.上面那种动词 是否应该提取  --作为科主任  --需要确认
3.介入）主任  --截取不全  
4.还有能合并的 --比如前面有个院长 后面有个XX院长  --需要确认
5.前任字样需要去掉  --待确认？
"""

class DoctorSearchInfoLabel():
    # 行政职位dict  行政职务
    # duty_list=[u'院长',
    # u'副院长',u'所长',u'副所长',u'主任',
    # u'副主任',u'团委',u'支部',u'书记',
    # u'党委',u'助理',u'督导']
    # duty_list=[u'院长',u'副院长',u'所长',u'副所长',u'主任',
    # u'副主任',u'团委',u'支部',u'书记',u'党委',u'校长助理',u'院长助理',u'主任助理',u'处长',u'副处长',u'党委委员'
    #            ,u'理事长', u'主任顾问', u'科负责人',  u'工作室负责人', u'政协委员', u'科长', u'副科长']
#     duty_list = [u'党委委员', u'理事长', u'科负责人', u'工作室负责人', u'校长助理',
#                  u'院长助理', u'主任助理', u'副院长', u'院长', u'副所长', u'所长', u'副主任', u'主任', u'副处长', u'处长', u'副科长', u'科长',
#                  u'团委', u'支部', u'书记', u'党委',u'会计师']
#     "需要排除的关键词 和 时间段"
#     # ex_re = "主任委员|主任医师|主任医生|副主任委员|副主任医师|副主任医生|会|编辑部|曾任|曾担任|主任办|曾历任|曾在|曾先后任|曾先后|曾长期担任|曾先后担任|曾为|原主任|原副主任|原中心主任|历任原|原科主任|原放射"

#     ex_re = "主任委员|主任医师|主任医生|副主任委员|副主任医师|副主任医生|会|编辑部|曾任|曾担任|主任办|原任|原担任|院原|担任原|曾任|曾担任|主任办|曾历任|曾在|曾先后任|曾先后|曾长期担任|曾先后担任|曾为|曾经担任|曾经任|曾兼任|曾多年担任|曾多年任|曾是|曾挂任|曾挂职|历任"

    df = pd.read_excel('标签关键词汇总.xlsx',sheet_name='行政职务')
    df.fillna('',inplace=True)
    df_keyword = df.loc[df['version']==max(df.version)]
    df_keyword = df_keyword.rename(columns={"行政职务关键词":"duty_re","排除关键词":"ex_re"})
    duty_re = df_keyword.duty_re.values[0]
    duty_list = duty_re.split('|')
    ex_re = df_keyword.ex_re.values[0]

    # 学术成就dict
    academic_achievement_dict = {}
    academic_achievement_re = ""
    # 所属协会dict
    belong_association_dict = {}
    belong_association_re = ""

    def dict_init(self, df_1, df_2):
        belong_association_list = []
        academic_achievement_list = []
        # 学术成就dict构造
        for index, row in df_1.iterrows():
            # for col_name in df_1.columns:
            #     self.academic_achievement_dict[row[col_name]]=row[col_name]
            self.academic_achievement_dict[row['achievement']] = row['achievement']
            academic_achievement = row['achievement']
            if academic_achievement.find('(') > -1:
                academic_achievement = academic_achievement[0:academic_achievement.find('(')]
            academic_achievement_list.append(academic_achievement)
        # 所属协会dict构造
        for index, row in df_2.iterrows():
            # for col_name in df_2.columns:
            # self.belong_association_dict[row[col_name]] = row[col_name]
            self.belong_association_dict[row['association']] = row['association']
            belong_association = row['association']
            belong_association = belong_association.replace("(", "（").replace(")", "）")
            if belong_association.find('(') > -1:
                belong_association = belong_association[0:belong_association.find('(')]
            belong_association_list.append(belong_association)

        self.belong_association_re = "|".join(belong_association_list)
        self.academic_achievement_re = "|".join(academic_achievement_list)

    def get_mongodb_conn(self):
        mongodb_host = "221.215.48.85"
        mongodb_db = "Doctor_Medicine_Related_DB"
        mongodb_user = "dbuser"
        mongodb_pwd = "!qaz2wsx"
        uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
            mongodb_user, mongodb_pwd, mongodb_host, mongodb_db, mongodb_db)
        mongodb_conn = pymongo.MongoClient(uri)
        return mongodb_conn

    # def get_mongodb_conn(self):
    #     client = pymongo.MongoClient("localhost", 27017)
    #     # mongodb_conn = client["Doctor_Medicine_Related_DB"]
    #     # mongodb_conn = client.get_database("Doctor_Medicine_Related_DB")
    #     return client

    def read_mongo_academic2Df(self, col=' Haodf_Doctor_Info_re', db=""):
        df = pd.DataFrame(list(db[col].find()))
        return df

    def read_mongo_academic2Df_limit(self, col, query={}, db="",limit_num=0,skip_num=0):
        df = pd.DataFrame(list(db[col].find(query).limit(limit_num).skip(skip_num)))
        return df

    def read_csv(self, path):
        df = pd.read_csv(path)
        return df

    def read_excel(self, path, sheet):
        return pd.read_excel(path, sheetname=sheet)

    def is_duty(self, str):
        if len(str) > 2:
            str_ = str[2:]
        else:
            str_ = str+"（）" #防止 当短语只有两个字符时，报错：超出索引范围
        "去掉曾任"
        if str and len(re.findall(r"[0-9]{4}", str)) < 2 and str[0] != '原' and not re.findall(self.ex_re, str) and (
                not re.findall("原|前任", str) or re.findall("原市|原县|目前任", str) or re.findall('（原', str_)):
            for duty in self.duty_list:
                if len(str) > 50:
                    return
                """原始版本"""
                if str.replace("”", "").endswith(duty):  # 什么意思是具体数据来看的嘛
                    # print()
                    return str
                elif str.find(duty) > -1:
                    "包含标志词并且标志词后有括号"
                    if str.find("）") > str.find(duty):
                        return str
                    elif str.find(")") > str.find(duty):  # 包含标志词并且标志词后有括号
                        return str

    def is_academic_achievement(self, str):
        for dic in self.academic_achievement_dict:
            # print(str,self.academic_achievement_dict[dic])
            if str.find(self.academic_achievement_dict[dic]) > -1:
                if self.academic_achievement_dict[dic] == '通讯作者' and '（' in str:
                    return
                else:
                    return str
            # return str if str.find(academic_achievement_dict[dic])>-1 else None;

    def parse_administration_position(self, str):
        # str_split = str.split("。")
        administration_position_list = []
        # for s in str_split:
        str_temp = str.split("，")
        "去重"
        contents = dict()
        for ss in str_temp:
            # print(ss)
            contents[ss] = ss
        for s_ in contents:
            if self.is_duty(s_) != None:
                administration_position_list.append(self.is_duty(s_))
        # print(administration_position_list)
        return "/".join(administration_position_list)

    def parse_academic_achievement(self, str):
        # str_split = str.split("。")
        academic_achievement_list = []
        # for s in str_split:
        str_temp = str.split("，")
        "去重"
        contents = dict()
        for ss in str_temp:
            # print(ss)
            contents[ss] = ss
        for s_ in contents:
            result = self.is_academic_achievement(s_)
            # print(result)
            if result != None:
                academic_achievement_list.append(result)
        return "/".join(academic_achievement_list)

    def process(self, input_table="", query={}, output_table="", db="",limit_num=0,skip_num=0):

        institute_df = self.read_mongo_academic2Df(col='Association_final', db=db)
        "学术成就关键特征词"
        key_df = self.read_mongo_academic2Df(col='Academic_Achievement', db=db)
        # key_df = self.read_excel(u"学术成就关键特征词.xlsx", u"学术成就关键特征词")
        self.dict_init(key_df, institute_df)
        # doctor_df=read_csv(path_)
        # query={'doctor_name':'张旭'}
        doctor_df = self.read_mongo_academic2Df_limit(col=input_table, query=query, db=db,limit_num=limit_num,skip_num=skip_num)
        doctor_df.fillna('',inplace=True)
        # doctor_df = doctor_df.loc[:, ['doctor_department', 'doctor_name', 'doctor_hospital', 'pract_experien','doctor_province']]

        process_search_label_list = []
        if doctor_df.empty == False:
            count = 0
            for index, row in tqdm(doctor_df.iterrows()):
                count += 1
                record = dict()
                record['doctor_id'] = row.get('doctor_id','')
                record['doctor_department'] = row.get('doctor_department','')
                record['doctor_name'] = row.get('doctor_name','')
                record['doctor_hospital'] = row.get('doctor_hospital','')
                record['pract_experien_all'] = row.get('pract_experien_all','')
                record['pract_experien'] = row.get('pract_experien','')
                record['update_time'] = row.get('update_time','')
                record['type'] = row.get('type','')
                pract_experien = row.get('pract_experien_all','')
                # print(record['doctor_hospital'])
                pract_experien = pract_experien.replace("好大夫：", "").replace("名医汇", "")
                pract_experien = self.replace_punctuation(pract_experien)
                # 处理格式

                # print(pract_experien)
                "职位(去重)"
                record['administration_post'] = self.parse_administration_position(pract_experien)
                "学术成就(去重)"
                record['academic_achievement'] = self.parse_academic_achievement(pract_experien)
                process_search_label_list.append(record)
            # doctor_df['pract_experien']=doctor_df['pract_experien'].apply(self.replace_punctuation)
            # "职位"
            # doctor_df['administration_position'] = doctor_df['pract_experien'].apply(
            #     self.parse_administration_position)
            # "学术成就"
            # doctor_df['academic_achievement'] = doctor_df['pract_experien'].apply(
            #     self.parse_academic_achievement)
            # "所属协会"
            # doctor_df['belong_association'] = doctor_df['pract_experien'].apply(self.parse_belong_association)

            # print(doctor_df.drop(['_id','flag','personal_intro','illness'],axis=1))

            "需要处理时再解决"
            # doctor_df = doctor_df.drop(['pract_experien'],axis=1)
            # doctor_df['province'] = province
            # doctor_df.fillna("")
            # doctor_df.to_csv('./data/doctor_search_info_label_(曾浩-孙颖浩).csv',columns=['doctor_name', 'doctor_hospital', 'doctor_department', 'administration_position',
            #                             'belong_association', 'academic_achievement'],index=False,encoding='utf-8')
            # """
            # print('数据保存开始')
            # '保存成csv文件'
            # dic_ = {}
            # for dic_res in process_search_label_list:
            #     for k,v in dic_res.items():
            #         if dic_.get(k):
            #             dic_[k].append(v)
            #         else:
            #             dic_[k]=[]
            #             dic_[k].append(v)
            # df_res = pd.DataFrame(dic_)
            # df_res.to_csv(r'E:\internship work\academic label\label\search_label\doctor_search_info_all.csv')
            # '保存成json文件'
            # with open(r'E:\internship work\academic label\label\search_label\doctor_search_info_10000.all','w',encoding='utf8') as f:
            #     json.dump(process_search_label_list,f,ensure_ascii=False,indent=4)
            # """

            if process_search_label_list:
#                 print("数据保存")
                result = db[output_table].insert_many(process_search_label_list)
#                 print('保存到mongodb')
            else:
                print('数据不存在')

            # for index, row in doctor_df.iterrows():  # 获取每行的index、row
            #     # 更新好大夫医简介表职位、学术成就、所协属协会处理状态
            #     filter_query = []
            #     filter_query.append({'doctor_name': row['doctor_name']})
            #     filter_query.append({'doctor_department': row['doctor_department']})
            #     filter_query.append({'doctor_hospital': row['doctor_hospital']})
            #     query = {'$and': filter_query}
            #     update_content = {'$set': {'position': True}}
            #     db['Haodf_Doctor_Info_AllProvince'].update_many(filter=query, update=update_content)
            #     mongodb_conn.close()
#             print('数据保存结束')

    def get_search_info_label4DataFrame(self, df, db, collection):
        record_list = []
        for index, row in df.iterrows():  # 获取每行的index、row
            record = dict()
            for col_name in df.columns:
                # self.academic_achievement_dict[row[col_name]] = row[col_name]
                record[col_name] = row[col_name]

            record_list.append(record)
        # print(record_list)
        if len(record_list) > 0:
            print("即将插入")
            db[collection].insert_many(record_list)
            print("插入结束")

    def replace_punctuation(self, str_):
        result = str(str_).replace(" ", "").replace('<bbr>', '，').replace("　　", "，").replace("\n", "").replace("；",
                                                                                                               "，").replace(
            ",", "，").replace("：", "，").replace(":", "，").replace("。", "，").replace(".", "，").replace("<br>",
                                                                                                      "，").replace(';',
                                                                                                                   '，').replace(
            '、', '，').replace(' ', '，').replace('    ', '，').replace(' ', '，').replace('/', '￥')
        return result


if __name__ == "__main__":
    doctorSearch = DoctorSearchInfoLabel()
    # db = doctorSearch.get_mongodb_conn().get_default_database()

    "数据库"
    mongodb_host = "192.168.1.135"
    mongodb_db = "Doctor_Medicine_Related_DB"
    mongodb_user = "dbuser"
    mongodb_pwd = "!qaz2wsx"
    uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
        mongodb_user, mongodb_pwd, mongodb_host, mongodb_db, mongodb_db)
    mongodb_conn = pymongo.MongoClient(uri)
    db = mongodb_conn['Doctor_Medicine_Related_DB']

    input_table = "algorithm_doctor_info"
    query = {}
    output_table = "AI_algorithm_result_administrative_post"
    doctorSearch.process(input_table=input_table, query=query, output_table=output_table
                         , db=db)
