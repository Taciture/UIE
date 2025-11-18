# -*- coding:utf8 -*-
import pandas as pd
import json
import pymongo
import fool
import regex as re
import logging
import logging.config
import sys
from time import *
from LAC import LAC
from tqdm import tqdm
lac = LAC(mode='lac')
sys.setrecursionlimit(1000000) #例如这里设置为一百万

"对之前的进行修改"

class DoctorWorkLabel(object):
    mongodb_host = "221.215.48.85"
    mongodb_db = "Doctor_Medicine_Related_DB"
    mongodb_user = "dbuser"
    mongodb_pwd = "!qaz2wsx"
    mongodb_conn=None
    # location = [u'日本', '新加坡', '印尼', '韩国', '澳大利亚', '美国', '法国', '英国', '德国', '比利时', '瑞士', '瑞典', '加拿大', '墨西哥', '荷兰']
    # overseas_study_flag = [u'进修', u'学习', u'交流学习', u'访问学习', u'博士后', u'博士后研究', u'培训', u'研修', u'攻读', u'科研', u'科学研究', u'梅奥',
    #                        u'访问学者', u'公派', u'留学', u'出国进修']
    hospital_flag = [u'附院',u'医学中心',u'研所',u'医院',u'诊所',u'医疗中心',u'研究所',u'研究（所',u'保健院',u'医学院附',u'研究中心',u'研究院','一院', '二院','三院', '四院', '五院', '六院', '九院']
    duty_list = [u'副主任医师',u'主任医师', u'主治医师', u'住院医师',u'副主任',u'主任','副所长','所长',u'副教授',u'教授','住院总医师', '主持医师',
                 '主管医师', '主诊医师', '助理']
    # job_flag = [u'工作',u'从事',u'就职',u'任职',u'分配',u'进修',u'研修',u'曾任']
    job_flag = [u'工作', u'从事', u'就职', u'任职', u'分配', u'进修', u'研修', u'曾任', '赴', '现为', '调', '担任', '现任',  '外派',
                '选送', '就任','任' ]
    hospital_exclusion_re = "二甲医院|三甲医院|研究型医院|基层医院|执业医院|学会|协会|教授|长期|短期|第十九期"
    hospital_str = "|".join(hospital_flag)
    hospital_exclusion_three = "中医院|月医院|二医院|三医院|一附院|国医院|\/医院"
    hospital_exclusion_eq = [ "大学医院" ,"医院" , "现医院" , '人民医院' , '协和医院']

    sign_re = "进修|研修"

    "外网服务器连接"
    def get_mongodb_conn_server(self):
        mongodb_host = "221.215.48.85"
        mongodb_db = "Doctor_Medicine_Related_DB"
        mongodb_user = "dbuser"
        mongodb_pwd = "!qaz2wsx"
        uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
            mongodb_user, mongodb_pwd, mongodb_host, mongodb_db, mongodb_db)
        mongodb_conn = pymongo.MongoClient(uri)
        db = mongodb_conn['Doctor_Medicine_Related_DB']
        return db

    "内网服务器连接"

    def get_mongodb_conn_inner_server(self):
        mongodb_host = "192.168.1.135"
        mongodb_db = "Doctor_Medicine_Related_DB"
        mongodb_user = "dbuser"
        mongodb_pwd = "!qaz2wsx"
        uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
            mongodb_user, mongodb_pwd, mongodb_host, mongodb_db, mongodb_db)
        mongodb_conn = pymongo.MongoClient(uri)
        db = mongodb_conn['Doctor_Medicine_Related_DB']
        return db

    "本地服务器"

    def get_mongodb_conn_local(self):
        client = pymongo.MongoClient("localhost", 27017)
        db = client['Doctor_Medicine_Related_DB']
        return db

    def read_mongo_academic2Df(self,col='dw1_doc_bda_author_target',query={},limit_num=10,skip_num=0,db= ""):

        df = pd.DataFrame(list(db[col].find(query).limit(limit_num).skip(skip_num)))
        return df

    def read_data(file_path,columns):
        df=None
        #print(columns)
        if columns==None:
            df = pd.read_csv(file_path)
        else:
            df = pd.read_csv(file_path,names=columns)
        return df

    def read_data_from_excel2DF(self,file_path,columns,SheetName):
        df = None
        # print(columns)
        if columns == None:
            df = pd.read_excel(file_path,sheet_name=SheetName)
        else:
            df = pd.read_excel(file_path, names=columns,sheet_name=SheetName)
        return df

    def to_dict(self,df,row_name1):
        data_dict = {}
        for index, row in df.iterrows():
            department = row[row_name1]
            data_dict[department] = department
        return data_dict

    def to_str(self,df,row_name):
        list_str = []
        for index, row in df.iterrows():
            list_str.append(row[row_name])
        return ("|".join(list_str))

    "生成年份 1949-2025"
    def generate_year(self):
        year_list = []
        year = 1949
        for i in range(1, 75):
            year += 1
            year_list.append(str(year))
        return "|".join(year_list)

    def arrange_work_time(self,ss, work_time_list, year_re):
        generate_year_re = self.generate_year()
        if work_time_list:
            for work_time in work_time_list:
                if re.findall("-|－", work_time) and not re.findall("月", work_time) \
                        and len(re.findall(year_re, work_time)) < 2:
                    ss = re.sub('－','-',ss)
                    work_time_list = re.findall('(\d{4}-\d{4})', ss)
                elif len(re.findall('年', work_time)) == 2 and len(re.findall(generate_year_re, work_time)) < 2 and len(re.findall(generate_year_re,ss))>=2:
                    if re.findall('~|～',work_time):
                        ss = re.sub('~', '～', ss)
                        work_time_list = re.findall('(\d{4}年\d{1}月～\d{4}年\d{1}月)', ss)
                    elif re.findall('至',ss):
                        work_time_list = re.findall('(\d{4}年\d{1}月至\d{4}年\d{1}月)', ss)
        return work_time_list


    def deal_work_time(self,work_time,ss):
        #print(work_time)
        if not work_time[0].isdigit():
            num = re.search(r'\d+', work_time).group()[0]
            work_time =work_time[work_time.find(num):]
        if work_time[-1] == '～':
            work_time = re.sub('～',"",work_time)
        if re.findall('\.', work_time[:2]):
            work_time = work_time[2:]
        "处理杂的词"
        if re.findall('余年|大年三十夜',work_time):
            work_time = re.sub("30余年.|大年三十夜","",work_time)

        "处理同年x月的情况 -- 截止x月"
        if re.findall('(\d{1}月至\d{4}年)', work_time) and len(re.findall('年', work_time)) < 2:
            word_index = work_time.find('至') + len('至')
            work_time = '截止' + work_time[word_index:]
        if re.findall('(\d{4}日)', work_time):
            work_time = work_time.replace('日','')
        if re.findall('前',work_time) and re.findall('前往',ss):
            work_time = work_time.replace('前','')
        return work_time

    def LAC_recognize_hospital(self,content,hospital_list):
        "LAC识别医院"
        seg_result = lac.run(content)
        for index, seg_sign in enumerate(seg_result[1]):
            seg_hospital = seg_result[0][index]
            if seg_sign == 'ORG' and re.findall(self.hospital_str, seg_hospital) and len(seg_hospital) > 3 and not re.findall(self.hospital_exclusion_three,seg_hospital[:3]):
                hospital_list.append(seg_hospital)
        return hospital_list

    def clean_hospital(self,work_hospital ):
        "对医院的包含数字的进行处理"
        if re.findall('\d+', work_hospital):
            work_list = re.findall('\d+', work_hospital)
            for w in work_list:
                if len(w) == 6:
                    work_hospital = re.sub(w, "", work_hospital)
                if len(w) == 4:
                    w_y = w + '年'
                    x = "-" + w + "|" + w_y + "|" + w
                    work_hospital = re.sub(x, "", work_hospital)
                elif len(w) == 2:
                    if work_hospital[:2] == w or work_hospital[:3] == '/' + w or work_hospital[:3] == '.' + w:
                        x = w + "|" + "/" + w + "|" + "." + w
                        work_hospital = re.sub(x, "", work_hospital)
                elif len(w) == 1:
                    x = "." + w + "|" + w + "."
                    work_hospital = re.sub(x, "", work_hospital)
        "对学校和医院混在一起的处理"
        if re.findall('大学/', work_hospital):
            work_hospital = work_hospital.split('大学/')[1]
        "对医院杂词进行直接替空"
        if re.findall('h365：|职务|现任',work_hospital):
            work_hospital = re.sub("h365：|职务|现任", "", work_hospital)
        "对大学医院等直接替空"
        if work_hospital in self.hospital_exclusion_eq:
            work_hospital = ""
        "对医院名称首部带有标点符号进行截取"
        if work_hospital and re.findall('\.|:|/', work_hospital[0]):
            work_hospital = work_hospital[1:]
        return work_hospital

    "处理一个院校 多个毕业年份的情况 最终只取一个"

    def deal_oneacademy2manyyear(self,ss, work_hospital,work_time_list,work_time):
        # print("处理问题")
        # print(graduation_year_list)
        # print(work_time_list)
        academy_index = ss.find(work_hospital)
        graduation_year_index = ""
        "进行判断的标志"
        graduation_year_sign = 0
        # print(content)
        # print(academy)
        # print("一对多")
        # print(work_time_list)
        for work_time_str in work_time_list:
            graduation_year_index_sign = academy_index - ss.find(work_time_str)
            # print(graduation_year_index_sign)
            if graduation_year_index_sign > 0:
                graduation_year_sign = 1
                if graduation_year_index:
                    if graduation_year_index_sign < graduation_year_index:
                        graduation_year_index = graduation_year_index_sign
                        work_time = work_time_str
                else:
                    graduation_year_index = graduation_year_index_sign
                    work_time = work_time_str

        if graduation_year_sign == 0:
            work_time = ""

        return work_time

    def replace_punctuation(self,str_):
        # result=str(str_).replace(" ","，").replace("、","，").replace("    ","，").replace("\n","，").replace("；","，").replace(",","，").replace("：","，").replace(":","，").replace("。","，").replace(".","，")
        result = str(str_).replace("\n", "，").replace(",", "，").replace("。", "，").replace('；','，').replace(';','，')
        return result

    def is_department(self, str,department_dict):
        "拿取到已有的科室mapping表科室别名进行匹配"
        # df_department = self.read_data_from_excel2DF(file_path=r'query-hive-34896.xlsx',
        #                                              columns=None, SheetName="Sheet")
        # department_dict = self.to_dict(df_department, 'ods_hos_department_map.department')
        # print("获取到科室")
        # print(department_dict)
        department_name = ""
        department_index = ""
        department_re = "|".join(department_dict.keys())
        department_list = re.findall(department_re,str)
        # print(department_list)
        for department in department_list:
            # print(department)
            if str.find(department) > -1:
                # print(department)
                if department_name:
                    if  department_index > str.find(department):
                        department_name = department
                        department_index = str.find(department)
                else:
                    department_name = department
                    department_index = str.find(department)
        return department_name



    def process_academy4mongodb(self,input_table="", query={}, output_table="",db ="" ,limit_num=0,skip_num=0):
        "读取库中数据"
        df = pd.DataFrame(list(db[input_table].find(query).limit(limit_num).skip(skip_num)))
        "读取excel文件"
        df_department = self.read_data_from_excel2DF(file_path=r'query-hive-34896.xlsx',
                                                     columns=None, SheetName="Sheet")
        department_dict = self.to_dict(df_department, 'ods_hos_department_map.department')

        count = 0
        work_list = []
        academy_doctor_exception_list = []
        # 将列表转换成用"|"分隔的字符串，然后查找，避免循环

        duty_str = "|".join(self.duty_list)
        job_str = "|".join(self.job_flag)
        year_re = self.generate_year()

        for index, row in tqdm(df.iterrows()):
            other_kind = "0"
            count = count + 1
            # print(count)
            dict_name = {}
            list_work = []
            update_time = row['update_time']
            doctor_id = row['doctor_id']
            doctor_hospital = row['doctor_hospital']
            doctor_name = row['doctor_name']
            doctor_department = row['doctor_department']
            personal_intro = self.replace_punctuation(row['pract_experien_all'])  #??????????  另加 师从 合作
            type = row['type']
            pract_experien = row['pract_experien']
            # personal_intro = row['pract_experien_all']
            # print(personal_intro)
#             print(doctor_name)

            # print(hospital_str)
            str_split = personal_intro.split("。")
            for sss in str_split:
                if re.findall(self.hospital_str,sss) and re.findall(job_str,sss):
                    sub_ss = sss.split('，')
                    for ss in sub_ss:
                        if re.findall(self.hospital_str,ss):

                            hospital_list = []
                            hospital_list = self.LAC_recognize_hospital(ss,hospital_list)
                            for s in hospital_list:
                                if re.findall(self.hospital_str,s) and not re.findall(self.hospital_exclusion_re,s) and not re.findall('市|县|省',s[0]) and not re.findall('附属',s[:2]):

                                    other_kind = "1"
                                    sign = ""
                                    work_time = ""
                                    "补充年份"
                                    words, ners = fool.analysis(ss)
                                    work_time_list = [s[3] for s in ners[0] if s[2] == 'time' and re.findall(year_re, s[3])]

                                    "对 work_time_list 进行调整 处理"
                                    work_time_list = self.arrange_work_time(ss, work_time_list, year_re)

                                    "截取医院"
                                    hospital = re.findall(self.hospital_str,s)[0]
                                    hospital_location = s.rfind(hospital)
                                    work_hospital = s[:hospital_location] + hospital
                                    work_hospital = "".join(work_hospital.split())
                                    "清洗医院"
                                    work_hospital = self.clean_hospital(work_hospital)

                                    "只取一个工作年份"
                                    if work_time_list:
                                        if len(work_time_list) == 1:
                                            work_time = work_time_list[0]
                                        else:
                                            work_time = self.deal_oneacademy2manyyear(ss, work_hospital,work_time_list,work_time)

                                    "清洗年份"
                                    if not work_hospital:
                                        work_time = ""
                                    if work_time:
                                        work_time = self.deal_work_time(work_time,ss)
                                    "识别类型"
                                    if re.findall(self.sign_re,ss):
                                        sign = re.findall(self.sign_re,ss)[0]


                                    #获取具体医院所在的位置  -- 科室 职称
                                    hospital_index = str(ss).find(work_hospital)
                                    hospital_len = len(work_hospital)
                                    hospital_index = hospital_index + hospital_len
                                    #截取个人简介中从医院到最后的语句
                                    new_personal_intro = ss[hospital_index:]
                                    # for hospital in self.hospital_flag:
                                    "有第二或更多医院存在的情况"
                                    work_department = ""
                                    work_title = ""
                                    if re.findall(self.hospital_str,new_personal_intro):
                                        hospital_abstract = re.findall(self.hospital_str,new_personal_intro)
                                        new_hospital_index = new_personal_intro.find(hospital_abstract[0])
                                        new_words = new_personal_intro[:new_hospital_index]
                                        "科室"
                                        if self.is_department(new_words,department_dict) != None:
                                            work_department = self.is_department(new_words,department_dict)
                                        "医生职称"
                                        if re.findall(duty_str,new_words):
                                            work_title = re.findall(duty_str,new_words)[0]
                                    else:
                                        "只有一家医院的情况"
                                        "科室"
                                        if self.is_department(new_personal_intro,department_dict) != None:
                                            work_department = self.is_department(new_personal_intro,department_dict)
                                        "医生职称"
                                        if re.findall(duty_str,new_personal_intro):
                                            work_title = re.findall(duty_str,new_personal_intro)[0]

                                # if other_kind == '1':
                                if work_hospital:

                                    #判断字典是否为空
                                    dict_name[work_hospital + "/ID"] = doctor_id
                                    dict_name[work_hospital + "/姓名"] = doctor_name
                                    dict_name[work_hospital + "/医院"] = doctor_hospital
                                    dict_name[work_hospital + "/科室"] = doctor_department

                                    if not dict_name:
                                        list_work.append(work_hospital)
                                        dict_name[work_hospital + "/工作医院"] = work_hospital
                                        dict_name[work_hospital + "/工作科室"] = work_department
                                        dict_name[work_hospital + "/工作职称"] = work_title
                                        dict_name[work_hospital + "/工作年份"] = work_time
                                        dict_name[work_hospital + "/工作类型"] = sign
                                    else:
                                        if not (dict_name.get(work_hospital + "/工作医院")):
                                            list_work.append(work_hospital)
                                            dict_name[work_hospital + "/工作医院"] = work_hospital
                                            dict_name[work_hospital + "/工作科室"] = work_department
                                            dict_name[work_hospital + "/工作职称"] = work_title
                                            dict_name[work_hospital + "/工作年份"] = work_time
                                            dict_name[work_hospital + "/工作类型"] = sign
                                        else:
                                            if not (dict_name.get(work_hospital + "/工作科室")):
                                                dict_name[work_hospital + "/工作科室"] = work_department
                                            if not (dict_name.get(work_hospital + "/工作职称")):
                                                dict_name[work_hospital + "/工作职称"] = work_title
                                            # if not dict_name[work_hospital + "/工作年份"]  or (dict_name[work_hospital + "/工作年份"] and work_time):
                                            #     dict_name[work_hospital + "/工作年份"] = work_time
                                            "当同一个医院 出现有时间的短语时  所有的信息均按有时间的短语重新赋值"
                                            if work_time:
                                                dict_name[work_hospital + "/工作科室"] = work_department
                                                dict_name[work_hospital + "/工作职称"] = work_title
                                                dict_name[work_hospital + "/工作年份"] = work_time
                                                dict_name[work_hospital + "/工作类型"] = sign
                                            if not dict_name[work_hospital + "/工作年份"]  or (dict_name[work_hospital + "/工作年份"] and work_time):
                                                dict_name[work_hospital + "/工作年份"] = work_time
                                            if not dict_name[work_hospital + "/工作类型"] :
                                                dict_name[work_hospital + "/工作类型"] = sign
            # print(list_work)
            for work_hospital_name in list_work:
                record = dict()
                record['type'] = type
                record['update_time'] = update_time
                record['doctor_id'] = dict_name[work_hospital_name +  "/ID"]
                record['doctor_name'] = dict_name[work_hospital_name + "/姓名"]
                record['doctor_hospital'] = dict_name[work_hospital_name + "/医院"]
                record['doctor_department'] = dict_name[work_hospital_name + "/科室"]
                record['pract_experien_all'] = personal_intro
                record['pract_experien'] = pract_experien
                record['work_hospital'] = dict_name[work_hospital_name + "/工作医院"]
                record['work_department'] = dict_name[work_hospital_name + "/工作科室"]
                record['work_title'] = dict_name[work_hospital_name + "/工作职称"]
                record['work_time'] = dict_name[work_hospital_name + "/工作年份"]
                record['work_state'] = dict_name[work_hospital_name + "/工作类型"]
                # print(record)
                work_list.append(record)
#         print(work_list)
        "医院保存到mongodb"
        print("工作经历开始保存")

        if work_list:
            result = db[output_table].insert_many(work_list)
            print('医院保存到mongodb')


if __name__ == '__main__':
    doctorworklabel = DoctorWorkLabel()
    begin_time = time()
    sign = 2  # 0:本地连接 1：外网服务器连接 2：内网服务器连接
    if sign == 0:  #本地连接
       db = doctorworklabel.get_mongodb_conn_local()
    elif sign == 1: #外网服务器
       db = doctorworklabel.get_mongodb_conn_server()
    else:
       db = doctorworklabel.get_mongodb_conn_inner_server()
    query = {'doctor_id':'2939ed1fd892efa22cd2ebdaf4f8f862'}
    input_table = "doc_yiling_main_info_20210715"
    "doctor_work_yiling_info_20210719_1"
    "doctor_work_yiling_info_20210719_ceshi"
    "doctor_work_yiling_info_20210725_ceshi"
    "　　职务　　浙江大学医学院附属第一医院"
    "doctor_work_yiling_info_20211025"
    "doctor_work_yiling_info_20211026"
    output_table = "doctor_work_yiling_info_20220314"
    limit_num = 0
    skip_num = 0
    doctorworklabel.process_academy4mongodb(input_table=input_table, query=query, output_table=output_table,
                            db=db, limit_num=limit_num, skip_num=skip_num)
    end_time = time()
    run_time = end_time-begin_time
    print("该程序运行时间为：" ,run_time,'秒')

