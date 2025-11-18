import re
import math
import paramiko
import time
import pandas as pd
from tqdm import tqdm
#引入公用包
from db_util import *

class Doctor_Periodical():
    
    def __init__(self):  
        self.period_post_re = '审稿专家|副秘书长|国际编委|国际顾问|秘书长|审稿员|审稿人|副会长|副主编|副主任|副总编|总顾问|总编|主席|主任|主编|社长|会长|编委|编审|委员|顾问|编辑|助理|秘书|记者|理事'
        self.post_str = '总编/主席/主任/主编/社长/秘书长/会长/副总编/副主任/副主编/副秘书长/副会长/总顾问/国际顾问/国际编委/理事/编委/编审/审稿专家/顾问/编辑/审稿员/审稿人/委员/助理/秘书/记者'

        self.predict_table = "AI_label_extraction_result"
        self.predict_status = "periodical_predict_status"
        self.db_tools = DataBaseTools()
    
    "职称排序"
    def post_sort(self):
        post_list = self.post_str.split('/')
        post_str_dict = {}
        l = len(post_list)
        for p in post_list:
            post_str_dict[p] = l
            l-=1
        return post_str_dict
    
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
        print("ssh exec_command: source /etc/profile;cd /home/jupyterhub_project/cuiyiping/entity_recognition_tool;rm -rf predict.log;python run_predict_label.py --corpus_type='期刊' --query='%s' >> predict.log" %(str(process_query).replace('\'','\"')))
        stdin,stdout,stderr = ssh.exec_command("source /etc/profile;cd /home/jupyterhub_project/cuiyiping/entity_recognition_tool;rm -rf predict.log;python run_predict_label.py --corpus_type='期刊' --query='%s' >> predict.log" %(str(process_query).replace('\'','\"')))
        stderr.readlines()
        ssh.close()
        print('连接关闭')
    
    def get_result(self,df_source,process_query): 
        process_query = "%s and %s is null" % (process_query,self.predict_status)
        df_process = self.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=process_query)
        print(len(df_process))
        if not df_process.empty:
            # "调用预测功能"
            self.model_predict(process_query)
            print('预测完成')
        "最终结果—对应回医生并提取职称"
        predict_query = "select distinct phrase,word from %s where label = '期刊' and sign = '%s'" % (self.predict_table,'N')
        df_predict = self.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=predict_query)
        data_dict = {}
        "杂词"
        for index,item in df_predict.iterrows():
            phrase = item['phrase']
            word = item['word']
            "过滤无效数据 除杂 并进行调整"
            if word and len(word) > 2:   
                word = word.replace('》《','》/《').replace('》 《','》/《')
                word_list = word.split('/')
                word_store_list = []
                for w in word_list:
                    if len(w) > 2:                      
                        if len(w) == 2  and not re.findall('《|中|》',w):
                             word_str = w
                        elif len(w) ==3 and not re.findall('《|中华|》',w):
                             word_str = w
                        elif len(w) > 3 :
                             word_str = w  
                        
                        "对每个词结尾处 做处理 除杂"
                        if word_str.endswith('(') or word_str.endswith('（'):
                            word_str = word_str[:-1]
                        elif word_str.endswith('（电') :
                            word_str = word_str[:-2]
                        elif word_str.endswith('（电子') :
                            word_str = word_str[:-3]
                        
                        "对只有一个括号 做处理 进行补充 #[世界胃肠病杂志"
                        if re.findall('》',word_str) and not re.findall('《',word_str):
                            word_str = "《" + word_str
                        elif re.findall('《',word_str) and not re.findall('》',word_str):
                            word_str = word_str + "》"
                        if re.findall(r'\[',word_str) and not re.findall(r'\]',word_str):
                            word_str = word_str + "]"
                        if re.findall(r'\(',word_str) and not re.findall(r'\)',word_str):
                            word_str = word_str + ")"
                        if re.findall('〈〈',word_str) and not re.findall('〉〉',word_str):
                            word_str = word_str + "〉〉"
                        if re.findall('〈',word_str) and not re.findall('〉',word_str):
                            word_str = word_str + "〉"
                        
                            
                        "如果结尾只有'杂' 应该是'杂志' 进行补充"
                        if word_str.endswith('杂') :
                            word_str = word_str + "志"
                            
                        "正则中 需要转义些符号 如:\[当代医药-中国介入放射学杂志\]"
                        if  word_str.find('[') >-1 and word_str.find(']') > -1 :
                            word_str = word_str.replace('[',r'\[').replace(']',r'\]')
                        if  word_str.find('(') >-1 and word_str.find(')') > -1 :
                            word_str = word_str.replace('(',r'\(').replace(')',r'\)')
                        
                        try:
                            if  re.findall(word_str,phrase):                
                                word_store_list.append(word_str)
                        except Exception as err:
                            print("Exception:%s"%err)
                            print('phrase',phrase,'word_str',word_str)
                          
                "根据短语 判断数据 除杂 如:发表|著作|教材|教科书"
                               
                phrase_comma_list = (phrase.replace(',','，').replace(' ','，')).split('，')
                word_re = "|".join(word_store_list)  
                for phrase_comma in phrase_comma_list:
#                     print(phrase_comma)
                    if re.findall(word_re,phrase_comma) and re.findall("发表|著作|教材|教科书",phrase_comma):
                        word_remove = re.findall(word_re,phrase_comma) 
#                         print(word_remove)
                        word_store_list = list(set(word_store_list) ^ set(word_remove))
#                 print(word_store_list)               
                word = "/".join(word_store_list) 
                                          
                if word:    
                    data_dict[phrase] = word
                    

        "读取简介中的数据 对接模型结果 并匹配职称"
        "职称排序后的"
        post_str_dict = self.post_sort()
        data_list = []
        for index,item_ in df_source.iterrows():
            pract_experien = item_['pract_experien']
            pract_experien_str = pract_experien.replace('*',"").replace('.','。').replace(';','。').replace('；','。')
            pract_experien_list = list(set(pract_experien_str.split('。')))
            
            "期刊所在短语"
            period_phrase_list = []
            "期刊+职称 短语"
            period_post_list = []
            for phrase_str in pract_experien_list:                           
                "存储不变字符"
                phrase_str = phrase_str.strip()             
                phrase_str_ = phrase_str
                match_list = []
                "测试"
#                 if phrase_str.find('《中国中西医结合影像学杂志》第二届编委，济南市槐荫区侨联副主席') > -1:
#                     print("文本短语")
#                     print(phrase_str)
                if data_dict.get(phrase_str) and re.findall(self.period_post_re,phrase_str):
                    "根据短语提取职称  达到除杂效果"
                    match_period = data_dict.get(phrase_str)                  
#                     print(match_period)
                    match_period_list = match_period.split('/')
                    match_list = match_period_list + re.findall(self.period_post_re,phrase_str)
#                     print(phrase_str)
#                     print(match_list)
                    data_index= {}
                    for m in match_list:   
                        index_list = [i.start() for i in re.finditer(m,phrase_str)] 
                        
                        if len(index_list) >1:
                            for index in index_list:
                                data_index[index] = m
                        else:
                            data_index[index_list[0]] = m
                    
                    "过滤data"
                   
                    for k in list(data_index.keys()):
                        
                        if data_index.get(k-1):
                            data_index.pop(k)
                        elif data_index.get(k-2):
                            data_index.pop(k)
                    "位置排序后数据（协会+职称）"
                    sort_list = sorted(data_index.keys())
                    "期刊和职称相匹配 4种情况 一对一 多对一 一对多"
                    period_list = []
                    post_dict = {}
                    count = 0   
                    "按在短语中的位置从前往后 以此取（协会+职称） "
                    period_post = ""
                    for i in sort_list:
                        count += 1                    
                        v = data_index[i]
                        "需在有期刊值的情况下 存职称"
                        if period_list and re.findall(self.period_post_re,v) and post_str_dict.get(v):
                            "key:职称 value:职称的高低顺序值"
                            post_dict[v] = post_str_dict.get(v)
                        "取职称"
                        if post_dict and period_list and (not re.findall(self.period_post_re,v) or  count == len(sort_list)):
                            "取所有职称中的最高职称"
                            post = (max(post_dict,key=post_dict.get))
                            "待做 匹配的问题"
#                             period_post = "、".join(period_list) + "#"+post
#                             period_post_list.append(period_post)
                            for period in period_list:
                                period_post = period + "#"+post
                                period_post_list.append(period_post)
#                             print(period_post)
                            period_list.clear()
                            post_dict.clear()
                        if not re.findall(self.period_post_re,v):
                            period_list.append(v)
                    period_phrase_list.append(phrase_str_)
            # 短语字段暂时不入表
            # item_['phrase'] = "/".join(list(set(period_phrase_list)))
            # item_['period'] = ";".join(list(set(period_post_list)))
            for period_post in list(set(period_post_list)):
                item_ = item_.copy()
                item_['periodical_name'] = period_post.split('#')[0] if re.findall('#',period_post) else period_post
                item_['periodical_title'] = period_post.split('#')[1] if re.findall('#',period_post) else ''
                data_list.append(item_)
        return pd.DataFrame(data_list)