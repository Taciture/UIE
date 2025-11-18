#!/usr/bin/env python
# coding: utf-8
#   注意：所有的filename不可动，这个filename需要与hive中的附件链接进行关联，统一使用md5()加密
import hashlib
import os
import re
import csv
import time
import shutil
from urllib.parse import quote
from datetime import datetime
import pandas as pd
import requests
#引入公用包
from common.db_util import *
# 依赖库pdfminer3k,pip install pdfminer3k即可
from pdfminer.pdfparser import PDFParser, PDFDocument
from pdfminer.pdfinterp import PDFResourceManager, PDFPageInterpreter
from pdfminer.layout import LAParams, LTTextBoxHorizontal
from pdfminer.converter import PDFPageAggregator
from pdfminer.pdfinterp import PDFTextExtractionNotAllowed
from paddleocr import PaddleOCR
import sys
from LAC import LAC
from tqdm import tqdm
os.environ['JUPYTER_NOTEBOOK']='/opt/notebooks/notebooks/'
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'
if os.environ['JUPYTER_NOTEBOOK']not in sys.path:
    sys.path.append(os.environ['JUPYTER_NOTEBOOK'])
class AttachDownload():
    def __init__(self):
        self.parent_path = './attach/'
        
        self.attach_type_dict={
                "doc":".doc|.docx",
                "pdf":".pdf",
                "img":".jpg|.JPG|.jpeg|.png",
                "xlsx":".xlsx|.xls",
                "rar":".rar|.RAR",
                "zip":".zip|.ZIP",
                "other":"",
                "uncompressed":""    
                }
        #unrar x ./attach/rar/xx.rar ./attach/uncompressed/ 
        #unzip -d ./attach/uncompressed/ ./attach/zip/xx.zip
        self.compression_command_dict={
                'rar':"unrar x %s %s",
                'zip':"unzip -d %s %s "    
                }
        self.db_tools = DataBaseTools()
        self.attach_table = "AI_ATTACH_EXTRA_INFO"
        self.headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/30.0.1599.101 Safari/537.36"
                }
    #取得处理类型
    def get_process_type(self):
        sql = "select `type` from %s where `status` is null group by `type` "%(self.attach_table)
        df = self.db_tools.load_data2df_from_mysql(
                connect_type='sqlalchemy', sql=sql)
        process_type = []
        if not df.empty:
           process_type = df.type.values() 
        return process_type   
    #读取附件URL从数据库
    def load_attach_url2df(self,process_type):
        sql = "select * from %s where `type`= '%s and `status` is null"%(self.attach_table,process_type)
        df = self.db_tools.load_data2df_from_mysql(
                connect_type='sqlalchemy', sql=sql)
        return df 

    #下载附件
    def download_attach(self,url, savepath,attach_type):
         try:
              # filename不可动
              filename = hashlib.md5(url.encode()).hexdigest() + '.%s'%attach_type
              r = requests.get(url, headers=self.headers,verify=False,timeout=15)
              with open(savepath + '/' + filename, "wb") as code:
                        code.write(r.content)
                        code.close()
         except Exception as e:
              print(e)
              with open(r'%s/log/download_error_%s_url.txt'%(self.parent_path,attach_type), 'a') as f:
                        f.write(url + '\n')
                        f.close()
    #取得附件类型
    def get_attach_type(self,attach_url):
        for key,value in self.attach_type_dict.items():
          if re.findall(value,attach_url):
              return key
        return "other"
    #根据附件类型，得取附件存储路径
    def get_attach_savepath(self,attach_type,attach_url_md5):
        parent_path = "%s/%s/"%(self.parent_path,attach_type)
        path = "%s/%s/%s/"%(self.parent_path,attach_type,attach_url_md5)
        if not os.path.exists(parent_path):
            os.mkdir(parent_path)
        if not os.path.exists(path):
            os.mkdir(path)
            return parent_path
        
    #根据处理状态取得全部业务类型 并下载附件   
    def download_batch(self):
        process_type_list = self.get_process_type()
        for process_type in process_type_list:
            self.download_batchByType(process_type)
            self.decompression()
        
    #依据处理类型下载对应类型的附件(如：新建医院、IB)    
    def download_batchByType(self,process_type):
        df = load_attach_url2df(process_type)
        for index,row in tqdm(df.iterrows()):
            attach_url = row["attach_url"]#附件链接
            attach_url_md5 = row["attach_url_md5"]#附件url md5
            type_ = row["type"]#数据类型
            attach_type = get_attach_type(attach_url)#根据url判断附件类型
            save_path = get_attach_savepath(attach_type,attach_url_md5)#生成附件下载保存路径
            download_attach(attach_url, savepath=save_path,attach_type=attach_type)#下载保存附件
        self.decompression()
            
    #解压下载文件（RAR、ZIP）        
    def decompression(self):
        uncompressed_parent_path = '%s/uncompressed/'%self.parent_path
        if not os.path.isdir(uncompressed_parent_path):
             os.mkdir(uncompressed_parent_path)
        for compress_type in ['rar','zip']:
          dir_path = '%s/%s/'%(self.parent_path,compress_type)
          if os.path.exists(dir_path):
            file_name_list = os.listdir(dir_path)
            _command = self.compression_command_dict.get(compress_type) 
            for file_name in file_name_list:
                file_name_path = os.path.join(dir_path, file_name)
                uncompressed_path = uncompressed_parent_path + file_name[:-4]
                if os.path.isfile(file_name_path):
                    if file_name.endswith('.zip'):
                          os.system(_command%(uncompressed_path,file_name_path))
                    elif  file_name.endswith('.rar'):
                        if not os.path.exists(uncompressed_path):
                            os.mkdir(uncompressed_path)
                        os.system(_command%(file_name_path,uncompressed_path))
                    else:
                        print("不是文件", file_name_path)
                
    def del_all_dirs(self):
        for attach_type in self.attach_type_dict.keys():
             self.del_dir(attach_type)
    def del_dir(self,attach_type):
        path = "%s/%s"%(self.parent_path,attach_type)
        if os.path.exists(path):
            shutil.rmtree('%s/%s'%(self.parent_path,attach_type))
            print("delete %s dir  complete！"%attach_type)

class TextExtraction():
    def __init__(self):
        self.parent_path = './attach/'
        # need to run only once to download and load model into memory
        self.ocr = PaddleOCR(use_angle_cls=True, lang="ch",use_space_char=False,det=True,det_db_unclip_ratio=3) 
        self.all_file_path = []
        self.db_tools = DataBaseTools()
        self.extra_text_table = "AI_ATTACH_EXTRA_TEXT"
    #递归取得文件平下全部文件 
    def get_file(self,path):
      self.all_file = os.listdir(path)
      for file in all_file:
            file_path=os.path.join(path,file)
            #判断是不是文件夹
            if os.path.isdir(file_path):
                self.get_file(file_path)
            self.all_file_path.append(file_path)
      return self.all_file_path

    def extract_text_from_pdfByFile(self,file_path,pdf_name):
        if os.path.isfile(file_path):
            content_result = []
            try:
                        with open(file_path, 'rb') as f:
                            parser = PDFParser(f)
                            doc = PDFDocument()
                            parser.set_document(doc)
                            doc.set_parser(parser)
                            # 设置初始化密码
                            doc.initialize()
                            if not doc.is_extractable:
                                raise PDFTextExtractionNotAllowed
                            else:
                                rsrcmgr = PDFResourceManager()
                                laparams = LAParams(line_margin=0.7)
                                device = PDFPageAggregator(rsrcmgr, laparams=laparams)
                                interpreter = PDFPageInterpreter(rsrcmgr, device)
                                for page in doc.get_pages():
                                    interpreter.process_page(page)
                                    layout = device.get_result()
                                    for x in layout:
                                        if isinstance(x, LTTextBoxHorizontal):
                                            content_result.append(x.get_text())
                        return  "".join(content_result),pdf_name[:-4]
    #                     content.append("".join(content_result))
    #                     attach_url_md5.append(pdf[:-4])
        #                                 
        #                                     with open(output, 'a', encoding='utf-8') as f1:
        #                                         results = x.get_text()
        #                                         f1.write(results)
                        #return True
            except Exception as e:
                        print(e)
                        #return False
        return  "",pdf_name[:-4]

    def extract_text_from_pdf(self):
        pdf_path = "%s/pdf/"%self.parent_path
        attach_url_md5 = []
        content = []
        if os.path.exists(pdf_path):
            pdf_list = os.listdir(pdf_path)
            for pdf_name in pdf_path_list:
                file_path = "%s/pdf/%s"%(self.parent_path,pdf_name)
                if os.path.isfile(file_name):
                    result,ulr_md5 = self.extract_text_from_pdfByFile(file_path,pdf_name)
                    content.append(result)
                    attach_url_md5.append(ulr_md5)
        df_result = pd.DataFrame({"attach_url_md5":attach_url_md5,"content":content})
        return df_result
                                                                      
    def extract_text_from_imgByFile(self,img_path,img):
        try:
                content_result = []
                if os.path.isfile(img_path):
                    result = ocr.ocr(img_path, cls=True)
                    for line in result:

                        content_result.append(line[1][0])
                return ''.join(content_result),img[:-4]

        except Exception as e:
                print(e)
    #             with open(r'./attach/log/jpg_error.txt', 'a',encoding='utf-8') as f:
    #                 f.write(str(e) + '&&' + jpg + '\n')
    #                 f.close()
        return "",img[:-4]                                                                      
    
    def extract_text_from_img(self):
        img_parent_path = "%s/img/"%self.parent_path
        attach_url_md5 = []
        content = []
        if os.path.exists(img_parent_path):
            img_list = os.listdir(img_parent_path)
            for img in tqdm(img_list):
                img_path = img_parent_path +img
                if os.path.isfile(img_path):
                    result,url_md5 = self.extract_text_from_imgByFile(img_path,img)
                    content.append(result)
                    attach_url_md5.append(url_md5)
                                                    
                                                                      
    def extract_text_from_doc(self):
        doc_path = "%s/doc/"%self.parent_path
        attach_url_md5 = []
        content = []
        if os.path.exists(doc_path):
            doc_list = os.listdir(doc_path)
            outpath = '%s/doc/extra_txt/'%self.parent_path
            if not os.path.exists(outpath):
                os.mkdir(outpath)
            for doc in doc_list:
                file_name = doc_path+doc
                if os.path.isfile(file_name):
                 extra_command="soffice --invisible --convert-to txt %s --outdir %s"%(file_name,outpath)
                 os.system(extra_command)
                 #   print(doc)
            out_doc_list = os.listdir(outpath)
            for out_doc in out_doc_list:
                file_name = outpath+out_doc
                with open(file_name, 'r', encoding="utf-8") as f:
                            text = f.read().replace('\n', '')
                            f.close()
                            attach_url_md5.append(out_doc[:-4])
                            content.append(text)
        df_result = pd.DataFrame({"attach_url_md5":attach_url_md5,"content":content})
        return df_result

    #从解压文件中提取信息
    def extract_text_from_uncompressed(self):
        uncompressed_path = "%s/uncompressed/"%self.parent_path
        attach_url_md5 = []
        content = []
        if os.path.exists(uncompressed_path):
            uncompressed_dirs = os.listdir(uncompressed_path)
            uncompressed_doc_out = "%s/other/doc/"%self.parent_path
            for _dir in uncompressed_dirs:
                url_md5 = _dir
                parent_path = os.path.join(uncompressed_path,_dir)
                all_file_path = []
                #遍历取得解压文件夹下所有文件
                all_file_path = self.get_file(parent_path)
                #提取doc文件输出的文件夹
                outpath = os.path.join(parent_path,"doc")
                #遍历所有文件并根据相应类型提取文本内容
                for file_path in all_file_path:
                    file_path_split = os.path.split(file_path)
                    file = file_path_split[1]
                    if ".pdf" in file:
                        result,_ = self.extract_text_from_pdfByFile(file_path,file)
                        content.append(result)
                        attach_url_md5.append(url_md5)
                    elif ".jpg" in file:
                        result,_ = self.extract_text_from_imgByFile(file_path,file)
                        content.append(result)
                        attach_url_md5.append(url_md5)
                    elif ".doc" in file:
                        if not os.path.exists(outpath):
                            os.mkdir(outpath)
                        if os.path.isfile(file_path):
                           extra_command="soffice --invisible --convert-to txt %s --outdir %s"%(file_path,outpath)
                           os.system(extra_command)
                #提取导出doc文件的内容
                if os.path.exists(outpath):
                    out_doc_list = os.listdir(outpath)
                    for out_doc in out_doc_list:
                        file_name = os.path.join(outpath,out_doc)
                        with open(file_name, 'r', encoding="utf-8") as f:
                                text = f.read().replace('\n', '')
                                f.close()
                                attach_url_md5.append(url_md5)
                                content.append(text)

                        #result,_ = extrac_jpg(file_path,file)
        df_result = pd.DataFrame({"attach_url_md5":attach_url_md5,"content":content})
        return df_result
    
    #提取全部类型的文本                                                                  
    def extract_text_all(self):
        df_pdf = self.extract_text_from_pdf()
        df_img = self.extract_text_from_img()   
        df_doc = self.extract_text_from_doc()
        df_compress = self.extract_text_from_uncompressed()
        df_result = pd.concat([df_doc,df_pdf,df_img,df_compress])
        df_result.to_csv("%s/extra_result.csv"%self.parent_path,index=False)
        self.save_data2db(df_result)
                                                                      
                                                                      
    def save_data2db(self,df):
         #取得系统日期:格式 年月日 
         system_date_str = datetime.now().strftime('%Y-%m-%d')
         df['update_date'] =  system_date_str
         df['type'] = ''                                                             
         save_filed = ['attach_url_md5',
                   'type',
                   'content',
                   'update_date']
         self.db_tools.save_data2mysql_from_df(
                df.loc[:, save_filed],self.extra_text_table)
         print("%s 处理结束"%data_type)
                                                                      

                                                                      
                                                             
                                                                      

'''
提取新建医院科室、床位数、医院程序
'''

extra_list =[
    
]
extra_txt_pattern = '>(.*?)<'
def extra_txt_from_html(content):
    return "".join(re.findall(extra_txt_pattern,content))

excel_path_list = [
'./data/pdf转文字详情.xlsx',
'./data/图片转文字详情.xlsx',
'./data/doc转文字详情.xlsx',
'./data/近三天审批-环评且有附件的数据清单_20210524(1).xlsx'
]

class NewHPExtraInfo:
                                                                      
    def __init__(self):
        self.lac = LAC()
        self.db_tools = DataBaseTools()
        self.attach_table = "AI_ATTACH_EXTRA_INFO"
        self.extra_text_table = "AI_ATTACH_EXTRA_TEXT"
        self.extra_result_table = "AI_ATTACH_EXTRA_INFO_RESULT"
        self.lac.load_customization('./data/dept_dict.txt', sep=None)
        self.hp_key_word='医院|卫生所|社区服务中心|卫生服务中心|卫生院|妇幼保健|分院|东院|西院'
        self.df_dept = self.read_data_from_excel('./GEProject/data/科室过滤.xlsx')
        self.dept_filter = self.df_dept['科室'].tolist()                                                       
    
    #读取data从数据库生成DataFrame
    def load_data2df(self,sql):
        df = self.db_tools.load_data2df_from_mysql(
                connect_type='sqlalchemy', sql=sql)
        return df                                                                   
     #取得处理类型
    def get_process_type(self):
        sql = "select `type` from %s where `status` is null group by `type` "%(self.attach_table)
        df = self.load_data2df(sql)
        process_type = []
        if not df.empty:
           process_type = df.type.values() 
        return process_type                                                                     
        
    #查找字符串在整个文本中出现的位置并含该字符串的前后文本段
    def get_str_pos(self,txt,content):
        start_index = 0
        res = []
        paragraph = []
        is_end = True
        while is_end:
            index_ = content.find(txt,start_index,len(content))
            if  index_ > -1:
              res.append(index_)
              paragraph.append(content[index_-50:index_+30])
              start_index = index_ + len(txt) 
            elif index_ == -1:
                is_end = False
        return paragraph
    
    def read_data_from_csv(self,path):
        df = pd.read_csv(path)
        return df
    
    def read_data_from_excel(self,path):
        df = pd.read_excel(path)
        return df
        
    def meger_data(self):
        dflist =[]
        for path in excel_path_list:
            df_temp = self.read_data_from_excel(path)
            if '环评' in path:
                df_temp['file_name'] = ''
                df_temp['content'] = df_temp.content.apply(extra_txt_from_html)
                df_temp = df_temp.rename(columns = {'attach_urls':'attach_url'})
                df_temp = df_temp.loc[:,['attach_url','file_name','content']]
            
            dflist.append(df_temp)
        #print(dflist)
        return pd.concat(dflist)
        
    #def meger_df
    def extra_hp(self,lac_result):
          result = []
          #lac_result = lac.run([content])
          for i,item in enumerate(lac_result):
            #text = content
            words = item[0]
            tags = item[1]
            for t_i,tag in enumerate(tags):
                if tag in ['ORG'] and re.findall(hp_key_word,words[t_i]):
                    key_word =re.findall(hp_key_word,words[t_i])[0]
                    result_word = words[t_i][:words[t_i].find(key_word)+len(key_word)]
                    result.append(result_word)
                
          return "/".join(list(set(result)))
#     def extra_bed_num(self,content):
#         result = ""
#         bed_num,bed_num_new,bed_num_act,bed_num_design = extra_bed_num(content)
#         if bed_num:
#            result = "总床位数:%s张"%bed_num
#         if bed_num_new:
#            result += " 新增或扩建床位数:%s张"%bed_num_new
#         if bed_num_act:
#            result += " 实有床位数:%s张"%bed_num_act 
#         if bed_num_design:
#            result += " 编制或核定床位数:%s张"%bed_num_design
#         return result
    def extra_bed_num(content):
        pattern_bed_num_new =r'(新增(急诊)?|扩建)(病床|床位|病床床位)?(数|数为)?( )?(?P<bed_num_new>\d{1,5})( )?(张|余张)'
        pattern_bed_num = r'(.*)?((床位增至|设置|设有|共设置|共设|共有|开设|医疗|，|开放|总|提供|现有)(医疗|康复医疗|住院)?)(病床|床位|病床床位)?(数|数为)?( )?(?P<bed_num>\d{1,5})( )?(张|余张)'
        pattern_bed_num_act=r'(实际开放|实有)(病床|床位|病床床位)?( )?(?P<bed_num_act>\d{1,5})( )?(张|余张)'
        pattern_bed_num_design = r'(编制|核定(住院)?|编制|规划)(病床|床位|病床床位)(数|数为)?( )?(?P<bed_num_design>\d{1,5})( )?(张|余张)'
        bed_num_new = None
        bed_num = None
        bed_num_act = None
        bed_num_design = None
        result = ""                                                              
        if re.findall(pattern_bed_num,content):
            bed_num = re.findall(pattern_bed_num,content)[0][7]
            result = "总床位数:%s张"%bed_num
        if re.findall(pattern_bed_num_new,content):
            bed_num_new = re.findall(pattern_bed_num_new,content)[0][5]
            result += " 新增或扩建床位数:%s张"%bed_num_new
                                                                      
        if re.findall(pattern_bed_num_act,content):
            bed_num_act = re.findall(pattern_bed_num_act,content)[0][3]
            result += " 实有床位数:%s张"%bed_num_act 
        if re.findall(pattern_bed_num_design,content):
            bed_num_design = re.findall(pattern_bed_num_design,content)[0][5]
            result += " 编制或核定床位数:%s张"%bed_num_design
        
        #return bed_num,bed_num_new,bed_num_act,bed_num_design
        return result
        
    def process(self,lac_result,dept_filter):
        result_dept,result_hp = [],[]
        #hp_key_word='医院|卫生所|社区服务中心|卫生服务中心|卫生院|妇幼保健'
        for i,item in enumerate(lac_result):
            words = item[0]
            tags = item[1]
            for t_i,tag in enumerate(tags):
                if tag in ['DEPT']:
                    if words[t_i] not in dept_filter:
                        result_dept.append(words[t_i])
                if tag in ['ORG'] and re.findall(self.hp_key_word,words[t_i]):
                    key_word =re.findall(self.hp_key_word,words[t_i])[0]
                    result_word = words[t_i][:words[t_i].find(key_word)+len(key_word)]
                    result_hp.append(result_word)

        return "/".join(list(set(result_dept))),"/".join(list(set(result_hp)))
    
    def extra_info(self,df):
        dept_info_list = []
        bed_num_list   = []
        hospital_list  = []
        attach_url_list     = []
        content_list        = []
        attach_url_md5_list = []
        for index,row in tqdm(df.iterrows()):
            content = row['content']
            attach_url_md5    = row['attach_url_md5']
            content_list.append(content)
            attach_url_md5_list.append(attach_url_md5)
            lac_result = self.lac.run([content])
            dept_info,hp_info = self.process(lac_result,self.dept_filter)
            dept_info_list.append(dept_info)
            hospital_list.append(hp_info)
            #过滤包含关键词的前后文本以提升速度
            content_temp = ''
            keyword_list = "床位增至|设置|设有|共设置|共设|共有|开设|开放|病床|床位|病床床位".split("|")
            for keyword in keyword_list:
                paragraph = self.get_str_pos(keyword,content)
                content_temp += "".join(paragraph) 
            bed_num_list.append(self.extra_bed_num(content_temp))
        df_result = pd.DataFrame({#'附件链接':attach_url_list,
                                'attach_url_md5':attach_url_md5_list,
                                'content':content_list,
                                'dept_info':dept_info_list,
                                'bed_num':bed_num_list,
                                'hospital':hospital_list})
        return df_result
                                                                      
    def save_data2db(self,df,data_type):
         result_table = "AI_ATTACH_EXTRA_INFO_RESULT"
         raw_data_table = "AI_ATTACH_EXTRA_INFO"
         save_filed = ['attach_url',
                       'attach_url_md5',
                       'dept_info',
                       'bed_num',
                       'hospital',
                       'type',
                       'content',
                       'update_date']
         db_tools.save_data2mysql_from_df(
                df.loc[:, save_filed], result_table)
         update_status_sql_template = 'update %s set `status` = %s where `status` is null and `type` = "%s"'
         db_tools.update2mysql(update_status_sql_template %
                              (raw_data_table, '1',data_type))
         print("%s 处理结束"%data_type)
                                                                      
    def extract_info_main(self):
        process_type_list = self.get_process_type()
        for process_type in process_type_list:                                                             
          sql = "select `attach_url_md5`,`type` from %s where `type`= '%s and `status` is null"%(self.attach_table,process_type)
          df_attach = self.load_data2df(sql)
          sql = "select * from %s where  `status` is null"%(self.extra_text_table)
          df_extra_text = self.load_data2df(sql)
          df_result = pd.merge(df_attach,df_extra_text,on="attach_url_md5")
          df_result_finall.rename(columns={'type_x':'type'}, inplace = True)                                      
          df_result_finall = self.extra_info(df_result,self.dept_filter)
          system_date_str = datetime.now().strftime('%Y-%m-%d')
          df_result_finall_['update_date'] =  system_date_str
          self.save_data2db(df_result_finall_,process_type) 
                                                               
                                                                      
                                                                      
          
                                                                      
                                                                      
                                                                      
                                                              
                                                                      
    
    
        
