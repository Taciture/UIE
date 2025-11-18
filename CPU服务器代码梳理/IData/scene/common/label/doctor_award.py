# -*- coding:utf8 -*-
import re
import pandas as pd
from tqdm import tqdm
import datetime
now = datetime.datetime.now()

DATETIME_PATTERN = [
    r"(\d{4}[-|/|.]\d{1,2}[-|/|.]\d{1,2})",
    r"(\d{4}年\d{1,2}月\d{1,2}日)",
    r"(\d{4}年\d{1,2}月)",
    r"(\d{4})",
]

class DoctorAward(object):

    def __init__(self):  
        self.award_grade_re = '[一二三四五六七八九十特]等奖'
        self.num2cn_str = {"1等":"一等","2等":"二等","3等":"三等","4等":"四等","5等":"五等","6等":"六等","7等":"七等","8等":"八等","9等":"九等",
				            "壹等":"一等","贰等":"二等","叁等":"三等","肆等":"四等","伍等":"五等","陆等":"六等","柒等":"七等","捌等":"八等","玖等":"九等"}
        self.year_re = self.generate_year()
        
    def num2cn(self,text):
        for k,v in self.num2cn_str.items():
            if text.find(k) > -1:
                text = text.replace(k,v)
        return text 
        
    def generate_year(self):
        year_list = []
        year_start = 1949
        year_end = now.year
        year_list = list(range(year_start, year_end+1))
        return "|".join([str(year) for year in year_list])
    
    def replace_punctuation(self,str_):
        result=str(str_).replace(" ","，").replace("、","，").replace("    ","，").replace("\n","，").replace("；","，").replace(",","，").replace("．","，").replace("：","，").replace(":","，").replace("。","，").replace(".","，").replace(";","，").replace("<br>","，")
        # 奖项拆分正则
        result = re.sub('及|和|授予|定为','，',result)
        return result
    
    def extract_dt_from_text(self,text):
        for dt in DATETIME_PATTERN:
            dt_obj = re.search(dt, text)
            if dt_obj:
                return dt_obj.group(1) if re.search(self.year_re,dt_obj.group(1)) else ''
        else:
            return ''
        
    def extract_grade_from_text(self,text):
        return re.findall(self.award_grade_re,text)[0] if re.findall(self.award_grade_re,text) else ''

    
    # 获奖经历标签生成
    def parse_award_name(self,pract_experien):
        award_list=[]
        phrases = set(pract_experien.split("，"))
        for phrase in phrases:
            phrase_str = phrase
            phrase = re.sub(r'.{0,1}项|嘉奖|奖励|得奖|获奖情况|获奖|受奖|"|“|”|\*|\(|\)|【|】','',phrase)
            phrase = re.sub('获得了|获得|取得','获',phrase)
            phrase= self.num2cn(phrase[0:phrase.find("奖")+1]) if phrase.find("奖") > -1 else ''
            if phrase:
                award_list.append(phrase)
        return award_list
    
    def process(self,df_source):
        process_award_list = []
        for index, row in tqdm(df_source.iterrows()):
            record = dict()
            record['id'] = row['id']
            record['update_time'] = row['update_time']
            record['pract_experien'] = row['pract_experien']
            pract_experien  = self.replace_punctuation(row['pract_experien'])

            phrases = set(pract_experien.split("，"))
            for phrase in phrases:
                phrase = re.sub(r'.{0,1}项|嘉奖|奖励|得奖|获奖情况|获奖|受奖|"|“|”|\*|\(|\)|【|】','',phrase)
                phrase = re.sub('获得了|获得|取得','获',phrase)
                phrase= self.num2cn(phrase[0:phrase.find("奖")+1]) if phrase.find("奖") > -1 else ''
                if phrase:
                    award = phrase[phrase.find("获")+1:]
                    record = record.copy()
                    if award and len(award)>3 and len(award)<20:
                        record['award_name'] = award
                        record['award_grade'] = self.extract_grade_from_text(phrase)
                        record['award_time'] = self.extract_dt_from_text(phrase)
                        process_award_list.append(record)

        return pd.DataFrame(process_award_list)
    

