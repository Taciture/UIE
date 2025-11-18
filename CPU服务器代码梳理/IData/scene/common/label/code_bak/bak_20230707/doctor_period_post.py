import pymongo
import re
import math
import paramiko
import time
import pandas as pd
from tqdm import tqdm

class Doctor_Periodical():
    
    def __init__(self,query={"periodical_sign":{"$ne":"Y"}}):  
        self.period_post_re = '审稿专家|副秘书长|国际编委|国际顾问|秘书长|审稿员|审稿人|副会长|副主编|副主任|副总编|总顾问|总编|主席|主任|主编|社长|会长|编委|编审|委员|顾问|编辑|助理|秘书|记者|理事'
        self.post_str = '总编/主席/主任/主编/社长/秘书长/会长/副总编/副主任/副主编/副秘书长/副会长/总顾问/国际顾问/国际编委/理事/编委/编审/审稿专家/顾问/编辑/审稿员/审稿人/委员/助理/秘书/记者'
        self.query = query
    
    def connect_mongo(self):
        mongodb_host = "192.168.1.135"
        mongodb_db = "Doctor_Medicine_Related_DB"
        mongodb_user = "dbuser"
        mongodb_pwd = "!qaz2wsx"
        uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
            mongodb_user, mongodb_pwd, mongodb_host, mongodb_db, mongodb_db)
        mongodb_conn = pymongo.MongoClient(uri)
        db = mongodb_conn['Doctor_Medicine_Related_DB']
        return db
    
    "职称排序"
    def post_sort(self):
        post_list = self.post_str.split('/')
        post_str_dict = {}
        l = len(post_list)
        for p in post_list:
            post_str_dict[p] = l
            l-=1
        return post_str_dict
    
    def replace_punctuation(self, str_):
        result = str(str_).replace(" ", "").replace("、", "，").replace("    ", "，").replace("\n", "").replace("；",
                                                                                                             "，").replace(
            ",", "，").replace("：", "，").replace(":", "，").replace("。", "，").replace(".", "，").replace("<br>","，").replace(";","，").replace("(","（").replace(")","）")
        return result
    
    "多次调用预测功能"
    def model_predict(self):
        hostname = '192.168.1.111'
        username = 'root'
        password = 'AIdata@C$Tem&78Ps2021'
        paramiko.util.log_to_file('syslogin.log')                             #发送paramiko日志到syslogin.log文件

        ssh = paramiko.SSHClient()                                            #创建一个SSH客户端client对象
        ssh.load_system_host_keys()                                           #获取客户端host_keys,默认~/.ssh/known_hosts,非默认路径需指定 
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname=hostname,username=username,password=password)    #创建SSH连接
        
        db = self.connect_mongo()
        df_count = db['algorithm_doctor_info'].count_documents(self.query)
        df_len = math.ceil(df_count/500) #需入  
        print(df_len)
        for i in range(df_len):                
            print(i)
            "前台运行"
            stdin,stdout,stderr = ssh.exec_command("source /etc/profile;cd /home/jupyterhub_project/cuiyiping/entity_recognition_tool;rm -rf predict.log;python run_predict_label.py --corpus_type='期刊' --batch_num=%d --query='%s' >> predict.log" %(i, str(self.query).replace('\'','\"')))
            stderr.readlines()
        ssh.close()
        print('连接关闭')       
    
    def get_result(self): 
        "调用预测功能"        
        self.model_predict()
        "读取并处理 模型提取后的结果"
        db = self.connect_mongo()   
        df = db['AI_label_extraction_result'].find(self.query)
        data_dict = {}
        "杂词"
        for item in df:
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
                        if re.findall('\[',word_str) and not re.findall('\]',word_str):
                            word_str = word_str + "]"
                        if re.findall('\(',word_str) and not re.findall('\)',word_str):
                            word_str = word_str + ")"
                        if re.findall('\〈〈',word_str) and not re.findall('\〉〉',word_str):
                            word_str = word_str + "〉〉"
                        if re.findall('\〈',word_str) and not re.findall('\〉',word_str):
                            word_str = word_str + "〉"
                        
                            
                        "如果结尾只有'杂' 应该是'杂志' 进行补充"
                        if word_str.endswith('杂') :
                            word_str = word_str + "志"
                            
                        "正则中 需要转义些符号 如:\[当代医药-中国介入放射学杂志\]"
                        if  word_str.find('[') >-1 and word_str.find(']') > -1 :
                            word_str = word_str.replace('[','\[').replace(']','\]')
                        if  word_str.find('(') >-1 and word_str.find(')') > -1 :
                            word_str = word_str.replace('(','\(').replace(')','\)')
                        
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
#                     "测试"
#                     if phrase.find('主编的《介入心脏病学》、《心律失常射频消融图谱》和《心脏病学实践》在国内有广泛影响') > -1:
#                         print(phrase,word)
                    data_dict[phrase] = word
                    

        "读取简介中的数据 对接模型结果 并匹配职称"
        df_ = db['algorithm_doctor_info'].find(self.query)
        "职称排序后的"
        post_str_dict = self.post_sort()
        data_list = []
        for item_ in tqdm(df_):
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
                            period_post = "、".join(period_list) + "#"+post
                            period_post_list.append(period_post)
#                             print(period_post)
                            period_list.clear()
                            post_dict.clear()
                        if not re.findall(self.period_post_re,v):
                            period_list.append(v)
#                             print(period_list)
                                                
#                     period = data_dict.get(phrase_str)                                  
#                     print(period_post_list)
                    period_phrase_list.append(phrase_str_)
            
            "短语"
            item_['phrase'] = "/".join(list(set(period_phrase_list)))
            "期刊任职"
            item_['period'] = ";".join(list(set(period_post_list)))
            if len(item_['period']) > 0:
                data_list.append(item_)
#         for item in data_list:
#             if item['phrase']:
#                 print(item['phrase'],'####', item['period'])
        db['AI_algorithm_result_periodical_post'].insert_many(data_list)
        "更新预测结果表状态"
        db['AI_label_extraction_result'].update_many({'label': '期刊','sign':{'$exists':False}}, {'$set':{'sign':'Y'}})
        print('更新结束')


if __name__ == '__main__':
    "开始时间"
    start = time.clock()
    doctor_periodical = Doctor_Periodical()    
    doctor_periodical.get_result()   
    end = time.clock()   
    print(str(end-start))

