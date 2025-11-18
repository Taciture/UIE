# -*- coding:utf8 -*-
import pandas as pd
import re
from tqdm import tqdm

"""
20211021：曾任/原
          时间段所在短语不要
"""
"年1月一2008年9月南昌大学第一临床医学院"
"""
'理事长', '科负责人', '工作室负责人',  '副科长', '科长' 这几个加上 --
"""
"""
测试问题：1.职务是否需要根据时间取最新或者取最高级别  --神经外科主任  和副主任 肯定不会是一个人 同一个时间  --需要确认
2.上面那种动词 是否应该提取  --作为科主任  --需要确认
3.介入）主任  --截取不全  
4.还有能合并的 --比如前面有个院长 后面有个XX院长  --需要确认
5.前任字样需要去掉  --待确认？
"""

class DoctorSearchInfoLabel():
    
    duty_re = '党委委员|理事长|科负责人|工作室负责人|校长助理|院长助理|主任助理|副院长|院长|副所长|所长|副主任|主任|副处长|处长|副科长|科长|团委|支部|书记|党委|会计师'
    ex_re = '主任委员|主任医师|主任医生|副主任委员|副主任医师|副主任医生|会|编辑部|曾任|曾担任|主任办|原任|原担任|院原|担任原|曾任|曾担任|主任办|曾历任|曾在|曾先后任|曾先后|曾长期担任|曾先后担任|曾为|曾经担任|曾经任|曾兼任|曾多年担任|曾多年任|曾是|曾挂任|曾挂职|历任'
    duty_list = duty_re.split('|')

    def replace_punctuation(self, str_):
        result = str(str_).replace(" ", "").replace('<bbr>', '，').replace("　　", "，").replace("\n", "").replace("；",
                                                                                                               "，").replace(
            ",", "，").replace("：", "，").replace(":", "，").replace("。", "，").replace(".", "，").replace("<br>",
                                                                                                      "，").replace(';',
                                                                                                                   '，').replace(
            '、', '，').replace(' ', '，').replace('    ', '，').replace(' ', '，').replace('/', '￥')
        return result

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

    def process(self, df_source):
        process_search_label_list = []
        for index, row in tqdm(df_source.iterrows()):
            record = dict()
            record['id'] = row.get('id','')
            record['update_time'] = row.get('update_time','')
            record['pract_experien'] = row.get('pract_experien','')
            # 处理格式
            pract_experien = row.get('pract_experien','').replace("好大夫：", "").replace("名医汇", "")
            pract_experien = self.replace_punctuation(pract_experien)
            "职位(去重)"
            administration_post_list = set(self.parse_administration_position(pract_experien))
            for administration_post in administration_post_list:
                record = record.copy()
                record['admin_position'] = administration_post
                process_search_label_list.append(record)
        return pd.DataFrame(process_search_label_list)
