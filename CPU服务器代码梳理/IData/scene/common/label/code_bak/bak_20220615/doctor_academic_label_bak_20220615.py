# -*- coding:utf8 -*-
import pandas as pd
import json
import pymongo
import fool
import re
import logging
import logging.config
import sys
import datetime
from tqdm import tqdm
import os


class DoctorTecherLabel(object):
    location = [u'日本', '新加坡', '印尼', '韩国', '澳大利亚', '美国', '法国', '英国', '德国', '比利时', '瑞士', '瑞典', '加拿大', '墨西哥', '荷兰',
                '意大利','沙特','以色列','赴德','赴美','欧洲','亚洲','维也纳','赴英','澳洲','非洲','匈牙利','意大利','欧美','丹麦','赴法',
                '欧美','留德','奥地利','赴美','泰国','马来西亚','俄罗斯','赴日','乌克兰','巴基斯坦']
    overseas_study_flag = [ u'出国进修', u'交流学习','学术交流', u'访问学习',u'科学研究',u'博士后研究', u'访问学者', u'博士后', u'培训', u'研修', u'攻读', u'科研', '工作','深造', u'梅奥',u'公派', u'留学',u'进修', u'学习']

    # 省标志词
    province = [u'省', u'山东', u'江苏', u'上海', u'浙江', u'安徽', u'福建', u'江西', u'广东', u'广西', u'海南', u'河南', u'湖南', u'湖北',
                u'北京', u'天津', u'河北', u'山西', u'内蒙古', u'宁夏', u'青海', u'陕西', u'甘肃', u'新疆', u'四川', u'贵州', u'云南'
        , u'重庆', u'西藏', u'辽宁', u'吉林', u'黑龙江', u'香港', u'澳门'u'台湾']

    #进修、学习、交流学习、学术交流、访问学习、博士后、博士后研究、培训、研修、攻读、科研、科学研究、工作、深造、梅奥、访问学者、留学、公派、出国进修
    school_flag = ["医学院", "医学部", "医学院临床医学","大学"]
    school_flag_re ="医学院|医学部|医学院临床医学|大学"

    def read_mongo_academic2Df(self,col='doc_haf_main_info',query={},db="",limit_num=0,skip_num=0):
        df = pd.DataFrame(list(db[col].find(query).limit(limit_num).skip(skip_num)))
        return df

    def read_data(file_path,columns):
        df=None
        if columns==None:
            df = pd.read_csv(file_path)
        else:
            df = pd.read_csv(file_path,names=columns)
        return df
    def read_data_from_excel2DF(self,file_path,columns,SheetName):
        df = None
        if columns == None:
            df = pd.read_excel(file_path,sheetname=SheetName)
        else:
            df = pd.read_excel(file_path, names=columns,sheetname=SheetName)
        return df
    #海外留学标签判断
    #1.判断传入string是否存在location中对应的国家
    #2.判断传入string是否存在overseas_study_flag中地应标志词汇
    def is_overseas_study_flag(self,str):
        for x in self.overseas_study_flag:
             if str.find(x)>-1:
                return True
        return False
    def is_location(self,str):
        for loc in self.location:
            #if (loc in str) and (str.find(u"学习")>-1 or str.find(u"交流")>-1):
            if (loc in str) and ( self.is_overseas_study_flag(str)):
               return True
        return False

    #海外留学标签生成
    def parse_overseas_study(self,str,flag):
        #str_split = str.split("。")
        overseas_study=[]
        #overseas_study_dic=dict()
        #for s in str_split:
        str_temp = str.split("，")
        "去重"
        contents = dict()
        for str_ in str_temp:
            # print(ss)
            contents[str_] = str_
        for s_ in contents:
            if self.is_location(s_):
               overseas_study.append(s_)
        label_1=None
        label_2=None
        if len(overseas_study)>0:
            label_1="海外留学"
            label_2="/".join(overseas_study)
        if flag==1:
            return label_1
        elif flag==2:
            return label_2

        #return ",".join(overseas_study)
        # if len(overseas_study)>0:
        #     overseas_study_dic={'overseas_study':"海外留学",'overseas_study_loc':",".join(overseas_study)}
        # print(overseas_study_dic)
        # return overseas_study_dic
        #return json.dumps(overseas_study_dic)
    #青年才俊标签生成
    #1.判断传入string是否出现表青年委员、青年人才或是同时出现青年和人才
    #2.暂无判断年龄<45(年龄需要使用身份证得到年龄)
    #3.
    def parse_talent(self,str,flag):
        # str_split = str.split("。")
        talent =[]
        talent_dict=dict()
        # talent_1=str.count("委员")
        # talent_2=str.count("奖")
        # for s in str_split:
        str_temp = str.split("，")
        "去重"
        contents = dict()
        for str_ in str_temp:
            # print(ss)
            contents[str_] = str_
        for s_ in contents:
                if s_.find(u"青年委员")>-1:
                    talent.append(s_)
                elif s_.find(u"青年人才")>-1:
                    talent.append(s_)
                elif s_.find(u"青年")>-1 and s_.find(u"人才")>-1:
                    talent.append(s_)
                # elif talent_1>2 and s_.find(u"委员")>-1:
                #     talent.append(s_)
                # elif talent_2 > 2 and s_.find(u"奖") > -1:
                #    talent.append(s_)
                #elif s_.find(u"青年")>-1 :
                #    talent.append(s_)
                #elif s_.find(u"人才")>-1:
                #    talent.append(s_)
        # if len(talent)>0:
        #     talent_dict[u"青年才俊"] =  "/".join(talent)
        #     #talent_dict={"talent":"青年才俊","talent_desc":",".join(talent)}
        # win=self.parse_win(str,2)
        # influence=self.parse_academic_influence(str,2)
        # win_=""
        # if win:
        #    win_= win
        #
        # influence_ = ""
        # if influence:
        #     influence_=influence
        #        #influence_ = influence.get('学术泰斗')
        #        #if influence_ == None:
        #        #    influence_ = influence.get('学术领导人')
        #        #    if influence_ == None:
        #        #        influence_ = influence.get('学术先锋')
        # #win_=win['win_text_desc']  >0 else ""
        # #influence_=influence['inf_desc'] if len(influence)>0 else ""
        # if win_.count(u"奖")>2:
        #     if len(talent_dict)>0:
        #         talent_dict['青年才俊']=talent_dict.get('青年才俊')+win_
        #     else:
        #         talent_dict['青年才俊'] = win_
        # if influence_.count(u"委员")>2:
        #     for s in  influence_.split(","):
        #         if s.find(u"委员")>-1:
        #             if len(talent_dict) > 0:
        #                 talent_dict['青年才俊'] = talent_dict.get('青年才俊') + s
        #             else:
        #                 talent_dict['青年才俊'] = s
                    #talent_dict['talent_desc']=talent_dict['talent_desc']+","+s
        label_1 = None
        label_2 = None
        if len(talent) > 0:
            label_1 = '青年才俊'
            label_2 = "/".join(talent)
        if flag == 1:
            return label_1
        elif flag == 2:
            return label_2
        #print(talent_dict)
        #return json.dumps(talent_dict)
        #return talent_dict
    #获奖经历标签生成
    #1.“特等奖”、“一等奖”、“二等奖”、”三等奖”、“奖”大于两次为获奖达人，否则为获奖经历
    def parse_win(slef,str,flag):
        #str_split = str.split("。")
        win_count=0
        win_text_desc=[]
        #win=dict()
        #for s in str_split:
        str_temp = str.split("，")
        "去重"
        contents = dict()
        for str_ in str_temp:
            # print(ss)
            contents[str_] = str_
        for s_ in contents:
                s_ = s_.replace("\n","")
                s_ = s_.replace("获奖情况", "")
                s_ = s_.replace("获奖：", "")
                # if s_.find("特等奖")>-1:
                #     win_count+=1
                #     win_text_desc.append(s_)
                # elif s_.find("一等奖")>-1:
                #     win_count += 1
                #     win_text_desc.append(s_)
                # elif s_.find("二等奖")>-1:
                #     win_count += 1
                #     win_text_desc.append(s_)
                # elif s_.find("三等奖")>-1:
                #     win_count += 1
                #     win_text_desc.append(s_)
                # elif s_.find("奖")>-1:
                #     win_count += 1
                #     win_text_desc.append(s_)
                if s_.find("奖") > -1:
                    win_count += 1
                    if s_.find("获奖成果") == -1:
                        s_= s_[0:s_.find("奖")+1]
                    win_text_desc.append(s_)
        label_1=None
        label_2=None
        if win_count>2:
            label_1="获奖达人"
            label_2="/".join(win_text_desc)
        elif win_count>0:
            label_1 ="获奖经历"
            label_2 ="/".join(win_text_desc)
        if flag == 1:
            return label_1
        elif flag == 2:
            return label_2


    #学术影响标签生成
    #1.传入string中出现“中国工程院院士”、中国科学院院士”、“长江学者”并且无"师从"，标签为学术泰斗
    #2.传入string中出现“常委”、“副主任委员”、“秘书长”、“副主席”“主席”、“副会长”、“常务理事”、“主任委员”、"会长"，标签为学术领导人
    #3.传入string中出现“委员”、“国家自然科学基金”、“会员”、“省部级”，标签为学术先锋
    def parse_academic_influence(self,str,flag):
        #str_split = str.split("。")
        inf=['外籍院士','长江学者','首席科学家','院院长','所所长','终身教授','评审专家','领军人才','突出贡献专家',
             '专家库专家','命审题专家','命题专家','国家自然基金评委','国家教委学位评委','院士']
        # inf=[u'中国工程院院士',u'中国科学院院士',u'长江学者']
        inf2=[ '副主任委员','百人计划','千人计划','常务理事','副会长','理事长','副理事长','秘书长','主任委员','名誉主任','常务委员','副主席',
             '常委','会长','主席','主委']
        # inf2=[u'常委',u'副主任委员',u'秘书长',u'副主席',u'主席',u'副会长',u'常务理事',u'主任委员',u'会长']
        inf3=['青年委员','特殊津贴','副秘书长','带头人','学者','开拓者','专家','顾问','理事','委员']
        # inf3=[u'委员',u'国家自然科学基金',u'会员',u'省部级']
        inf_s=[]
        inf2_s = []
        inf3_s = []
        inf_dict=dict()
        is_inf=str.find(u'师从')
        #for s in str_split:
        str_temp = str.split("，")
        "去重"
        contents = dict()
        for str_ in str_temp:
            # print(ss)
            contents[str_] = str_
        for s_ in contents:
                province_re = "|".join(self.province)
                if is_inf == -1:
                    for s_i in inf:
                        if s_i in s_:
                            inf_s.append(s_)
                            break
                for s_i in inf2:
                    if s_i in s_:
                        inf2_s.append(s_)
                        break
                for s_i in inf3:
                    if s_i in s_  and re.findall(province_re,s_):
                        inf3_s.append(s_)
                        break
        label_1=None
        label_2=None
        if len(inf_s)>0:
            inf_dict[u"学术泰斗"]="/".join(inf_s)
            label_1=u"学术泰斗"
            label_2="/".join(inf_s)
            #inf_dict={"inf":u"学术泰斗","inf_desc":",".join(inf_s)}
        elif len(inf2_s)>0:
            inf_dict[u"学术领导人"] = "/".join(inf2_s)
            label_1 = u"学术领导人"
            label_2 = "/".join(inf2_s)
            #inf_dict = {"inf": u"学术领导人", "inf_desc": ",".join(inf2_s)}
        elif len(inf3_s)>0:
            inf_dict[u"学术先锋"] = "/".join(inf3_s)
            label_1 = u"学术先锋"
            label_2 = "/".join(inf3_s)
            #inf_dict = {"inf": u"学术先锋", "inf_desc": ",".join(inf3_s)}
        #print(inf_dict)
        #return inf_dict
        if flag==1:
            return label_1
        elif flag==2:
            return label_2
        #return json.dumps(inf_dict)

    #杂志编委标签生成
    #1.传入string出现“审稿”、“编委”、“编辑”、“副主编”、“主编”，标签为杂志编委
    def parse_editorial_board(self,str,flag):
        str_split = str.split("。")
        "去重"
        contents = dict()
        for str_ in str_split:
            # print(ss)
            contents[str_] = str_
        edit_=['常务驻外编审','特约审稿专家','特邀审稿专家','编辑部主任','副主任编审','Section Editor','常务副主编','特邀审稿人',
               '杂志编委','特邀编委','特约编委','专家编委','青年编委','通讯编委','通信编委','执行编委','特约编辑','常务编委',
               '特约专家','审稿专家','学术秘书','审稿人','副主编','撰稿人','编辑','顾问','副总编',
               '通讯员','审稿员','记者','社长','主编','总编','理事','常委','编委']
        # edit_=[u'审稿',u'编委',u'编辑',u'副主编',u'主编']
        edit_s=[]
        edit_dict=dict()
        for s in contents:
            str_temp = s.split("，")
            for s_ in str_temp:
                for s_i in edit_:
                   if s_i in s_:
                      edit_s.append(s_)
                      break
        label_1=None
        label_2=None
        if len(edit_s)>0:
            #edit_dict[u"杂志编委"] = ",".join(edit_s)
            label_1=u"杂志编委"
            label_2="/".join(edit_s)
            #edit_dict={"editorial_board":u"杂志编委","editorial_board_desc":",".join(edit_s)}
        #print(edit_dict)
        if flag==1:
            return label_1
        elif flag==2:
            return label_2
        #return edit_dict
        #return json.dumps(edit_dict)
    #国务院特殊津贴标签生成
    #1.传入string判断国务院特殊津贴是否存在
    def parse_allowance(self,str,flag):
        #str_split = str.split("。")

        special_allowance = ['国务院政府特殊津贴','国务院特殊津贴','政府特殊津贴','特殊政府津贴','突出贡献政府津贴','国务院津贴','军队特殊人才津贴']
        allowance_s=[]
        #allowance_dict=dict()
        #for s in str_split:
        str_temp = str.split("，")
        "去重"
        contents = dict()
        for str_ in str_temp:
            # print(ss)
            contents[str_] = str_
        for s_ in contents:
                for s_i in special_allowance:
                    if s_i in s_:
                        allowance_s.append(s_)
                        break
                # if s_.find(u"国务院特殊津贴")>-1:
                #     allowance_s.append(s_)
        label_1=None
        label_2=None
        if len(allowance_s)>0:
            label_1=u"国务院津贴"
            label_2="/".join(allowance_s)
        if flag == 1:
            return label_1
        elif flag == 2:
            return label_2

    # 博士生导师&硕士生导师
    def parse_master_doctor(self,str,flag):
        label_1 = ""
        label_2 = None

        doctor = [u'博士导师', u'博士生导师', u'博导', u'博士研究生导师']
        master = [u'硕士生导师', u'硕士研究生导师',u'硕士导师',u'硕导']
        for doc in doctor:
            if str.find(doc) >-1:
                label_1 = "博士生导师"
                label_2=  doc
                if label_2:
                    if flag == 1:
                        return label_1
                    elif flag == 2:
                        return label_2
                break

        for m in master:
                if str.find(m) > -1:
                    label_1 = "硕士研究生导师"
                    label_2 = m
                    if label_2:
                        if flag == 1:
                            return label_1
                        elif flag == 2:
                            return label_2
                    break

    # 教授、副教授、讲师、助教
    def parse_professor(self, str, flag):
        label_1 = ""
        label_2 = None
        professor = [u'副教授',u'教授', u'讲师', u'助教']
        for pro in professor:
            if str.find(pro) > -1:
                label_1 = pro
                label_2 = pro
                if label_2:
                    if flag == 1:
                        return label_1
                    elif flag == 2:
                        return label_2
                break

    # 研究员或副研究员
    def parse_researcher(self, str, flag):
        label_1 = ""
        label_2 = None
        researcher = [u'研究员', u'副研究员']
        for research in researcher:
            if str.find(research) > -1:
                label_1 = research
                label_2 = research
                if label_2:
                    if flag == 1:
                        return label_1
                    elif flag == 2:
                        return label_2
                break


    #学历职称
    def parse_education(self,str,flag):
        #str_split = str.split("。")
        label_1 = ""
        label_2 = None
        education = [u"博士",u"硕士",u'学士',u'本科']
        education_pattern = '博士导师|博士生导师|博导|博士研究生导师|硕士生导师|硕士研究生导师|硕士导师|硕导'
        #str_temp = str.split("，")
        #for s_ in str_temp:
        for pattern in education_pattern.split("|"):
            str=str.replace(pattern,'')
        for edu in education:
                #if re.findall(education_pattern,str):
                #    pass
                #else:
                    if str.find(edu) >-1:
                        label_1 = "最高学历"
                        if edu == "本科":
                            edu = "学士"
                        label_2=edu
                        break

        #str_split = str.split("。")
        allowance_s = []
        # allowance_dict=dict()
        #for s in str_split:
        # str_temp = str.split("，")
        # for s_ in str_temp:
        #     for edu in education:
        #         if s_.find(edu)>-1:
        #              label_1="最高学位"
        #                 #edu_=edu
        #              label_2=edu
        #              break
        #     if label_2 != None:
        #         break

        if label_2:
            if flag==1:
                return label_1
            elif flag==2:
                return label_2
    #论文达人
    def parse_paper(self,count,flag):
        label_1=None
        label_2=None
        if int(count)>30:
           label_1=u"论文达人"
           label_2=str(count)
        elif int(count)>0:
            label_1 = u"论文活跃者"
            label_2 = str(count)
        if flag==1:
            return label_1
        elif flag==2:
            return label_2
    
    def process_academic_label(self,input_table="", query={}, output_table="",db="",limit_num=0,skip_num=0):
        df = self.read_mongo_academic2Df(col=input_table, query=query,db=db,limit_num=limit_num,skip_num=skip_num)
        if df.empty == False:
            process_academic_record_list = []
            for index, row in tqdm(df.iterrows()):
                "海外留学标签生成"
                # print( "海外留学标签生成")
                pract_experien = self.replace_punctuation(row['pract_experien_all'])
                academic_first_tag = self.parse_overseas_study(pract_experien, 1)
                if academic_first_tag is not None:
                    record = dict()
                    record['doctor_id'] = row['doctor_id']
                    record['doctor_name'] = row['doctor_name']
                    record['doctor_hospital'] = row['doctor_hospital']
                    record['doctor_department'] = row['doctor_department']
                    record['update_time'] = row['update_time']
                    record['type'] = row['type']
#                     print(record['doctor_name'])
                    # print(academic_first_tag)
                    record['academic_first_tag'] = academic_first_tag
                    record['academic_second_tag'] = self.parse_overseas_study(pract_experien, 2)
                    # record['province'] = row['province']
                    process_academic_record_list.append(record)
                #
                "获奖达人标签生成"
                # print("获奖达人标签生成")
                pract_experien  = self.replace_punctuation(row['pract_experien_all'])
                academic_first_tag = self.parse_win(pract_experien, 1)
                if academic_first_tag is not None:
                    record = dict()
                    record['doctor_id'] = row['doctor_id']
                    record['doctor_name'] = row['doctor_name']
                    record['doctor_hospital'] = row['doctor_hospital']
                    record['doctor_department'] = row['doctor_department']
                    record['update_time'] = row['update_time']
                    record['type'] = row['type']
                    # print(academic_first_tag)
                    record['academic_first_tag'] = academic_first_tag
                    record['academic_second_tag'] = self.parse_win(pract_experien, 2)
                    # record['province'] = row['province']
                    process_academic_record_list.append(record)

                "青年才俊标签生成"
                # print("青年才俊标签生成")
                pract_experien = self.replace_punctuation(row['pract_experien_all'])
                academic_first_tag = self.parse_talent(pract_experien, 1)
                if academic_first_tag is not None:
                    record = dict()
                    record['doctor_id'] = row['doctor_id']
                    record['doctor_name'] = row['doctor_name']
                    record['doctor_hospital'] = row['doctor_hospital']
                    record['doctor_department'] = row['doctor_department']
                    record['update_time'] = row['update_time']
                    record['type'] = row['type']
                    # print(academic_first_tag)
                    record['academic_first_tag'] = academic_first_tag
                    record['academic_second_tag'] = self.parse_talent(pract_experien, 2)
                    # record['province'] = row['province']
                    process_academic_record_list.append(record)

                "学术影响标签生成"
                # print("学术影响标签生成")
                pract_experien = self.replace_punctuation(row['pract_experien_all'])
                academic_first_tag = self.parse_academic_influence(pract_experien, 1)
                if academic_first_tag is not None:
                    record = dict()
                    record['doctor_id'] = row['doctor_id']
                    record['doctor_name'] = row['doctor_name']
                    record['doctor_hospital'] = row['doctor_hospital']
                    record['doctor_department'] = row['doctor_department']
                    record['update_time'] = row['update_time']
                    record['type'] = row['type']
                    # print(academic_first_tag)
                    record['academic_first_tag'] = academic_first_tag
                    record['academic_second_tag'] = self.parse_academic_influence(pract_experien, 2)
                    # record['province'] = row['province']
                    process_academic_record_list.append(record)

                "杂志编委标签生成"
                # print("杂志编委标签生成")
                pract_experien = self.replace_punctuation(row['pract_experien_all'])
                academic_first_tag = self.parse_editorial_board(pract_experien, 1)
                if academic_first_tag is not None:
                    record = dict()
                    record['doctor_id'] = row['doctor_id']
                    record['doctor_name'] = row['doctor_name']
                    record['doctor_hospital'] = row['doctor_hospital']
                    record['doctor_department'] = row['doctor_department']
                    record['update_time'] = row['update_time']
                    record['type'] = row['type']
                    # print(academic_first_tag)
                    record['academic_first_tag'] = academic_first_tag
                    record['academic_second_tag'] = self.parse_editorial_board(pract_experien, 2)
                    # record['province'] = row['province']
                    process_academic_record_list.append(record)

                "国务院特殊津贴标签生成"
                # print("国务院特殊津贴标签生成")
                pract_experien= self.replace_punctuation(row['pract_experien_all'])
                academic_first_tag = self.parse_allowance(pract_experien, 1)
                if academic_first_tag is not None:
                    record = dict()
                    record['doctor_id'] = row['doctor_id']
                    record['doctor_name'] = row['doctor_name']
                    record['doctor_hospital'] = row['doctor_hospital']
                    record['doctor_department'] = row['doctor_department']
                    record['update_time'] = row['update_time']
                    record['type'] = row['type']
                    # print(academic_first_tag)
                    record['academic_first_tag'] = academic_first_tag
                    record['academic_second_tag'] = self.parse_allowance(pract_experien, 2)
                    # record['province'] = row['province']
                    process_academic_record_list.append(record)

                "学历职称"
                # print("学历职称")
                pract_experien = self.replace_punctuation(row['pract_experien_all'])
                academic_first_tag = self.parse_education(pract_experien, 1)
                if academic_first_tag is not None:
                    record = dict()
                    record['doctor_id'] = row['doctor_id']
                    record['doctor_name'] = row['doctor_name']
                    record['doctor_hospital'] = row['doctor_hospital']
                    record['doctor_department'] = row['doctor_department']
                    record['update_time'] = row['update_time']
                    record['type'] = row['type']
                    # print(academic_first_tag)
                    record['academic_first_tag'] = academic_first_tag
                    record['academic_second_tag'] = self.parse_education(pract_experien, 2)
                    # record['province'] = row['province']
                    process_academic_record_list.append(record)

                "博士生导师&硕士生导师"
                # print("博士生导师&硕士生导师")
                pract_experien= self.replace_punctuation(row['pract_experien_all'])
                academic_first_tag = self.parse_master_doctor(pract_experien, 1)
                if academic_first_tag is not None:
                    record = dict()
                    record['doctor_id'] = row['doctor_id']
                    record['doctor_name'] = row['doctor_name']
                    record['doctor_hospital'] = row['doctor_hospital']
                    record['doctor_department'] = row['doctor_department']
                    record['update_time'] = row['update_time']
                    record['type'] = row['type']
                    # print(academic_first_tag)
                    record['academic_first_tag'] = academic_first_tag
                    record['academic_second_tag'] = self.parse_master_doctor(pract_experien, 2)
                    # record['province'] = row['province']
                    process_academic_record_list.append(record)

                "教授、副教授、讲师、助教标签"
                # print("教授、副教授、讲师、助教标签")
                pract_experien = self.replace_punctuation(row['pract_experien_all'])
                academic_first_tag = self.parse_professor(pract_experien, 1)
                if academic_first_tag is not None:
                    record = dict()
                    record['doctor_id'] = row['doctor_id']
                    record['doctor_name'] = row['doctor_name']
                    record['doctor_hospital'] = row['doctor_hospital']
                    record['doctor_department'] = row['doctor_department']
                    record['update_time'] = row['update_time']
                    record['type'] = row['type']
                    # print(academic_first_tag)
                    record['academic_first_tag'] = academic_first_tag
                    record['academic_second_tag'] = self.parse_professor(pract_experien, 2)
                    # record['province'] = row['province']
                    process_academic_record_list.append(record)

                "研究员或副研究员"
#                 print("研究员或副研究员")
                pract_experien = self.replace_punctuation(row['pract_experien_all'])
                academic_first_tag = self.parse_researcher(pract_experien, 1)
                if academic_first_tag is not None:
                    record = dict()
                    record['doctor_id'] = row['doctor_id']
                    record['doctor_name'] = row['doctor_name']
                    record['doctor_hospital'] = row['doctor_hospital']
                    record['doctor_department'] = row['doctor_department']
                    record['update_time'] = row['update_time']
                    record['type'] = row['type']
#                     print(academic_first_tag)
                    record['academic_first_tag'] = academic_first_tag
                    record['academic_second_tag'] = self.parse_researcher(pract_experien, 2)
                    # record['province'] = row['province']
                    process_academic_record_list.append(record)

                "将结果保存到mongodb"
            if process_academic_record_list:
#                 print("数据保存")
                db[output_table].insert_many(process_academic_record_list)
#                 print('学术标签保存到mongodb')


    def replace_punctuation(self,str_):
        result=str(str_).replace(" ","，").replace("、","，").replace("    ","，").replace("\n","，").replace("；","，").replace(",","，").replace("：","，").replace(":","，").replace("。","，").replace(".","，").replace(";","，").replace("<br>","，")
        return result

    def parse_school(self,str):
        if re.findall(self.school_flag_re,str):
            words, ners = fool.analysis(str)
            for s in ners:
                if s[2] == 'org':
                    for school in self.school_flag:
                       # result = s[3] if s[3].find(school) > -1 else "无"
                       result = s[3] if s[3].endswith(school)  else "无"
                       if result != "无":
                            return result

    def parse_tea_and_stu(self,str):
        if re.findall("师从于|师从",str):
            words, ners = fool.analysis(str)
            for ss in ners:
                result = ss[3] if ss[2] == "person" else "无"
                if result != "无":
                    return result
                
    def parse_teacher_and_student(self,str):
        if str.find("师从") > -1:
            str_split = str.split("。")
            for s in str_split:
                str_temp = s.split("，")
                for s_ in str_temp:
                    if re.findall("师从于|师从",str):
                        words, ners = fool.analysis(s_)
                        for ss in ners:
                            result = ss[3] if ss[2] == "person" else "无"
                            if result != "无":
                                return result
                            
    def process_academy(self,query={}):
        df = self.read_mongo_academic2Df('Haodf_Doctor_Info_re',query=query)
        df = df.loc[:, ['doctor_department', 'doctor_name', 'doctor_hospital', 'pract_experien']]
        df['pract_experien'] = df['pract_experien'].apply(self.replace_punctuation)
        df['academy']=df['pract_experien'].apply(self.parse_school)
        df=df.dropna(axis=0, how='any')

    def process_relation_name(self,query={}):
        df = self.read_mongo_academic2Df('Haodf_Doctor_Info_full',query=query)
        df['pract_experien'] = df['pract_experien'].apply(self.replace_punctuation)
        df['relation_name']=df['pract_experien'].apply(self.parse_teacher_and_student)
        df = df.dropna(axis=0, how='any')
        df['relation_type'] = 1

    def process_academy4mongodb(self,input_table="", query={}, output_table="",db="",limit_num=0,skip_num=0):
        df = self.read_mongo_academic2Df(col= input_table,query=query,db=db,limit_num=limit_num,skip_num=skip_num)
        count = 0

        academy_list = []
        academy_doctor_exception_list = []

        try:
            for index, row in df.iterrows():
                count = count + 1
                # print(count)
                doctor_id = row['doctor_id']
                doctor_hospital = row['doctor_hospital']
                doctor_name = row['doctor_name']
                doctor_department = row['doctor_department']
                update_time = row['update_time']
                # province = row['province']
                personal_intro = self.replace_punctuation(row['pract_experien_all'])
                # print(personal_intro)
#                 print(doctor_name)
                str_split= personal_intro.split("，")
                # print(str_split)
                contents = dict()
                "去重"
                for ss in str_split:
                   # print(ss)
                   contents[ss] = ss
                for content in contents:
                   if content.find('毕业于') > -1 :   #//// 毕业于后面的短语提出来 需再用实体包识别出学校

                       content_str = re.findall('毕业于(.*)?',content)[0]
                       if not re.match('^[0-9]',content_str):
                           words, ners = fool.analysis(content_str)
                           if len(ners[0]) > 0:
                               for s_ in ners:
                                   for s in s_:
                                       if s[2] == 'org':
                                           # print("yes")
                                           for school in self.school_flag:
                                               if s[3].endswith(school):
                                                   record = dict()
                                                   record['doctor_id'] = doctor_id
                                                   record['doctor_name'] = doctor_name
                                                   record['doctor_hospital'] = doctor_hospital
                                                   record['doctor_department'] = doctor_department
                                                   record['update_time'] = update_time
                                                   record['academy'] = s[3]
                                                   academy_list.append(record)
                   else:
                       words, ners = fool.analysis(content)
                       # print(ners)
                       # print(len(ners[0]))
                       if len(ners[0]) > 0 :
                           for s_ in ners:
                               for s in s_:
                                    "校友关系"
                                    # print(s)
                                    # print(s[2])
                                    if s[2] == 'org':
                                        # print("yes")
                                        for school in self.school_flag:
                                            if s[3].endswith(school) :
                                                record = dict()
                                                academy_index = s[3].find(school) + len(school)
                                                record['doctor_id'] = doctor_id
                                                record['doctor_name'] = doctor_name
                                                record['doctor_hospital'] = doctor_hospital
                                                record['doctor_department'] = doctor_department
                                                record['update_time'] = update_time
                                                record['academy'] =  s[3]
                                                # record['province'] = province
                                                academy_list.append(record)
        except Exception as e:
            print(doctor_name)
            print(str_split)
            print(ss)
            academy_doctor_exception = []
            academy_doctor_exception.append(doctor_name)
            academy_doctor_exception.append(doctor_hospital)
            academy_doctor_exception.append(doctor_department)
            academy_doctor_exception.append(count)
            academy_doctor_exception_list.append(academy_doctor_exception)
            print(count)
            print("错误异常")
            logging.error(e)
            print("重新调用程序继续执行")
            self.process_academy4mongodb(db= db,table= input_table,query= query,output_table=output_table)

        "医生学院保存到mongodb"
        #self.init_mongo_conn()
        # db = self.mongodb_conn.get_default_database()
        #db = self.mongodb_conn['Doctor_Medicine_Related_DB']
        print(academy_doctor_exception_list)
        if academy_list:
            result = db[output_table].insert_many(academy_list)
            print('医生学院保存到mongodb')

    def process_tea_and_stu4mongodb(self,input_table="", query={}, output_table="",db="",limit_num=0,skip_num=0):
        tea_stu_record_list = []
        df = pd.DataFrame(list(db[input_table].find(query).limit(limit_num).skip(skip_num)))
        for index, row in tqdm(df.iterrows()):
            doctor_id = row['doctor_id']
            doctor_hospital = row['doctor_hospital']
            doctor_name = row['doctor_name']
            update_time = row['update_time']
            type = row['type']
            doctor_department = row['doctor_department']
            pract_experien_all = row['pract_experien_all']
            pract_experien = row['pract_experien_all']
            personal_intro = self.replace_punctuation(row['pract_experien_all'])
            if '师从' in personal_intro:
                str_split= personal_intro.split("，")
                contents = dict()
                for ss in str_split:
                    contents[ss] = ss
                for content in contents:
                    if '师从' in content:
                        words, ners = fool.analysis(content)
                        if len(ners[0]) > 0 :
                            for s in ners[0]:
                                if s[2] == 'person' and str(s[3]).find('从于') == -1:
                                    record = dict()
                                    record['doctor_id'] = doctor_id
                                    record['doctor_name'] = doctor_name
                                    record['doctor_hospital'] = doctor_hospital
                                    record['doctor_department'] = doctor_department
                                    record['update_time'] = update_time
                                    record['pract_experien_all'] = pract_experien_all
                                    record['pract_experien'] = pract_experien
                                    record['type'] = type
                                    record['relation_name']=s[3]
                                    record['relation_department']=''
                                    record['relation_hospital'] = ''
                                    tea_stu_record_list.append(record)

        "师生关系保存到mongodb"
        print("师生关系保存开始")
        if tea_stu_record_list:
            print("存在")
            db[output_table].insert_many(tea_stu_record_list)
            print("师生关系保存结束")
        else:
            print("不存在")


if __name__ == '__main__':
    doctorAcademic = DoctorTecherLabel()
    mongodb_host = "192.168.1.135"
    mongodb_db = "Doctor_Medicine_Related_DB"
    mongodb_user = "dbuser"
    mongodb_pwd = "!qaz2wsx"
    uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
        mongodb_user, mongodb_pwd, mongodb_host, mongodb_db, mongodb_db)
    mongodb_conn = pymongo.MongoClient(uri)
    db = mongodb_conn['Doctor_Medicine_Related_DB']

    connect_sign = 2
    query_time = '20211102'
    label_type = "师生关系"
    limit_num = 0
    skip_num = 0
    input_table = "AI_doctor_intro"
    

    query = {'update_time':query_time}
    "毕业院校-旧版"
#     if label_type == "毕业院校":
#         print("毕业院校生成开始")
#         print(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
#         print("son_one:%s  father:%s" % (os.getpid(), os.getppid()))
#         doctorAcademic.process_academy4mongodb(input_table=input_table, query=query,
#                                                output_table=output_table
#                                                , db=db, limit_num=limit_num, skip_num=skip_num)
#         print("毕业院校生成结束")
    if label_type == "师生关系":
        output_table = "AI_tag_teastu_relation"
        print("师生关系生成开始")
        print(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        doctorAcademic.process_tea_and_stu4mongodb(input_table=input_table, query=query,
                                               output_table=output_table
                                               , db=db, limit_num=limit_num, skip_num=skip_num)
        print("师生关系生成结束")
        
    elif label_type == "学术标签":
        output_table = "AI_tag_academic_label"
        print("学术标签生成开始")
        print(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        doctorAcademic.process_academic_label(input_table=input_table, query=query,
                                               output_table=output_table
                                               , db=db, limit_num=limit_num, skip_num=skip_num)
        print("学术标签生成结束")
        
    else:
        print("输入标签类型")
