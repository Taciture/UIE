from tqdm import tqdm
import re,os
import math
import paramiko
import time
import pandas as pd
#引入公用包
from db_util import *

class Doctor_Association():
    
    def __init__(self):  
        df = pd.read_excel('标签关键词汇总.xlsx',sheet_name='协会任职')
        df.fillna('',inplace=True)
        df_keyword = df.loc[df['version']==max(df.version)]
        df_keyword = df_keyword.rename(columns={"协会任职关键词":"duty_re"})
        self.duty_re = df_keyword.duty_re.values[0]
        
        self.predict_table = "AI_label_extraction_result"
        self.predict_status = "association_predict_status"
        self.db_tools = DataBaseTools()

    def post_sort(self):
        duty_sort_list = [u'主席', u'副主席', u'会长', u'副会长', u'理事长', u'副理事长', u'秘书长',
                          u'副秘书长', u'主委', u'主任委员', u'名誉主任',u'副主委', u'副主任委员', u'常务理事',
                          u'理事常务', u'常委', u'常务委员', u'理事', u'专家', u'顾问', u'青年委员', u'青委', u'组长'
                        , u'副组长', u'委员', u'秘书', u'会员', u'成员', '默认']
        i = 29
        dict = {}
        for duty in duty_sort_list:
            i -= 1
            dict[duty] = i
        return dict

    "获取职位"
    def get_post(self,phrase_str,association):
        phrase_post = phrase_str.replace(association, '')
        post_gender = self.post_sort()
        post = ""
        if re.findall(self.duty_re, phrase_post):
            post_list = re.findall(self.duty_re, phrase_post)
            # print(post_list)
            if len(post_list) == 2 and '专家' in post_list and '成员' in post_list: #处理特殊情况 如：省市司法鉴定委员会专家库成员
                post = "成员"
            elif len(post_list) > 1:  #处理同一个协会 兼任多个职位
                post_index = -1
                for post_str in post_list:
                    if post_gender.get(post_str) > post_index:
                        post_index = post_gender.get(post_str)
                        post = post_str
            elif len(post_list) == 1:
                post = post_list[0]
#         print(post)
        post_pre = "原任|曾任|上一届|原|曾" 
#         if re.findall(post_pre,phrase_str):
#             post = post_pre
        if re.findall(post_pre,phrase_post):
            post = '曾任' + post
        elif re.findall("第.+?届",phrase_post):
            post = re.findall("第.+?届",phrase_post)[0] + post
        return post

    def replace_punctuation(self, str_):
        result = str(str_).replace(" ", "").replace("、", "，").replace("    ", "，").replace("\n", "").replace("；",
                                                                                                             "，").replace(
            ",", "，").replace("：", "，").replace(":", "，").replace("。", "，").replace(".", "，").replace("<br>","，").replace(";","，").replace("(","（").replace(")","）")
        return result
    
    "多次调用预测功能"
    def model_predict(self,process_query):
        hostname = '192.168.1.111'
        username = 'root'
        password = 'AIdata@C$Tem&78Ps2021'
        paramiko.util.log_to_file('syslogin.log')                             #发送paramiko日志到syslogin.log文件
        ssh = paramiko.SSHClient()                                            #创建一个SSH客户端client对象
        ssh.load_system_host_keys()                                           #获取客户端host_keys,默认~/.ssh/known_hosts,非默认路径需指定 
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname=hostname,username=username,password=password,allow_agent=False)    #创建SSH连接
        print("ssh exec_command: source /etc/profile;cd /home/jupyterhub_project/cuiyiping/entity_recognition_tool;rm -rf predict.log;python run_predict_label.py --corpus_type='协会' --query='%s' >> predict.log" %(str(process_query).replace('\'','\"')))
        stdin,stdout,stderr = ssh.exec_command("source /etc/profile;cd /home/jupyterhub_project/cuiyiping/entity_recognition_tool;rm -rf predict.log;python run_predict_label.py --corpus_type='协会' --query='%s' >> predict.log" %(str(process_query).replace('\'','\"')))
        stderr.readlines()
        ssh.close()
        print('连接关闭')


    def get_result(self,df_source,process_query):
        process_query = "%s and %s is null" % (process_query,self.predict_status)
        df_process = self.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=process_query)
        if not df_process.empty:
            # "调用预测功能"
            self.model_predict(process_query)

        "最终结果—对应回医生并提取职称"
        predict_query = "select distinct phrase,word from %s where label = '协会' and sign = '%s'" % (self.predict_table,'N')
        df_predict = self.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=predict_query)
        data_dict = {}
        "杂词"
        ex_list = ['及','分', '年','（']
        for index,item in df_predict.iterrows():
            phrase = item['phrase']
            word = item['word']
            "过滤无效数据"
            if re.findall('/', word):
                word_list = word.split('/')
                word_store_list = []
                for w in word_list:
                    if len(w) > 3:
                        word_store_list.append(w)
                word = "/".join(word_store_list)
            "过滤无效数据"
            if word and len(word) > 2 and not word.endswith('大学') and not word.endswith('促进会') \
                    and re.findall('会|联盟|专家组', word) and not re.findall('社会保障|社会发展|联谊会|同学会', word):
                data_dict[phrase] = self.replace_punctuation(word)

        "读取简介中的数据 对接模型结果 并匹配职称"
        data_list = []
        for index,item_ in df_source.iterrows():
            pract_experien = item_['pract_experien']
            pract_experien_str = self.replace_punctuation(pract_experien)
            pract_experien_list = pract_experien_str.split('，')
            phrase_list = [pract_experien_ for pract_experien_ in pract_experien_list if
                           pract_experien_ and len(pract_experien_) > 2 and re.findall('会|联盟|专家组', pract_experien_)
                           and not re.findall('年会|研讨会|会议|社会发展', pract_experien_)]

            association_post_list = []
            association_phrase_list = []
            for phrase_str in phrase_list:
                "存储不变字符"
                phrase_str = phrase_str.strip()
                phrase_str_ = phrase_str
                if data_dict.get(phrase_str):
                    association = data_dict.get(phrase_str)
                    # print(association)
                    "对结果数据除杂"
                    if re.findall('/', association):
                        word_list = association.split('/')
                        for w in word_list:
                                post = ""
                                "提取协会"
                                "除杂"
                                if w[0] == "和":
                                    w = w[1:]
                                w_len = len(w) -1
                                if w[w_len] in ex_list :
                                    w = w[:w_len]
                                # association_list.append(w)
                                "提取职称"

                                association_index = phrase_str.find(w) + len(w)
                                phrase_str = phrase_str[association_index:]
                                if re.findall(self.duty_re, phrase_str):
                                    post = re.findall(self.duty_re, phrase_str)[0]
                                    "职位与协会的距离验证"
                                    post_index = phrase_str.find(post)
                                    # print(phrase_str_)
                                    # print(association_index)
                                    # print(post_index)
                                    
                                    post_pre = "前任" + post
                                    if re.findall(post_pre,phrase_str):
                                        post = post_pre
                                    
                                    if (association_index - post_index) < 5:
                                        post = ""

                                association_post_list.append(w + '#' + post)
                                "存相关短语"
                                association_phrase_list.append(phrase_str_)
#                                     item_dict = {}
#                                     item_dict['doctor_name'] = doctor_name
#                                     item_dict['doctor_department'] = doctor_department
#                                     item_dict['doctor_hospital'] = doctor_hospital
#                                     item_dict['pract_experien_all'] = pract_experien_all
#                                     item_dict['phrase'] = phrase_str_  #存不变字符
#                                     item_dict['association'] = w + '#' + post
#                                     data_list.append(item_dict)

                    else:
                        "提取协会"
                        "除杂"
                        if association[0] == "和":
                            association = association[1:]
                        association_len = len(association)-1
                        if association[association_len] in ex_list :
                            association = association[:association_len]

                        "补充xxx届"
                        if re.findall('(第.*届)', phrase_str[0:6]) and not re.findall('(第.*届)',association):
                            session = re.findall('(第.*届)', phrase_str)[0]
                            session_str = session + association
                            if re.findall(session_str.replace('[','\[').replace(']','\]'), phrase_str):
                                association = session_str

                        "补充xxx组"
                        supply_re = '专家组|学组|专家库|评议组'
                        if re.findall(supply_re, phrase_str) and not re.findall(supply_re,association):
                            supply = re.findall(supply_re, phrase_str)[0]
                            association_supply = association + supply
                            if re.findall(association_supply, phrase_str):
                                association = association_supply
                            else:
                                word_list = re.findall('(%s.*%s)' % (association, supply), phrase_str)
                                if word_list:  # 如：浙江省医学会医疗事故鉴定专家组成员
                                    association = word_list[0]
                        
                        "判断书名号是否缺失 如缺则补充"
                        if association.find('》') > -1 and  association.find('《') == -1:
                                association = "《" + association
                        
                        
                        "提取职称 同时有前任 和 现任"
                        phrase_post = phrase_str.replace(association, '')
                        
                        if re.findall('前任',phrase_post) and re.findall('现任',phrase_post) and len(re.findall(self.duty_re,phrase_post)) == 2:
                            post_list = re.findall(self.duty_re,phrase_post)
                            for post in post_list:
                                post_str = "%s|%s"%('前任'+post,'现任'+post)
                        #         print(post_str)
                                if re.findall(post_str,phrase_post) :
                                    post = re.findall(post_str,phrase_post)[0]
                                    association_post_list.append(association + '#' + post)
                                    association_phrase_list.append(phrase_str_)
#                                         item_dict = {}
#                                         item_dict['doctor_name'] = doctor_name
#                                         item_dict['doctor_department'] = doctor_department
#                                         item_dict['doctor_hospital'] = doctor_hospital
#                                         item_dict['pract_experien_all'] = pract_experien_all
#                                         item_dict['phrase'] = phrase_str
#                                         item_dict['association'] = association + '#' + post
#                                         data_list.append(item_dict)
                        else:                                    

                            "提取职称 提取一个"
                            if not re.findall('奖|师承',phrase_str_):
                                post = self.get_post(phrase_post, association)
                                association_post_list.append(association + '#' + post)
                                association_phrase_list.append(phrase_str_)

#                                 item_dict = {}
#                                 item_dict['doctor_name'] = doctor_name
#                                 item_dict['doctor_department'] = doctor_department
#                                 item_dict['doctor_hospital'] = doctor_hospital
#                                 item_dict['pract_experien_all'] = pract_experien_all
#                                 item_dict['phrase'] = phrase_str
#                                 item_dict['association'] = association + '#' + post
#                                 data_list.append(item_dict)

                        # association_list.append(association)
            # 短语字段暂时不入表
            # item_['phrase'] = "/".join(list(set(association_phrase_list)))
            # item_['association_post'] = ";".join(list(set(association_post_list)))
            for association_post in list(set(association_post_list)):
                item_ = item_.copy()
                item_['association_name'] = association_post.split('#')[0] if re.findall('#',association_post) else association_post
                item_['association_title'] = association_post.split('#')[1] if re.findall('#',association_post) else ''
                data_list.append(item_)

        return pd.DataFrame(data_list)





