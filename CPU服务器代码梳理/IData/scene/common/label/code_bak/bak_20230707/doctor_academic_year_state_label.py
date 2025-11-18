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
    
    df = pd.read_excel('标签关键词汇总.xlsx',sheet_name='毕业院校')
    df.fillna('',inplace=True)
    df_keyword = df.loc[df['version']==max(df.version)]
    df_keyword = df_keyword.rename(columns={"毕业关键词":"graduate_re","组织关键词":"school_flag_re","排除短语关键词":"exclusion_re","排除学校关键词":"school_exclusion","学历关键词":"degree_re"})

    graduate_re = df_keyword.graduate_re.values[0]
    school_flag_re = df_keyword.school_flag_re.values[0]
    exclusion_re = df_keyword.exclusion_re.values[0]
    school_exclusion = df_keyword.school_exclusion.values[0]
    degree_re = df_keyword.degree_re.values[0]
#     print(graduate_re,'\n',school_flag_re,'\n',exclusion_re,'\n',school_exclusion)
    

    "区别是否是进修"
    study_words = "进修|研修|深造|留学|学习"

    foreign_country_re = "|".join(foreign_country)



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
    
    "获取学历"
    def get_degree(self,content):
        degree = re.findall(self.degree_re,content)
        return degree[0] if degree else ''
    
    "获取专业"
    def get_major(self,content):
        majors = []
        "LAC识别专业"
        lac.load_customization('lac_major.txt', sep=None)
        seg_result = lac.run(content)
        for index, seg_sign in enumerate(seg_result[1]):
            seg_major = seg_result[0][index]
            if seg_sign == 'MAJOR':
                majors.append(seg_major)
        return majors[0] if majors else ''
    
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
        lac.load_customization('lac_academy.txt', sep=None)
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
        academy_index = content.find(academy)
        graduation_year_index = ""
        "进行判断的标志"
        graduation_year_sign = 0
        for graduation_year_str in graduation_year_list:
            graduation_year_index_sign = academy_index - content.find(graduation_year_str)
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

        doctor_academy_list = []
        for item in tqdm(df):
            doctor_id = item['doctor_id']
            source = item['source']
            update_time = item['update_time']
            personal_intro = self.replace_punctuation(item['pract_experien'])
            content_list = personal_intro.split("，")
            "去重"
            content_list = list(set(content_list))
            "处理"
            for content in content_list:
                academy_dict = {}
                academy_dict['doctor_id'] = doctor_id
                academy_dict['update_time'] = update_time
                academy_dict['source'] = source
                academy_dict['phrase'] = content
                academy_dict['pract_experien'] = item['pract_experien']
                academy_list = []
                graduation_year_list = []

                "对语句进行排除"
                if re.findall(self.graduate_re, content) and re.findall(self.school_flag_re, content) and not re.findall(self.exclusion_re,content):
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
                        if academy:
                            academy_dict['graduate_academy'] = academy
                            academy_dict['graduate_year'] = graduation_year
                            academy_dict['graduate_state'] = key_word
                            academy_dict['graduate_degree'] = self.get_degree(content)
                            academy_dict['education_major'] = self.get_major(content)
                            doctor_academy_list.append(academy_dict)
                    # Test_jxxv_20220614_补充多个院校逻辑缺失_去除判断年份长度逻辑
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
                            if academy:
                                academy_dict = {}
                                academy_dict['doctor_id'] = doctor_id
                                academy_dict['update_time'] = update_time
                                academy_dict['source'] = source
                                academy_dict['phrase'] = content
                                academy_dict['pract_experien'] = item['pract_experien']
                                academy_dict['graduate_academy'] = academy
                                academy_dict['graduate_year'] = graduation_year
                                academy_dict['graduate_state'] = key_word
                                academy_dict['graduate_degree'] = self.get_degree(content)
                                academy_dict['education_major'] = self.get_major(content)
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
                        if academy:
#                             print(academy)
                            academy_dict['graduate_academy'] = academy
                            academy_dict['graduate_year'] = graduation_year
                            academy_dict['graduate_state'] = key_word
                            academy_dict['graduate_degree'] = self.get_degree(content)
                            academy_dict['education_major'] = self.get_major(content)
                            doctor_academy_list.append(academy_dict)
                    # Test_jxx_20220614~20220614 临时补充未提取学校的数据
#                     else:
#                         academy_dict['graduate_academy'] = ''
#                         academy_dict['graduate_year'] = ''
#                         academy_dict['graduate_state'] = ''
#                         doctor_academy_list.append(academy_dict)
                
                
#         for item in doctor_academy_list:
#             print(item)
#             print('update_time:', item['update_time'], 'phrase: ', item['phrase'], 'graduate_academy: ', item['graduate_academy'], 'graduate_year: ', item['graduate_year'], 'graduate_state: ', item['graduate_state'])
        db[output_table].insert_many(doctor_academy_list)

if __name__ == '__main__':
    doctorAcademic = DoctorAcademicLabel()
    'doc_yiling_main_info_20210715'
   
    input_table = "algorithm_doctor_info"
    output_table = "AI_algorithm_result_graduate_school_test_20220623"
    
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
    query = {'doctor_id':{'$regex':'0000408dbece4e004274dc641fbadeac|0006f04cab286d267a4c062410818540|00084032896cabe80285672a56c1ab73|00096d224f78fc5a099ad32f7b1ca0b0|000b24613fcf1557110b35db0ca8d0ef|000bae95382be59bde4eb629616b3357|000cc2c3150978a057430a2660cfa72f|00126e435bcda3c703a30e152850166d|0014028fbfb6d7edb07248a7d0eb6d2e|0015ec47ff45bf002741ad7f24be6b7c|0017645cb3d246d82e57e4ee6af54aa7|001952e5ff67390f528da8d7bf9c513d|0019f241c2c85ef17bee5775b395349a|001afc5e8a6b5b9d9eee8fef32c7475d|001b0994cc51f87e2513f8886f52ff6d|001d27b3045c63bd41692640789bc467|001f0f13566b252e26601084590b4b48|0022571391e6de1e0b7c0fb683e038b3|002266cf9ecd8037724cc6786d0313f9|00282006ff419f2488b00d2debcb06bc|002862da27b27b1c4ef179cc683712d6|002ab2c4c018b5397a7bd6ed4c5c1242'}}
    doctorAcademic.process_academy4mongodb(input_table=input_table,query = query,output_table = output_table,db=db,limit_num=limit_num,skip_num=skip_num)


