# -*- coding:utf8 -*-
import pandas as pd
import json
import pymongo
import fool
import re
import numpy
import logging
import logging.config
from LAC import LAC
from tqdm import tqdm
lac = LAC(mode='lac')

"""
进一步调整程序  ： 将院校 == ‘学校、毕业学校’
"""

class DoctorAcademicLabel(object):
    foreign_country = [ '智利','阿根廷','乌拉圭','巴拉圭','巴西','厄瓜多尔','秘鲁','玻利维亚','哥伦比亚','委内瑞拉','圭亚那','苏里南',
                        '墨西哥','危地马拉','伯利兹','萨尔瓦多','洪都拉斯','尼加拉瓜','哥斯达黎加','巴拿马','加拿大','美国',
                        '安哥拉','赞比亚','马拉维','莫桑比克','纳米比亚','博茨瓦纳','津巴布韦','南非','斯威士兰','莱索托','马达加斯加',
                        '毛里求斯','科摩罗','澳大利亚','新西兰','日本','韩国','朝鲜','蒙古','越南','柬埔寨','老挝','泰国','缅甸','菲律宾',
                        '文莱','马来西亚','新加坡','印度尼西亚','东帝汶','尼泊尔','不丹','巴基斯坦','印度','孟加拉国','马尔代夫','斯里兰卡',
                        "哈萨克斯坦","吉尔吉斯斯坦",'塔吉克斯坦','乌兹别克斯坦','土库曼斯坦',"阿富汗","伊朗","伊拉克","叙利亚","黎巴嫩",
                        "以色列","巴勒斯坦","约旦","沙特阿拉伯","巴林","卡塔尔","科威特","阿拉伯联合酋长国","阿曼","也门","格鲁吉亚",
                        "亚美尼亚","阿塞拜疆","土耳其","塞浦路斯",'冰岛','丹麦','挪威','瑞典','芬兰','英国','爱尔兰','法国','摩纳哥','荷兰','比利时','卢森堡',
                        "德国","瑞士","列支敦士登","波兰","捷克","斯洛伐克","奥地利","匈牙利",'爱沙尼亚','拉脱维亚','立陶宛','白俄罗斯',
                        '乌克兰','摩尔多瓦','俄罗斯',"葡萄牙","西班牙","安道尔","意大利","圣马力诺","梵蒂冈","马耳他",'斯洛文尼亚',' 克罗地亚','波斯尼亚和黑塞哥维那',
                        '黑山','塞尔维亚','阿尔巴尼亚','北马其顿','保加利亚','希腊','罗马尼亚']

    #进修、学习、交流学习、学术交流、访问学习、博士后、博士后研究、培训、研修、攻读、科研、科学研究、工作、深造、梅奥、访问学者、留学、公派、出国进修
    school_flag = ["医学院", "医学部", "医学院临床医学","大学","医学系",'University', 'university', '医专', '医学科学院', '学校', '学院']
    # exclusion_re = '卫生厅|卫生院|一院|二院|导师|医院|访问|教师|教授|教材|教学|带教|院长|任|评审专家|党委书记|' \
    #                '校长|带头人|会长|秘书|所长|奖|负责人|学报|编委|基金|党委委员|院士|杂志|主编|党委常委|委员|会员|高等学校|先进个人|党员|标兵|讲师|合作'
    exclusion_re = '培训|卫生厅|一院|二院|导师|访问|教师|教授|教材|教学|带教|院长|任|评审专家|党委书记|' \
                   '校长|带头人|会长|秘书|所长|奖|负责人|学报|编委|基金|党委委员|院士|杂志|主编|党委常委|委员|会员|高等学校|先进个人|党员|标兵|讲师|合作|老师|处长|工作|从事|研究|出版社|人才|名医|期刊|百人计划|接班人|杰出青年|称号|访学|调入|新光奖|骨科主治医师|年会|演讲'


    school_exclusion = "卫生院|医院|一院|二院|卫生厅|导师|访问|教师|教授|教材|教学|带教|医学中心|保健院|防治中心|外科中心|超声科|眼科中心|附院|三院|病院|白内障科|学会|分会|联谊会|委员会|编辑|协会|会计|毕业学校|引录|长期|专家|尤其|发表|不同|至今|经过|现任"

    "区别是否是进修"
    study_words = "进修|研修|深造|留学|学习"

    foreign_country_re = "|".join(foreign_country)

    school_flag_re = "|".join(school_flag)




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

    "生成年份 1949-2025"
    def generate_year(self):
        year_list = []
        year = 1949
        for i in range(1,75):
            year += 1
            year_list.append(str(year))
        return "|".join(year_list)
    "标点符号统一替换为中文逗号"
    def replace_punctuation(self,str_):
        # replace("：", "，")..replace(":","，")
        result=str(str_).replace('－','-').replace('&ldquo;',"").replace("名医汇：","").replace("名医汇:","").replace("&rdquo;","").replace("、", "，").replace("    ","，").replace("\n","，").replace(",","，").replace("；","，").replace("。","，")\
            .replace(".","，").replace(";","，").replace("<br>","，")
        return result

    "将外国学校补充全"
    def deal_foreign_universities(self,academy,content):
        if re.search('[a-zA-Z]', academy) and not re.search(self.foreign_country_re,academy) and re.search(self.foreign_country_re, content) and not re.search('和|及',content):
            country = re.search(self.foreign_country_re, content)[0]
            country_index = content.find(country)
            academy_index = content.find(academy) + len(academy)
            academy = content[country_index:academy_index]
        return academy


    "清洗院校数据 -去除院校里 数字 年 月 -  以及包含系却不以系结尾的"
    def deal_academy(self,academy):
        academy = re.sub('\d+|-|年|月', "", academy)
        if re.findall('系',academy) and not academy.endswith('系'):
            system_index = academy.rfind('系')
            academy = academy[:system_index + 1]

        if academy and academy[-1] == '医':
            academy = ""

        if not re.sub('医科大学|大学|医学院|毕业学校|中医学院|市中药学校', "", academy.strip()):
            academy = ""
        return academy

    "读取数据"
    def read_data(self,db,input_table,query,limit_num,skip_num):
        #if sign == 0:  #本地连接
        #    db = self.get_mongodb_conn_local()
        #elif sign == 1: #外网服务器
        #    db = self.get_mongodb_conn_server()
        #else:
        #    db = self.get_mongodb_conn_inner_server()
        "读取数据"
        df = db[input_table].find(query).limit(limit_num).skip(skip_num)
        return df


    def LAC_recognize_academy(self,content,academy_list):
        "20220524_jxx_通用需求_加载干预词典"
        lac.load_customization('academy_lac.txt', sep=None)
        "LAC识别院校"
        seg_result = lac.run(content)
        for index, seg_sign in enumerate(seg_result[1]):
            seg_school = seg_result[0][index]

            if seg_sign == 'ORG' and re.findall(self.school_flag_re, seg_school) and not re.findall(self.school_exclusion, seg_school) :
                # print(seg_school)
                academy_list.append(seg_school)
        return academy_list

    "处理一个院校 多个毕业年份的情况 最终只取一个"
    def deal_oneacademy2manyyear(self,content,academy,graduation_year_list,graduation_year):
        # print("处理问题")
        # print(graduation_year_list)
        # print(graduation_year)
        academy_index = content.find(academy)
        graduation_year_index = ""
        "进行判断的标志"
        graduation_year_sign = 0
        # print(content)
        # print(academy)
        for graduation_year_str in graduation_year_list:
            graduation_year_index_sign = academy_index - content.find(graduation_year_str)
            # print(graduation_year_index_sign)
            if graduation_year_index_sign > 0:
                graduation_year_sign = 1
                if graduation_year_index :
                    if graduation_year_index_sign < graduation_year_index:
                        graduation_year_index = graduation_year_index_sign
                        graduation_year = graduation_year_str
                else:
                    graduation_year_index = graduation_year_index_sign
                    graduation_year = graduation_year_str

        if graduation_year_sign ==0:
            graduation_year = ""
        return graduation_year


    def arrange_graduation_year(self,content,graduation_year_list,year_re):
        if graduation_year_list:
            for graduation_year in graduation_year_list:
                if re.findall("-",graduation_year) and not re.findall("月",graduation_year) \
                                and len(re.findall(year_re,graduation_year))<2:
                    graduation_year_list = re.findall('(\d{4}-\d{4})', content)
        return graduation_year_list

    def deal_graduation_year(self,graduation_year):
        if not graduation_year[0].isdigit():
            num = re.search(r'\d+', graduation_year).group()[0]
            graduation_year =graduation_year[graduation_year.find(num):]
        graduation_year = graduation_year.replace('至今','').replace('月年','月')
        graduation_year = re.sub(r"\s+", "", graduation_year)
        if re.findall('–|~|-',graduation_year[-1]):
            graduation_year = graduation_year[:-1]
        if len(re.findall('年', graduation_year)) > 1 and len(re.findall('月', graduation_year)) == 1 and graduation_year[-1] == '年':
            #graduation_year = re.findall('\d{4}年', graduation_year)[1]
            graduation_year_list = re.findall('\d{4}年', graduation_year)
            if len(graduation_year_list) ==1:
                graduation_year = graduation_year_list[0]
            if len(graduation_year_list) >1:
                graduation_year = graduation_year_list[1]
        return graduation_year

    "处理程序"
    def process_academy4mongodb(self,input_table="",query = {},output_table = "",db="",limit_num=0,skip_num=0):

        #if sign == 0:  #本地连接
        #    db = self.get_mongodb_conn_local()
        #elif sign == 1: #外网服务器
        #    db = self.get_mongodb_conn_server()
        #else:
        #    db = self.get_mongodb_conn_inner_server()

        "读取数据"
#         print(input_table)
        df = self.read_data(db,input_table,query,limit_num,skip_num)
        "生成年份"
        year_re = self.generate_year()
        "院校标志词"
        school_flag_re = "|".join(self.school_flag)

        doctor_academy_list = []
        count = 0
        for item in tqdm(df):
            count = count + 1
            doctor_id = item['doctor_id']
            doctor_hospital = item['doctor_hospital']
            doctor_name = item['doctor_name']
#             print(doctor_name)
            pract_experien = item['pract_experien']
            doctor_department = item['doctor_department']
            update_time = item['update_time']
            type = item['type']
            personal_intro = self.replace_punctuation(item['pract_experien_all'])
            content_list = personal_intro.split("，")
            # print(content_list)
            "去重"
            content_list = list(set(content_list))
            "处理"
            for content in content_list:
                academy_dict = {}
                academy_dict['doctor_id'] = doctor_id
                academy_dict['doctor_hospital'] = doctor_hospital
                academy_dict['doctor_name'] = doctor_name
                academy_dict['doctor_department'] = doctor_department
                academy_dict['update_time'] = '20220614'
                academy_dict['phrase'] = content
                academy_dict['type'] = type
                academy_dict['pract_experien'] = pract_experien
                academy_dict['pract_experien_all'] = item['pract_experien_all']
                academy_list = []
                graduation_year_list = []

                "对语句进行排除"
#                 if (re.findall(school_flag_re, content) and not re.findall(self.exclusion_re,content)) or (re.findall("毕业|本科|博士|硕士|研究生", content) and re.findall("工作|从事",content) and not re.findall("博士后|年会|演讲",content)):
                if re.findall(school_flag_re, content) and not re.findall(self.exclusion_re,content):
                    graduation_year = ""
                    content_year_list = []
                    "LAC识别院校"
                    academy_list = self.LAC_recognize_academy(content,academy_list)
#                     "fool识别院校 时间"
#                     words, ners = fool.analysis(content)
#                     # print(content)

#                     "如果LAC未识别出来院校 fool进行补充"
#                     if not academy_list:
#                         "院校"
#                         academy_list = [s[3] for s in ners[0] if s[2] == 'org' and re.findall(school_flag_re, s[3]) and not re.findall(self.school_exclusion, s[3]) ]
#                     "时间"
#                     graduation_year_list = [s[3] for s in ners[0] if s[2] == 'time' and re.findall(year_re, s[3])]


                    "对 graduation_year_list 进行判断 调整"
                    graduation_year_list = self.arrange_graduation_year(content, graduation_year_list, year_re)

                    graduation_year = "<bbr>".join(list(set(graduation_year_list)))

                    key_word = ""
                    "获取时间状态"
                    # print(content)
                    if re.findall('毕业',content) or (re.findall('获|取得',content) and  re.findall('学位|博士|硕士|学历|文凭',content)):
                        key_word = "毕业"
                    elif re.findall(self.study_words, content):
                        key_word = re.findall(self.study_words, content)[0]
                    elif re.findall('年起|年到|就读|考入|赴|年进|攻读',content) or (re.findall('年于|年在',content) and  re.findall('学习|进修|攻读|研修',content)):
                        key_word = "起"
                    # print(key_word)


                    "区分是否是进修或毕业等"

                    "///////将院校和毕业年份对应起来"
                    "院校只有一个  年份却有多个"
#                     print(academy_list)
#                     print(graduation_year_list)
                    if len(academy_list) == 1 and len(graduation_year_list) >= 1:
#                         print("一个院校多个年份")
                        academy = academy_list[0]
                        # print(graduation_year)
                        # print("只有一个院校 年份却有多个")
                        # "将年份部分短缺的用规则替换掉"
                        # if re.findall(year_re, content):
                        #     content_year_list = re.findall(year_re, content)
                        # if re.findall(year_re, graduation_year):
                        #     graduation_year_list = re.findall(year_re, graduation_year)
                        # if len(content_year_list) > len(graduation_year_list):
                        #     graduation_year = "-".join(content_year_list)

                        "将外国大学有英文的补全"
                        academy = self.deal_foreign_universities(academy, content)
                        "清洗院校数据 -去除数字 年 月 -  以及包含系却不以系结尾的"
                        academy = self.deal_academy(academy)
                        "只取一个毕业年份"
                        graduation_year = self.deal_oneacademy2manyyear(content, academy, graduation_year_list,graduation_year)
                        "清洗毕业年份"
                        if graduation_year:
                            graduation_year = self.deal_graduation_year(graduation_year)
                        "清洗时间状态"
                        if len(re.findall(year_re,graduation_year)) > 1 and not re.findall(self.study_words,key_word):
                            key_word = ""

                        if re.findall('起',graduation_year):
                            key_word = "起"
                            graduation_year = graduation_year.replace("起","")
#                         if academy:
                        academy_dict['graduate_academy'] = academy
                        academy_dict['graduate_year'] = graduation_year
                        academy_dict['graduate_state'] = key_word
                        doctor_academy_list.append(academy_dict)
                    # Test_jxx_20220614_补充多个院校逻辑缺失_去除判断年份长度逻辑
#                     elif len(academy_list) > 1 and len(graduation_year_list) >= 1:
                    elif len(academy_list) > 1:
#                         print('有多个院校和年份时')
                        "有多个院校和年份时"
                        graduation_year_index_dict = {}
                        "年份-列表"
                        for graduation_year_str in graduation_year_list:
                            graduation_year_index = content.find(graduation_year_str)
                            graduation_year_index_dict[graduation_year_index] = graduation_year_str
                        array = numpy.array(list(graduation_year_index_dict.keys()))
                        "学校-列表"
                        for academy_str in academy_list:
                            academy_index = content.find(academy_str)
                            academy_index_list = list(academy_index - array)
                            min_index_list = [x for x in academy_index_list if x >= 0]
                            if min_index_list:
                                min_index = min(min_index_list)
                                graduation_year = graduation_year_index_dict.get(academy_index - min_index)
                            else:
                                graduation_year = ""

                            "将外国大学有英文的补全"
                            academy = self.deal_foreign_universities(academy_str, content)
                            "清洗院校数据 -去除数字 年 月 -"
                            academy = self.deal_academy(academy)
                            "清洗毕业年份"
                            if graduation_year:
                                graduation_year = self.deal_graduation_year(graduation_year)

                            "获取时间状态"
                            if re.findall('毕业', content) or (
                                    re.findall('获|取得', content) and re.findall('学位|博士|硕士|学历|文凭', content)):
                                key_word = "毕业"
                            elif re.findall(self.study_words, content):
                                key_word = re.findall(self.study_words, content)[0]
                            elif re.findall('年起|年到|就读|考入|赴|年进', content) or (
                                    re.findall('年于|年在', content) and re.findall('学习|进修|攻读|研修', content)):
                                key_word = "起"


                            "清洗时间状态"
                            if len(re.findall(year_re, graduation_year)) > 1 and not re.findall(self.study_words,key_word):
                                key_word = ""

                            if re.findall('起', graduation_year):
                                key_word = "起"
                                graduation_year = graduation_year.replace("起", "")
#                             if academy:
                            academy_dict = {}
                            academy_dict['doctor_id'] = doctor_id
                            academy_dict['doctor_hospital'] = doctor_hospital
                            academy_dict['doctor_name'] = doctor_name
                            academy_dict['doctor_department'] = doctor_department
                            academy_dict['update_time'] = update_time
                            academy_dict['type'] = type
                            academy_dict['phrase'] = content
                            academy_dict['pract_experien'] = pract_experien
                            academy_dict['pract_experien_all'] = item['pract_experien_all']
                            academy_dict['graduate_academy'] = academy
                            academy_dict['graduate_year'] = graduation_year
                            academy_dict['graduate_state'] = key_word
                            doctor_academy_list.append(academy_dict)

                    elif len(academy_list) == 1 :

                        academy = academy_list[0]
                        "补漏掉的年份"
                        if not graduation_year_list and re.findall(year_re,content):

                            content = re.sub('－|—|--|~|～','-',content)

                            if re.findall('年',content) and re.findall('月',content):
                                graduation_year_re = re.findall('(\d{4}年\d{1,2}月-\d{4}年\d{1,2}月)', content)
                                if not graduation_year_re:
                                    graduation_year_re = re.findall('(\d{4}年\d{1,2}月)', content)
                            elif re.findall('年',content):
                                graduation_year_re = re.findall('(\d{4}年-\d{4}年)', content)
                                if not graduation_year_re:
                                    graduation_year_re = re.findall('(\d{4}年)',content)
                            else:
                                graduation_year_re = re.findall('(\d{6}-\d{6})', content)
                                if not graduation_year_re:
                                    graduation_year_re = re.findall('(\d{4}-\d{4})', content)
                                    if not graduation_year_re:
                                        graduation_year_re = re.findall('(\d{4})', content)

                            if graduation_year_re :
                                if len(graduation_year_re) ==1:
                                    graduation_year = graduation_year_re[0]
                                else:
                                    graduation_year = self.deal_oneacademy2manyyear(content, academy,
                                                                                    graduation_year_re, graduation_year)

                        "将外国大学有英文的补全"
                        academy = self.deal_foreign_universities(academy, content)
                        "清洗院校数据 -去除数字 年 月 -"
                        academy = self.deal_academy(academy)

                        "清洗毕业年份"
                        if graduation_year:
                            graduation_year = self.deal_graduation_year(graduation_year)
                        else:
                            if not re.findall(self.study_words,key_word):
                                key_word = ""

                        "清洗时间状态"
                        if len(re.findall(year_re, graduation_year)) > 1 and not re.findall(self.study_words,key_word):
                            key_word = ""

                        if re.findall('起',graduation_year):
                            key_word = "起"
                            graduation_year = graduation_year.replace("起","")
#                         if academy:
#                             print(academy)
                        academy_dict['graduate_academy'] = academy
                        academy_dict['graduate_year'] = graduation_year
                        academy_dict['graduate_state'] = key_word
                        doctor_academy_list.append(academy_dict)
                    # Test_jxx_20220614~20220614 临时补充未提取学校的数据
                    else:
                        academy_dict['graduate_academy'] = ''
                        academy_dict['graduate_year'] = ''
                        academy_dict['graduate_state'] = ''
                        doctor_academy_list.append(academy_dict)
                
                
#         for item in doctor_academy_list:
#             print('type:', item['type'],'update_time:', item['update_time'], 'phrase: ', item['phrase'], 'graduate_academy: ', item['graduate_academy'], 'graduate_year: ', item['graduate_year'], 'graduate_state: ', item['graduate_state'])
        db[output_table].insert_many(doctor_academy_list)

if __name__ == '__main__':
    doctorAcademic = DoctorAcademicLabel()
    'doc_yiling_main_info_20210715'
   
    input_table = "AI_tag_graduate_school_test_20220527_"
    output_table = "AI_tag_graduate_school_test_20220527_1"
    
    mongodb_host = "192.168.1.135"
    mongodb_db = "Doctor_Medicine_Related_DB"
    mongodb_user = "dbuser"
    mongodb_pwd = "!qaz2wsx"
    uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
        mongodb_user, mongodb_pwd, mongodb_host, mongodb_db, mongodb_db)
    mongodb_conn = pymongo.MongoClient(uri)
    db = mongodb_conn['Doctor_Medicine_Related_DB']
    
    limit_num = 0
    skip_num = 0
    # 20220527_学校标签测试_短语中包含'和'
#     query = {'type':{'$regex':'强生HCP|通用'},'update_time':{'$regex':'20220414|20220419|20220420'},'graduate_academy':{'$regex':'Aarhus大学|Baylor|Baylor医学院|Case Western Reserve University|CaseWesternReserveUniversity|Curtin大学|DouglasMentalHealthUniversityInstitute|Duke University Medical Center|DukeUniversityMedicalCenter|Emory大学医学院|ESSEN大学|JeffersonUniversity|Loma Linda University|Loma Linda大学|Louis University School of Medicine|MAINZ大学|McGill University and Genome Quebec Innovation Centre|Michigan大学|Oslo大学|Tomas Jefferson大学|UMASS医学院|University of Rochester Medical Center|UnversitiyofLowa大学|Washington University in St|WashingtonUniversityinSt|Yousei University Medical College|安徽医科大学|澳大利亚Charles Gordon 医院|澳大利亚CharlesGordon|澳大利亚Wollongong大学|澳大利亚墨尔本Monash大学|澳大利亚悉尼大糖尿病中心|柏林自由大学Charité医学院|比利时 Ghent University Hospital|宾夕法尼亚大学|产业医科大学|丹麦Steno糖尿病中心|德国 KLINIK KASSEL 医疗中心|德国BONN大学|德国Humboldt(洪堡)大学|德国Humboldt（洪堡）大学|德国wiesbaden州立医院|德国Würzberg大学|第三军医大学|第四军医大学口腔医学院|俄亥俄州立大学|费城Thomas Jefferson University|复旦大学上海医学院|广州中山医科大学|华西医科大学口腔医学院|加拿大hompson Rivers University|加拿大hompsonRiversUniversity|加拿大McGill University的Centre for the study of Host Resistance|加拿大多伦多大学|美国 SUNY Upstate Medical University|美国 University of Southern California|美国AdvocateChristMedicalCenter|美国Barrow Neurological Institute|美国Case Western大学|美国Cleveland Clinic|美国EmoryUniversity|美国GLS药理学实验室|美国House耳研所|美国Houston Methodist Hospital|美国Loma Linda 大学|美国Loma Linda大学|美国MarylandUniversity|美国MAYO Clinic|美国Mayo Clinic医学中心|美国MayoClinic医学中心|美国MD Anderson Cancer Center|美国MDAndersonCancerCenter|美国Ohio州立大学|美国University of Southern California|美国UniversityofVirginia|美国波士顿TUFTS医学中心|美国达拉斯Medical Hospital|美国达拉斯MedicalHospital|美国加州大学旧金山分校|美国加州大学旧金山分校医学中心|美国堪萨斯大学医学院|美国路易维尔大学|美国纽约Hospital for Special Surgery|美国纽约HospitalforSpecialSurgery|美国匹滋堡大学|美国圣路易斯华盛顿大学|美国斯坦福大学|美国威斯康辛大学医学院|美国西奈山医学院|美国亚利桑那大学|密苏里大学医学院Ellis Fischel肿瘤中心|密苏里大学医学院EllisFischel肿瘤中心|牛津大学|日本金泽医科大学|斯坦福大学医院|田纳西大学|湘雅医学院|牙科大学UMDNJ|意大利Humanitas Research Hospital|英国UniversityofStrathclyde|约翰霍普金斯大学|约翰霍普斯金大学|约克大学','$regex':'和|及|与'}}
#     query = {'type':{'$regex':'强生HCP|通用'},'update_time':{'$regex':'20220414|20220419|20220420'},'graduate_academy':{'$regex':'美国MD Anderson Cancer Center|日本东京国立国际医疗中心|UniversityofIllinoisatUrbanaCh aign|美国佛罗里达迈阿密大学附属 Miller School of Medicine|Sylvester Comprehensive Cancer Centre|美国ClevelandClinic|IndianaandPurdueUniversityIndianapolisMedic'}}
    # 20220527_学校标签测试_短语中包含'年会|演讲'
#     query = {'type':{'$regex':'强生HCP|通用'},'update_time':{'$regex':'20220414|20220419|20220420'},'pract_experien_all':{'$regex':'年会|演讲'}}
    query = {'type':{'$regex':'强生HCP|通用'}}
    doctorAcademic.process_academy4mongodb(input_table=input_table,query = query,output_table = output_table,db=db,limit_num=limit_num,skip_num=skip_num)


