# -*- coding:utf8 -*-
import pandas as pd
import json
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

    hospital_str = '附院|医学中心|研所|医院|诊所|医疗中心|研究所|研究（所|保健院|医学院|研究中心|研究院|一院|二院|三院|四院|五院|六院|九院'
    duty_str = '医师|医士|中医士|国医名师|国医大师|主治医生|针灸师|药师|药剂师|药士|技师|技士|护师|护士|护长|护理师|按摩师|助产士|助产师|营养师|修复重建大师|治疗师|康复师|检验士|检验师|技术总监|技术院长|咨询师|教授|研究员|博士生导师|博士研究生导师|博导|副教授|副研究员|硕士生导师|硕士研究生导师|硕导|高级实验师|助理|研究实习员|讲师|助教'
    job_str = '工作|从事|就职|任职|分配|进修|研修|曾任|担任|现任|外派|现为|学习|选送|医生|就任'
    duty_re = '党委委员|理事长|科负责人|工作室负责人|校长助理|院长助理|主任助理|副院长|院长|副所长|所长|副主任|主任|副处长|处长|副科长|科长|团委|支部|书记|党委|会计师'
    ex_re = '主任委员|主任医师|主任医生|副主任委员|副主任医师|副主任医生|会|编辑部|曾任|曾担任|主任办|原任|原担任|院原|担任原|曾任|曾担任|主任办|曾历任|曾在|曾先后任|曾先后|曾长期担任|曾先后担任|曾为|曾经担任|曾经任|曾兼任|曾多年担任|曾多年任|曾是|曾挂任|曾挂职|历任'
    hospital_exclusion_re = "二甲医院|三甲医院|研究型医院|基层医院|执业医院|学会|协会|教授|长期|短期|第十九期"
    hospital_exclusion_three = "中医院|月医院|二医院|三医院|一附院|国医院|\/医院"
    hospital_exclusion_eq = [ "大学医院" ,"医院" , "现医院" , '人民医院' , '协和医院']
    duty_list = duty_re.split('|')
    sign_re = "进修|研修"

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
        return administration_position_list


    def process(self,df_source):
        "读取excel文件"
        df_department = self.read_data_from_excel2DF(file_path=r'query-hive-34896.xlsx',
                                                     columns=None, SheetName="Sheet")
        department_dict = self.to_dict(df_department, 'ods_hos_department_map.department')

        work_list = []
        # 将列表转换成用"|"分隔的字符串，然后查找，避免循环

        duty_str = self.duty_str
        duty_re = self.duty_re
        job_str = self.job_str
        year_re = self.generate_year()
        for index, row in tqdm(df_source.iterrows()):
            dict_name = {}
            list_work = []
            id = row['id']
            update_time = row['update_time']
            pract_experien = row['pract_experien']
            personal_intro = self.replace_punctuation(row['pract_experien'])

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
#                                     print('清洗后医院:', work_hospital)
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
                                    "有第二或更多医院存在的情况"
                                    work_department = ""
                                    work_title = ""
                                    work_position = ""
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
                                        "医生职务"
                                        if re.findall(duty_re,new_words):
                                            position_list = self.parse_administration_position(new_words)
                                            work_position = position_list[0] if position_list else ''
                                    else:
                                        "只有一家医院的情况"
                                        "科室"
                                        if self.is_department(new_personal_intro,department_dict) != None:
                                            work_department = self.is_department(new_personal_intro,department_dict)
                                        "医生职称"
                                        if re.findall(duty_str,new_personal_intro):
                                            work_title = re.findall(duty_str,new_personal_intro)[0]
                                        if re.findall(duty_re,new_personal_intro):
                                            position_list = self.parse_administration_position(new_personal_intro)
                                            work_position = position_list[0] if position_list else ''

                                if work_hospital:
                                    #判断字典是否为空
                                    dict_name[work_hospital + "/ID"] = id

                                    if not dict_name:
                                        list_work.append(work_hospital)
                                        dict_name[work_hospital + "/工作医院"] = work_hospital
                                        dict_name[work_hospital + "/工作科室"] = work_department
                                        dict_name[work_hospital + "/工作职称"] = work_title
                                        dict_name[work_hospital + "/工作职务"] = work_position
                                        dict_name[work_hospital + "/工作年份"] = work_time
                                        dict_name[work_hospital + "/工作类型"] = sign
                                    else:
                                        if not (dict_name.get(work_hospital + "/工作医院")):
                                            list_work.append(work_hospital)
                                            dict_name[work_hospital + "/工作医院"] = work_hospital
                                            dict_name[work_hospital + "/工作科室"] = work_department
                                            dict_name[work_hospital + "/工作职称"] = work_title
                                            dict_name[work_hospital + "/工作职务"] = work_position
                                            dict_name[work_hospital + "/工作年份"] = work_time
                                            dict_name[work_hospital + "/工作类型"] = sign
                                        else:
                                            if not (dict_name.get(work_hospital + "/工作科室")):
                                                dict_name[work_hospital + "/工作科室"] = work_department
                                            if not (dict_name.get(work_hospital + "/工作职称")):
                                                dict_name[work_hospital + "/工作职称"] = work_title
                                            if not (dict_name.get(work_hospital + "/工作职务")):
                                                dict_name[work_hospital + "/工作职务"] = work_position                                         
                                            # if not dict_name[work_hospital + "/工作年份"]  or (dict_name[work_hospital + "/工作年份"] and work_time):
                                            #     dict_name[work_hospital + "/工作年份"] = work_time
                                            "当同一个医院 出现有时间的短语时  所有的信息均按有时间的短语重新赋值"
                                            if work_time:
                                                dict_name[work_hospital + "/工作科室"] = work_department
                                                dict_name[work_hospital + "/工作职称"] = work_title
                                                dict_name[work_hospital + "/工作职务"] = work_position
                                                dict_name[work_hospital + "/工作年份"] = work_time
                                                dict_name[work_hospital + "/工作类型"] = sign
                                            if not dict_name[work_hospital + "/工作年份"]  or (dict_name[work_hospital + "/工作年份"] and work_time):
                                                dict_name[work_hospital + "/工作年份"] = work_time
                                            if not dict_name[work_hospital + "/工作类型"] :
                                                dict_name[work_hospital + "/工作类型"] = sign
            # print(list_work)
            for work_hospital_name in list_work:
                record = dict()
                record['id'] = dict_name[work_hospital_name +  "/ID"]
                record['update_time'] = update_time
                record['pract_experien'] = pract_experien
                record['hospital'] = dict_name[work_hospital_name + "/工作医院"]
                record['department'] = dict_name[work_hospital_name + "/工作科室"]
                record['title'] = dict_name[work_hospital_name + "/工作职称"]
                record['position'] = dict_name[work_hospital_name + "/工作职务"]
                record['work_time'] = dict_name[work_hospital_name + "/工作年份"]
                record['work_state'] = dict_name[work_hospital_name + "/工作类型"]
                work_list.append(record)

        return pd.DataFrame(work_list)

