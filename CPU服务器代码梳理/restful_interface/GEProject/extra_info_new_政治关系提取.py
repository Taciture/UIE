#coding:utf-8
from LAC import LAC

#import pandas as pd
#import paddlehub as hub
import re

import pandas as pd
import sys
import os
# 设置包引用路径
#os.environ['JUPYTER_NOTEBOOK']='/opt/notebooks/notebooks/'
#if os.environ['JUPYTER_NOTEBOOK']not in sys.path:
#    sys.path.append(os.environ['JUPYTER_NOTEBOOK'])
#引入公用包
#from common.db_util import *
#from common.paddlehub_nlp_module import PaddleHubNLPModule
#lac_module = hub.Module(name='lac')
lac = LAC()
lac.load_customization('C:\work\/vscode_workspace\doctor_content\customer_dict.txt', sep=None)



class_key_words = {
    '学术会议':'论坛|峰会|学术|圆桌会议|学习班|培训班|学术交流|讲座|医学会|医学诊疗技术|研讨会',
    '社会活动':'公益活动|义诊|志愿服务|活动|调研|考察|颁奖|获奖|视察|莅临|座谈会|发布会|捐赠|研讨会联谊会擂台赛|医疗队|表彰会|党课|慰问|劳模|巡演',
    '项目合作':'医联体|挂牌|合作|签订|签字|协议|签约|援建|写作|揭牌|签约仪式|启动会|实验室|工作站|落成|中心|落户',
    '协会关系':'协会|委员会|中华医学会|中国医师协会',
    '编委关系':'编委|主编|副主编',
    '政治关系':'中国国民党革命委员会|民革|中国民主同盟|民盟|中国民主建国会|民建|中国民主促进会|民进|中国农工民主党|农工党|中国致公党|九三学社|台湾民主自治同盟|台盟',
}
position = ['副书记','副会长','副主任','副局长','副区长','副总裁','副总经理','主席','委员长','副委员长',
            '副董事','创始人','CEO','党委书记','党委副书记','院长','副院长','副行长','司长','村长','乡长','县长','村委会主任',
            '所长','副所长','处长','副处长','科长','副科长','校长','副校长','秘书长','副秘书长',
            '理事长','副理事长', '总经理','董事长','总监','总裁','书记','会长','局长','区长','行长',
            '主任','主任委员','办公室主任','教授','副教授','组长','副组长','科长','副科长','副主席','院士','教授','博士生导师','博士']














party_list =['民建','中国民主建国会','民革','中国国民党革命委员会','民进','中国民主促进会','农工党','中国农工民主党','民盟','中国民主同盟','九三学社','致公党','台盟','台湾民主自治同盟']
class  ExtraInfo:
    #存储关系人，关系人单位，关系人职位
    person_list,org_list,pos_list = None,None,None

    pattern_list =[
        'OnPnP'
    ]

    spec_pattern_list =[
    'OnOOPn',
    'POnOnn',
    'POnOnOOn',
    'POnnn',
    'OnnnP',
    'OnPnPnPn',
    'POPOPO',
    'POPO',
    'OPOPOP',
    'OPOP', 
    'OnPOnOnP',   
    'OnnPnnP',
    'OnOnOnOnnPn',
    'OnOn-nPn',
    'OnOnOn-nPn',
    'OnOnOn-Pn',
    'OnOnOnOn-nPn',
    'OnOnOnnPn',
    'OPP'
    ]
    filter_person =[
    '习近平',
    '古特雷斯',
    '潘基文'    
    ]
    def set_class(self,content):
        for key,value in class_key_words.items():
            if re.findall(value,str(content)):
                #print(re.findall(value,str(content)))
                #print(key)
                return key
        return '无'
    def get_class_key_word(self,content):
        for key,value in class_key_words.items():
            if re.findall(value,str(content)):
                return " ".join(re.findall(value,str(content)))
        return '无'    


    
    # nz:其他专名  nw:作品名 s:处所名词  
    # texts =[
    # u'“2017东海骨科论坛暨植入式骨科钢板捐赠仪式”在上海浦东新区绿地假日酒店举行。上海市浦东医院副院长、大会执行主席禹宝庆、上海市慈善基金会副理事长施南昌、副秘书长祁申、上海伯塔医疗器械有限公司董事长曹群、民盟中央社会服务部委员、上海伯塔集团总经理、上海伯塔医疗器械有限公司总经理梁文魁及众多知名骨科界权威医师出席大会。<bbr>上海市浦东医院副院长、大会执行主席禹宝庆<bbr>', 
    # '上海市医学会全科分会名誉主委，复旦大学上海医学院全科医学系，中山医院全科医学科祝墡珠教授获得2019年WONCA亚太区五星医生奖，是我国大陆第一位获得此项殊荣的全科医生',
    # ]
    def check_contain_chinese(self,check_str):
        for ch in check_str:
            if u'\u4e00' <= ch <= u'\u9fff':
                return True
            else:
                return False
    skip_tag_list = ['n','nz','v','p']
    skip_word_list = ['被','任','命','为','志','/','原','区','司','局','处','兼','与','科','系','盟员']
    def is_skip_tag(self,tag,word):
        if tag in self.skip_tag_list : 
         if word[-1] in self.skip_word_list:
            return True
        return False
    stop_word = ['/']

    def is_loc2org(self,i,tag,tags):
        if tag == 'LOC':
         if i < (len(tags)-1):
            if tags[i+1] == 'POST':
              return 'ORG'
        return tag

    def locAddWord(self,tag,word):
        word_list = ['省','市','区','乡','镇','县']
        if tag  == 'LOC' and word[-1] in word_list:
            word = word + "政府"
        return word

    def org_n_merger(self,i,tag,tags,words):
        n_tag_word = ['司','局']
        if tag == 'ORG':
            if i < (len(tags)-1):
                current_word = words[i]
                next_tag  = tags[i+1]
                next_word = words[i+1]
                if next_tag == 'n' and next_word[-1] in n_tag_word:
                    return tag,(current_word+next_word),1,True
        return tag,words[i],0,False
    #总会与分会两词合并为一词 【'山东省医师协会','麻醉学医师分会'] 合并为 ['山东省医师协会麻醉学医师分会']
    def org_org_merger(self,i,tag,tags,words):
        previous_word_list = ['协会','总会','医院','学会','总部']
        current_word_list = ['分会','分院','分部']
        if i < (len(tags)-1):
            if tag == 'ORG':
                current_word = words[i]
                if len(current_word) > 2:
                    if current_word[-2:] in current_word_list:
                        previous_word = words[i-1]
                        previous_tag  = tags[i-1]
                        if len(previous_word) > 2:
                            if previous_tag == 'ORG' and previous_word[-2:] in previous_word_list:
                               return tag,(previous_word+current_word),-1,True
        return tag,words[i],0,False 

    #主任与科室合并
    def post_dev_merger(self,i,tag,tags,words):
        post_list = ['主任','副主任']
        word_list = ['科','系','室','部']
        if tag == 'POST':
            current_word = words[i]
            if current_word in post_list:
                if i < (len(tags)-1):
                    previous_tag  = tags[i-1]
                    previous_word = words[i-1]
                    if previous_tag != 'PER': 
                       if previous_word[-1] in word_list:
                           return tag,(previous_word+current_word),-1,True
                    # else:
                    #      previous_tag  = tags[i-2]
                    #      previous_word = words[i-2]
                    #      print(previous_tag)
                    #      print(previous_word)
                    #      return tag,(previous_word+current_word),-2,True
        return tag,words[i],0,False

    def set_del_index(self,del_index_list,index):
        if index != 0:
            del_index_list.append(index)
        return del_index_list 

    def filter_w(self,words,tags):
        #w_position_list = [m.start() for m in re.finditer('w', tags_txt)]
        word_new_list = []
        tags_new_list = []
        last_word = ''
        tag_list = ['PER','ORG','POST','nr','nt'] #+ skip_tag_list
        del_index_list =[]
        s_w_tag_list   =['S_W'] 
        for i,t in enumerate(tags):
                word = words[i]
                'loc补充相关词，例如：江宁区->江宁区政府'
                word = self.locAddWord(t,word)
                words[i] = word
                '当前词性为loc，当前词下个词为职位即(POST)，将当前词性转为org，'
                '例：words["江宁区","区长"],tags["LOC","POST"]->tags["ORG","POST"]'
                t = self.is_loc2org(i,t,tags)
                if t in tag_list:
                    if (t == 'ORG') and len(word) == 1:
                        continue
                    if (t == 'PER') and len(word) == 1:
                        last_word = word
                    else:
                        if (last_word != '') and (t == 'POST'):
                            last_word = ''
                        else:
                            if self.check_contain_chinese(word) and word[-1] not in self.stop_word:
                                    if t == 'ORG':
                                       ''
                                       t,word,del_index,is_process = self.org_n_merger(i,t,tags,words)
                                       if is_process:
                                            self.set_del_index(del_index_list,len(word_new_list)+del_index)
                                       else:
                                       #if not is_process:
                                            #总会与分会等合并
                                            t,word,del_index,is_process = self.org_org_merger(i,t,tags,words)
                                            if is_process:
                                                self.set_del_index(del_index_list,len(word_new_list)+del_index) 
                                    #主任与科室合并
                                    if t == 'POST':
                                        t,word,del_index,is_process = self.post_dev_merger(i,t,tags,words)
 
                                        if is_process:
                                            self.set_del_index(del_index_list,len(word_new_list)+del_index)
                                    word_new_list.append(word)
                                    tags_new_list.append(t)
                else:
                    if t not in ['w']:
                        #w_tags_list.append(i)
                        if self.check_contain_chinese(word):
                            if self.is_skip_tag(t,word):
                                continue 
                            else:       
                                    word_new_list.append("-")
                                    tags_new_list.append("-")
                        elif t in s_w_tag_list:
                             word_new_list.append("#")
                             tags_new_list.append("#")
                    
                    
            #del words[p]
        word_list,tags_list = [],[]
        for i,word in enumerate(word_new_list):
            if i not in del_index_list:
                word_list.append(word)
                tags_list.append(tags_new_list[i])
        # while len(del_index_list)>0:
        #     del word_new_list[del_index_list[-1]]
        #     del tags_new_list[del_index_list[-1]]
        #     del del_index_list[-1]
        

        return word_list,tags_list

    def set_data_(self,org,person,pos,data_dict):
        #key = person+"-"+org
        key = person
        if data_dict.get(key):
            val = data_dict.get(key)
            val_str = val.get('org_post:')#val.get("所在单位:")+"-"+val.get("职务:")
            org_pos_str = org+"-"+pos
            if org_pos_str != val_str:
                    org_val = val.get("所在单位:")+"/"+org
                    pos_val = val.get("职务:")+"/"+pos 
                    #data_dict.update({key:{"所在单位:":org_val,"职务:":pos_val,"org_post:":val_str+"/"+org_pos_str}})
                    data_dict[key] ={'所在单位:':org_val,'职务:':pos_val,"org_post:":val_str+"/"+org_pos_str}
            else:
                    data_dict[key] = val
        else:
            data_dict[key] = {"所在单位:":org,"职务:":pos,"org_post:":org+"-"+pos}

    def set_data(self,org,person,pos,data_dict):
        if person not in self.filter_person:
            self.org_list.append(org)
            self.person_list.append(person)
            self.pos_list.append(pos)
        # key = person
        # if data_dict.get(key):
        #     val = data_dict.get(key)
        #     val_str = val.get('org_post:')#val.get("所在单位:")+"-"+val.get("职务:")
        #     org_pos_str = org+"-"+pos
        #     if org_pos_str != val_str:
        #             org_val = val.get("所在单位:")+"/"+org
        #             pos_val = val.get("职务:")+"/"+pos 
        #             #data_dict.update({key:{"所在单位:":org_val,"职务:":pos_val,"org_post:":val_str+"/"+org_pos_str}})
        #             data_dict[key] ={'所在单位:':org_val,'职务:':pos_val,"org_post:":val_str+"/"+org_pos_str}
        #     else:
        #             data_dict[key] = val
        # else:
        #     data_dict[key] = {"所在单位:":org,"职务:":pos,"org_post:":org+"-"+pos}

    def get_pattern_start_position(self,tags_txt,patter_list_):
        tags_pos_list = []
        dict_ = {}
        for pa in patter_list_:
            tag_list = [m.start() for m in re.finditer(pa,tags_txt )]
            if pa in ['POnnn','POnn','POn','POnOn','OPnPnPn','OPnPn','OPn','OnnnP','OnnP','OPOP','POPO','OPOPOP','POPOPO','OnPOnOnP']:
                dict_[pa] = tag_list
            #if any(tag_list):
            if len(tag_list) > 0:
                tags_pos_list.append(tag_list)
            else:
                tags_pos_list.append([len(tags_txt)])
        return tags_pos_list,dict_

    def get_tag_position_list(self,pattern,tags_txt):
        #取pattern中n(即职位)出现的位置列表，例：pattern:OnOnOnP n的list为[1,3,5]
        n_index = [m.start() for m in re.finditer('n', pattern)]
        #取pattern中O(即所在单位)出现的位置列表，例：pattern:OnOnOnP O的list为[0,2,4]
        o_index = [m.start() for m in re.finditer('O', pattern)]
        #取pattern中P(即PERSON)出现的位置列表，例：pattern:OnOnOnP P的list为[5]
        p_index = [m.start() for m in re.finditer('P', pattern)]
        #根据pattern匹配到的词对应位置列表
        word_index = [m.start() for m in re.finditer(pattern, tags_txt)]
        #将分词对应位置列表进行反向处理
        word_index.reverse() if len(word_index) > 0 else word_index
        return n_index,o_index,p_index,word_index

    def fill_words(self,pattern,words,index):
        #删除已经处理过的分词，根据词所在的位置
        end_index = index+len(pattern)-1
        while end_index >= index:
            #del words[end_index]
            words[end_index] = "-"
            end_index = end_index-1
        return words

    def process_main(self,patterns,tags_txt,words,text,content_list):
        content_dict = {}
        spo_list=[]
        data_dict = {}
        _,tags_txt,words=self.process_spec_pattern(self.spec_pattern_list,tags_txt,words,text,content_list,spo_list,content_dict,data_dict)
        # print(tags_txt)
        # print(words)
        # print(spo_list)
        # print("first process end")
        _,tags_txt,words=self.process_data(self.pattern_list,tags_txt,words,text,content_list,spo_list,content_dict,data_dict)
        # print(tags_txt)
        # print(words)
        # print(spo_list)
        # print("second process end")
        pattern_list_ = ['POnOn','OnOnP','POnn','OnnP','POn','OnP','OPn','OnOnOnP','PnO','OnPn','OPnPn','OPnPnPn','OnnnP','OnOnOn--P','OnOnOn-P','OnOn-P','OnOn--P','O-Pn','OnO-Pn','OnO--Pn','OnO---Pn']
        while len(pattern_list_) > 0 and tags_txt != (len(tags_txt)*"-"):
            tags_pos_list,spec_pattern_dict = self.get_pattern_start_position(tags_txt,pattern_list_)
            tags_pos = tags_pos_list.index(min(tags_pos_list))
            pattern = pattern_list_[tags_pos]
            patterns = [pattern]
            #print(patterns)
            if 'POn' in patterns:
                if spec_pattern_dict.get('POnOn'):
                    pattern='POnOn' 
                elif spec_pattern_dict.get('POnn'):
                    pattern='POnn'
            if 'OPn' in patterns:
                if spec_pattern_dict.get('OPnPnPn'):
                    pattern='OPnPnPn'
                elif spec_pattern_dict.get('OPnPn'):
                    pattern='OPnPn'
            patterns = [pattern]
            # print(patterns)
            # print("-----")
            _,tags_txt,words = self.process_data(patterns,tags_txt,words,text,content_list,spo_list,content_dict,data_dict)
            # print(tags_txt)
            # print(words)
            # print(data_dict)
            # print("----------")
            pattern_list_.remove(pattern)
        pattern_list_ = ['PO','OP']
        #print("tags_txt:%s"%tags_txt)
        while len(pattern_list_) > 0 and tags_txt != (len(tags_txt)*"-"):
            tags_pos_list,spec_pattern_dict = self.get_pattern_start_position(tags_txt,pattern_list_)
            tags_pos = tags_pos_list.index(min(tags_pos_list))
            pattern = pattern_list_[tags_pos]
            patterns = [pattern]
            _,tags_txt,words = self.process_data(patterns,tags_txt,words,text,content_list,spo_list,content_dict,data_dict)
            pattern_list_.remove(pattern)
        #     #del pattern_list_[tags_pos]
        if len(spo_list) > 0:
            content_dict['text'] = text
            content_dict['spo_list'] =  spo_list
            content_list.append(content_dict)
        return content_list,tags_txt,words,data_dict

    def process_spec_pattern(self,patterns,tags_txt,words,text,content_list,spo_list,content_dict,data_dict):
        pattern_list_ = patterns
        while len(pattern_list_) > 0 and tags_txt != (len(tags_txt)*"-"):
        #for i_p,pattern in enumerate(patterns):
            tags_pos_list,pattern_dict = self.get_pattern_start_position(tags_txt,pattern_list_)
            tags_pos = tags_pos_list.index(min(tags_pos_list))
            pattern = pattern_list_[tags_pos]
            n_index,o_index,p_index,word_index = self.get_tag_position_list(pattern,tags_txt)
            #print("spec_pattern:%s"%pattern)
            for index in word_index:
                word = words[index:(index+len(pattern))]
                if 'OnOOPn' == pattern:
                    PER = word[p_index[0]]
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[0]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[1]],"职务":word[n_index[1]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[2]],"职务":word[n_index[1]]})
                    self.set_data(word[o_index[0]],PER,word[n_index[0]],data_dict)
                    self.set_data(word[o_index[1]],PER,word[n_index[1]],data_dict)
                    self.set_data(word[o_index[2]],PER,word[n_index[1]],data_dict)
                if 'POnOnn' == pattern:
                    PER = word[p_index[0]]
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[0]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[1]],"职务":word[n_index[1]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[1]],"职务":word[n_index[2]]})
                    self.set_data(word[o_index[0]],PER,word[n_index[0]],data_dict)
                    self.set_data(word[o_index[1]],PER,word[n_index[1]],data_dict)
                    self.set_data(word[o_index[1]],PER,word[n_index[2]],data_dict)
                if 'POnOnOOn' == pattern:
                    PER = word[p_index[0]]
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[0]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[1]],"职务":word[n_index[1]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[2]],"职务":word[n_index[2]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[3]],"职务":word[n_index[2]]})
                    self.set_data(word[o_index[0]],PER,word[n_index[0]],data_dict)
                    self.set_data(word[o_index[1]],PER,word[n_index[1]],data_dict)
                    self.set_data(word[o_index[2]],PER,word[n_index[2]],data_dict)
                    self.set_data(word[o_index[3]],PER,word[n_index[2]],data_dict)
                if 'POnnn' == pattern:
                    PER = word[p_index[0]]
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[0]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[1]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[2]]})
                    self.set_data(word[o_index[0]],PER,word[n_index[0]],data_dict)
                    self.set_data(word[o_index[0]],PER,word[n_index[1]],data_dict)
                    self.set_data(word[o_index[0]],PER,word[n_index[2]],data_dict)
                if 'OnnnP' == pattern:
                    PER = word[p_index[0]]
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[0]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[1]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[2]]})
                    self.set_data(word[o_index[0]],PER,word[n_index[0]],data_dict)
                    self.set_data(word[o_index[0]],PER,word[n_index[1]],data_dict)
                    self.set_data(word[o_index[0]],PER,word[n_index[2]],data_dict)
                if 'OnPnPnPn' == pattern:
                    ORG = word[o_index[0]]
                    n1  = word[n_index[0]]
                    for p in p_index:
                        spo_list.append({"关系人":word[p],"所在单位":ORG,"职务":n1})
                        self.set_data(ORG,word[p],n1,data_dict)
                    # spo_list.append({"关系人":word[p_index[0]],"所在单位":ORG,"职务":word[n_index[1]]})
                    # spo_list.append({"关系人":word[p_index[1]],"所在单位":ORG,"职务":word[n_index[2]]})
                    # spo_list.append({"关系人":word[p_index[2]],"所在单位":ORG,"职务":word[n_index[3]]})
                    # self.set_data(ORG,word[p_index[0]],word[n_index[1]],data_dict)
                    # self.set_data(ORG,word[p_index[1]],word[n_index[2]],data_dict)
                    # self.set_data(ORG,word[p_index[2]],word[n_index[3]],data_dict)
                #if 'OPOP' ==pattern:
                if pattern in ['OPOP','OPOPOP','POPO','POPOPO']:
                    for i,p in enumerate(p_index):
                        spo_list.append({"关系人":word[p],"所在单位":word[o_index[i]],"职务":''})
                        self.set_data(word[o_index[i]],word[p],'',data_dict)
                # if 'POPO' ==pattern:
                #     for i,p in enumerate(p_index):
                #         spo_list.append({"关系人":word[p],"所在单位":word[o_index[i]],"职务":''})
                #         self.set_data(word[o_index[i]],word[p],'',data_dict)
                if 'OnPOnOnP' ==pattern:
                    #last_p_index = 0
                    for i,p in enumerate(p_index):
                        for s_i,o in enumerate(o_index):
                            #if last_p_index == 0 or o < last_p_index:
                            if s_i >=i and o < p :
                                spo_list.append({"关系人":word[p],"所在单位":word[o],"职务":word[n_index[s_i]]})
                                self.set_data(word[o],word[p],word[n_index[s_i]],data_dict)
                if 'OPP' ==pattern:
                    ORG = word[o_index[0]]
                    for i,p in enumerate(p_index):
                        spo_list.append({"关系人":word[p],"所在单位":ORG,"职务":''})
                        self.set_data(ORG,word[p],'',data_dict)
                if 'OnnPnnP'==pattern:
                    ORG = word[o_index[0]]
                    index_ = None
                    n_i = 0
                    for i,p in enumerate(p_index):
                        if i == 0:
                           n_i = n_index[0]
                           index_ = 0
                        while (n_i < p) and ((index_) <len(n_index)):
                            spo_list.append({"关系人":word[p],"所在单位":ORG,"职务":word[n_i]})
                            self.set_data(ORG,word[p],word[n_i],data_dict)
                            index_ += 1
                            if index_ <= len(n_index)-1:
                                n_i = n_index[index_]
                # if 'OnOnOnOnnPn' == pattern:
                #     PER = word[p_index[0]]
                if 'OnOn-nPn'  == pattern:
                    PER = word[p_index[0]]
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[0]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[1]],"职务":word[n_index[1]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[1]],"职务":word[n_index[2]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[1]],"职务":word[n_index[3]]})
                    self.set_data(word[o_index[0]],PER,word[n_index[0]],data_dict)
                    self.set_data(word[o_index[1]],PER,word[n_index[1]],data_dict)
                    self.set_data(word[o_index[1]],PER,word[n_index[2]],data_dict)
                    self.set_data(word[o_index[1]],PER,word[n_index[3]],data_dict)
                if pattern in ['OnOnOn-nPn','OnOnOnnPn']:
                    PER = word[p_index[0]]
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[0]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[1]],"职务":word[n_index[1]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[2]],"职务":word[n_index[2]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[2]],"职务":word[n_index[3]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[2]],"职务":word[n_index[4]]})
                    self.set_data(word[o_index[0]],PER,word[n_index[0]],data_dict)
                    self.set_data(word[o_index[1]],PER,word[n_index[1]],data_dict)
                    self.set_data(word[o_index[2]],PER,word[n_index[2]],data_dict)
                    self.set_data(word[o_index[2]],PER,word[n_index[3]],data_dict)
                    self.set_data(word[o_index[2]],PER,word[n_index[4]],data_dict)
                if pattern in ['OnOnOn-Pn','OnOnOnPn']:
                    PER = word[p_index[0]]
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[0]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[1]],"职务":word[n_index[1]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[2]],"职务":word[n_index[2]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[2]],"职务":word[n_index[3]]})
                    self.set_data(word[o_index[0]],PER,word[n_index[0]],data_dict)
                    self.set_data(word[o_index[1]],PER,word[n_index[1]],data_dict)
                    self.set_data(word[o_index[2]],PER,word[n_index[2]],data_dict)
                    self.set_data(word[o_index[2]],PER,word[n_index[3]],data_dict)
                if 'OnOnOnOnnPn'  == pattern:
                    PER = word[p_index[0]]
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[0]],"职务":word[n_index[0]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[1]],"职务":word[n_index[1]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[2]],"职务":word[n_index[2]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[3]],"职务":word[n_index[3]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[3]],"职务":word[n_index[4]]})
                    spo_list.append({"关系人":PER,"所在单位":word[o_index[3]],"职务":word[n_index[5]]})
                    self.set_data(word[o_index[0]],PER,word[n_index[0]],data_dict)
                    self.set_data(word[o_index[1]],PER,word[n_index[1]],data_dict)
                    self.set_data(word[o_index[2]],PER,word[n_index[2]],data_dict)
                    self.set_data(word[o_index[3]],PER,word[n_index[3]],data_dict)
                    self.set_data(word[o_index[3]],PER,word[n_index[4]],data_dict) 
                    self.set_data(word[o_index[3]],PER,word[n_index[5]],data_dict)   
                #if ''
                # #删除已经处理过的分词，根据词所在的位置
                words = self.fill_words(pattern,words,index)
            #删除已经处理过分词对应的词性标识
            tags_txt = tags_txt.replace(pattern,'-'*len(pattern))
            pattern_list_.remove(pattern)
        return spo_list,tags_txt,words


    def process_data(self,patterns,tags_txt,words,text,content_list,spo_list,content_dict,data_dict):
        #content_dict = {}
        #spo_list=[]
        #content_list = []
        for i_p,pattern in enumerate(patterns):
            n_index,o_index,p_index,word_index = self.get_tag_position_list(pattern,tags_txt)
            o_count = pattern.count('O')
            p_count = pattern.count('P')
            n_count = pattern.count('n')
            #取所在单位,PERSON,职位出现最多的数量
            max_count = max([o_count,p_count,n_count])
            #判断仅有一个所在单位
            is_onlyone_o = True if o_count == 1 else False
            #判断仅有一个PERSON
            is_onlyone_p = True if p_count == 1 else False
            for index in word_index:
                #根据pattern截取对应分词的切片
                word = words[index:(index+len(pattern))]
                #如仅有一个所在单位取对应在切片中的分词
                ORG =  word[pattern.index('O')] if is_onlyone_o else ''
                #如仅有一个PERSON取对应在切片中的分词
                PER =  word[pattern.index('P')] if is_onlyone_p else ''

                for max_index in range(max_count):
                    if is_onlyone_o and is_onlyone_p :
                        #ORG = word[pattern.index('O')]
                        if pattern not in ['PO','OP']:
                            spo_list.append({"关系人":PER,"所在单位":ORG,"职务":word[n_index[max_index]]})
                            self.set_data(ORG,PER,word[n_index[max_index]],data_dict)
                        else:
                            spo_list.append({"关系人":PER,"所在单位":ORG,"职务":''})
                            self.set_data(ORG,PER,'',data_dict)
                    elif is_onlyone_o:
                        #if pattern  == 'Onp'
                        spo_list.append({"关系人":word[p_index[max_index]],"所在单位":ORG,"职务":word[n_index[max_index]]})
                        self.set_data(ORG,word[p_index[max_index]],word[n_index[max_index]],data_dict)
                    else:
                        spo_list.append({"关系人":PER,"所在单位":word[o_index[max_index]],"职务":word[n_index[max_index]]})
                        self.set_data(word[o_index[max_index]],PER,word[n_index[max_index]],data_dict)
                #删除已经处理过的分词，根据词所在的位置
                words = self.fill_words(pattern,words,index)

            #删除已经处理过分词对应的词性标识
            tags_txt = tags_txt.replace(pattern,'-'*len(pattern))
            # print("--------")
        return spo_list,tags_txt,words

    def merger_dict(self,dict_list):
        dict_result = {}
        dict_result_final ={}
        for dict_ in dict_list:
            if dict_result:
                for key,val in dict_.items():
                    if dict_result.get(key):
                        val_str = val.get('org_post:')
                        result_list = dict_result.get(key).get('org_post:').split("/")
                        for val_ in val_str.split("/"):
                            item =  val_.split("-")
                            org  = ''
                            post = ''
                            if len(item) >1:
                                org = item[0]
                                post = item[1]
                            else:
                                org = item[0]  
                            if  val_ not in result_list:
                            #if org_str not in dict_result.get(key).get('所在单位:'):
                                org_str = dict_result.get(key).get('所在单位:')+"/"+org
                        #if post_str not in dict_result.get(key).get('职务:'):
                                post_str = dict_result.get(key).get('职务:')+"/"+post
                                val_str  = dict_result.get(key).get('org_post:')+"/"+val_
                                dict_result[key] ={'所在单位:':org_str,'职务:':post_str,"org_post:":val_str}
                                dict_result_final[key] ={'所在单位:':org_str,'职务:':post_str}
                            #else:
                    else:
                        dict_result[key] = val
                        dict_result_final[key] = {'所在单位:':val.get('所在单位:'),'职务:':val.get('职务:')}
                #print(dict_result)
            else:
                dict_result.update(dict_)
                #dict_result_final.update(dict_)
                #keys = dict_result_final.keys
                for key,val in dict_result.items():
                #    del val['org_post:']
                    dict_result_final[key] = {'所在单位:':val.get('所在单位:'),'职务:':val.get('职务:')}
                # if any(dict_result_final):
                #     print("del org_post:")
                #     dict_result_final.pop("org_post:")
                #dict_result_final[key] = {'所在单位:':dict_.get('所在单位:'),'职务:':val.get('职务:')}
                #print(dict_result)
        return dict_result_final
    #过滤政党关键词
    def filter_key_content(self,contents):
        pattern = "|".join(party_list)
        key_content =['']
        for content in contents:
          if re.findall(pattern,content):
              key_content.append(content)
        return key_content


    def extrct_info(self,content):
        data_dict = {}
        self.set_class(content)
        self.person_list,self.org_list,self.pos_list=[],[],[]
        if any(content):
        
            contents =None
            pattern_ = r' \d{1,3} ([\u4e00-\u9fa5 A-Z（）、。，\-\\]*) [A|B|C]?[ ]?' 
            contents =  re.findall(pattern_,content)
            if not contents:
               #content = content.replace("　　","<bbr>")
               content = content.replace("。","<bbr>")
               content = content.replace(" ","")
               #content = content.replace(":","<bbr>")
               content = content.replace("(","")
               content = content.replace(")","")
               #content = content.replace("、","<bbr>") 
               contents = content.split('<bbr>')
            lac_result = lac.run(contents)
            #lac_result = lac.run(self.filter_key_content(content.split('<bbr>')))
            #print(content)
            #lac_result = lac.run([content])
            #print(lac_result)
            data_list = []
            content_list = []
            for i,item in enumerate(lac_result):
                #text = texts[i]
                text = content
                words = item[0]
                tags = item[1]

                words,tags= self.filter_w(words,tags)
                tags_txt = "".join(tags)
                tags_txt = tags_txt.replace('ORG','O').replace('PER','P').replace('POST','n').replace('TIME','T').replace('LOC','L')
                # '将tags:nPOnP words:["副处长","刘娜","广东省人民医院","院长","余学清"] 副处长刘娜去掉'
                # if len(tags_txt)>2 and tags_txt[:2] == 'nP':
                #     tags_txt = tags_txt[2:]
                #     del words[:2]
                # print(words)
                # print(tags_txt)
                "人员信息"
                if tags_txt.count('P') == 1 and tags_txt[0] == 'P':
                    tags_txt = tags_txt.replace('-','')
                    is_del = True
                    while is_del:
                        try:
                            words.remove('-')
                        except:
                            is_del = False
                content_list,tags_txt,words,data_dict = self.process_main(self.pattern_list,tags_txt,words,text,content_list)
                #data_dict.update(data_dict_)
                #data_list.append(data_dict)
            #data_dict = self.merger_dict(data_list)
            #print("data_list")
            #print(data_dict)
            # print("person_list:")
            # print(self.person_list)
            # print("org_list:")
            # print(self.org_list)
            # print("pos_list:")
            # print(self.pos_list)
            print("--------")
        return  self.person_list,self.org_list,self.pos_list#data_dict

extraInfo = ExtraInfo()
def extract_info_f(text):
    return extraInfo.extrct_info(text)


def extract_info_():
    file_path = './doc/18-19年GE百度政党正文.xlsx'
    df = pd.read_excel(file_path)
    df_temp = df
    df_temp.extract_content.fillna('',inplace=True)
    mongo_id_list,title_list,doctor_hospital_list,extract_content_list,keyword_list,doctor_name_list,result_url_list = [],[],[],[],[],[],[]
    person_list,org_list,pos_list =[],[],[]
    for index,row in df_temp.iterrows():
        person_item_list,org_item_list,pos_item_list= extract_info_f(row['extract_content'])
        if len(person_item_list) < 1:
            person_item_list.append("无关系人")
        else:
            person_list.extend(person_item_list)
            org_list.extend(org_item_list)
            pos_list.extend(pos_item_list)
        for item in person_item_list:
            #print(item)
            #title_list.append(row['title'])
            mongo_id_list.append(row['mongo_id'])
            doctor_name_list.append(row['doctor_name'])
            doctor_hospital_list.append(row['doctor_hospital'])
            #keyword_list.append(row['keyword'])
            #extract_content_list.append(row['extract_content'])
            result_url_list.append(row['result_url'])
            if item == '无关系人':
                person_list.append("")
                org_list.append("")
                pos_list.append("")

    
    df_result = pd.DataFrame({'mongo_id':mongo_id_list,'result_url':result_url_list,'doctor_name':doctor_name_list,'doctor_hospital':doctor_hospital_list,'relationship_person':person_list,"org":org_list,"position":pos_list})   
    df_result.drop_duplicates()
    #print(df_result)
    df_result.to_csv("./doc/GE政党提取结果_1819.csv",index=False)
    #df_temp['extract_info']=df_temp.extract_content.apply(extract_info_f)
    #df_temp.to_excel('C:\work\/vscode_workspace\doctor_content\/2020年GE政党正文_标题筛选_new.xlsx',index=False)
def read_data():
    df = pd.read_csv('C:\work\/vscode_workspace\project_\doc\18-19年GE百度政党正文.csv')
    #df = pd.read_excel('./doctor_content_extract_text.xlsx')
    #df = pd.read_excel('C:\work\/vscode_workspace\project_\doc\/2020年GE百度政党正文.xlsx')
    #print(df.head(10).loc[:,['doctor_name','type','content']])
    #print(df.head(100).apply(lambda x :set_class(str(x['content']),'政治关系'),axis=1))
    #df.drop_duplicates(subset=['title','doctor_name'],keep='first',inplace=True)
    
    #df = df.loc[:500,:]
    print(df)
    df.extract_content.fillna('',inplace=True)
    #df['content'] = df.extract_content.apply(str)
    #df['class']=df.extract_content.apply(set_class)
    df['extract_info']=df.extract_content.apply(extrct_info)
   # df['key_words'] = df.extract_content.apply(get_class_key_word)
    #df.loc[:100,['class']]=df.head(100).apply(lambda x :set_class(str(x['content'])),axis=1)
    #df.loc[:,['doctor_name','doctor_hospital','website','title','type','class','result_url','content','html','extract_info']].to_excel('doctor_content_extract_text_new.xlsx',index=False)
    #mongo_id	result_url	doctor_name	doctor_hospital	keyword	title	extract_content	publish_time	list_publish_time

    df.loc[:,['mongo_id','result_url','doctor_name','doctor_hospital','keywords','title','extract_content','extract_info','publish_time','list_publish_time']].to_excel('2020年GE百度政党正文_new.xlsx',index=False)
    print("完成")
    #print(df.head(100).loc[:,['title','type','class','result_url','content','html']])

    #print(df.type.value_counts())

def df_set_class():
    df = pd.read_excel('./搜狗正文_20210223.xlsx')
    df['class_title'] = df.title.apply(self.set_class)
    df['class_content'] = df.extract_content.apply(self.set_class)
    df.loc[:,['doctor_name','title','extract_content','class_title','class_content']].to_excel('./搜狗正文_20210223_result.xlsx')

# pattern_ = r' \d{1,3} ([\u4e00-\u9fa5 （）]*) [A|B|C]?[ ]?'    
text_ = '序号 姓名 工作单位及职务 类别 1 姚瀚鑫 吉林大学第一医院检验科 技师长 A 2 贾冶 吉林大学第一医院肾内科 主任医师 A 3 王檀 长春中医药大学附属医院肺病科主任 A 4 魏锋 吉林大学第一医院医务部 主任 B 5 盛辉 吉林大学第一医院二部呼吸科 主任 B 6 徐静 吉林大学第一医院门诊部 主任 B 7 薛霁 吉林大学第二医院中医科主任 B 8 靖丽娟 吉林大学第二医院远程会诊中心中心主任 B 9 张健 吉林大学第二医院放疗科主治医师 B 10 张亚芹 吉林大学第二医院皮肤科主任医师 B 11 王宏光 吉林大学第二医院皮肤科副主任护师 B 12 张立会 吉林大学第二医院妇产科主任医师 B 13 张捷 吉林大学第二医院呼吸内科主任医师 科室主任 B 14 张玉红 吉林大学第二医院病案室 内科组长 B 15 赵莹 吉林大学第二医院内分泌科 护士长 B 16 夏轶男 吉林大学第二医院耳鼻喉科 主管护师 B 17 徐阳春 吉林大学第二医院皮肤科主治医师 B 18 于艳辉 吉林大学第二医院检验科体液组副组长 B 19 于雷 吉林大学第二医院放疗科 B 20 袁庆海 吉林大学第二医院放射线科 科室主任 B 21 薛建华 吉林大学第二医院 B 22 顾锐 吉林大学中日联谊医院，骨科常务副主任，脊柱外科副主任 B 23 张文风 长春中医药大学基础医学院院长 B 24 李光哲 长春中医药大学科协办公室负责人 科技处主持工作 B 25 董莹 东北师范大学医院检验科 主任 B 26 崔亚儒 东北师大校医院外科医生 B 27 徐峥嵘 东北师大医院口腔科 副主任医师 B 28 王雨霏 东北师范大学 校友会 职员 C 29 姜鹏 东北师范大学继续教育学院 学生部 副主任 C 30 舒红 长春市传染病医院 B 31 赵淑杰 长春市传染病医院 B 32 汪洋 长春市传染病医院 B 33 张晓霞 长春市传染病医院 B 34 周渤 长春市传染病医院 B 35 蒋赫 长春市妇产医院 信息管理办公室主任 B 36 李跃 长春市妇产医院 医生 B 37 韩 光 长春市中医院眼科 负责人 B 38 李宝华 长春市中医院内科 医生 B 39 张英武 吉林省长春市榆树市人民医院传染科，医师 B 40 郑东洋 吉林省长春市榆树市人民医院骨科 护士 B 41 张建平 吉林省榆树市农村集体资产管理公司。科员 C 42 王世聪 吉林省长春市绿园区青年社区卫生服务中心，内科医师 C 43 娄长胜 榆树市市场监督管理局环城分局 副局长 C 44 郑洪岩 榆树市文广旅局执法大队 中队长 C 45 丁鹤 长春市九台区人力资源和社会保障局信访仲裁科科员 C 46 潘玉梅 长春市九台区妇联副主席 C 47 蔡凤艳 长春市九台区九郊街道办事处乡村建设管理所所长 C 48 徐丽莉 长春市九台区九郊街道办事处人口和计划生育服务站站长 C 49 向红 长春市第二医院二部 门急诊护士长 B 50 费艳丽 长春市第二医院 门诊部护士长 B 51 宁丽敏 长春市儿童医院 主任医师 B 52 槐婉舒 长春市儿童医院 副主任护师 B 53 韩立君 长春市儿童医院 副主任医师 B 54 崔钊 长春市儿童医院 外科主任 副主任医师 B 55 冯英 长春市儿童医院 副主任护师 B 56 杜爱民 长春市儿童医院感染性疾病科 B 57 程创新 长春市儿童医院 预诊 分诊 发护士长 副主任护师 B 58 李铁 长春市双阳区中医院中医门诊主任，针灸推拿科主任 B 59 李巍 长春市双阳区医院，内二科副主任医师 B 60 陈时伟 长春市双阳区融媒体中心，新闻宣传策划部主任 C 61 李海波 长春市双阳区自然资源局，信访科副科长 C 62 王蔚 长春市二道区英俊镇卫生院副院长 B 63 刘岩 吉林省朝晖城市建设工程有限公司总经理 C 64 张安玲 吉林省一汽总医院口腔科主任医师 C 65 郑伟 吉林省一汽总医院质量控制部部长 A 66 郑天贺 长春新区卫生监督所公共场所监督科负责人 B 67 于文瀚 吉林省一汽总医院中医科主治医师 B 68 吴歌 吉林省一汽总医院临床药学部部长 C 69 王丽萍 吉林省一汽总医院妇产科负责人 C 70 胡少娟 吉林省一汽总医院血液肿瘤科主任医师 C 71 付跃波 吉林省一汽总医院神经内科主任医师 C 72 王莉梅 吉林省一汽总医院临床药学部副主任药师 C 73 宋成伟 吉林省一汽总医院内分泌科主任 C 74 李晓红 吉林省一汽总医院皮肤科主任 C 75 张秀萍 吉林省一汽总医院康复科主任医师 C 76 姚默 长春市朝阳区文化馆 副馆长 C 77 赵晓霞 永昌社区卫生服务中心 办公室主任 C 78 秦晓燕 永昌社区卫生服务中心 护士长 C 79 姜贺 长春江月财务管理连锁有限公司 总经理 C 80 孙文博 长春文博口腔医院 院长 C 81 王强 长春市地方交通道路运输汽电车管理处 副处长 C 82 魏金财 长春市朝阳区就业局 科长 C 83 谢敏 长春市宽城区劳动保障监察大队大队长 C 84 王伟 宽城区就业局创业就业科科长 C 85 林艳梅 长春市宽城区财政服务中心科长 C 86 刘芳 长春民族医院副主任医师 C 87 刘金鸣 长春市宽城区房屋征收工作管理办公室信访部部长 C 88 马万心 长春市宽城区劳动保障监察大队科员 C 89 汪涵源 长春市宽城区中医院主管药师 C 90 王洪峰 长春市宽城区中医院针灸骨伤科主任 C 91 王娟 长春市宽城区医院透析科主任 C 92 杨秋梅 长春市宽城区团山社区卫生服务中心社区办主任 C 93 战鹰 长春市第六医院护士长 B 94 左曦明 长春市宽城区医院内二科主任 B 95 刘玉娥 南关区疾控中心副主任 B 96 张志伟 南关区长通社区卫生服务中心药剂师 B 97 杜文鹏 长春市南关区妇幼保健院计划生育服务中心主管检验师 B 98 党鸿飞 南关区卫计局中医科 C 99 侯陶森 长春博爱医院 副院长 C 100 任建强 长春市绿园区人民医院 应急办公室主任 B 101 孙学锐 长春市绿园区中医院 儿科主任 C 102 黄丽娟 长春市绿园区普阳社区卫生服务中心 管理办公室主任 C 103 李战发 长春市绿园区人民医院 外科 主治医师 B 104 刘晓丽 长春市绿园区人民医院 儿科 主任 B 105 田晶 长春市绿园区青年社区卫生服务中心 检验科主任 C 106 韩继英 长春市绿园区人民医院 中医科主治医师 B 107 罗巍巍 长春市绿园区普阳社区卫生服务中心 主管护师 B 108 王海波 长春市绿园区人民医院 手术室 主管护师 B 109 张育晖 长春市绿园区人民医院 手术室 主管护师 B 110 滕永波 长春市绿园区中医院 妇产科 主治医师 C 111 李丽 长春市绿园区中医院 儿科 主管护师 B 112 包宝龙 长春市人民医院，皮肤科主任 B 113 娄国斌 农工党长春市委会宣传调研处副处长 C 114 王瑜 农工党长春市委会宣传调研处干部 C 115 孙明 农工党长春市南关区基层委员会委员，第八支部副主委 C 116 胡延祖 长春市妇产科医院 主治医师 C 117 刘林林 农工党长春市委会 主委 C 118 张继良 农工党长春市委会 专职副主委 C 119 张金权 长春市环保局 污染防治处处长 C 120 阴春霞 长春市妇产科医院 副院长 C 121 王洪亮 吉林大学第一临床医院 副院长 C 122 王强 长春市地方交通道路运输管理局 汽电车管理处处员 C 123 姚铭 吉林省一汽总医院 临床药学部主任药师 C 124 刘立铭 吉林省普修市政工程有限公司 C 125 王安玲 吉林省职业病防治院 内科主任医师 C 126 鞠险峰 长春市第一��四中学 教师 C 127 蒋立昀 吉林医药学院附属医院 护士长 A 128 苑树宁 吉林市妇产医院 麻醉科副主任 B 129 文大鹏 吉林省吉林中西医结合医院 手足血管外科 医生 B 130 王岩 吉林省吉林中西医结合医院 骨伤一科 副主任 B 131 郑琳 吉林省吉林中西医结合医院 风湿免疫科 科主任 B 132 郑秋宇 吉林省吉林中西医结合医院 心血管二疗区 主治医师 B 133 沃剡 吉林市国际正大医院 消化内科主任 B 134 姜宇 吉林省吉林中西医结合医院 呼吸内科主治医师 B 135 梅雪靖 吉林省吉林中西医结合医院 心血管二疗区 医生 B 136 姚英姿 吉林市传染病医院肝病3疗区主任 B 137 苗韫晗 吉林市传染病医院肝病2疗区负责医 B 138 代玉平 吉林市传染病医院中医疗区负责医 B 139 牛丽莉 吉林市传染病医院肝病4疗区负责医 B 140 冯雷 吉林市传染病医院肝病2疗区医生 B 141 张晶 吉林市船营区卫生健康局人口监测与家庭发展科 科员 C 142 聂晶焱 吉林市船营区卫生健康局人口监测与家庭发展科 科长 C 143 魏丽娜 吉林市船营二医院检验科 主管检验师 B 144 夏至 吉林市船营区人力资源和社会保障局 科长 C 145 迟永梅 德胜社区卫生服务中心 儿保科 科长 B 146 张洪庆 船营区林业畜牧局 科员 C 147 于欣瑶 吉林市经济广播电台 主持人 C 148 赵瑛 船营区赵瑛口腔科诊所 执业医师 C 149 曹海霞 吉林市动物卫生监督所 职员 C 150 周亚丽 吉林市结核病防治研究所 副主任技师 B 151 潘清宇 吉林市船营区茶宇茶庄 总经理 C 152 崔磊 吉林市淘联装饰装潢工程有限公司 总经理 C 153 郑力维 吉林市经济广播电台 工会副主席、办公室主任 C 154 任晓云 仁心堂大药房 驻店药师 C 155 赵良毅 船营区第二十五小学校 班主任教师 C 156 杨彪 吉林市中医院 针灸科医生 B 157 于洋 江城于洋中医诊所 主任医师 B 158 朱小晶 吉林市结核病防治研究所 科员 B 159 刘明阳 吉林市船营区结核病防治所门诊医师 B 160 董晓溪 吉林市教育局 科员 C 161 高菲 吉林市结核病防治研究所 科员 C 162 沙波 吉林市 钰铭房地产经纪公司 C 163 尤涛 吉化总医院二院放疗科副主任 B 164 王慧博 农工党吉林市委 副主任科员 C 165 生茂宏 吉林市鸿蒙农业科技有限公司董事长 C 166 王秀华 吉林市儿童医院 眼科主任 B 167 高宏伟 吉林市儿童医院 医务科长 C 168 徐雅 吉林市儿童医院 主治医师 B 169 李彩蓉 吉林市儿童医院 检验师 B 170 矫淑芳 吉林市儿童医院 护士 B 171 王英伦 丰满区中医院中医科科员主治医师 B 172 姜昆 丰满区疾控中心卫生监督所副所长 B 173 李玉辉 吉林市立鑫驾校 校长 C 174 程学凯 吉林市结核病防治研究所 影像科主任 B 175 段志东 吉林省药品监督管理局吉林检查分局 三级主任科员 C 176 孙卓 吉林市龙潭区铁东医院放射科主任 B 177 何兆臣 吉林市龙潭区铁东医院外科主治医师 B 178 杨茗驿 吉林市人民医院总务科电力中心 B 179 孙竟然 吉林市人民医院微机室 B 180 赵竹 吉林市人民医院设备维修科 B 181 褚为 吉林市人民医院肾内科、负责主治医（副主任医师） B 182 李玄 吉林市国际大酒店餐饮部经理 C 183 齐英 吉林市人民医院检验科组长 主管技师 B 184 宋秀燕 吉林市人民医院检验科微生物组组长 副主任技师 B 185 叶明 吉林市人民医院特诊科 主治医师 B 186 全春兰 吉林市中心医院普外科 护士长 A 187 闫巍中 吉林市中心医院消化科 主治医师 A 188 孙丽娜 吉林市中心医院消化科 护士长 B 189 张丽 吉林市中心医院护理部 主任 B 190 董鹏 吉林市中心医院外宣办 干事 C 191 滕月 吉林市中心医院营养科 主任 B 192 李明子 吉林市中心医院病案室 主任医师 B 193 张焕生 吉林市中心医院眼科 护士长 B 194 陈燕 吉林市中心医院眼科 主任 B 195 初文亮 农工党吉林市委 三级主任科员 C 196 白翠翠 吉林市妇幼保健计划生育服务中心 主管检验师 B 197 尹玉杰 吉林市船营区青岛街妇幼保健院 疗区主任 B 198 王文哲 吉林市康圣医院/业务院长兼妇产科主任 B 199 孙矢电 吉林市中心医院 副院长 B 200 孔洪杰 市华侨医院副院长 B 201 王世杰 丰满区小白山乡卫生院后勤科长 B 202 周伟锋 磐石市取柴河镇人民政府扶贫办主任 C 203 关超 丰满区结核病防治所所长 B 204 恒绍 市爱新觉罗恒绍中医中药研究所所长 C 205 包学英 北华大学附属医院检验科副主任 B 206 张猛 北华大学附属医院检验科 B 207 赵奇 北华大学附属医院检验科 B 208 牟晓梅 北华大学附属医院检验科 B 209 王宏颖 北华大学附属医院检验科 B 210 周建民 吉林市昌邑区江湾路口腔医院院长 C 211 王仙锐 市肛肠医院科教科 科长 C 212 朱海峰 吉林市慧盟口腔门诊院长 C 213 崔宇锋 吉林昌邑崔宇峰口腔诊所 院长 C 214 马东 市肛肠医院普外科 主任 C 215 贾晓辉 市二医院肿瘤内二科 主任 C 216 唐亮 吉林市精残康复医院副院长 C 217 田静武 吉林美好医疗器材有限公司总经理 C 218 王洋 市福鼎馨食品有限公司 总经理 C 219 罗占云 龙潭区铁东医院院长 B 220 罗杨 龙潭区卫健局监督科 科长 B 221 席百卉 龙潭区卫健局副局长 B 222 王宇 龙潭区江北乡卫生院院长 B 223 刘辉明 市龙潭区铁东医院口腔科 主任 B 224 刘晗 龙潭区中医院副院长 B 225 孙晶 市康圣医院检验科 主任 B 226 于净 龙潭区中医院康复疗区 主任 B 227 赵国华 龙潭区人民医院 副院长 B 228 刘文革 市中心医院第一ICU/急诊室主任 B 229 姚兰兰 市中心医院手术室 护士长 B 230 邢继满 市中心医院心血管2组 主任 B 231 郭威 北华大学附属医院资产管理办公室负责人 C 232 邓艳平 北华大学附属医院 投诉管理办公室 干事 C 233 ， 臧真亮 吉化总医院二院放射科 B 234 高超 北华大学附属医院投诉管理办公室 干事 C 235 李季 北华大学附属医院神经一科主治医师 B 236 周小月 北华大学附属医院内分泌科 医师 B 237 任晓伟 农工党吉林市委会 专职副主委 C 238 刘明 吉林市丰满区中医院 针灸科主治医师 C 239 王鑫 吉林市昌邑区王鑫口腔诊所负责人 C 240 赵海臣 农工党吉林市委会 办公室主任 C 241 刘立国 吉林市达信科技有限公司 董事长 C 242 仲博 吉林省君诚信息技术有限公司 副总经理 C 243 李滢 农工党吉林市委会 秘书长 C 244 丁向辉 四平市中西医结合医院外科主治医师 B 245 齐亚丽 吉林省四平市中西医结合医院、医院感染管理科科长 B 246 田宏 四平市铁西区仁兴社区卫生服务中心全科医生 B 247 苏靖 吉林省公主岭市八屋镇卫生院中医师 B 248 邵世伟 四平市铁西区郭家店镇农业发展服务中心主任 B 249 樊立坤 四平市疾病预防控制中心免疫规划科科长 B 250 王学青 四平市疾病预防控制中心营养与食品科科员 B 251 周扬 四平市疾病预防控制中心 健康教育科 B 252 张龙 吉林省四平市中心人民医院 医生 B 253 袁冰 吉林省四平市中心人民医院 医生 B 254 杜向阳 吉林省四平市中心人民医院 医生 B 255 杜薇薇 吉林省四平市中心人民医院 眼科医生 B 256 王亚岩 四平市中心人民医院 儿科主任 B 257 刘道卓 四平市中心人民医院 医生 B 258 纪国义 四平市第一人民医院 医生 B 259 朱磊 四平市第一人民医院放疗科 技师 B 260 王升 四平市第一人民医院，泌尿外科 B 261 董媛媛 四平市第一人民医院皮肤科 B 262 张桂荣 吉林省四平市第一人民医院 肾内科护士长 B 263 宋长远 四平市烧伤整形医院办公室副主任 B 264 田淑萍 吉林省脑科医院手术室护士长 B 265 马春彪 吉林省神农健康产业集团有限公董事长 C 266 门馥郁 农工党四平市委会机关干部 C 267 包相坤 四平市血液病研究所主任 C 268 任玉华 四平市中西结合医院康复科主任 C 269 韩晶 农工党辽源市委办公室组人 C 270 陈新宇 辽源市中心医院重症医学科主任 B 271 方树源 辽源市骨伤研究所所长 C 272 顾镭 辽源市第二人民医院投诉科科长 B 273 李佳 辽源市东吉街社区卫生服务中心―副主任中医师 B 274 李建新 辽源职业技术学院医药分院保卫处副处长 C 275 刘新艳 辽源市文化市场综合行政执法支队副支队长（正科）兼任辽源市文化广播电视和旅游局旅游科负责人 C 276 李义 辽源市彭滨6段围棋学校校长 C 277 齐炜 吉林省辽源市东辽县第一人民医院呼吸科主任 B 278 石峰 东辽县安恕镇石驿卫生院副院长 B 279 汪哲 辽源市中心医院影像科 B 280 王琳琳 辽源市中医院心病科护士长 B 281 王振鹏 辽源市中心医院影像中心 CT MRI诊断医师 B 282 王政刚 辽源市胸科医院副院长 B 283 王志国 辽源市小蜜蜂家政服务有限公司总经理 C 284 徐莹 辽源市中心医院骨科护士长 B 285 张云鹏 辽源市第二人民医院外科 B 286 赵楠楠 辽源市中心医院骨二科护士长 B 287 周丽梅 辽源市中心医院血液净化中心护士长 B 288 邹俊 辽源市市场监管局西安分局副局长（一级主任科员） C 289 祖靖博 辽源市天河纺织有限公司总经理 C 290 杨国华 辽源市市场监督管理局食品化妆品稽查局 C 291 闫连海 辽源市卫生健康综合行政执法支队副科长 C 292 崔艳玲 通化市疾病预防控制中心 地方病科科长 B 293 何柳 通化市疾病预防控制中心慢病科科长 B 294 郭慧敏 通化市疾病预防控制中心职业卫生科副科长 B 295 刘继生 通化市疾病预防控制中心 B 296 马正军 通化市中心医院耳鼻喉科 副主任医师 B 297 杨政权 通化市中心医院耳鼻喉科 主治医师 B 298 王晓丽 通化市中心医院神经外二科 B 299 王斌 通化市中心医院 住院医师 B 300 柳雨宏 通化市中心医院耳鼻喉科 护士 B 301 白玫 通化市中心医院重症医学科 护士长 B 302 陈亮 通化市煜策康养中心 主任 C 303 陕丽萍 通化市东昌区新站街道社区卫生服务中心副主任 B 304 张涤非 通化市第三人民医院 副院长 B 305 周启佳 通化市东昌区卫生健康局社区办 科长 C 306 张熙禹 通化市东昌区新站街道社区卫生服务中心 职员 B 307 肖金新 通化市东昌区人民医院内科副主任 B 308 唐嘉翼 通化市生态环境局 四级主任科员 C 309 李峰 通化市自然信息中心 主任 C 310 李文军 通化市公共资源交易中心 副科长 C 311 王炳强 农工党通化市委会 秘书长 C 312 李金花 通化市卫生局卫生监督所 B 313 王东颜 通化市卫生局卫生监督所 财务科长 B 314 崔贵卿 通化市卫生局卫生监督所 学校卫生科长 B 315 李颖 通化市卫生局卫生监督所 B 316 孙欢龙 梅河口市疾控中心 B 317 张晓玉 通化市第二人民医院 副主任护师 B 318 张龙 通化市第二人民医院放射科 主管医师 B 319 李红军 通化市第二人民医院循环内科 教授 B 320 易俊丽 通化市第二人民医院 主管护师 B 321 魏丽莉 通化市第二人民医院手术室 护士长 B 322 弓文荣 通化市第二人民医院普外科 护士长 B 323 张俸荣 通化市鲲腾健康科技有限公司 总经理 C 324 王鹏 通化百事帮公司总经理 C 325 李铮 通化市二道江区人民医院 体检中心主任 B 326 张春梅 通化市二道江区人民医院 供应室护士长 B 327 王彦君 通化市二道江区人民医院 B 328 付广燕 通化市卫生学校 B 329 马廷巍 通化市卫生学校 教师 B 330 刘岩 通化市卫生学校 教师 B 331 吕晶 通化市卫生学校 教师 B 332 金春玉 通化市卫生学校 校医 B 333 朱珠 通化市卫生学校校医室主任 B 334 郭俊杰 通化市城投房屋征收补偿有限公司副经理 C 335 钱立帅 通化及时雨商贸有限公司 执行董事 C 336 张邵帅 通化市卫健委 C 337 董梅 通化县文化馆 C 338 杜丽伟 通化县人民医院 内一科主任医师 B 339 谭洪 通化县人民医院 检验科副主任 B 340 刘光明 通化市中医院急诊科医生 B 341 张立坤 通化市中医院 医生 B 342 隋云庆 集安市中医医院护理主管副院长 护理部主任 B 343 刘文春 集安市医院 副院长 B 344 柏庆江 集安市医院门诊部主任 B 345 张欣颖 集安市疾病预防控制中心 环境卫生科科长 B 346 赵诚 集安市卫生监督所 所长助理 B 347 杨婷婷 集安市疾病预防控制中心 疾控科科长 B 348 宋晖 集安市中医医院心内科护士长、副主任护师 B 349 徐智华 集安市中医医院 B 350 金军一 集安市市场监督管理局食品化妆品监督所 所长 B 351 王学胜 通化师范学院文学院副院长 C 352 关宝民 白城中心医院 B 353 周焱 白城中心医院 B 354 周美杉 中共洮北区委党校 科研部主任 C 355 付飞 白城市吉剧团歌舞团有限责任公司 总经理 C 356 陈秀红 白城市吉剧团歌舞团有限责任公司 C 357 葛斌 白城市洮北区市容环境管理服务中心车辆管理科科长 C 358 马玉芝 白城市妇幼保健计划生育服务中心，妇幼科主任 B 359 赵洪波 白城市妇幼保健计划生育服务中心，检验中心主任 B 360 赵玉佳 白城市妇幼保健计划生育服务中心 B 361 庄天婵 白城市医院 放疗中心 医生 B 362 李丽 白城市文化小学教师 C 363 常娜 白城市长庆小学教师 C 364 陈明霞 白城市洮北区道东小学 校办主任 C 365 李丽 吉林省白城市洮北区发展和改革局 C 366 季海军 白城市靖安小学 数学科组长 C 367 刘红娜 白城市洮北区文化小学 教师 C 368 王光宇 白城市靖安小学少先队辅导员 C 369 王雪峰 白城市 洮北区朝阳小学 教师 C 370 邢丽丽 白城市靖安小学教师 C 371 杨旭 白城市靖安小学教师 C 372 邹吉菲 白城市文化小学 教师 C 373 姜凤玉 镇赉煤县炭管理中心科员，镇赉县工信局经济系统副工委副主任、经济运行投资科科长 C 374 于红艳 白城市洮北区第二幼儿园 C 375 鲍桂叶 白城市生态环境局镇赉县分局 C 376 张铁男 白城市政务服务和数字化建设管理局 科员 C 377 刘春梅 白城市妇幼保健计划生育服务中心 医师 B 378 李晓波 白城市洮北区林海镇卫生院防保站站长 B 379 刘海东 洮北区平安镇卫生院防保站长 B 380 孙旭 白城市洮北区整骨医院 医生 B 381 付金玲 白城市妇幼保健计划生育服务中心 信息科长 B 382 陈健 白城市红十字中心血站 B 383 杨秀 白城中心医院临床护士 B 384 王治军 白城市洮北区平安镇中心卫生院 主治医师 B 385 马艳波 白城中心医院 B 386 韩晓华 白城市吉剧团歌舞团有限责任公司 C 387 杨艳军 白城市第十中学 教师 C 388 赵玉卓 白城市三中学教师 C 389 孙光宇 白城市商务局综合科 科长 C 390 张丹丽 白城市医院工会干事 B 391 王亚杰 白城中心医院 副主任 B 392 苏立莹 白城中心医院 B 393 华晓娇 国家税务总局白城市税务局 科员 C 394 刘艳 白城市金属公司会计（退休） C 395 魏强 白城市机关事务管理局工会主席 C 396 胡玉梅 白城市医院ICU护士长 B 397 邓玲 白城市君邦建材有限公司 董事长 C 398 郭旭 白城市第二中学 教师 C 399 胡春艳 白城市第十中学 教师 C 400 李宏贺 白城市医院 检验科检验师 B 401 梁宇鹏 吉林电力股份有限公司白城发电公司 物资计划 C 402 孙桂芝 白城市第三中学 教师 C 403 孙海波 吉林省地方病第一防治研究所副主任医师 C 404 狄光海 白城市洮北区交通输局乡 道科科长 C 405 王晓霞 白城市第三中学 教师 C 406 邓志新 白城爱尔眼科医院经营院长 C 407 王亚军 白城市医院宣传科科长 B 408 吴海燕 吉林广播电视大学白城电大分校教师 C 409 于泓 白城市医院 信访科主任 B 410 王亚苏 白城广播电视台栏目编导 C 411 裴志华 瑞光街道瑞庆社区 C 412 赵亚凤 吉林省镇赉县政协 C 413 刘旭明 白城市第十中学教师 C 414 于洪泽 白城市第十三中学教师 C 415 贾春雨 吉林省优客汇电子商务运营有限公司总经理 C 416 崔高伟 白城技师学院教师 C 417 王希程 白城市市场监督管理局 C 418 孙丽男 农工党白城市委会机关干部 C 419 李丽 白城市洮北区发改委干部 C 420 张宝峰 前郭县医院院办主任 B 421 郑国艳 前郭县医院药剂科副主任 B 422 张建军 前郭县医院基建办主任 B 423 付艳华 前郭县医院体检科主任 B 424 刘春艳 前郭县医院院长助理 B 425 鲁光雷 前郭县医院科员 B 426 戚柏东 前郭县医院采购办主任 B 427 王力夫 吉林省前郭蒙古族县医院护士长 B 428 王维武 前郭县医院输血科医生 B 429 王永军 前郭县医院副院长 B 430 王政 前郭县医院心内呼吸二科主任 B 431 温艳辉 前郭县医院老年病科主任 B 432 仝思远 前郭尔罗斯蒙古族自治县人民政府办公室科员 B 433 齐兵 前郭县医院科员 B 434 韩士华 前郭县蒙医医院院长 B 435 吕艳伟 前郭县医院护理部主任 B 436 王雪梅 前郭县医院心功能科主任 B 437 韩孝 前郭县医院医务科科员 B 438 曲泳澎 前郭县医院采购办科员 B 439 张广庆 前郭县医院器械科长 B 440 陈勇 松原油田医院主任医师 B 441 王雁德 松原油田医院主任医师 B 442 王国昌 松原油田医院副主任医师 B 443 肖丹 松原油田医院主管护师 B 444 董天宇 松原吉林油田医院副主任医师 B 445 国同歌 松原油田医院 主任医师 B 446 蔡丽威 松原市中医院内二科主任 B 447 侯霞 松原市疾控中心精神卫生防控科科长 B 448 宫伟国 前郭县中医院内科主任 B 449 孟莹 前郭县中医院外科护士 B 450 李志峰 松原市中西医结合医院工会主席 B 451 刘少华 吉林省松原市中心医院病理科主任 B 452 蒋晶 松原市中心医院（松原市儿童医院CT科副主任 B 453 尹志恒 松原市中心医院医务科医疗干事 B 454 秦杰 吉林省松原市中心医院病案扫描室副主任 B 455 尹占东 松原占东皮肤科诊所所长 C 456 车亦雪 松原市政协副主席、农工党松原市委主委 C 457 王静 松原市宁江区职业技能鉴定所所长 C 458 罗广娟 松原市宁江区团结街道办事处副主任 C 459 周晓煜 宁江区卫生健康局副局长 C 460 胡婉春 松原市宁江区地方志办公室科员 C 461 薛辛 中共松原市宁江区委宣传部科员 C 462 路平 松原市宁江区财政投资评审中心科员 C 463 王桂华 前郭县文化馆导演 C 464 李程程 松原市宁江区农业综合执法职员 C 465 刘长乐 前郭县文物保护管理所科员 C 466 巴特尔 前郭县城市管理行政执法局副局长 C 467 王洪哲 前郭尔罗斯蒙古族自治县人民检察院主任检察官 C 468 李蔚 前郭尔罗斯蒙古族自治县自然资源局财务科科员 C 469 曲歌 前郭尔罗斯蒙古族自治县自然资源局纪检监察室科员 C 470 王俊伟 前郭县水利局河道堤防管理站副站长 C 471 包晓菊 前郭县妇女联合会办公室主任 C 472 康明春 前郭县法院政治部副主任 C 473 唐丹丹 松原市社会医疗保险管理局科室负责人 C 474 王雷 前郭县精神病医院办公室主任 C 475 沈长顺 吉林省致远彩虹基地负责人 C 476 籍哲 农工党松原市委二级主任科员 C 477 邢丽婷 松原哈达山生态农业旅游示范区科员 C 478 黄永刚 梦想支点教育集团董事长 C 479 周会 松原市文学艺术界联合会编辑部副主任科员 C 480 李想 前郭县执法局规划监察大队中队长 C 481 石立国 松原市扶余市康联消防器材有限公司 C 482 刘相海 吉林省人民医院呼吸科副主任医师 A 483 鲍慧铮 吉林省肿瘤医院主任医师 B 484 盖超 吉林省肿瘤医院护师 B 485 鲁晓军 长白山保护开发区中心医院眼耳鼻咽喉科副主任医师 B 486 王晶 吉林省疾病预防控制中心门诊部主任 B 487 李秋茼 吉林省疾病预防控制中心科员 B 488 林琳 吉林省疾病预防控制中心 B 489 王姝雅 吉林省疾病预防控制中心科员 B 490 尹菲 吉林省疾病预防控制中心副主任护师 B 491 张弘 吉林省疾病预防控制中心副主任技师 B 492 孙鹏 吉林省结核病医院（吉林的传染病医院） 副院长 B 493 彭喜林 吉林省结核病医院（吉林的传染病医院）科主任 C 494 高欣悦 吉林省结核病医院（吉林的传染病医院）科主任 C 495 邢玉会 吉林省结核病医院（吉林的传染病医院）科主任 C 496 郑丽华 吉林省结核病医院（吉林的传染病医院）科主任 C 497 孔令云 吉林省结核病医院（吉林的传染病医院）护士长 C 498 陈喜海 吉林省结核病医院（吉林的传染病医院）医 生 C 499 吴进超 吉林省结核病医院（吉林的传染病医院）医 生 C 500 倪沙 吉林省结核病医院（吉林的传染病医院）医 生 C 501 徐微 吉林省结核病医院（吉林的传染病医院）医 生 C 502 张晶 吉林省结核病医院（吉林的传染病医院）科 员 C 503 韦黎莎 吉林祥云启程科技服务有限公司副总经理 C 504 栾嘉 中央电视台数字频道实论栏目组制片人 编导 C 505 崔巍 吉林省茂德经贸有限公司 总经理 C 506 杜峰 再鼎医药公司 董事副总裁 C 507 董向民 吉林省晟澜建筑有限公司 董事长 C 508 于航 吉林省泽益经贸有限公司 C 509 关凤媛 吉林省尚医堂中医集团-董事长 C 510 张海涛 吉林省锡伯族医药研究所 C 511 周向明 吉林省药品监督管理局 医疗器械注册管理处 C 512 贾婷婷 农工党吉林省委会 参政议政部四级主任科员 C 513 李博 吉林省职业病防治院 副主任医师 C 514 赵海生 吉林省职业病防治院 主任 C 515 崔巍 吉林省茂德经贸有限公司总经理 C 516 王莹莹 吉林省民营企业和中小企业协会 常务副会长 C 517 周丹 农工党吉林省委会宣传部部长 C 518 安轩逸 农工党吉林省委会宣传部干部'
# print(re.findall(pattern_,text_))
#extract_info_()
text='2018年5月18日-5月20日，由山东大学齐鲁医院、山东大学第二医院和山东大学齐鲁儿童医院共同举办的“2018齐鲁麻醉高峰论坛”在济南圆满召开。该论坛旨在促进麻醉学领域的学术交流，搭建麻醉教学、科研与临床交流的平台。会议邀请了国际和国内麻醉界顶级的专家，就麻醉和围术期医学的热点问题展开深入的探讨，扩大研究视野，加深合作。山东大学齐鲁医院院长李新钢，山东大学第二医院党委书记赵小刚，山东大学齐鲁儿童医院党委书记、理事长盖中涛出席大会开幕式并致辞。开幕式由山东大学齐鲁儿童医院麻醉科主任胡卫东，山东大学第二医院麻醉科主任赵鑫主持。盖中涛书记首先对参加会议的国际和国内麻醉专家表示欢迎，对他们多年来对儿童医院麻醉科的信任与帮助表示感谢，并介绍了医院的概况和近几年所取得的成绩，在肯定医院麻醉科这些年对医院发展所做的努力与付出的同时，也对麻醉科今后的发展提出了更高的要求与期望，最后预祝会议圆满成功。赵小刚书记和李新钢院长对大会的顺利召开表示了祝贺。大会执行主席山东大学齐鲁医院麻醉科于金贵主任回顾了麻醉学科在“百年齐鲁医学”发展中的历程，并展望了麻醉学科在围术期医学发展趋势下的美好前景。中国医师协会麻醉学医师分会主任委员米卫东教授简述了麻醉学在未来国家医学发展体系中的重要性，并传达了国家卫健委即将重点大力发展麻醉学的重要指示，麻醉学科又一次迎来快速发展的春天。图片来源：齐鲁儿童医院作为主办方之一，我院麻醉科针对科室的特点与学员的要求，采用了临床实际观摩与会场理论授课相结合的方法，为来自全国各地的50多名对儿童麻醉感兴趣的学员提供了学术交流的盛宴。学员们5月18日对我院麻醉科手术室，无痛腔镜中心和门诊镇静的临床工作进行了观摩，在对感兴趣的话题与问题深入交流的同时，也赞誉了我院麻醉科在儿童麻醉方面的临床工作。5月19日-20日会议期间，胡卫东主任，赵献亮主任，张彬主任和杨振东医师针对目前儿童麻醉所关注的热点和难点，以及临床麻醉管理的要点进行了理论授课。会后举办了以儿童气道管理为主题的实际操作的Workshop培训班，现场模拟授课，解惑答疑。共有来自全国各地的900多名麻醉界的同道参加了此次会议。作为首届“齐鲁麻醉高峰论坛”，授课内容前沿与重点兼具，会议学术气氛浓厚，成功地开创了强院联合办会的模式，展示了齐鲁麻醉的深厚底蕴。搜索(编辑:陈医生)'
#text='丁明(工人)，1982年1月生，江苏南通人，现任中海油惠州石化有限公司炼油三部工艺主管。<bbr>卫三芳(女，民建)，1973年8月生，山西晋城人，现任东莞银行股份有限公司总行财会部副总经理。<bbr>马化腾(无党派)，1971年10月生，广东汕头人，现任腾讯计算机系统有限公司董事会主席、首席执行官。'
#text='国家卫健委医政医管局医疗资源处副处长王斐、陕西省卫健委医政医管局<bbr>滕云致辞<bbr>副处长刘娜、广东省人民医院院长余学清、广东省人民医院纪检书记严晋、中国宋庆龄基金会副处长赵宾、阿斯利康中国副总裁黄彬、子长县县委常委、政府副县长滕云、子长县卫健局局长谢延军等领导出席了大会，出席启动仪式的还有来自广东省人民医院的专家团队和县医院的全体医护人员。会议由子长县人民医院院长吴伟主持'
  
#text='兰考县第一医院业务院长，主任医师谢红磊 开封市鼓楼区州桥街道党工委书记刘克银 通许县厉庄乡塔湾村党支部书记赵丽萍(女)开封市龙亭区疾病预防控制中心主任洛阳市张 宾 新安县第二人民医院副院长，副主任中医师王 琴(女)洛阳市中医院骨二科护士长张国强 洛阳市中心医院内科党总支第三党支部书记，感染科主任，主任医师万宇凯'
#
text='近日，由中国生命关怀协会与丁香园、西安交通大学、家庭生活报联合举办的「第二届中国人文品牌医疗机构、团队、个人奖项推选」活动圆满闭幕，二百多家医疗机构和个人获得嘉奖。<bbr>此次第二届「人文品牌医院、人文创新医院、人文品牌团队、人文创新团队、杰出人物、风尚人物、人文风尚案例、人文创新案例」推选活动于 2019 年 12 月举行，后因新型冠状病毒肺炎疫情顺延至 2020 年 3 月，并增设「抗疫爱心勇者」项目。<bbr>活动开展以后，得到全国各地医疗机构和医务工作者的积极响应，共计 1200 多家医疗卫生机构及个人自愿申报。经过中国生命关怀协会医院人文建设专业委员会和丁香园组织三轮评审后，<bbr>树兰(杭州)医院李兰娟院士、湖南省人民医院黄利华、柳州市妇幼保健院林忠<bbr>等十人获得年度「人文品牌杰出人物」称号。<bbr>复旦大学附属华山医院、武汉大学中南医院、香港大学深圳医院<bbr>等 120 家医院获得年度「人文品牌医院」和「人文创新医院」称号。<bbr>北京小汤山医院志愿服务队、华中科技大学同济医学院附属同济医院治心团队、中国人民解放军陆军特色医学中心人文护理学组<bbr>等 90 家学科团队获得「年度人文品牌团队」和年度「人文创新团队」称号。<bbr>常州市第一人民医院何小茜、宜宾市第二人民医院韩平<bbr>等 52 人获得年度「人文品牌风尚人物」称号。新型冠状病毒肺炎疫情期间，参与「岂曰无衣 与子同袍」活动的海内外志愿者代表王灵君、余高妍等 22 人获得「抗疫爱心勇者」称号。<bbr>西安交通大学第一附属医院「与死神掰手腕，救治全省最危重新冠肺炎患者」，镇江市第一人民医院「十五载康复爱心工程擦亮医院人文底色」上海市第一妇婴保健院「你敢说，我们就敢改， 直说 PDCA 精细化管理体系」<bbr>等 90 个案例获得年度「人文品牌案例」和年度「人文创新案例」称号。<bbr>获奖名单如下:<bbr>一、人文品牌医院<bbr>北京清华长庚医院<bbr>常州市第一人民医院<bbr>郴州市第一人民医院<bbr>成都市第五人民医院<bbr>大理白族自治州人民医院<bbr>东莞市松山湖中心医院<bbr>东营市人民医院<bbr>阜新市中心医院<bbr>复旦大学附属华山医院<bbr>富平县妇女儿童医院<bbr>广州市第一人民医院<bbr>国药东风总医院<bbr>湖南省人民医院<bbr>济宁医学院附属医院<bbr>兰州市第二人民医院<bbr>柳州市妇幼保健院<bbr>南京同仁医院<bbr>青岛大学附属医院<bbr>山东省立医院<bbr>山南市人民医院<bbr>上海交通大学医学院瑞金医院<bbr>上海市第十人民医院<bbr>上海市儿童医院<bbr>上海市同济医院<bbr>上海中医药大学附属岳阳中西医结合医院<bbr>首都医科大学附属北京儿童医院<bbr>树兰(杭州)医院<bbr>苏州市吴中人民医院<bbr>武汉大学中南医院<bbr>武汉儿童医院<bbr>西安医学院第一附属医院<bbr>西藏自治区人民政府驻成都办事处医院<bbr>咸阳市第一人民医院<bbr>香港大学深圳医院<bbr>襄阳市中西医结合医院<bbr>新泰市中医医院<bbr>邢台市第五医院<bbr>徐州医科大学附属医院<bbr>烟台毓璜顶医院<bbr>延安大学附属医院<bbr>宜宾市第二人民医院<bbr>宜宾市第四人民医院<bbr>益阳市中心医院<bbr>岳池县人民医院<bbr>浙江大学医学院附属第四医院<bbr>郑州人民医院<bbr>中国福利会国际和平妇幼保健院<bbr>中国科学技术大学附属第一医院<bbr>中国人民解放军陆军特色医学中心<bbr>自贡市第一人民医院<bbr>二、人文创新医院<bbr>安徽省第二人民医院<bbr>安徽理工大学第一附属医院淮南市第一人民医院<bbr>蚌埠医学院第二附属医院<bbr>宝鸡高新人民医院<bbr>北海市人民医院<bbr>北京陆道培医院<bbr>北京小汤山医院<bbr>北京中医药大学枣庄医院<bbr>沧州市人民医院<bbr>常德市第四人民医院<bbr>成都市第三人民医院<bbr>成都医学院第一附属医院<bbr>成武县人民医院<bbr>达川区人民医院<bbr>东莞市妇幼保健院<bbr>敦化市医院<bbr>丰城市妇幼保健院<bbr>佛山市中医院<bbr>抚顺市第四医院<bbr>阜外华中心血管病医院<bbr>复旦大学附属中山医院<bbr>复旦大学附属肿瘤医院<bbr>广西中医药大学附属瑞康医院<bbr>桂平市人民医院<bbr>汉中市中心医院<bbr>河北燕达医院<bbr>黑龙江省农垦红兴隆管理局中心医院<bbr>湖北江汉油田总医院<bbr>湖北省第三人民医院<bbr>湖南省财贸医院<bbr>淮北市妇幼保健院<bbr>黄山市人民医院<bbr>济南市皮肤病防治院<bbr>济南市人民医院<bbr>济阳区人民医院<bbr>聊城市东昌府人民医院<bbr>临洮县中医院<bbr>浏阳市中医医院<bbr>临沂市人民医院<bbr>绵阳四〇四医院<bbr>南昌大学第二附属医院<bbr>南昌市洪都中医院<bbr>南充市顺庆区人民医院<bbr>南京市口腔医院<bbr>南京医科大学附属逸夫医院<bbr>南宁市妇幼保健院<bbr>盘锦辽油宝石花医院<bbr>彭州市妇幼保健院<bbr>普洱市思茅区人民医院<bbr>青岛市市立医院<bbr>山西省儿童医院<bbr>上海计生所医院<bbr>上海市第八人民医院<bbr>上海市口腔病防治院<bbr>上海市普陀区妇婴保健院<bbr>上海中医药大学附属曙光医院<bbr>深圳平乐骨伤科医院<bbr>胜利油田中心医院<bbr>首都儿科研究所<bbr>首钢水钢总医院<bbr>四川省科学城医院<bbr>苏州市广济医院<bbr>遂宁市中医医院<bbr>天水市妇幼保健院<bbr>吐鲁番市第二人民医院<bbr>渭南市第二医院<bbr>温州市中心医院<bbr>武汉刘三屋中医骨伤医院<bbr>中国水电十三局医院<bbr>中山大学附属第七医院<bbr>周口永善医院<bbr>三、人文品牌团队<bbr>安徽医科大学第二附属医院 援鄂医疗队<bbr>北京小汤山医院 志愿服务队<bbr>北京大学深圳医院 宣传团队<bbr>北京清华长庚医院 耳鼻咽喉头颈外科<bbr>沧州市人民医院 护理部<bbr>常州市第三人民医院 感染科<bbr>常州市第一人民医院 血管外科<bbr>成都医学院第一附属医院 宣传部<bbr>重庆大学附属肿瘤医院 胖熊人文科普团队<bbr>迪庆藏族自治州人民医院 眼科<bbr>复旦大学附属中山医院 宣传科<bbr>合肥市第二人民医院 春香爱心团队<bbr>河北医科大学第二医院 产科<bbr>河南省直第三人民医院 宣传团队<bbr>华中科技大学同济医学院附属同济医院 治心团队<bbr>惠州市中心人民医院 重症医学团队<bbr>济宁医学院附属医院 医院宣传处<bbr>家庭与生活报 新媒体团队<bbr>聊城市东昌府人民医院 消化内科<bbr>柳州市妇幼保健院 宣传团队<bbr>泸州市人民医院 宣传科<bbr>南昌大学第三附属医院 宣传科<bbr>南方医科大学南方医院 护理部<bbr>南京同仁医院 团委<bbr>南京医科大学第二附属医院 宣传办<bbr>宁波市第一医院 社工部<bbr>宁德市闽东医院 宣传团队<bbr>启东市人民医院 工会<bbr>青岛大学附属医院 护理团队<bbr>庆阳市第二人民医院 宣传科<bbr>曲靖市第一人民医院 急诊科<bbr>上海健康医学院附属嘉定区中心医院 志愿者团队<bbr>上海市第一妇婴保健院 生殖免疫科<bbr>上海市金山卫镇社区卫生服务中心 安宁疗护团队<bbr>上海市杨浦区中心医院 医学人文服务团队<bbr>深圳市儿童医院 社工部<bbr>首都儿科研究所 麻醉科<bbr>树兰(杭州)医院 援鄂李兰娟院士医疗队<bbr>四川大学华西医院 芸公益团队<bbr>四川大学华西医院金堂医院 宣传科<bbr>四川省人民医院 健康管理中心<bbr>铜陵市立医院 绿马甲健康服务团队<bbr>温州市人民医院 护理部<bbr>武汉大学中南医院 宣传团队<bbr>武汉市第四医院 肾病内科团队<bbr>徐州医科大学附属医院 急诊科<bbr>兴化市妇幼保健院 孕妇学校<bbr>余姚市人民医院 马大姐团队<bbr>长治医学院附属和济医院 宣传品牌团队<bbr>中国人民解放军陆军特色医学中心 人文护理学组<bbr>四、人文创新团队<bbr>安徽省第二人民医院 药学部<bbr>安徽理工大学第一附属医院淮南市第一人民医院 宣传科<bbr>白银市第一人民医院 同馨医养院<bbr>蚌埠医学院第二附属医院 宣传团队<bbr>宝鸡高新人民医院 神经外科<bbr>北京和睦家医院 市场营销部团队<bbr>成都市第五人民医院 宣传统战部<bbr>成都市急救指挥中心 志愿服务队<bbr>东莞市妇幼保健院 志愿服务队<bbr>重庆市开州区人民医院 宣传团队<bbr>复旦大学附属华山医院 文化传播创作团队<bbr>甘肃宝石花医院 文化宣传部<bbr>甘州区妇幼保健院 妇科<bbr>高密市人民医院 客服部<bbr>固始县人民医院 感染性疾病科<bbr>广西医科大学第二附属医院 疼痛科<bbr>广西中医药大学附属瑞康医院 宣传部<bbr>广州市荔湾区骨伤科医院 西关正骨团队<bbr>广州医科大学附属第三医院 妇研所<bbr>广州医科大学附属顺德医院 健康教育讲师团<bbr>贵阳市妇幼保健院 急诊—PICU 团队<bbr>桂林市灵川县中医医院 老年病康复科<bbr>桂林医学院第二附属医院 手术室<bbr>国药东风总医院 重症医学团队<bbr>河北大学附属医院 泌尿外科<bbr>河南省肿瘤医院 护理团队<bbr>湖南省人民医院 介入血管外科<bbr>暨南大学附属第一医院 宣传科<bbr>简阳市人民医院 宣传科<bbr>江西省儿童医院 宣传科<bbr>江油市第二人民医院 志愿服务团队<bbr>醴陵市妇幼保健计划生育服务中心 产科<bbr>连云港市妇幼保健院 围产医学部<bbr>绵竹市人民医院 宣传部<bbr>南部战区总医院 心胸外科<bbr>南昌大学第二附属医院 新媒体团队<bbr>南方医科大学附属顺德医院 生命叙事健康分享团队<bbr>南京医科大学附属脑科医院 心境障碍科<bbr>南京医科大学附属逸夫医院 文化建设与发展部<bbr>南宁市第七人民医院 朱琏针灸团队<bbr>宁国市人民医院人文建设团队<bbr>平昌县人民医院 宣传科<bbr>普定县人民医院 社会服务部<bbr>厦门弘爱医院 宣传团队<bbr>山东大学第二医院 党委宣传部<bbr>上海交通大学医学院附属第九人民医院 医务社工团队<bbr>上海市奉贤区中心医院 宣传文明处<bbr>上海市普陀区中心医院 志愿者服务基地<bbr>上海市奉贤区中医医院 中医保健讲师团<bbr>上海市公共卫生临床中心 护理部<bbr>上海市普陀区人民医院 护理部<bbr>上海市长宁区新泾镇社区卫生服务中心「治未病」党员志愿者工作室<bbr>首都医科大学宣武医院 神经内科<bbr>苏州大学附属第一医院 宣传团队<bbr>渭南市中心医院 宣传科<bbr>温州市中医院 门诊部<bbr>温州医科大学附属第二医院 嗨医生工作室<bbr>吴川市妇幼保健院 宣传教育股<bbr>武汉汉阳艾格眼科医院 手术室<bbr>西安交通大学第一附属医院 护理部<bbr>西安市中心医院 眼科<bbr>西南医科大学附属中医医院 新生儿科<bbr>香港大学深圳医院 护理部<bbr>湘潭市妇幼保健院 功能科<bbr>新疆自治区人民医院皮山医院 帮扶团队<bbr>应城市人民医院 抗疫团队<bbr>镇江市第一人民医院 天使志愿服务队<bbr>郑州市中心医院 微信团队<bbr>郑州中医骨伤病医院 骨关节二科<bbr>中国科学技术大学附属第一医院 IBD 专业团队<bbr>五、杰出人物<bbr>常州市第三人民医院 徐天敏<bbr>成都市第五人民医院 雷建国<bbr>广州医科大学附属第三医院 赖永洪<bbr>湖南省人民医院 黄利华<bbr>柳州市妇幼保健院 林忠<bbr>山西长治云峰医院 徐云峰<bbr>树兰(杭州)医院 李兰娟<bbr>武汉大学中南医院 高翔<bbr>西南医科大学附属中医医院 孙同郊<bbr>郑州人民医院 郝义彬<bbr>六、风尚人物<bbr>宝石花医疗集团 张博卓<bbr>常州市第一人民医院 何小茜<bbr>常德市第四人民医院 莫艳妮<bbr>郴州市第一人民医院 首建国<bbr>敦化市医院 李传才<bbr>阜新市中心医院 杨柳<bbr>复旦大学附属华山医院 林怡<bbr>复旦大学附属中山医院 杨新梅<bbr>高台县妇幼保健院 向兴余<bbr>广东医科大学顺德妇女儿童医院 陈启康<bbr>广州医科大学附属顺德医院 王治伟<bbr>国药东风总医院 李斌<bbr>海阳市人民医院 范江华<bbr>湖南省人民医院 汪银兰<bbr>锦州市妇婴医院 徐艳<bbr>景洪市第一人民医院 段世泽<bbr>兰州市第二人民医院 于博<bbr>醴陵市中医院 肖宏韬<bbr>临邑县人民医院 张武臣<bbr>柳州市妇幼保健院 杨夏巍<bbr>弥牟镇公立卫生院 苏志<bbr>南方医科大学南方医院 宋慧娟<bbr>南京鼓楼医院集团仪征医院 范元欣<bbr>南京市职业病防治院 王桂珠<bbr>南京医科大学附属苏州科技城医院 陈峰<bbr>南宁市妇幼保健院 朱茂灵<bbr>青岛西海岸新区中心医院 丁梅<bbr>庆阳市第二人民医院 王振运<bbr>山西长治云峰医院 冯新忠<bbr>上海市浦东新区周浦医院 顾敏<bbr>上海市普陀区妇婴保健院 徐岚<bbr>上海市中医医院 罗云<bbr>首都医科大学宣武医院 凌锋<bbr>树兰(杭州)医院 邹芸<bbr>四川大学华西医院金堂医院 李琳<bbr>四川省人民医院 周晨燕<bbr>苏州市吴中人民医院 王平<bbr>吐鲁番市第二人民医院 查向东<bbr>潍坊市益都中心医院 王正玲<bbr>武汉大学中南医院 李家福<bbr>西安交通大学第一附属医院 刘昌<bbr>西安医学院第一附属医院 任天顺<bbr>香港大学深圳医院 李咏梅<bbr>新泰市中医医院 闫家平<bbr>宿迁口腔医院 张春利<bbr>阳光融和医院 周玉东<bbr>宜宾市第二人民医院 韩平<bbr>中国科学技术大学附属第一医院 刘连新<bbr>中山大学附属第六医院 陈双<bbr>宝鸡高新人民医院 孙彬<bbr>子长市人民医院 吴伟<bbr>中山市小榄人民医院 何淑明<bbr>七、抗疫爱心勇者<bbr>安徽医科大学第二附属医院 叶珺<bbr>安徽省第二人民医院 夏鹏程<bbr>成都市温江区人民医院 凌昆<bbr>东阳市横店医院 李正良<bbr>敦化市中医院 王炳强<bbr>固始县人民医院 石明仁<bbr>环县人民医院 拓学博<bbr>济南市章丘区人民医院 张帅<bbr>昆山市老年医院 谢宗渊<bbr>临沂市人民医院 秦大伟<bbr>「岂曰无衣 与子同袍」活动志愿者代表 陈飞宇<bbr>「岂曰无衣 与子同袍」活动志愿者代表 邱燕<bbr>「岂曰无衣 与子同袍」活动志愿者代表 王灵君<bbr>「岂曰无衣 与子同袍」活动志愿者代表 王诗瑶<bbr>「岂曰无衣 与子同袍」活动志愿者代表 应悦<bbr>「岂曰无衣 与子同袍」活动捐赠者代表 董德娟<bbr>「岂曰无衣 与子同袍」活动捐赠者代表 蒋善清<bbr>四川航空公司 李曼<bbr>四川航空公司 刘洋<bbr>武汉市肺科医院 杜荣辉<bbr>虾米妈咪 余高妍<bbr>仙女联盟志愿者代表 林璇<bbr>雁南飞药材群代表 贾艳艳<bbr>援鄂医疗队志愿者代表 王晶<bbr>八、人文风尚案例<bbr>北京清华长庚医院: 创新医务志愿服务 构建医学人文关怀<bbr>常州市第一人民医院:「常青藤」健康共筑行动品牌<bbr>成都大学附属医院:「爱心照护岗」的实践<bbr>成都市新都区人民医院: 香因堂，社区与医院的摆渡车<bbr>重庆大学附属肿瘤医院: 万人肿瘤科普<bbr>大理白族自治州人民医院: 人人学急救 急救为人人<bbr>东莞市妇幼保健院:「梦想医生」为患儿开出欢笑「处方」<bbr>佛山市中医院: 医疗保健学院护航生命健康<bbr>广州医科大学附属第三医院: 柔济基金救助贫困重症母婴<bbr>国药东风总医院: 宝贝别怕，我们守护你<bbr>广西中医药大学附属瑞康医院: 支援前线抗疫，做好后方关心关爱<bbr>湖南省人民医院: 人文视觉下的胸痛中心建设<bbr>华北石油管理局总医院: 通过传统文化推进人文管理构建<bbr>家庭与生活报社: 红丝带·12320 防艾青春行<bbr>柳州市妇幼保健院: 以党团文化艺术建设塑造医院人文品牌<bbr>南方医科大学中西医结合医院:「名医广东行」公益活动四年送医送技术到基层<bbr>南京医科大学附属苏州科技城医院: 让孩子浸润在医学人文的关怀中<bbr>宁波市第一医院: 欢笑进病房<bbr>厦门弘爱医院: 弘我所爱，护我健康<bbr>山东大学第二医院: 公益接力 让爱带来光明<bbr>山西省社会福利精神康宁医院: 精神科护理安全预警工作中的人文实践<bbr>上海健康医学院附属嘉定区中心医院: 叙事伦理查房 构建医患命运共同体<bbr>上海交通大学医学院附属第九人民医院:「微笑筑梦」唇腭裂患儿健康俱乐部<bbr>上海市第一妇婴保健院: 你敢说，我们就敢改，「直说」PDCA 精细化管理体系<bbr>上海市儿童医院: 打造儿童友好型医院<bbr>上海市奉贤区中心医院: 小南暖心社 暖暖的很贴心<bbr>上海市浦东新区公利医院:「蒲公英」健康科普驿站，打通健康科普「最后一公里」<bbr>上海市普陀区利群医院:「生命慈航」安宁疗护工作坊，让生死两相安<bbr>上海市杨浦区中心医院: 医校结合助力青少年生命教育<bbr>上海市长宁区新华街道社区卫生服务中心:「心」灵之窗 和谐医患<bbr>深圳市儿童医院:Vcare 关爱空间， 全方位关爱患者及医务人员<bbr>深圳市龙岗区人民医院: 我在抗疫一线，待得春江水<bbr>嵊州市人民医院: 医共体携手「邻舍+」 健康服务送到家<bbr>四川大学华西医院:「唱响华西」首届原创健康音乐大赛<bbr>天津市儿童医院: 读书·心路 & 碰撞·成长<bbr>温岭市第一人民医院: 把爱与关怀加倍传递到「抗疫医线」<bbr>武汉市普仁医院:「红马甲」医疗志愿服务<bbr>西安交通大学第一附属医院: 与死神掰手腕，救治全省最危重新冠肺炎患者<bbr>镇江市第一人民医院: 十五载「康复爱心工程」擦亮医院人文底色<bbr>郑州人民医院: 汇爱早教托育<bbr>九、人文创新案例<bbr>包头医学院第二附属医院:「杏林书香」读书会<bbr>巴彦淖尔市医院: 搭建救治生命「安全岛」<bbr>成都市郫都区人民医院: 郫都医声<bbr>成都市青白江区精神病防治院: 家居型的医院 居家型的关怀<bbr>承德市中心医院: 医者驿站<bbr>东莞市松山湖中心医院: 筑起民心「回音壁」，架起沟通「连心桥」<bbr>复旦大学附属华山医院: 全平台打造书香华山，以人文精神培育职业精神<bbr>阜新市中心医院: 将纪念建院 70 周年系列活动打造成一场「五心」文化盛宴<bbr>广西医科大学第二附属医院: 天使护航—关爱美丽孕妈妈桂林市灵川县中医医院: 你从微光中走来<bbr>高唐县人民医院: 医二代写给爸爸的信<bbr>河北医科大学第二医院: 小医入户<bbr>济南市皮肤病防治院: 用色彩描绘健康济南美丽画卷<bbr>江西省儿童医院: 遇见·陪伴<bbr>江油市第二人民医院: 职工文化月<bbr>揭阳市人民医院: 腹腔镜下宫颈环扎术圆了「母亲梦」<bbr>溧阳市人民医院: 大手牵小手 一起洗洗手<bbr>连云港市妇幼保健院: 吹响「爱·妇幼」集结号<bbr>绵竹市人民医院: 我们的「家文化」，我们的家园<bbr>南京医科大学第二附属医院:「凡星」闪耀<bbr>南京同仁医院: 解码战「疫」力量<bbr>平山县妇幼保健院: 从孙子兵法看县级妇幼系统新媒体建设运维<bbr>上海市奉贤区中医医院:" 银杏树下" 的医院人文<bbr>上海市普陀区人民医院:「青春医+行」健康服务送万家<bbr>上海市普陀区中心医院: 绘声绘影 情暖童心<bbr>上海中医药大学附属岳阳中西医结合医院: 心连心、一家亲<bbr>韶关市妇幼保健院: 四力树妇幼健康教育公益品牌<bbr>首都医科大学宣武医院: 用心， 神经外科医生沉思录<bbr>首钢水钢总医院: 构建社会心理服务体系，筑起品牌之魂<bbr>树兰(杭州)医院: 荣耀之路<bbr>四川省人民医院: 秋后的阳光<bbr>苏州大学附属第一医院:「晨间半小时」、「午间专病直通车」慢病健康知识宣教<bbr>苏州市广济医院: 创立「甦红」党建品牌 锻造「甦系」引擎燃活力<bbr>遂宁市中医医院: 重在「走心」<bbr>三门峡市中心医院: 献给出租车司机的爱<bbr>太原市中心医院: 你若盛放、蝴蝶自来<bbr>田东县中医医院: 孕妇学校开启优质助产<bbr>潍坊市妇幼保健院: 医院社会评价质量控制体系<bbr>温州市人民医院: 爱在行走<bbr>温州医科大学附属口腔医院: 为爱集结，让流动的风景线一路绽放<bbr>无锡市儿童医院: 打造有温度的门诊医疗服务体系<bbr>香港大学深圳医院: 个性化加速康复护理项目在肝胆外科的实施<bbr>焉耆县人民医院: 创新医疗服务模式，让群众共享健康红利<bbr>宜宾市第二人民医院: 早产宝宝袋鼠式护理记<bbr>应城市人民医院: 聚是一把火，散作满天星<bbr>枣庄市立医院: 医就生命温度<bbr>张家界市人民医院: 医校融合为依托， 用医学人文着力推进健康学校建设<bbr>中国福利会国际和平妇幼保健院: 给妈妈们的「音乐处方」<bbr>中国科学技术大学附属第一医院: 医院-医联体-家「纽带」式老年护理服务体系<bbr>自贡市第一人民医院: 智慧兰新 缔造完美体验<bbr>编辑: 杨玉婷<bbr>济南市章丘区人民医院<bbr>湖南省财贸医院<bbr>四川大学华西医院<bbr>西安交通大学第一附属医院<bbr>庆阳市第二人民医院<bbr>河北燕达医院<bbr>温州医科大学附属口腔医院<bbr>郴州市第一人民医院<bbr>济南市人民医院<bbr>揭阳市人民医院<bbr>惠州市中心人民医院<bbr>温州市中心医院<bbr>海阳市人民医院<bbr>包头医学院第二附属医院<bbr>南方医科大学南方医院<bbr>固始县人民医院<bbr>南京医科大学第二附属医院<bbr>青岛市市立医院<bbr>上海市第十人民医院<bbr>兰州市第二人民医院<bbr>济南市皮肤病防治院<bbr>潍坊市益都中心医院<bbr>简阳市人民医院<bbr>常州市第三人民医院<bbr>中国科学技术大学附属第一医院<bbr>长治云峰医院<bbr>曲靖市第一人民医院<bbr>温州医科大学附属第二医院<bbr>甘肃宝石花医院<bbr>湖北江汉油田总医院<bbr>东营市人民医院<bbr>咸阳市第一人民医院<bbr>山东大学第二医院<bbr>北京小汤山医院<bbr>自贡市第一人民医院<bbr>胜利油田中心医院<bbr>广西医科大学第二附属医院<bbr>临沂市人民医院<bbr>苏州科技城医院<bbr>承德市中心医院<bbr>青岛西海岸新区中心医院<bbr>南宁市第七人民医院<bbr>普洱市思茅区人民医院<bbr>聊城市东昌府人民医院<bbr>沧州市人民医院<bbr>安徽省第二人民医院<bbr>北海市人民医院<bbr>香港大学深圳医院<bbr>复旦大学附属华山医院<bbr>上海市奉贤区中医医院<bbr>厦门弘爱医院<bbr>铜陵市立医院<bbr>广州市第一人民医院<bbr>上海市普陀区中心医院<bbr>北京清华长庚医院<bbr>陆军特色医学中心<bbr>中山大学附属第六医院<bbr>吴川市妇幼保健院<bbr>益阳市中心医院<bbr>郑州人民医院<bbr>合肥市第二人民医院<bbr>江油市第二人民医院<bbr>上海市奉贤区中心医院<bbr>温州市人民医院<bbr>北京和睦家医院<bbr>首都医科大学附属北京儿童医院<bbr>溧阳市人民医院<bbr>岳池县人民医院<bbr>郑州市中心医院<bbr>苏州市吴中人民医院<bbr>上海交通大学医学院附属第九人民医院<bbr>平昌县人民医院<bbr>应城市人民医院<bbr>浙江大学医学院附属第四医院<bbr>成都大学附属医院<bbr>河北大学附属医院<bbr>嵊州市人民医院<bbr>上海市普陀区利群医院<bbr>南宁市妇幼保健院<bbr>青岛大学附属医院<bbr>江西省儿童医院<bbr>上海市儿童医院<bbr>广州市荔湾区骨伤科医院<bbr>宜宾市第二人民医院<bbr>敦化市中医院<bbr>渭南市中心医院<bbr>桂林医学院第二附属医院<bbr>国药东风总医院<bbr>潍坊市妇幼保健院<bbr>上海市口腔病防治院<bbr>暨南大学附属第一医院<bbr>重庆市开州区人民医院<bbr>湖北省第三人民医院<bbr>贵阳市妇幼保健院<bbr>太原市中心医院<bbr>醴陵市中医院<bbr>佛山市中医院<bbr>广州医科大学附属第三医院<bbr>上海市浦东新区公利医院<bbr>武汉大学中南医院<bbr>启东市人民医院<bbr>北京大学深圳医院<bbr>河南省直第三人民医院<bbr>邢台市第五医院<bbr>首都医科大学宣武医院<bbr>东阳市横店医院<bbr>广西中医药大学附属瑞康医院<bbr>郑州中医骨伤病医院<bbr>宁德市闽东医院<bbr>温岭市第一人民医院<bbr>成武县人民医院<bbr>上海市普陀区人民医院<bbr>温州市中医院<bbr>柳州市妇幼保健院<bbr>南京鼓楼医院集团仪征医院<bbr>南昌市洪都中医院<bbr>东莞市人民医院<bbr>临邑县人民医院<bbr>临洮县中医院<bbr>深圳市儿童医院<bbr>上海交通大学医学院附属瑞金医院<bbr>深圳市龙岗区人民医院<bbr>渭南市第二医院<bbr>新泰市中医医院<bbr>常州市第一人民医院<bbr>上海中医药大学附属曙光医院<bbr>常德市第四人民医院<bbr>湖南省人民医院<bbr>四川省科学城医院<bbr>彭州市妇幼保健计划生育服务中心<bbr>锦州市妇婴医院<bbr>镇江市第一人民医院<bbr>成都市第三人民医院<bbr>上海市第八人民医院<bbr>东莞市妇幼保健院<bbr>湖北民族大学附属民大医院<bbr>中国福利会国际和平妇幼保健院<bbr>山东省立医院<bbr>上海计生所医院<bbr>南昌大学第二附属医院<bbr>山东阳光融和医院<bbr>河南省肿瘤医院<bbr>上海市第一妇婴保健院<bbr>蚌埠医学院第二附属医院<bbr>三门峡市中心医院<bbr>南京同仁医院<bbr>敦化市医院<bbr>西南医科大学附属中医医院<bbr>泸州市人民医院<bbr>汉中市中心医院<bbr>上海市公共卫生临床中心<bbr>中山大学附属第七医院<bbr>复旦大学附属肿瘤医院<bbr>上海中医药大学附属岳阳中西医结合医院<bbr>烟台毓璜顶医院<bbr>连云港市妇幼保健院<bbr>成都医学院第一附属医院<bbr>丰城市妇幼保健院<bbr>广州医科大学附属顺德医院<bbr>淮南市第一人民医院<bbr>天津市儿童医院<bbr>四川省人民医院<bbr>西安医学院第一附属医院<bbr>武汉市第四医院<bbr>苏州大学附属第一医院<bbr>韶关市妇幼保健院<bbr>成都市郫都区人民医院<bbr>成都市新都区人民医院<bbr>济宁医学院附属医院<bbr>华中科技大学同济医学院附属同济医院<bbr>南京市口腔医院<bbr>阜新市中心医院<bbr>湘潭市妇幼保健院<bbr>成都市第五人民医院<bbr>张家界市人民医院<bbr>高唐县人民医院<bbr>上海市中医医院<bbr>白银市第一人民医院<bbr>安徽医科大学第二附属医院<bbr>南方医科大学中西医结合医院<bbr>复旦大学附属中山医院<bbr>抚顺市第四医院<bbr>普定县人民医院<bbr>上海市同济医院<bbr>桂平市人民医院<bbr>兴化市妇幼保健院<bbr>枣庄市立医院<bbr>武汉市肺科医院<bbr>上海市浦东新区周浦医院<bbr>高密市人民医院<bbr>巴彦淖尔市医院<bbr>中山市小榄人民医院<bbr>河北医科大学第二医院<bbr>徐州医科大学附属医院<bbr>武汉市普仁医院<bbr>长治医学院附属和济医院<bbr>成都市温江区人民医院<bbr>大理白族自治州人民医院<bbr>山西省儿童医院<bbr>深圳平乐骨伤科医院<bbr>宁波市第一医院<bbr>苏州市广济医院<bbr>绵竹市人民医院<bbr>黄山市人民医院<bbr>襄阳市中西医结合医院<bbr>延安大学附属医院<bbr>西安市中心医院<bbr>宁国市人民医院<bbr>重庆市肿瘤医院'
text='原标题：医院动态|成都市临床麻醉质量控制中心分中心落户郫都2018星期六1月27日成都市临床麻醉质量控制中心分中心落户郫都祝贺中心1月27日上午，成都市临床麻醉质量控制中心谢先丰主任、华西医院王泉云教授、川北医学院附属医院万勇教授、区卫计局副局长陈桥等各级领导及专家学者齐聚郫都区人民医院，共同见证成都市临床麻醉质量控制中心分中心落户郫都。授牌仪式在分中心成立授牌仪式上，成都市郫都区人民医院院长刘天虎首先向与会嘉宾表达了诚挚的欢迎，并强调此次分中心的成立是我区卫计系统麻醉学界的盛事，它的成立不仅会为郫都区广大麻醉界同仁搭建良好的学术交流平台，还将有力地促进该区麻醉学科的快速发展。成都市郫都区人民医院院长刘天虎区卫计局副局长陈桥在会上强调指出，麻醉医学是医学领域中的一门新兴学科，随着人们对生命质量、健康需求、疾病治疗的要求不断提高，同样对麻醉工作也提出了更高的期望。麻醉学科的工作领域已由手术室延伸到门诊和病房，将单纯临床麻醉扩大到急救复苏、重症监测和疼痛治疗。今后，全区医务人员要以麻醉质控中心为依托，不断丰富活动内容，促进技术创新和技术转化，以增强全区麻醉学的整体水平。成都市临床麻醉质控中心谢先丰主任充分肯定了郫都区人民医院近年来在麻醉医学学科建设、人才培养、教学科研等方面取得的显著成绩。同时期待医院充分发挥质控分中心作用，加快郫都区麻醉医学的规范化进程'
text='人间六月，鲜花满枝，由南部县人民医院主办、重症医学科承办的2019年四川省继续医学教育项目于2019年06月21日-22日在南部县人民医院学术厅圆满举行。本次重症医学科学术会议以"重症感染暨重症诊疗技术培训班"为主题，为推动基层重症医学专业发展、进一步规范基层重症医学科建设作出贡献。会议开幕式由南部县人民医院院长助理何明顺主持，出席开幕式的有华西医院周然，川北医学院附属医院万勇，南充市各县级医院重症医学科科主任以及南部县部分乡镇卫生院院长等200余名代表参加会议。大会设有专家讲座、专项培训班、病例讨论与分析等环节与内容，为大家带来了一场精彩的学术盛宴。开幕式结束后，来自各个医院的专家为大家带来了精彩的学术分享。专家们的授课深入浅出，不时引起大家的共鸣与思考，现场响起阵阵掌声。学术会后，南充市重症医学质量控制中心全体委员继续召开"重症医学质量控制中心半年总结会"，质控中心主任曹海泉主持会议，各位专家都积极参与讨论，并纷纷表示：我们要重视重症监护室机械通气的管理，使用镇痛镇静的患者需要做好RASS评分，CPOT评分，重视镇痛镇静的监测，每月按时向四川省重症质量控制中心网络数据上报。通过此次总结会，专家们一致赞同组织开展全市重症质控检查，加强各个领域的交流，促进各个医院的重症医学科学科建设，不断提高医疗质量，提升服务水平，为全市人民的健康保驾护航。此次学术会的成功召开，得到了参会人员的高度赞许及充分认可，必将推动南部县重症医学的快速发展。'
text='原标题：那一夜，你们是县域英雄——“县域医疗榜样力量”系列大奖盛大颁奖80余位县域医院院长、13个县域医院管理团队、112家县域医院、13位县域好医生以及15家医药企业共同分享了14个“第三届县域医疗榜样力量”大奖。记者 | 安晓双 王翔来源 | 中国县域卫生2019年5月25日，“第六届中国县域卫生发展论坛暨第三届全国医联体建设大会”期间，“第三届县域医疗榜样力量”颁奖典礼在厦门国际会展中心隆重举行。“第三届县域医疗榜样力量”系列大奖由中国县域卫生杂志、中国医药企业管理协会、县域卫生发展研究中心、医联体在线共同发起评选，80余位县域医院院长、13个县域医院管理团队、112家县域医院、13位县域好医生以及15家医药企业共同分享了14个榜样力量大奖。县域医院优秀院长奖改革浪潮中，他们是一批锐意进取、精于管理、勇谋兼备的县域医院的领头人，为提高县域医疗机构综合能力尽心、尽力、尽责。白茫茫陕西省延安大学附属医院总医院院长暴福生黑龙江省明水县人民医院院长蔡建华黑龙江省呼兰区中医医院党总支书记、 院长陈 波第一人民医院院长陈湘平湖南省湘乡市人民医院党委书记、院长陈阳生广东省普宁市人民医院院长程朝晖安徽省宁国市人民医院院长邓 芳安徽省颍上县人民医院院长邓声敏西藏墨脱县人民医院院长董永凯山西省万荣县医疗集团党组书记、院长郭廷建浙江省苍南县人民医院院长郭新春陕西省洛川县中医院院长韩 平四川省金堂县第一人民医院四川大学华西医院金堂医院院长郝保乾河北省武安市第一人民医院院长何宝强陕西省洋县人民医院院长何其志四川省富顺县人民医院院长黄继义福建省厦门市第五医院院长吉增良河北省邢台市第九医院巨鹿县医院院长贾世豪山西省新绛县人民医院院长姜伯俊甘肃省定西市中医院院长蒋 欣四川省绵竹市人民医院院长蒋仁发四川省安岳县人民医院院长李 明湖南省武冈市人民医院院长李 勇四川省广元市朝天区人民医院院长李凤垒河南省滑县人民医院院长李生勇福建省安溪县第三医院院长李淑莲福建省厦门市湖里区妇幼保健院书记、院长李天朗四川省德昌县人民医院院长李晓明山西省山阴县医疗集团人民医院院长李玉亭山东省微山县人民医院党总支书记、理事长刘 亮湖南省宁乡市人民医院院长刘海朝河南省孟津县第二人民医院院长刘学荣四川省平昌县人民医院党总支书记、院长刘益民四川省简阳市人民医院院长卢文华四川省三台县中医院党委副书记、 院长鲁国庆湖南省湘阴县人民医院院长皮杨德湖南省平江县第一人民医院院长乔来军河南省巩义市人民医院院长申俊岭河南省中牟县中医院院长史家明黑龙江省铁力市人民医院铁力市中医院院长史克祥重庆市奉节县人民医院院长孙喜蓉上海市浦东新区精神卫生中心院长孙喜琢广东省深圳市罗湖医院集团院长孙彦荣河北省清河县中心医院书记汪四花贵州省台江县人民医院院长王 栋四川省盐亭县人民医院党委书记、院长王健生陕西省韩城市人民医院院长王林森江苏省洪泽区人民医院院长王茂生广东省高州市人民医院院长王青江河北省新乐市医院院长王有良四川省彭州市人民医院院长温 准辽宁省大连市庄河市中心医院院长吴 伟陕西省子长县人民医院院长吴建平浙江省嵊州市人民医院院长伍国典湖南省汉寿县人民医院院长向正华湖南省华容县人民医院院长肖晓洪江西省泰和县人民医院院长谢小兵四川省盐亭县精神病医院院长徐必生湖北省天门市第一人民医院党委书记许 清湖北省大冶市人民医院党委书记、院长许长松安徽省天长市人民医院院长杨成虎四川省射洪县人民医院党委书记、院长杨凤军内蒙古赤峰市宁城县中心医院党委书记、院长杨洪波河南省禹州市人民医院院长杨柳明广东省廉江市人民医院党委书记、 院长尹志安湖南省隆回县人民医院院长于 健河南省郸城县人民医院院长余 阳广西平南县人民医院院长张 存陕西省勉县医院党委书记兼院长张 剑江苏省睢宁县中医院党委书记、 院长张 彤江苏省兴化市人民医院院长张腾云辽宁省朝阳市北票市第一人民医院院长张卫峰河北省保定市徐水区妇幼保健院院长郑健林江西省修水县第一人民医院院长郑宇韬福建省福州市连江县医院院长周业庭江苏省沭阳县人民医院院长周英勇江西省永修县人民医院院长朱世英四川省三台县人民医院院长县域医院优秀管理团队奖团结奋进的领导集体从来都是成就一份事业的先决条件。他们或出身临床一线，或是熟稔医疗管理的专家。凝是一颗心，聚是一团火，在一次次重大决策和关键任务落实上，他们互相补位，形成合力，以实干创造医院的未来。安徽省界首市人民医院管理团队福建省安溪县第三医院管理团队广东省普宁市人民医院管理团队广西省平南县人民医院管理团队河南省邓州市人民医院管理团队湖北省仙桃市第一人民医院管理团队湖北省应城市人民医院管理团队吉林省敦化市医院管理团队江西省泰和县人民医院管理团队山西省洪洞县人民医院管理团队四川省南部县人民医院管理团队四川省盐亭县人民医院管理团队浙江省衢州市柯城区人医院管理团队县域医院影响力价值奖为一方百姓健康保驾护航，他们是标杆，是全国同行竞相学习的榜样，是可推广、可复制的“实力担当”。安徽省太和县人民医院重庆市江津区中心医院广东省罗定市人民医院江苏省沭阳县人民医院内蒙古赤峰市宁城县中心医院四川省射洪县人民医院四川省绵阳市第三人民医院四川省德昌县人民医院四川省三台县中医院四川省彭州市人民医院四川省南部县人民医院湖北省汉川市人民医院江苏省兴化市人民医院医联体探路先锋奖引优质医疗资源，聚各方技术力量，构建更加成熟的分级诊疗制度。他们不断创新，争当先锋，力争让更多的人在县域内享受到优质的医疗服务。安徽省天长市人民医院安徽省颍上县人民医院河南省巩义市人民医院河南省郏县人民医院湖北省应城市人民医院内蒙古自治区赤峰市宁城县中心医院内蒙古自治区和林格尔县人民医院陕西省靖边县人民医院四川省蒲江县人民医院四川省成都市青白江区人民医院四川省绵竹市人民医院广东省广州中医药大学顺德医院附属均安医院县域医共体模范奖“小病就近看，大病不出县，未病共同防”。勇当龙头，通过整合县、乡、村医疗卫生资源，打造县域新型医疗卫生服务网络，趟出了一条方便基层群众防病、就医的医改之路。安徽省太湖县中医院安徽省界首市人民医院河北省南皮县人民医院河北省故城县医院湖南省宁乡市人民医院内蒙古自治区乌拉特前旗人民医院内蒙古自治区固阳县人民医院山东省青岛市即墨人民医院（集团）山西省万荣县医疗集团山西省高平市人民医院集团山西省阳曲县医疗集团陕西省韩城市人民医院陕西省洛川县医院四川省南部县人民医院四川省叙永县中医医院新疆维吾尔自治区伊宁县人民医院广西壮族自治区融水苗族自治县人民医院县域医院管理制度创新奖规范、严谨，务实、创新，用制度调动全员积极性，用制度保障医疗质量安全，用制度合理分配资源。制度创新，考验得是管理者的心胸，凝结得是管理者的智慧。安徽省安庆市岳西县医院河北省秦皇岛市抚宁区人民医院河南省登封市人民医院河南省睢县人民医院江西省鄱阳县人民医院内蒙古自治区乌拉特前旗人民医院四川省射洪县中医院四川省平昌县人民医院山西省吕梁市荣军医院县域医院学科能力建设奖实现“大病不出县”，医疗服务能力是硬指标，学科发展上见真章。他们打造出一批符合当地百姓需求的“拳头学科”，专科能力的提升，带动了全院业务的发展，加速了整个医院提质升级的步伐。安徽省利辛县人民医院安徽省阜南县人民医院安徽省寿县县医院福建省厦门市湖里区妇幼保健院广东省罗定市人民医院河北省南皮县人民医院河北省清河县中心医院河北省新乐市医院河南省登封市人民医院河南省巩义市人民医院河南省孟津县第二人民医院河南省睢县人民医院河南省禹州市人民医院江西省修水县第一人民医院辽宁省鞍山市岫岩满族自治县中医院内蒙古赤峰市宁城县中心医院内蒙古乌拉特前旗人民医院山东省龙口市人民医院四川省广元市朝天区人民医院县域医院信息化建设成就奖互联网发展缩短了时间和空间的距离，让信息多跑路，让患者少跑腿，成为现代化医院发展的方向，信息化还让管理者拥有了“上帝视角”，也是医院实现跨越式发展的基石。安徽省界首市人民医院安徽省太和县人民医院河南省邓州市人民医院湖北省监利县人民医院宁夏回族自治区彭阳县人民医院山东省微山县人民医院山西省万荣县医疗集团四川省金堂县第一人民医院县域优秀中医院奖既坚守传统医药精髓，又能掌握现代医疗技术。他们把传统中医药特色发挥到极致的同时，不忘与现代医院管理制度相融合，从而全面提升了基层百姓的医疗获得感。安徽省利辛县中医院安徽省临泉县中医院甘肃省定西市中医院河南省郏县中医院河南省南阳市镇平县中医院黑龙江省铁力市中医院黑龙江省望奎县中医院辽宁省鞍山市岫岩满族自治县中医院四川省邻水县中医医院四川省叙永县中医医院最美县医院奖在政府的大力投入下，县级医院的硬件条件显著提升，为提高医疗服务水平，为保障医疗质量夯实了基础。优美的环境，也给患者带来了更好的就医体验，通过优化服务流程和精细化的后勤管理，显著提升了医院的运行效率。安徽省寿县县医院贵州省台江县人民医院河北省武安市第一人民医院黑龙江省铁力市人民医院黑龙江省同江市人民医院内蒙古扎兰屯市人民医院陕西省靖边县人民医院四川省蓬安县人民医院新疆伊宁县人民医院浙江省苍南县人民医院浙江省嵊州市人民医院（浙大一院嵊州分院）县域人文医院奖医院文化是医院之魂，医院文化是医院软实力的具体体现。看似无形，却润物无声。患者从中感受到医者大爱，员工从中体验到职业的价值和幸福。安徽省明光市人民医院贵州省凯里市第一人民医院河北省故城县医院河南省禹州市人民医院湖南省汉寿县人民医院湖南省衡南县人民医院江苏省沭阳县人民医院山西省新绛县人民医院四川省绵阳市北川羌族自治县人民医院四川省彭州市人民医院基层帮扶领军人物奖他们是医学大家，在行业内，这些名字“自带光环”。他们播撒帮扶基层的“种子”，随着国家政策的春风，扎下了根，枝繁叶茂。么改琦山西省大宁县人民医院副院长马 鹏陕西省宜川县人民医院业务院长兰忠平陕西省延安大学附属医院洛川分院业务院长计 颖安徽省颍上县人民医院副院长胡长路安徽省颍上县人民医院主任医师王海波四川省古蔺县人民医院内科三病区科主任王 芹山东省日照市人民医院眼科主任县域好医生奖“金杯银杯不如百姓的口碑”，在广大的县域活跃着这样一群医生，他们也许不是蜚声国内的医学大咖，却是县医院人才队伍中的中流砥柱，是县域百姓心中信任的好医生。谁把守护百姓健康的重任扛在肩上，人民群众就把他放在心上。陈峰四川省射洪县人民医院大外科主任程龙领安徽省利辛县人民医院肿瘤内科主任邓江黔贵州省凯里市第一人民医院心血管内科主任丁振干浙江省苍南县人民医院皮肤科主任郜 勇湖北省洪湖市人民医院副主任医师黄孝王浙江省苍南县人民医院副院长龙治平贵州省凯里市第一人民医院团委书记骨外科副主任卢立国江苏省沭阳县人民医院呼吸与危重症医学科主任卢志文广东省罗定市人民医院院长马宏喜陕西省延大附院洛川分院心内科主任张成亮江苏省沭阳县人民医院骨科副主任张春华广东省罗定市人民医院党委书记副院长兼任妇产科主任张轼江西省修水县第一人民医院医务科长庄载受浙江省苍南县人民医院技能培训中心主任助力县域医疗能力提升公益企业奖时为基层群众的健康发力，为基层医疗卫生水平的提升助力。依托丰富的产品线和专科项目与医院共同努力提升学科建设水平和医疗服务能力。康弘药业默沙东（中国）投资有限公司石药集团欧意药业有限公司石药集团恩必普药业有限公司康哲药业北京四环生物制药有限公司江苏万邦医药营销有限公司力邦企业江苏康缘药业股份有限公司江西济民可信医药有限公司石家庄以岭药业股份有限公司天士力医药集团西藏奇正藏药北京东软望海科技有限公司卫材（中国）药业有限公司厦门市湖里区妇幼保健院员工为大家献上精彩演出颁奖晚会现场，来自厦门市湖里区妇幼保健中心的员工们为大家现场表演了精彩的节目。精彩不容错过编辑｜张静返回搜狐，查看更多责任编辑：'
text='山东省医师协会副会长兼秘书长宋良贞、山东省医师协会麻醉学医师分会主任委员苏帆、山东大学第二医院麻醉科主任赵鑫、济南市妇幼保健院党委书记张运利、济南市妇幼保健院院长聂文英、来自各省市单位的六十余人参加了大会'
text='□张瑞雪 王凯 报道 8月18日，第三个中国医师节，山东大学第二医院麻醉医师赵鑫坚守岗位，正为婴儿患者做气管插管。中国医师节 向医师致敬□通讯员 高晖 记者 王凯 报道本报济南8月18日讯 今天，山东省庆祝2020年“中国医师节”座谈会在济南召开。会议充分肯定了医务工作者在疫情防控中发挥的作用，向全省广大医师致以节日的问候。今年医师节的主题是“弘扬抗疫精神，护佑人民健康”。节日庆祝期间，省卫生健康委将通报表扬100名表现突出的医师，走访部分德高望重的医师代表，还将于8月19日当晚在济南地标建筑开启“亮灯工程”，向广大医师表达敬意。catalogs:13000045;contentid:6059494;publishdate:2020-08-19;author:张魏桔;file:1597802023607-a44e9feb-8fa3-4cef-b457-7c5a3ac508b1;source:30;from:大众日报;timestamp:2020-08-19 09:53:34;[责任编辑: ]'
#text='会议邀请了川北医学院附属医院麻醉与重症医学科万勇主任、南充市中心医院重症医学科雷霆主任、达州市中心医院重症医学科郑祥德主任、巴中市中心医院重症医学科沈华强主任、广安市人民医院重症医学科陈雪梅主任参与讨论，遂宁市重症医学质量控制中心全体委员均参会。会议由遂宁市中心医院重症医学科夏洪韬主任主持'
#text='四川大学华西医院王泉云教授讲授“纳布啡在产科的应用”四川大学华西医院罗朝志教授讲授“ERAS模式下的华西医院急性疼痛管理”成都中医药大学附属医院屈强教授讲授“B超技术在骨科老年患者手术麻醉风险管理中的价值”川北医学院附属医院万勇教授讲授“加速康复外科（ERAS）麻醉管理意见”南充市中心医院李林佶教授讲授“超声引导神经阻滞在老年病人手术麻醉的临床运用”西充县人民医院麻醉科何亮副主任医师讲授“老年患者术后谵妄”据悉'
text='会议邀请原山东大学齐鲁医院麻醉科主任、山东省医师协会麻醉学医师分会顾问类维富教授，泰安市中心医院副院长张开刚教授，北京大学人民医院麻醉科张欢主任参会。在召开的山东省医师协会麻醉学医师分会青年委员会成立大会上，选举出麻醉学医师分会第一届青年委员会主任委员 1 名、副主任委员 6 名和委员 61 名。宋良贞秘书长为新当选的主任委员、 副主任委员颁发了证书。新当选的主任委员苏帆教授主持召开了麻醉学医师分会青年委员会第一次全体委员会议。在山东省医师协会麻醉学医师分会第三届委员会第一次常务委员会议上，全体常务委员参加讨论，会上大家献计献策，各抒己见，就 19 项议题进行了充分而务实的讨论。新当选的青年委员会副主任委员列席了会议。学士讲座由泰安市中心医院麻醉科李胜德主任主持，麻醉学医师分会主任委员苏帆教授致词，齐鲁医院麻醉科主任类维富教授、于金贵教授分别发言，泰安市中心医院副院长张开刚教授参加了开幕式并讲话。（通讯员 曹云娇/文图）'
text='据了解，中国非公医疗机构协会眼科专业委员会于 2016 年 3 月成立，华厦眼科医院集团作为非公医疗机构协会眼科专业委员会的重要成员单位，多位专家当选为中国非公眼科专委会副主任委员、常务委员会和委员。<bbr>中国非公眼科专委会副主任委员:<bbr>苏庆灿<bbr>(华厦眼科医院集团董事长)<bbr>黎晓新<bbr>(厦门大学附属厦门眼科中心院长)<bbr>葛坚<bbr>(华厦眼科医院集团战略发展与学术委员会主任)<bbr>中国非公眼科专委会常务委员:<bbr>吴仁毅<bbr>(上海和平眼科医院业务院长)<bbr>燕振国<bbr>(兰州华厦眼科医院院长)<bbr>中国非公眼科专委会委员:<bbr>王骞<bbr>(厦门大学附属厦门眼科中心业务院长)<bbr>赵刚平<bbr>(佛山华厦眼科医院院长)<bbr>陈林义<bbr>(合肥名人眼科医院院长)<bbr>陈东<bbr>(赣州华厦眼科医院院长)<bbr>杨付合<bbr>(北京华厦民众眼科医院业务院长)<bbr>潘美华<bbr>(厦门大学附属厦门眼科中心小儿眼科学科带头人)<bbr>戴维智<bbr>(北京华厦民众眼科医院眼底病学科带头人)<bbr>此外，在首届中国非公眼科年会上还成立了眼底病分委会、角膜病分委会、白内障分委会、青光眼分委会、屈光手术分委会、眼科影像及信息分委会，集团多位专家当选各分委会主任、副主任、分委会委员。<bbr>编辑: 冯芳芳'
# text='主任委员：王月兰 教授（山东省千佛山医院）山东省医学会麻醉学分会于2015年7月17日在泰安选举产生第十届委员会，本届委员会共有委员63名。王月兰教授担任主任委员，类维富教授担任名誉主任委员，李刚教授担任学会顾问，副主任委员分别是：于金贵教授、张孟元教授、任杰教授、袁大川教授、齐峰教授、高成杰教授、苏帆教授、艾登斌教授、王世端教授、王士雷教授、李克忠教授、李胜德教授、隽兆东教授，委员48名。工作秘书：时鹏才、吴剑波、纪洪生（兼）。'
text='山东省千佛山医院麻醉科王月兰主任和主管科研、教学的孙传玉主任医师、时鹏才副主任医师经过几番周折'
text='9月18-19日，根据中共西城区委统战部关于对口扶贫工作的统一布置，九三学社西城区委和西城区知联会赴内蒙古自治区赤峰市喀喇沁旗联合进行了义诊扶贫活动。九三学社区委副主委曹淑琴、魏建新，秘书长安宇；西城区统战部党外干部科科长曹平；以及医学专家和工作人员共26人参加了本次活动。<bbr>经过近五个半小时的车程，大家来到美林镇，得到了喀喇沁旗常委、副旗长王燕彬，美林镇书记马树江，镇长齐学义等领导的亲切接待，大家在简单吃过午饭后，参观了正在建设中的冬奥会比赛专用的滑雪赛场和当地的林厂。<bbr>区委领导和专家们与当地的领导进行了座谈，双方就当地情况和区委能在扶贫方面做哪些工作进行了交流，同志们通过实地的考察，了解了当地的情况和需求，这也是我们的一次学习活动。<bbr>第二天一早，医务专家们来到了喀喇沁旗医院，到这里进行义诊、讲座活动。区委先与喀喇沁旗副旗长马永刚，旗卫计局局长李学军，副局长宫兆兴，旗医院院长赵志文等领导召开对接会，会后立即投入了紧张的义诊工作。参加义诊的九三学社专家有：王芳韵（北京儿童医院心脏科），张蕊（北京儿童医院血液科），李现令（北京儿童医院外科），赵靖（北京儿童医院耳鼻喉科），耿荣（北京儿童医院呼吸科），闫洁（北京儿童医院内分泌科），胡艳秀（北京儿童医院超声科），赵颖（宣武医院口腔科），刘殿刚（宣武医院外科），贾瑞珍（北京建筑大学医院老年病科），闫晋（北京第一康复医院麻醉科），李虹（北京圣康华眼科医院药剂科），刘向红（北京西城区德胜社区卫生服务中心全科），李明玮（复兴医院风湿免疫科）。知联会的专家有：范湘玲（北京第二医院妇科），高金霞（北京第二医院内科），朱宝荣（北京丰盛医院内科）。特别值得一提的是，本次义诊是区委成立以来参加义诊专家人数最多的一次，且所有医生均为高级或副高级职称。在一上午的义诊中，大夫们用高超的医术、和蔼的态度为近300余名当地居民进行了诊治和医生培训，起到了非常良好的效果。'
text='1月9日，民盟成都市委会、民盟成都中医药大学委员会、民盟新津县支部在新津县平岗社区双柏小区开展“蓉城星力·五津同心”微澜公益送健康送文化进社区活动。民盟市委会常委、成都民盟医卫专家团团长陆华，中共新津县委常委、统战部长宋德勋，新津县人大副主任、盟员罗智敏，民盟新津县支部主委朱峰，成都中医药大学附属医院盟员专家杨金蓉、张新霞、杜怀斌以及民盟新津县支部倪杨等医生盟员到现场参加义诊活动，盟员书法家王成孝、刘传杰、杨刚为广大群众送福送春联。<bbr>专家们冒着严寒，在活动广场临时搭设的就诊台，为广大患者提供精心的诊疗服务，一百多名群众参加了义诊活动，盟员书法家送春联150幅，现场的群众纷纷对盟员医卫专家深入基层义诊，盟员书法家新春送福送春联表示感谢。<bbr>宋德勋充分肯定了民盟送健康送文化进社区活动，他希望民盟更多的在新津县开展各种社会服务活动，使广大群众受益，支持新津县社会经济发展。<bbr>陆华希望民盟医卫专家团的盟员发挥自己的专业特长，积极参加服务社会的义诊等活动，树立民主党派良好的社会形象，为成都市社会经济发展贡献民盟的力量。<bbr>中共新津县统战部常务副部长文丕凌，民盟市委会社会服务处处长林昌华、研究室主任阴小雄、组织处副处长陈和学、办公室副主任许辉、宣传处二级调研员陈彦、社会服务处三级主任科员杨茜以及民盟新津县支部的全体盟员等参加了活动。(郭灵娟 报道)'
text='王祥贵<bbr>直属机关支部会员、宁波音王集团有限公司董事长<bbr>王慧荣<bbr>北仑区基层委员会副主委、宁波易通控股有限公司总经理、董事长<bbr>尤黎明<bbr>宁海三支部主委、宁海县越溪乡人民政府副乡长<bbr>方平原<bbr>直属机关事业一支部会员、宁波市商务委综合处科员<bbr>成美玲<bbr>慈溪四支部会员、慈溪市周巷镇人民政府经济发展服务办公室干部<bbr>朱松杰<bbr>镇海二支部主委、宁波市镇海区公共建设服务中心主任<bbr>许兆军<bbr>直属机关事业一支部会员、宁波市第二医院ICU病区主任<bbr>杨 秋<bbr>高新区基层委员会副主委、浙江林龙企业副董事长<bbr>吴克汀<bbr>北仑二支部会员、浙江海泰律师事务所权益合伙人<bbr>邱雪飞<bbr>北仑区基层委员会副主委、北仑区政协经济和城建资源环境委员会副主任<bbr>陆杰江<bbr>鄞州二支部主委、宁波市三鑫双氧水有限公司总经理<bbr>罗帮荣<bbr>直属工综二支部主委、宁波和阳建设工程有限公司董事长<bbr>胡 勇<bbr>鄞州六支部会员、宁波市第六医院脊柱外科主任医师<bbr>黄挺辉<bbr>慈溪市基层委员会副主委、民建慈溪市基层委员会办公室主任<bbr>韩 础<bbr>奉化二支部会员、奉化区关工委关协秘书长<bbr>民建浙江省先进基层组织名单宁波（11个）<bbr>民建宁波市海曙区基层委员会<bbr>民建宁波市江北区基层委员会民建宁波市镇海区总支部<bbr>民建宁波市北仑区基层委员会民建宁波市鄞州区基层委员会<bbr>民建宁波市奉化区基层委员会民建宁波市慈溪基层委员会<bbr>民建宁波市宁海县总支部民建宁波杭州湾新区支部<bbr>民建宁波国家高新区基层委员会民建宁波大学支部<bbr>民建全省抗击新冠肺炎疫情先进个人宁波（9人）阮立平<bbr>宁波市民建企业家协会副会长、公牛集团有限公司董事长<bbr>孙平范<bbr>宁波市民建企业家协会副会长、慈溪市基层委员会副主委、宁波慈星股份有限公司董事长<bbr>陆杰江<bbr>鄞州二支部主委、宁波市三鑫双氧水有限公司总经理<bbr>陆勤康<bbr>鄞州二支部会员、鄞州人民医院院长、眼科中心主任<bbr>周吉<bbr>奉化一支部会员、奉化中医院放射科主任<bbr>徐平炬<bbr>民建宁波市委会副主委、宁波市民建企业家协会会长、宁波赛尔集团有限公司董事长<bbr>徐普南<bbr>宁波市民建企业家协会副会长、盛威国际控股（中国）有限公司总裁<bbr>黄新华<bbr>慈溪一支部会员、宁波新海科技集团有限公司董事长<bbr>储江<bbr>宁海总支部副主委、宁波如意股份有限公司董事长<bbr>民建全省抗击新冠肺炎疫情先进集体（宁波4 个）<bbr>民建慈溪市基层委员会<bbr>民建宁波国家高新区基层委员会<bbr>民建宁波市鄞州区基层委员会<bbr>民建宁波市海曙区基层委员会<bbr>让我们对所有获得表彰的组织和会员表示衷心的祝贺，希望各级基层组织和会员能够以此为榜样标杆，砥砺奋进，争创佳绩！'
text='近日，由淮安市第二人民医院主办，九三学社淮安市医卫委员会协办的第一届清江浦儿童消化论坛暨省级继续医学教育项目《儿童消化、感染性疾病诊治进展》学习班、市级继续医学教育项目《小儿消化暨神经系统疾病诊治进展》学习班顺利开班。淮安市第二人民医院党委书记郑东辉教授、上海市儿童医院党委副书记刘海峰教授出席活动并致辞，九三学社淮安市医卫委员会市二院支社副主委、淮安市第二人民医院儿童消化科主任丁娴教授主持开幕式。<bbr>本次活动邀请到了“国之名医”四川省儿科肾脏病学组副组长冯仕品教授、上海市儿童医院党委副书记兼消化科主任刘海峰教授、南京市儿童医院消化科主任刘志锋教授、苏州市儿童医院消化科主任金忠芹教授、淮安市第二人民医院肾内科郑东辉教授、江苏省神经内分泌会神经重症学组委员陆敬民教授、淮安市第二人民医院儿科王耀邦主任、淮安市第二人民医院儿童消化科周婷主任、淮安市妇幼保健院李江书主任、淮安市妇幼保健院丁素芳主任、淮安市妇幼保健院陈莹主任等多位专家前来授课，参会学员受益匪浅。<bbr>活动中，江苏省医学会儿科分会消化学组委员、淮安市医学会儿科分会小儿消化学组组长、九三学社淮安市医卫委员会市二院支社副主委、淮安市第二人民医院儿童消化科主任丁娴教授、江苏省抗癫痫协会理事、淮安市第二人民医院的陆敬民教授以及淮安市第一人民医院、淮安市妇幼保健院、涟水县医院、洪泽区医院的多名专家对儿童消化及相关疾病的热点话题进行了交流、探讨。<bbr>会场气氛活跃，来自淮安市各级医院的医务人员与专家、学者们进行了面对面的交流。学员们一致认为，这是一次值得分享的学术盛宴，将助力我市儿童健康事业。（杨堃）'
text='抗击疫情：宁波民建在行动（八）<bbr>众志成城，为战“疫”加油，民建会员积极参与疫情防控工作，认真履职，建言献策，捐款捐物，抗战一线。<bbr>市委会从帮扶遭受疫情重大冲击的中小企业角度积极建言献策，“建议尽快出台应对新型肺炎疫情中小企业专门扶持政策”通过会内市人大代表曹云提交人大代表建议系统，火速立案，作为1号建议交由市政府督查室办理，其中部分内容纳入宁波市2月4日发布的《关于打赢疫情防控阻击战帮扶中小企业共渡难关的十八条意见》。截至目前为止，民建宁波市委会已收录社情民意信息30篇。<bbr>面对严峻的疫情形势，会员们依旧在自身的岗位上发挥光和热，体现着各自的坚守与奉献。<bbr>鄞州二支部会员，鄞州人民医院院长陆勤康于大年初二召开会议部署疫情防控工作，带领全体医务人员团结一致，加班加点，共同应战。鄞州四支部副主委、鄞州人民医院医务科科长、肝胆科副主任朱柯磊，鄞州八支部副主委、鄞州区疾病预防控制中心科长董朝晖，春节假期无休，持续坚守奋战，以实际行动支持疫情防控。<bbr>鄞州四支部会员，鄞州区市场监管局保化科科长杨巧颖组织对食品供应单位、各个药店、菜场、超市这类人员较为集中的地方进行严格检查、测体温、消毒等。<bbr>奉化基层委员会副主委、新桥骨科医院院长丁文军，抽出一个精英医护团队驰援隔离病房的建设；一支部会员、奉化市卫生局公共卫生科科长李雪波发挥自身专业特长，积极支援岳林街道疫情防控指挥部做好疫情防控业务指导工作；一支部会员、奉化贝爱卫浴有限公司总经理洪浩波奔走联系中国狮子联会等社会慈善组织筹措医用防护物资；一支部会员、奉化中医院放射科主任周吉作为区级新冠救治专家组成员，立足岗位，24小时待命，带领团队承担疑似、隔离病例的影像检查与诊断。<bbr>奉化一支部会员、奉化市劳动保障监察大队科员李武斌根据区人社局安排，对口支援萧王庙街道疫情防控工作，开展了青岭家苑的清楼工作和四明路与中学路交叉口进行24小时设卡管理。<bbr>奉化二支部会员、宁波博臻旅游发展有限公司总经理董萍儿在了解到中山社区增设卡点，人手不够的情况后主动找上门，积极投身志愿服务工作，还为志愿者们的后勤保障工作尽心尽力。'
text='不畏艰险迎难上，众志成城勇战疫——九三学社武汉市硚口区工委市第一医院支社积极迎战新冠肺炎<bbr>2020年春节前夕，武汉市陆续出现新型冠状病毒感染的肺炎病例，一场没有硝烟的抗疫阻击战打响了！九三学社武汉市硚口区工委市第一医院支社全体社员，认真学习领会习近平总书记对疫情防控工作的重要指示精神，和全国人民一起，奋勇拼搏，迎难而上，我们是“九三人”，更是医务工作者，要更加义不容辞地投入战斗，以实际行动践行救死扶伤的天职，以生命筑起疫情防控的坚实壁垒，无愧新时代最美“逆行者”的称号。<bbr>医者仁心显大爱<bbr>市第一医院支社发动社员积极投身抗疫一线。硚口区工委副主委、支社主委凃茜坚守在疫情防控的第一线，无怨无悔做病患群众“守护神”。凃茜每天超负荷为病人进行CT检查，厚重防护服里汗水湿透，如抖音上急诊科的病人刘霖、长江日报报道的妇产科病人曹丽蓉等院内外很多确诊病人都是经她手亲自做的检查。她认为，人生在世为民请命不能避。她鼓励那些害怕上班的工作人员说：只争朝夕，不负韶华，武汉加油，愿我们百毒不侵。她组织志愿者为市内各医院募集各种防疫物资和食品，如捐赠一百只鸭子到武汉市第一医院、二百件防护服到协和医院、三百件防护服到同济医院等，而且响应捐款倡议，全支社募集善款数千元。<bbr>市第一医院主任医师潘静、副主任医师刘缨红自新冠肺炎爆发以来一直在门诊接诊病人，尤其是在市第一医院成为新冠肺炎定点医院后，她们负责该院感染科18、19病区病人的中医诊治工作，大部分患者重症转轻症痊愈出院。<bbr>周军是该院心血管内科的副主任医师，他带领科室先一边尽快确定新冠病人的诊断，一边创造条件做好医护人员的隔离防护，在该院成为新冠肺炎病人定点医院期间，为了完成医院的改造工作，连续超强度奋战20多个小时 ，同时又担任感染重症科组长，周军逆行前行，以院为家 ，不辞辛苦，与死神作战，全身心救治每一位病人，让许多病人转危为安，留下感动的眼泪！<bbr>青春磨砺挑大梁<bbr>该院主治医生余志华在首都医科大学攻读博士学位，听闻武汉爆发新型肺炎，立即请假赶回武汉请战，在随后近40天的紧张工作中，看到挣扎在死亡线上的病人转危为安，看到病人一个个健康地出院，觉得自己各种辛苦、各种努力、各种付出都是值得的：积极参与抗疫工作就是爱国的体现，使用医学知识救治新冠肺炎患者就是科学的实践，是在以实际行动践行我社的宗旨。<bbr>田佳玉是该院一名年轻的医生，平时看她弱小秀气、甜美可爱，对工作是兢兢业业。这次面对疫情，她无畏无惧，奋战在该院外科楼11楼的感染科18病区，践行“健康所系，性命相托”这句誓言。<bbr>甘于奉献勇担当<bbr>放射CT检查技术对新冠肺炎早期诊断和疗效评估起到了至关重要的作用，面对大量的病人，该院放射科的同志走在最前端，不畏与病人有直接触感染的风险，该科室副主任董进，医生周俊、袁德华尽职尽责，积极战斗在自己的岗位上！袁德华不幸感染了新冠肺炎，支社密切关注他的思想动态，关心他的生活，积极开展慰问，社组织凝聚力得到增强。<bbr>支社社员闽凯到江汉大学方舱医院隔离点拼搏2个多月，为病人精心治疗，提供了优质、高效的医疗服务！和同道们一起，迎来了最后37名新冠患者出院的时刻，胜利闭舱！<bbr>新冠肺炎爆发期，化验室人手不够，核酸及各种化验指标检测压力大，暴露风险大，生物安全防护要求高，马威主任临危不惧，主动到检验科协助工作，担当了大量的检查工作，做到“哪里需要哪里搬”！<bbr>叶爱萍主任始终坚守岗位，和临床一线工作保持高度一致，捐赠N95口罩2000只 ，价格约6万元。同道而相益，同心且相济，2月初，疫情发生初期，因处于春节假日期间且受武汉“封城”影响，医院设备处、总务处、营养科、工会等部门接受社会捐赠物资，工作量大幅增加且人手不足，该院财务人员胡亚菲、曹莉捷放弃假期休息时间，第一时间主动到院设备处、总务处等科室协助开展工作， 2月11日，医院正式被征收为新冠肺炎重症患者定点收治医院，医院在24小时内完成外科大楼改造，并于4天内完成1000名重症患者的收治。<bbr>履职尽责献良策<bbr>尽管工作繁忙，支社主委凃茜撰写了关爱因核酸阴性未确诊新冠肺炎医护人员的建议；潘静写了疫后改善医疗系统服务和待遇的建议；董进写了提前谋划有序恢复公共交通运营工作的建议。随着新型冠状病毒肺炎在全球的肆虐，余志华想的是把该院的救治经验总结传播出去，为全国、乃至全世界的病人救治贡献自己的力量。他参与该院与国家中医药管理局研究《武汉地区1071例新型冠状病毒肺炎中西医结合治疗临床结局的回顾性队列研究》课题，收集病例，撰写论文。<bbr>这次以武汉为主战场的抗疫战斗，在中共中央的坚强领导下 ，全国人民上下齐心，众志成城，取得了阶段性的胜利 。市第一医院支社的全体社员，在九三学社组织的指导和关怀下，不负重任，砺砺前行，在打赢抗疫总体战、阻击战中，发挥了先锋作用，作出了积极贡献，我们坚信山河无恙，祖国的明天更美好！（九三学社武汉市委 武汉市第一医院支社）'
#text='面对形势严峻的新型肺炎疫情，民盟吉林省委认真贯彻落实中共吉林省委、省政府关于疫情防控的安排部署，号召基层组织和广大盟员拓展思路，积极发声，坚定信念，共抗疫情。截至目前，共收到相关建议意见近六十条，已分别报送民盟中央、吉林省政协及中共省委统战部。盟省委希望各基层盟组织和广大盟员继续为共抗疫情献计出力。<bbr>信息报送信箱：，也可通过微信报送。<bbr>联系方式：盟省委参政议政部陈嘉润 13331677797（微信同步）<bbr>孙明越18043102201<bbr>孔郝娇13314312869<bbr>信 息 选 萃<bbr>（一）民盟通化市委韩秀平建议：开通“线上医疗义诊”和“线上心理咨询”服务<bbr>建议各级政府开通由专业医生组成的“线上医疗义诊”和由专业心理咨询师组成的“线上心理咨询”服务热线，给予群众及时准确回复。同时做好民众心理疏导，缓解恐惧和焦躁情绪。<bbr>（二）民盟四平市委财经支部黄耀胜建议：禁食野味、禁止捕杀贩售野生动物<bbr>一是教育部门要编制相关内容，在各级各类学校开展禁食野味、禁止捕杀贩售野生动物教育，宣传部门做好宣传工作。二是市场监管部门要加大执法力度，坚决查处和取缔野生动物交易场所和烹饪野生动物的餐饮机构。三是野生动物保护部门要严厉打击各种捕杀售贩野生动物行为，依法依规严肃查处。对于移交法院的案件，在量刑上对犯罪嫌疑人从重判决。<bbr>（三）民盟白山市委王德福建议：多部门联动，通过大数据分析排查疫情<bbr>以居住地为网格，由公安局主导，以住建局、供电公司为主，以水务集团、供热公司及移动、联通、电信三大运营商为辅，建立排查模型。三大运营商提供1、2月份漫游用户及每个基站实时用户。同时做好外出调查。<bbr>（四）吉林市船营区北山街道乐园社区委员宗星宇建议：增加社区工作人员工资收入和福利待遇。提高社区工作人员在公务员和事业编制招聘录用中的比例。<bbr>（五）民盟长春市南关区委五支部沙志玉、吉林师范大学李国峰建议：合理生产、使用和订购医药物资<bbr>尽快恢复医药物资企业生产，政府可出台税收、原材料、交通运输等方面的优惠保障政策，加大医药物资供应。如无必要可不佩戴口罩，不要盲目消毒。医药物资可通过各社区统筹下发或线上预订后线下派送，防止人员聚集。<bbr>（六）民盟吉林省委机关办公室干部傅饶建议：继续加强预算审计公开<bbr>针对特殊项目专项审计及时通报，避免糊涂账、小金库的现象。在公共资源使用分配上，弱化层级管理，强化点点对接，提高分配时效性。<bbr>（七）吉林大学第一医院医生陈林姣、民盟吉林省委社会服务委员会主任于晓菲建议：加快研究新冠病毒防控和治疗措施<bbr>一是加快研究不同温度、不同湿度下新冠病毒的生长情况。二是针对有条件的室内空间、公共交通工具或直接接触的物品，定期采取高温干燥消毒措施，如热能灯光照射、烘烤等。三是总结中医经验，辩证施治，提高人体免疫力，结合西医抗病毒药物，呼吸机支持、离子体液平衡等生命支持措施治疗新冠病毒。<bbr>（八）民盟吉林省委组织部干部张金铭建议：规范排查工作<bbr>在防控疫情的居民信息调查和登记过程中，建议由政府主管部门加强对街道、社区和小区物业的规范要求，明确公民信息管理负责人，实行专人保管，确定使用权限，保护好公民个人住址、电话、身份证号等隐私，强化因信息泄露给居民造成损失的责任追究倒查机制。<bbr>（九）民盟吉林省委文化委员会委员董先鸿建议：强化隔离措施<bbr>一是建立医学观察隔离区。隔离区内单人单间，定期消毒，严格杜绝交叉感染。二是利用大数据追踪筛查重点疫区在外流动人口。通过铁路民航等订票信息掌握其行程。三是业主委员会和物业联合做好登记和隔离。<bbr>（十）退休盟员孙正文建议：在新闻中增加手语播报员，以方便有需要的观众及时准确了解疫情和相关信息。<bbr>（十一）四平市第四人民医院副院长、民盟四平市委副主委王辉建议：居家防控疫情注意鞋底消毒<bbr>在家门口放一条毛巾，每天喷洒消毒剂，进出门在毛巾上清洁鞋底。<bbr>（十二）民盟松原市委张静建议：加强智慧课堂建设及校园防控<bbr>第一，开展智慧课堂与智慧办公。通过网络直播开展教学授课，示范学校共享网络教学与作业资源。第二，做好宣传教育工作。推送抗疫典型，组织学生参与书法、绘画等形式的教育宣传活动。第三，学校做好物资采购和消毒，严肃校园监测上报工作，制定校园疫情防控细则。<bbr>（十三）四平循环经济示范区管理委员会阮波思建议：切割新型肺炎传染源<bbr>定点，定人，定车将返城、返乡人员直接送到政府指定宾馆，统一隔离。根据人员来自疫情高发区、省外区、省内区三种情况，分别隔离至不同的宾馆。如家里无其他亲人，可在家接受隔离。<bbr>（十四）缪研健康产业集团（吉林）有限公司董事长缪峰建议：推广使用无触式“小区卡点登记”小程序<bbr>一是统计各卡点出入人员姓名、身份证号、手机号、小区名称、体温，实现嵌入式查询“新型肺炎确诊患者行程查询”“城市感染患者所在小区追踪”。二是全程通过扫描二维码自主填写。三是后台工作人员每天定时对登记人员统计。<bbr>（十五）民盟四平市委财经支部黄耀胜建议：规范并促进城市集贸市场转型<bbr>强化安全生产管理，落实安全风险评估与管控措施。通过政策引导促进集贸市场批发功能和零售功能分离，逐步减少零售功能占主导的集贸市场。政府回收土地用于其他公共用途，合理规划城市郊区农产品物流设施用地。'
#text='2020年5月9日，民盟天津市委员会召开“发展智慧医疗，提高城市健康管理水平”重点课题调研座谈会。天津市政协副主席、民盟天津市委员会主委高玉葆，民盟天津市委会专职副主委兼秘书长郭维丽出席会议。研讨会上，来自天津市科技局、天津市南开医院、天津医科大学总医院、零氪科技有限公司、九安医疗电子股份有限公司等单位的盟内外专家深入研讨。围绕“发展智慧医疗，提高城市健康管理水平”重点课题的调研方向、研究重点，从加强智慧医疗的平台规范化建设、基础健康管理、智能技术临床应用、医疗数据开发的法律层面问题、破解机制体制障碍、智能医疗研发建设等方面，提出意见和建议。医疗机构和企业的专家详细介绍了医院、企业目前在智慧医疗方面的主要经验和做法。<bbr>高玉葆主委主持会议并讲话。他指出，建设智慧城市对于加快天津高质量发展、推进城市治理体系和治理能力现代化有着重要意义。特别是在新冠肺炎防控过程中，智慧医疗作用更加凸显。市委委托各民主党派市委会开展“智慧城市建设”重点考察调研，是深入贯彻落实习近平总书记网络强国重要思想和党的十九届四中全会精神的具体举措。希望大家充分认识此项调研的重要意义，充分发挥自身专业优势。他对下一步调研提出明确要求，要高站位、小切口、具体化、高质量，选取合适切入点，明确调研方向，严控时间进度，迅速组织相关力量开展市内外调研，提出的意见建议一定要切实可行，有针对性和可操作性，精准建言，提出策论，确保调研取得实效。<bbr>天津城建大学副校长王中良、河北区政协副主席田强、天津市科技局生物医药处处长王锐、天津市南开医院院长王西墨、天津医科大学总医院肺部肿瘤外科主任陈军、零氪科技有限公司副总裁杨文琳、九安医疗电子股份有限公司知识产权经理赵海珍、天津国际生物医药联合研究院研究员闫凌洲、天津汇英律师事务所主任窦立君、民盟天津市委员会调研室副主任张媛等同志参加了调研座谈会。<bbr>民盟天津市委员会高度重视中共市委委托的“加快智慧城市建设，提升大都市治理能力和水平”重点调研任务，研究确定围绕“发展智慧医疗，提高城市健康管理水平”开展调研。此前，高玉葆主委于4月29日主持召开此项课题的课题组会议。与会同志围绕当前我市智慧医疗发展的瓶颈问题和实际需求展开讨论，提出通过智慧医疗缓解大医院看病难、城乡医疗资源分配不均、医疗数据开发利用等意见和建议。郭维丽、王锐以及天津大学智能与计算学部副主任陶文源，南开大学经济学院经济系副主任李宝伟，天津商业大学经济学院副教授姜达洋等课题组成员参加会议。（张茹）<bbr>责任编辑：民盟天津市委委员会'
#text='生命重于泰山，疫情就是命令，防控就是责任。新型冠状病毒感染的肺炎疫情发生以来，习近平总书记高度重视，作出一系列重要指示，多次主持召开会议，对疫情防控工作进行研究部署。河南省委、省政府全面系统贯彻落实习近平总书记重要讲话、重要指示精神和党中央、国务院决策部署。值此防控疫情的关键时刻，农工党郑州大学委员会号召广大党员提高政治站位，按照省委、省政府的统一部署，充分发挥界别优势，积极主动参与疫情防控工作，坚决遏制疫情蔓延势头。<bbr>自疫情爆发以来，农工党郑州大学委员会广大党员放弃了春节假期，充分发挥农工党人才和智力优势，以高度的政治自觉和责任担当坚守工作岗位，积极投身到疫情防控大局中，用实际行动践行着“敬佑生命、救死扶伤、甘于奉献、大爱无疆”的精神，在重症救治、接诊排查、化验检测等战斗一线奉献着智慧和力量，全力以赴打赢这场疫情防控阻击战。<bbr>春节期间，农工党郑州大学委员会100余位医务工作者全部在临床一线坚守岗位，积极防控疫情。各支部的农工党党员临危受命，运用医疗专业特长，积极为防控治疗疫情建言献策，并立足本职工作，加强疾病预防知识宣教，做好防护和排查工作，以无私奉献、不怕牺牲的可贵品质，积极请战、不畏艰险、任劳任怨，做好疫情防控工作，守护人民群众的生命安全和身体健康。近期，在防疫抗击新型冠状病毒引起的肺炎过程中，农工党郑州大学委员会各支部进行防控知识培训4609人次，一线筛查3208人次，参与前线救治303人次，为遏制疫情发展做出了积极的贡献。<bbr>面对新型冠状病毒感染的肺炎疫情严峻形势，农工党郑州大学委员会主委、郑州大学第三附属医院院长张小安带领郑大三附院全体干部职工第一时间学习上级文件精神以及相关防控知识，安排布置工作。在除夕和大年初一带领该院相关职能部门负责人到发热门诊、预检分诊、急诊科、郑州火车站等重点部门进行查房检查，查看疫情防控工作情况，统筹安排部署相关工作，确保疫情防控工作安全高效顺利开展，通过多措并举守护好全省人民的健康。<bbr>“你们在前线作战，我同样也要为湖北出些力！”在新型冠状病毒感染的肺炎疫情爆发后，面对奋战在疫情防控前线的湖北医护人员，农工党员姜丽华教授看在眼里，急在心里，在短短时间内，她个人筹集并捐赠了价值4000元的防疫物品和药品，让真情在豫鄂医护人员的心中温暖流淌。<bbr>姜丽华是农工党郑州大学委员会副主委、三附院总支主委、郑州大学第三附属医院麻醉科的主任。这个春节，一场突如其来的疫情牵动着每个人的心。在接到医院第一次疫情通报和动员会后，她就立即在科室安排部署特殊患者应急急救措施，并准备了发热患者所需要的气管插管箱、防护服等应急物品，准备随时投入一线战斗中。<bbr>疫情来势汹汹，形势非常严峻。随着疫情进展，武汉急救物资全面告急，医疗防护物资全面告急，姜丽华主任提前预判，在1月23日就发动全家帮忙从全国各地购买医用防护用品。在武汉向全国发出医务人员防护眼镜紧缺信号后，姜丽华主任第一时间将从天津等地买到的330个护目镜寄到了最急需的武汉协和医院和湖北省人民医院，将温暖和关爱送到了抗击疫情一线。<bbr>协和医院麻醉科在接到物品后非常感动，向姜丽华主任反复表示感谢。但她说，“疫情面前，我们能做的有限，但是我们时刻与奋战在一线的医护人员心连心，做我们力所能及的事情，支援武汉！”<bbr>小处见真情，小事显大爱。姜丽华主任热心的举动，感动着科室坚守在岗位上的每一位医护人员。春节期间，在姜丽华的带领下，郑大三附院麻醉科邵勇、魏晓勇等一批农工党员和全体医护人员认真学习相关疫情防控知识，发挥医疗专业特长，立足本职工作，加强疾病预防知识宣教，制订各项防控措施和流程，加强就诊患者管理，在做好疫情防控工作的同时，安全顺利完成麻醉428例，为妇产科急诊和小儿外科急诊患者构筑了一道牢固的防线，在小小的手术间守护着人民群众的生命安全和身体健康。<bbr>党员张瑞2020年1月30日向广东省南山医学发展基金会捐款全家共计10000元。党员张宁个人出资购买100瓶500ml装的医用酒精，捐赠给郑大二附院农工党支部，党员侯飞飞2月5日捐款600元为河南省夏邑县孔庄乡辛集村购买口罩，党员陈永俊向慈善总会捐款500元，支援一线。<bbr>党员张鑫，作为校第二附属医院对外协作联络办公室主任，在宣传疫情防控上创新做法：通过各种形式宣传预防传播的重要性并演示，2020年2月1日参与两条河南广播电视台大象新闻录制的视频宣传拍摄，均被“学习强国”录用，并且取得了良好的宣传效果。<bbr>生命重于泰山，疫情就是命令，防控就是责任。在这场没有硝烟的战争中，传递着妇幼战线线上的农工党员精神的暖心小故事不断上演。随着新型冠状病毒感染的肺炎疫情不断发展，妇幼战线线上的农工党员充分发挥医疗资源优势和专业优势，以高度的政治自觉和责任担当坚守在工作岗位上，积极主动参与疫情防控工作，用实际行动践行着“敬佑生命、救死扶伤、甘于奉献、大爱无疆”的精神，在疫情一线奉献着智慧和力量，全力以赴打赢这场疫情防控阻击战。<bbr>面对新型冠状病毒感染的肺炎疫情的关键时期，妇幼战线线上的农工党员在疫情防控工作中充分展现出医者的担当和作为，以高超的医疗护理技术为疫情防控加油助力，筑起抗击新型冠状病毒感染的肺炎疫情的安全屏障，守护好全省人民群众的生命安全和身体健康。<bbr>医者仁心，满腔热血，疫情中的逆行者们，<bbr>我们万众一心，心手相牵，<bbr>没有翻不过的山，没有跨不过的坎，<bbr>一定能打赢这场疫情防控阻击战！<bbr>农工党党员、护理部主任张金燕不仅在第一时间制定详细的防控管理流程，在全院范围内进行专项查房，还每天深入临床一线，预检分诊门诊、发热门诊、火车站地区，进行疾病知识、职业防护、工作流程的现场指导，严把每个细节，努力做好疫情防控工作。<bbr>农工党党员、呼吸内科主任邵润霞教授、祁绍艳教授2月3日受商丘市卫健委委派，奔赴商丘地区开展患者病情会诊等工作。<bbr>农工党党员侯飞飞与科室30余名医护人员一起到郑州火车站进出站口进行24小时值守，对旅客进行体温检测，开展可疑病例筛查、防控知识宣教与咨询等工作。在郑州火车站进出站口，他们留下了“最美逆行者”的身影。他们没有“超人”的能力，他们只是平凡的爸爸和妈妈、丈夫和妻子、儿子和女儿……但是为了人民群众的生命安全，他们冲锋在前，守护着人民群众的身体健康。像这样发生在河南医疗卫生领域的农工党党员身上的故事还有很多很多……<bbr>农工党郑大五附院支部党员，神经内科赵幸娟教授结合自己从事臭氧治疗20多年的丰富临床经验，提出了“关于使用臭氧治疗新冠肺炎的建议”。<bbr>面对新型冠状病毒感染的肺炎疫情的严峻形势，农工党郑州大学委员会医疗战线的党员在疫情防控工作中充分展现出了医者的担当和作为，以高超的医疗护理技术为疫情防控加油助力，筑起抗击新型冠状病毒感染的肺炎疫情的坚实防线，守护好全省人民群众的生命安全和身体健康。我们相信，在中共中央的坚强领导下，在全社会的共同努力下，坚定信心、同舟共济、科学防治、精准施策，一定能够打赢疫情防控阻击战！'
#text='9月16日，由人民日报社指导，人民日报健康客户端、人民日报社健康时报主办的人民日报健康客户端上线仪式暨第四届国之名医盛典（2020年度）在线举行，发布了第四届国之名医系列榜单。来自全国98个学科（含亚学科或疾病组）的顶尖名医组成学术委员会委员参与推举，历经三月，经过学术委员会委员推荐、材料审查、社会公示、所在单位或主管部门函询、主席团评议，最终报联合主席审定等环节，共366位国之名医入选榜单。农工党广东省人民医院总支副主委罗建方、中山大学基层委员会委员李宇红光荣入选今年“国之名医·优秀风范”系列榜。<bbr>为保证榜单的权威性和公信力，在组织架构上，榜单推举由来自全国98个学科的185名学术委员组成学术委员会进行推举，学术委员会成员均是来自国家级临床专业协会、学会分会主委、候任主委、副主委，或专科排行榜居全国前十的医院党委书记、院长等。原卫生部副部长王陇德院士、北京协和医院院长赵玉沛院士、中国医师协会常务副会长董家鸿院士、复旦大学附属中山医院心内科主任葛均波院士担任学术委员会主席团联合主席。榜单设特别致敬、卓越建树、优秀风范、青年新锐四类荣誉称号，展示诊疗成就突出、患者口碑良好、科研成果显著的医生群体。同时本届特别设立“抗疫·致敬”单元，向逆行武汉抗疫一线的专家代表致敬。（办公室综合）<bbr>罗建方，1966年1月生，广东省人民医院南海医院院长，农工党广东省医卫工作委员会委员、广东省人民医院总支副主委。累计完成复杂冠脉介入手术 10000 余例，主动脉疾病介入手术 2000 余例，推动了泛血管疾病微创介入诊疗的发展以及区域内血管疾病多学科诊治的规范。临床工作中“立足心脏，关注全身”，注重患者血管疾病的个体化综合诊治。获有广东省人民医院“十佳”医德医风先进个人称号；发表 SCI 论文 30 余篇，以第一完成人获得广东省科技进步三等奖。获得专利 4 项，所研发主动脉介入器械获得欧盟 CE 认证、美国 FDA 及我国CFDA 批准。<bbr>李宇红，1968年6月生，中山大学附属肿瘤医院内科主任医师，农工党中山大学基层委员会委员。从事肿瘤内科治疗近30年，擅长消化道肿瘤和鼻咽癌的临床诊治工作。积极参与结直肠癌防治宣传活动以及对落后偏远地区的消化道肿瘤的诊疗帮扶及治疗指南宣讲活动，让更多的患者获益。主持多项科研基金，在国内外各大期刊发表SCI论文百余篇，在转移性鼻咽癌和结直肠癌的化疗方案优化和疗效预测指标探索方面取得了一定成绩，相关成果写入了国际、国内指南，为我国鼻咽癌和结直肠癌诊疗水平的提高做出了一定贡献。<bbr>农工党中央网站相关报道http://<bbr>相关阅读：第四届国之名医盛典'
#text='10月18日，九三学社内蒙古区委卓资县专家工作室启动仪式在我县卫健委举行。自治区政协副主席刘新乐、自治区政协常委、九三学社内蒙古区委副主任闫伟，内蒙古自治区肿瘤医院院长、九三学社内蒙古区委医学院委员会主任、医药专委会主任赵海平，九三学社呼和浩特市委副主席、内蒙古区委社会服务委员会主任冯小红，九三学社内蒙古区委扶贫委员会副主任寿建伟，九三学社内蒙古区委社会服务部副部长王英，市人大常委会副主任、九三学社乌兰察布市委员会主任李洁，九三学社乌兰察布市委员会副主委任慧京。县委书记王晓军，县委副书记、自治区派驻我县脱贫攻坚总队总队长李俊，副总队长王宝柱，县委常委、政府副县长刘琦，政协副主席李金星出席启动仪式。刘琦主持仪式并致欢迎辞，他指出，建立九三学社专家工作室，旨在通过基础医疗卫生机构的服务功能和网点资源，解决贫困地区群众就近诊治疾病的难题，同时为我县培养一批优秀青年人才，逐步实现“小病进社区，大病转医院，康复回社区”的“双向转诊”目标。自治区政协常委、九三学社内蒙古区委副主任闫伟介绍了“九三学社专家工作站”有关情况，九三学社内蒙古区有关负责人与我县卫健委负责人签订服务协议书。刘新乐与王晓军共同为“内蒙古九三学社卓资县专家工作站”揭牌。揭牌仪式后，一行人参观了县人民医院专家工作室与我县易地移民小区卓镇第二社区卫生服务中心，听取了相关工作人员对我县医疗技术水平和医疗资源的介绍。九三学社专家工作室的建立，充分彰显了九三学社作为民主党派的政治担当精神和社会责任意识，对于进一步提高我县医疗卫生机构服务能力和技术水平具有极大的促进作用。图文：耿亚潮编 辑：郭晓霞初 审：李 芳复 审：肖秀峰终 审：杨利军供稿邮箱：喜欢此内容的人还喜欢原标题：《我县举行九三学社内蒙古区委卓资县专家工作室启动仪式》'
# text='8月10日下午，山东大学第二医院第六批援华池医疗队启程，赴甘肃省华池县人民医院对口支援。'
# text='近日，由中国生命关怀协会与丁香园、西安交通大学、家庭生活报联合举办的「第二届中国人文品牌医疗机构、团队、个人奖项推选」活动圆满闭幕，二百多家医疗机构和个人获得嘉奖。<bbr>此次第二届「人文品牌医院、人文创新医院、人文品牌团队、人文创新团队、杰出人物、风尚人物、人文风尚案例、人文创新案例」推选活动于 2019 年 12 月举行，后因新型冠状病毒肺炎疫情顺延至 2020 年 3 月，并增设「抗疫爱心勇者」项目。<bbr>活动开展以后，得到全国各地医疗机构和医务工作者的积极响应，共计 1200 多家医疗卫生机构及个人自愿申报。经过中国生命关怀协会医院人文建设专业委员会和丁香园组织三轮评审后，<bbr>树兰(杭州)医院李兰娟院士、湖南省人民医院黄利华、柳州市妇幼保健院林忠<bbr>等十人获得年度「人文品牌杰出人物」称号。<bbr>复旦大学附属华山医院、武汉大学中南医院、香港大学深圳医院<bbr>等 120 家医院获得年度「人文品牌医院」和「人文创新医院」称号。<bbr>北京小汤山医院志愿服务队、华中科技大学同济医学院附属同济医院治心团队、中国人民解放军陆军特色医学中心人文护理学组<bbr>等 90 家学科团队获得「年度人文品牌团队」和年度「人文创新团队」称号。<bbr>常州市第一人民医院何小茜、宜宾市第二人民医院韩平<bbr>等 52 人获得年度「人文品牌风尚人物」称号。新型冠状病毒肺炎疫情期间，参与「岂曰无衣 与子同袍」活动的海内外志愿者代表王灵君、余高妍等 22 人获得「抗疫爱心勇者」称号。<bbr>西安交通大学第一附属医院「与死神掰手腕，救治全省最危重新冠肺炎患者」，镇江市第一人民医院「十五载康复爱心工程擦亮医院人文底色」上海市第一妇婴保健院「你敢说，我们就敢改， 直说 PDCA 精细化管理体系」<bbr>等 90 个案例获得年度「人文品牌案例」和年度「人文创新案例」称号。<bbr>获奖名单如下:<bbr>一、人文品牌医院<bbr>北京清华长庚医院<bbr>常州市第一人民医院<bbr>郴州市第一人民医院<bbr>成都市第五人民医院<bbr>大理白族自治州人民医院<bbr>东莞市松山湖中心医院<bbr>东营市人民医院<bbr>阜新市中心医院<bbr>复旦大学附属华山医院<bbr>富平县妇女儿童医院<bbr>广州市第一人民医院<bbr>国药东风总医院<bbr>湖南省人民医院<bbr>济宁医学院附属医院<bbr>兰州市第二人民医院<bbr>柳州市妇幼保健院<bbr>南京同仁医院<bbr>青岛大学附属医院<bbr>山东省立医院<bbr>山南市人民医院<bbr>上海交通大学医学院瑞金医院<bbr>上海市第十人民医院<bbr>上海市儿童医院<bbr>上海市同济医院<bbr>上海中医药大学附属岳阳中西医结合医院<bbr>首都医科大学附属北京儿童医院<bbr>树兰(杭州)医院<bbr>苏州市吴中人民医院<bbr>武汉大学中南医院<bbr>武汉儿童医院<bbr>西安医学院第一附属医院<bbr>西藏自治区人民政府驻成都办事处医院<bbr>咸阳市第一人民医院<bbr>香港大学深圳医院<bbr>襄阳市中西医结合医院<bbr>新泰市中医医院<bbr>邢台市第五医院<bbr>徐州医科大学附属医院<bbr>烟台毓璜顶医院<bbr>延安大学附属医院<bbr>宜宾市第二人民医院<bbr>宜宾市第四人民医院<bbr>益阳市中心医院<bbr>岳池县人民医院<bbr>浙江大学医学院附属第四医院<bbr>郑州人民医院<bbr>中国福利会国际和平妇幼保健院<bbr>中国科学技术大学附属第一医院<bbr>中国人民解放军陆军特色医学中心<bbr>自贡市第一人民医院<bbr>二、人文创新医院<bbr>安徽省第二人民医院<bbr>安徽理工大学第一附属医院淮南市第一人民医院<bbr>蚌埠医学院第二附属医院<bbr>宝鸡高新人民医院<bbr>北海市人民医院<bbr>北京陆道培医院<bbr>北京小汤山医院<bbr>北京中医药大学枣庄医院<bbr>沧州市人民医院<bbr>常德市第四人民医院<bbr>成都市第三人民医院<bbr>成都医学院第一附属医院<bbr>成武县人民医院<bbr>达川区人民医院<bbr>东莞市妇幼保健院<bbr>敦化市医院<bbr>丰城市妇幼保健院<bbr>佛山市中医院<bbr>抚顺市第四医院<bbr>阜外华中心血管病医院<bbr>复旦大学附属中山医院<bbr>复旦大学附属肿瘤医院<bbr>广西中医药大学附属瑞康医院<bbr>桂平市人民医院<bbr>汉中市中心医院<bbr>河北燕达医院<bbr>黑龙江省农垦红兴隆管理局中心医院<bbr>湖北江汉油田总医院<bbr>湖北省第三人民医院<bbr>湖南省财贸医院<bbr>淮北市妇幼保健院<bbr>黄山市人民医院<bbr>济南市皮肤病防治院<bbr>济南市人民医院<bbr>济阳区人民医院<bbr>聊城市东昌府人民医院<bbr>临洮县中医院<bbr>浏阳市中医医院<bbr>临沂市人民医院<bbr>绵阳四〇四医院<bbr>南昌大学第二附属医院<bbr>南昌市洪都中医院<bbr>南充市顺庆区人民医院<bbr>南京市口腔医院<bbr>南京医科大学附属逸夫医院<bbr>南宁市妇幼保健院<bbr>盘锦辽油宝石花医院<bbr>彭州市妇幼保健院<bbr>普洱市思茅区人民医院<bbr>青岛市市立医院<bbr>山西省儿童医院<bbr>上海计生所医院<bbr>上海市第八人民医院<bbr>上海市口腔病防治院<bbr>上海市普陀区妇婴保健院<bbr>上海中医药大学附属曙光医院<bbr>深圳平乐骨伤科医院<bbr>胜利油田中心医院<bbr>首都儿科研究所<bbr>首钢水钢总医院<bbr>四川省科学城医院<bbr>苏州市广济医院<bbr>遂宁市中医医院<bbr>天水市妇幼保健院<bbr>吐鲁番市第二人民医院<bbr>渭南市第二医院<bbr>温州市中心医院<bbr>武汉刘三屋中医骨伤医院<bbr>中国水电十三局医院<bbr>中山大学附属第七医院<bbr>周口永善医院<bbr>三、人文品牌团队<bbr>安徽医科大学第二附属医院 援鄂医疗队<bbr>北京小汤山医院 志愿服务队<bbr>北京大学深圳医院 宣传团队<bbr>北京清华长庚医院 耳鼻咽喉头颈外科<bbr>沧州市人民医院 护理部<bbr>常州市第三人民医院 感染科<bbr>常州市第一人民医院 血管外科<bbr>成都医学院第一附属医院 宣传部<bbr>重庆大学附属肿瘤医院 胖熊人文科普团队<bbr>迪庆藏族自治州人民医院 眼科<bbr>复旦大学附属中山医院 宣传科<bbr>合肥市第二人民医院 春香爱心团队<bbr>河北医科大学第二医院 产科<bbr>河南省直第三人民医院 宣传团队<bbr>华中科技大学同济医学院附属同济医院 治心团队<bbr>惠州市中心人民医院 重症医学团队<bbr>济宁医学院附属医院 医院宣传处<bbr>家庭与生活报 新媒体团队<bbr>聊城市东昌府人民医院 消化内科<bbr>柳州市妇幼保健院 宣传团队<bbr>泸州市人民医院 宣传科<bbr>南昌大学第三附属医院 宣传科<bbr>南方医科大学南方医院 护理部<bbr>南京同仁医院 团委<bbr>南京医科大学第二附属医院 宣传办<bbr>宁波市第一医院 社工部<bbr>宁德市闽东医院 宣传团队<bbr>启东市人民医院 工会<bbr>青岛大学附属医院 护理团队<bbr>庆阳市第二人民医院 宣传科<bbr>曲靖市第一人民医院 急诊科<bbr>上海健康医学院附属嘉定区中心医院 志愿者团队<bbr>上海市第一妇婴保健院 生殖免疫科<bbr>上海市金山卫镇社区卫生服务中心 安宁疗护团队<bbr>上海市杨浦区中心医院 医学人文服务团队<bbr>深圳市儿童医院 社工部<bbr>首都儿科研究所 麻醉科<bbr>树兰(杭州)医院 援鄂李兰娟院士医疗队<bbr>四川大学华西医院 芸公益团队<bbr>四川大学华西医院金堂医院 宣传科<bbr>四川省人民医院 健康管理中心<bbr>铜陵市立医院 绿马甲健康服务团队<bbr>温州市人民医院 护理部<bbr>武汉大学中南医院 宣传团队<bbr>武汉市第四医院 肾病内科团队<bbr>徐州医科大学附属医院 急诊科<bbr>兴化市妇幼保健院 孕妇学校<bbr>余姚市人民医院 马大姐团队<bbr>长治医学院附属和济医院 宣传品牌团队<bbr>中国人民解放军陆军特色医学中心 人文护理学组<bbr>四、人文创新团队<bbr>安徽省第二人民医院 药学部<bbr>安徽理工大学第一附属医院淮南市第一人民医院 宣传科<bbr>白银市第一人民医院 同馨医养院<bbr>蚌埠医学院第二附属医院 宣传团队<bbr>宝鸡高新人民医院 神经外科<bbr>北京和睦家医院 市场营销部团队<bbr>成都市第五人民医院 宣传统战部<bbr>成都市急救指挥中心 志愿服务队<bbr>东莞市妇幼保健院 志愿服务队<bbr>重庆市开州区人民医院 宣传团队<bbr>复旦大学附属华山医院 文化传播创作团队<bbr>甘肃宝石花医院 文化宣传部<bbr>甘州区妇幼保健院 妇科<bbr>高密市人民医院 客服部<bbr>固始县人民医院 感染性疾病科<bbr>广西医科大学第二附属医院 疼痛科<bbr>广西中医药大学附属瑞康医院 宣传部<bbr>广州市荔湾区骨伤科医院 西关正骨团队<bbr>广州医科大学附属第三医院 妇研所<bbr>广州医科大学附属顺德医院 健康教育讲师团<bbr>贵阳市妇幼保健院 急诊—PICU 团队<bbr>桂林市灵川县中医医院 老年病康复科<bbr>桂林医学院第二附属医院 手术室<bbr>国药东风总医院 重症医学团队<bbr>河北大学附属医院 泌尿外科<bbr>河南省肿瘤医院 护理团队<bbr>湖南省人民医院 介入血管外科<bbr>暨南大学附属第一医院 宣传科<bbr>简阳市人民医院 宣传科<bbr>江西省儿童医院 宣传科<bbr>江油市第二人民医院 志愿服务团队<bbr>醴陵市妇幼保健计划生育服务中心 产科<bbr>连云港市妇幼保健院 围产医学部<bbr>绵竹市人民医院 宣传部<bbr>南部战区总医院 心胸外科<bbr>南昌大学第二附属医院 新媒体团队<bbr>南方医科大学附属顺德医院 生命叙事健康分享团队<bbr>南京医科大学附属脑科医院 心境障碍科<bbr>南京医科大学附属逸夫医院 文化建设与发展部<bbr>南宁市第七人民医院 朱琏针灸团队<bbr>宁国市人民医院人文建设团队<bbr>平昌县人民医院 宣传科<bbr>普定县人民医院 社会服务部<bbr>厦门弘爱医院 宣传团队<bbr>山东大学第二医院 党委宣传部<bbr>上海交通大学医学院附属第九人民医院 医务社工团队<bbr>上海市奉贤区中心医院 宣传文明处<bbr>上海市普陀区中心医院 志愿者服务基地<bbr>上海市奉贤区中医医院 中医保健讲师团<bbr>上海市公共卫生临床中心 护理部<bbr>上海市普陀区人民医院 护理部<bbr>上海市长宁区新泾镇社区卫生服务中心「治未病」党员志愿者工作室<bbr>首都医科大学宣武医院 神经内科<bbr>苏州大学附属第一医院 宣传团队<bbr>渭南市中心医院 宣传科<bbr>温州市中医院 门诊部<bbr>温州医科大学附属第二医院 嗨医生工作室<bbr>吴川市妇幼保健院 宣传教育股<bbr>武汉汉阳艾格眼科医院 手术室<bbr>西安交通大学第一附属医院 护理部<bbr>西安市中心医院 眼科<bbr>西南医科大学附属中医医院 新生儿科<bbr>香港大学深圳医院 护理部<bbr>湘潭市妇幼保健院 功能科<bbr>新疆自治区人民医院皮山医院 帮扶团队<bbr>应城市人民医院 抗疫团队<bbr>镇江市第一人民医院 天使志愿服务队<bbr>郑州市中心医院 微信团队<bbr>郑州中医骨伤病医院 骨关节二科<bbr>中国科学技术大学附属第一医院 IBD 专业团队<bbr>五、杰出人物<bbr>常州市第三人民医院 徐天敏<bbr>成都市第五人民医院 雷建国<bbr>广州医科大学附属第三医院 赖永洪<bbr>湖南省人民医院 黄利华<bbr>柳州市妇幼保健院 林忠<bbr>山西长治云峰医院 徐云峰<bbr>树兰(杭州)医院 李兰娟<bbr>武汉大学中南医院 高翔<bbr>西南医科大学附属中医医院 孙同郊<bbr>郑州人民医院 郝义彬<bbr>六、风尚人物<bbr>宝石花医疗集团 张博卓<bbr>常州市第一人民医院 何小茜<bbr>常德市第四人民医院 莫艳妮<bbr>郴州市第一人民医院 首建国<bbr>敦化市医院 李传才<bbr>阜新市中心医院 杨柳<bbr>复旦大学附属华山医院 林怡<bbr>复旦大学附属中山医院 杨新梅<bbr>高台县妇幼保健院 向兴余<bbr>广东医科大学顺德妇女儿童医院 陈启康<bbr>广州医科大学附属顺德医院 王治伟<bbr>国药东风总医院 李斌<bbr>海阳市人民医院 范江华<bbr>湖南省人民医院 汪银兰<bbr>锦州市妇婴医院 徐艳<bbr>景洪市第一人民医院 段世泽<bbr>兰州市第二人民医院 于博<bbr>醴陵市中医院 肖宏韬<bbr>临邑县人民医院 张武臣<bbr>柳州市妇幼保健院 杨夏巍<bbr>弥牟镇公立卫生院 苏志<bbr>南方医科大学南方医院 宋慧娟<bbr>南京鼓楼医院集团仪征医院 范元欣<bbr>南京市职业病防治院 王桂珠<bbr>南京医科大学附属苏州科技城医院 陈峰<bbr>南宁市妇幼保健院 朱茂灵<bbr>青岛西海岸新区中心医院 丁梅<bbr>庆阳市第二人民医院 王振运<bbr>山西长治云峰医院 冯新忠<bbr>上海市浦东新区周浦医院 顾敏<bbr>上海市普陀区妇婴保健院 徐岚<bbr>上海市中医医院 罗云<bbr>首都医科大学宣武医院 凌锋<bbr>树兰(杭州)医院 邹芸<bbr>四川大学华西医院金堂医院 李琳<bbr>四川省人民医院 周晨燕<bbr>苏州市吴中人民医院 王平<bbr>吐鲁番市第二人民医院 查向东<bbr>潍坊市益都中心医院 王正玲<bbr>武汉大学中南医院 李家福<bbr>西安交通大学第一附属医院 刘昌<bbr>西安医学院第一附属医院 任天顺<bbr>香港大学深圳医院 李咏梅<bbr>新泰市中医医院 闫家平<bbr>宿迁口腔医院 张春利<bbr>阳光融和医院 周玉东<bbr>宜宾市第二人民医院 韩平<bbr>中国科学技术大学附属第一医院 刘连新<bbr>中山大学附属第六医院 陈双<bbr>宝鸡高新人民医院 孙彬<bbr>子长市人民医院 吴伟<bbr>中山市小榄人民医院 何淑明<bbr>七、抗疫爱心勇者<bbr>安徽医科大学第二附属医院 叶珺<bbr>安徽省第二人民医院 夏鹏程<bbr>成都市温江区人民医院 凌昆<bbr>东阳市横店医院 李正良<bbr>敦化市中医院 王炳强<bbr>固始县人民医院 石明仁<bbr>环县人民医院 拓学博<bbr>济南市章丘区人民医院 张帅<bbr>昆山市老年医院 谢宗渊<bbr>临沂市人民医院 秦大伟<bbr>「岂曰无衣 与子同袍」活动志愿者代表 陈飞宇<bbr>「岂曰无衣 与子同袍」活动志愿者代表 邱燕<bbr>「岂曰无衣 与子同袍」活动志愿者代表 王灵君<bbr>「岂曰无衣 与子同袍」活动志愿者代表 王诗瑶<bbr>「岂曰无衣 与子同袍」活动志愿者代表 应悦<bbr>「岂曰无衣 与子同袍」活动捐赠者代表 董德娟<bbr>「岂曰无衣 与子同袍」活动捐赠者代表 蒋善清<bbr>四川航空公司 李曼<bbr>四川航空公司 刘洋<bbr>武汉市肺科医院 杜荣辉<bbr>虾米妈咪 余高妍<bbr>仙女联盟志愿者代表 林璇<bbr>雁南飞药材群代表 贾艳艳<bbr>援鄂医疗队志愿者代表 王晶<bbr>八、人文风尚案例<bbr>北京清华长庚医院: 创新医务志愿服务 构建医学人文关怀<bbr>常州市第一人民医院:「常青藤」健康共筑行动品牌<bbr>成都大学附属医院:「爱心照护岗」的实践<bbr>成都市新都区人民医院: 香因堂，社区与医院的摆渡车<bbr>重庆大学附属肿瘤医院: 万人肿瘤科普<bbr>大理白族自治州人民医院: 人人学急救 急救为人人<bbr>东莞市妇幼保健院:「梦想医生」为患儿开出欢笑「处方」<bbr>佛山市中医院: 医疗保健学院护航生命健康<bbr>广州医科大学附属第三医院: 柔济基金救助贫困重症母婴<bbr>国药东风总医院: 宝贝别怕，我们守护你<bbr>广西中医药大学附属瑞康医院: 支援前线抗疫，做好后方关心关爱<bbr>湖南省人民医院: 人文视觉下的胸痛中心建设<bbr>华北石油管理局总医院: 通过传统文化推进人文管理构建<bbr>家庭与生活报社: 红丝带·12320 防艾青春行<bbr>柳州市妇幼保健院: 以党团文化艺术建设塑造医院人文品牌<bbr>南方医科大学中西医结合医院:「名医广东行」公益活动四年送医送技术到基层<bbr>南京医科大学附属苏州科技城医院: 让孩子浸润在医学人文的关怀中<bbr>宁波市第一医院: 欢笑进病房<bbr>厦门弘爱医院: 弘我所爱，护我健康<bbr>山东大学第二医院: 公益接力 让爱带来光明<bbr>山西省社会福利精神康宁医院: 精神科护理安全预警工作中的人文实践<bbr>上海健康医学院附属嘉定区中心医院: 叙事伦理查房 构建医患命运共同体<bbr>上海交通大学医学院附属第九人民医院:「微笑筑梦」唇腭裂患儿健康俱乐部<bbr>上海市第一妇婴保健院: 你敢说，我们就敢改，「直说」PDCA 精细化管理体系<bbr>上海市儿童医院: 打造儿童友好型医院<bbr>上海市奉贤区中心医院: 小南暖心社 暖暖的很贴心<bbr>上海市浦东新区公利医院:「蒲公英」健康科普驿站，打通健康科普「最后一公里」<bbr>上海市普陀区利群医院:「生命慈航」安宁疗护工作坊，让生死两相安<bbr>上海市杨浦区中心医院: 医校结合助力青少年生命教育<bbr>上海市长宁区新华街道社区卫生服务中心:「心」灵之窗 和谐医患<bbr>深圳市儿童医院:Vcare 关爱空间， 全方位关爱患者及医务人员<bbr>深圳市龙岗区人民医院: 我在抗疫一线，待得春江水<bbr>嵊州市人民医院: 医共体携手「邻舍+」 健康服务送到家<bbr>四川大学华西医院:「唱响华西」首届原创健康音乐大赛<bbr>天津市儿童医院: 读书·心路 & 碰撞·成长<bbr>温岭市第一人民医院: 把爱与关怀加倍传递到「抗疫医线」<bbr>武汉市普仁医院:「红马甲」医疗志愿服务<bbr>西安交通大学第一附属医院: 与死神掰手腕，救治全省最危重新冠肺炎患者<bbr>镇江市第一人民医院: 十五载「康复爱心工程」擦亮医院人文底色<bbr>郑州人民医院: 汇爱早教托育<bbr>九、人文创新案例<bbr>包头医学院第二附属医院:「杏林书香」读书会<bbr>巴彦淖尔市医院: 搭建救治生命「安全岛」<bbr>成都市郫都区人民医院: 郫都医声<bbr>成都市青白江区精神病防治院: 家居型的医院 居家型的关怀<bbr>承德市中心医院: 医者驿站<bbr>东莞市松山湖中心医院: 筑起民心「回音壁」，架起沟通「连心桥」<bbr>复旦大学附属华山医院: 全平台打造书香华山，以人文精神培育职业精神<bbr>阜新市中心医院: 将纪念建院 70 周年系列活动打造成一场「五心」文化盛宴<bbr>广西医科大学第二附属医院: 天使护航—关爱美丽孕妈妈桂林市灵川县中医医院: 你从微光中走来<bbr>高唐县人民医院: 医二代写给爸爸的信<bbr>河北医科大学第二医院: 小医入户<bbr>济南市皮肤病防治院: 用色彩描绘健康济南美丽画卷<bbr>江西省儿童医院: 遇见·陪伴<bbr>江油市第二人民医院: 职工文化月<bbr>揭阳市人民医院: 腹腔镜下宫颈环扎术圆了「母亲梦」<bbr>溧阳市人民医院: 大手牵小手 一起洗洗手<bbr>连云港市妇幼保健院: 吹响「爱·妇幼」集结号<bbr>绵竹市人民医院: 我们的「家文化」，我们的家园<bbr>南京医科大学第二附属医院:「凡星」闪耀<bbr>南京同仁医院: 解码战「疫」力量<bbr>平山县妇幼保健院: 从孙子兵法看县级妇幼系统新媒体建设运维<bbr>上海市奉贤区中医医院:" 银杏树下" 的医院人文<bbr>上海市普陀区人民医院:「青春医+行」健康服务送万家<bbr>上海市普陀区中心医院: 绘声绘影 情暖童心<bbr>上海中医药大学附属岳阳中西医结合医院: 心连心、一家亲<bbr>韶关市妇幼保健院: 四力树妇幼健康教育公益品牌<bbr>首都医科大学宣武医院: 用心， 神经外科医生沉思录<bbr>首钢水钢总医院: 构建社会心理服务体系，筑起品牌之魂<bbr>树兰(杭州)医院: 荣耀之路<bbr>四川省人民医院: 秋后的阳光<bbr>苏州大学附属第一医院:「晨间半小时」、「午间专病直通车」慢病健康知识宣教<bbr>苏州市广济医院: 创立「甦红」党建品牌 锻造「甦系」引擎燃活力<bbr>遂宁市中医医院: 重在「走心」<bbr>三门峡市中心医院: 献给出租车司机的爱<bbr>太原市中心医院: 你若盛放、蝴蝶自来<bbr>田东县中医医院: 孕妇学校开启优质助产<bbr>潍坊市妇幼保健院: 医院社会评价质量控制体系<bbr>温州市人民医院: 爱在行走<bbr>温州医科大学附属口腔医院: 为爱集结，让流动的风景线一路绽放<bbr>无锡市儿童医院: 打造有温度的门诊医疗服务体系<bbr>香港大学深圳医院: 个性化加速康复护理项目在肝胆外科的实施<bbr>焉耆县人民医院: 创新医疗服务模式，让群众共享健康红利<bbr>宜宾市第二人民医院: 早产宝宝袋鼠式护理记<bbr>应城市人民医院: 聚是一把火，散作满天星<bbr>枣庄市立医院: 医就生命温度<bbr>张家界市人民医院: 医校融合为依托， 用医学人文着力推进健康学校建设<bbr>中国福利会国际和平妇幼保健院: 给妈妈们的「音乐处方」<bbr>中国科学技术大学附属第一医院: 医院-医联体-家「纽带」式老年护理服务体系<bbr>自贡市第一人民医院: 智慧兰新 缔造完美体验<bbr>编辑: 杨玉婷<bbr>济南市章丘区人民医院<bbr>湖南省财贸医院<bbr>四川大学华西医院<bbr>西安交通大学第一附属医院<bbr>庆阳市第二人民医院<bbr>河北燕达医院<bbr>温州医科大学附属口腔医院<bbr>郴州市第一人民医院<bbr>济南市人民医院<bbr>揭阳市人民医院<bbr>惠州市中心人民医院<bbr>温州市中心医院<bbr>海阳市人民医院<bbr>包头医学院第二附属医院<bbr>南方医科大学南方医院<bbr>固始县人民医院<bbr>南京医科大学第二附属医院<bbr>青岛市市立医院<bbr>上海市第十人民医院<bbr>兰州市第二人民医院<bbr>济南市皮肤病防治院<bbr>潍坊市益都中心医院<bbr>简阳市人民医院<bbr>常州市第三人民医院<bbr>中国科学技术大学附属第一医院<bbr>长治云峰医院<bbr>曲靖市第一人民医院<bbr>温州医科大学附属第二医院<bbr>甘肃宝石花医院<bbr>湖北江汉油田总医院<bbr>东营市人民医院<bbr>咸阳市第一人民医院<bbr>山东大学第二医院<bbr>北京小汤山医院<bbr>自贡市第一人民医院<bbr>胜利油田中心医院<bbr>广西医科大学第二附属医院<bbr>临沂市人民医院<bbr>苏州科技城医院<bbr>承德市中心医院<bbr>青岛西海岸新区中心医院<bbr>南宁市第七人民医院<bbr>普洱市思茅区人民医院<bbr>聊城市东昌府人民医院<bbr>沧州市人民医院<bbr>安徽省第二人民医院<bbr>北海市人民医院<bbr>香港大学深圳医院<bbr>复旦大学附属华山医院<bbr>上海市奉贤区中医医院<bbr>厦门弘爱医院<bbr>铜陵市立医院<bbr>广州市第一人民医院<bbr>上海市普陀区中心医院<bbr>北京清华长庚医院<bbr>陆军特色医学中心<bbr>中山大学附属第六医院<bbr>吴川市妇幼保健院<bbr>益阳市中心医院<bbr>郑州人民医院<bbr>合肥市第二人民医院<bbr>江油市第二人民医院<bbr>上海市奉贤区中心医院<bbr>温州市人民医院<bbr>北京和睦家医院<bbr>首都医科大学附属北京儿童医院<bbr>溧阳市人民医院<bbr>岳池县人民医院<bbr>郑州市中心医院<bbr>苏州市吴中人民医院<bbr>上海交通大学医学院附属第九人民医院<bbr>平昌县人民医院<bbr>应城市人民医院<bbr>浙江大学医学院附属第四医院<bbr>成都大学附属医院<bbr>河北大学附属医院<bbr>嵊州市人民医院<bbr>上海市普陀区利群医院<bbr>南宁市妇幼保健院<bbr>青岛大学附属医院<bbr>江西省儿童医院<bbr>上海市儿童医院<bbr>广州市荔湾区骨伤科医院<bbr>宜宾市第二人民医院<bbr>敦化市中医院<bbr>渭南市中心医院<bbr>桂林医学院第二附属医院<bbr>国药东风总医院<bbr>潍坊市妇幼保健院<bbr>上海市口腔病防治院<bbr>暨南大学附属第一医院<bbr>重庆市开州区人民医院<bbr>湖北省第三人民医院<bbr>贵阳市妇幼保健院<bbr>太原市中心医院<bbr>醴陵市中医院<bbr>佛山市中医院<bbr>广州医科大学附属第三医院<bbr>上海市浦东新区公利医院<bbr>武汉大学中南医院<bbr>启东市人民医院<bbr>北京大学深圳医院<bbr>河南省直第三人民医院<bbr>邢台市第五医院<bbr>首都医科大学宣武医院<bbr>东阳市横店医院<bbr>广西中医药大学附属瑞康医院<bbr>郑州中医骨伤病医院<bbr>宁德市闽东医院<bbr>温岭市第一人民医院<bbr>成武县人民医院<bbr>上海市普陀区人民医院<bbr>温州市中医院<bbr>柳州市妇幼保健院<bbr>南京鼓楼医院集团仪征医院<bbr>南昌市洪都中医院<bbr>东莞市人民医院<bbr>临邑县人民医院<bbr>临洮县中医院<bbr>深圳市儿童医院<bbr>上海交通大学医学院附属瑞金医院<bbr>深圳市龙岗区人民医院<bbr>渭南市第二医院<bbr>新泰市中医医院<bbr>常州市第一人民医院<bbr>上海中医药大学附属曙光医院<bbr>常德市第四人民医院<bbr>湖南省人民医院<bbr>四川省科学城医院<bbr>彭州市妇幼保健计划生育服务中心<bbr>锦州市妇婴医院<bbr>镇江市第一人民医院<bbr>成都市第三人民医院<bbr>上海市第八人民医院<bbr>东莞市妇幼保健院<bbr>湖北民族大学附属民大医院<bbr>中国福利会国际和平妇幼保健院<bbr>山东省立医院<bbr>上海计生所医院<bbr>南昌大学第二附属医院<bbr>山东阳光融和医院<bbr>河南省肿瘤医院<bbr>上海市第一妇婴保健院<bbr>蚌埠医学院第二附属医院<bbr>三门峡市中心医院<bbr>南京同仁医院<bbr>敦化市医院<bbr>西南医科大学附属中医医院<bbr>泸州市人民医院<bbr>汉中市中心医院<bbr>上海市公共卫生临床中心<bbr>中山大学附属第七医院<bbr>复旦大学附属肿瘤医院<bbr>上海中医药大学附属岳阳中西医结合医院<bbr>烟台毓璜顶医院<bbr>连云港市妇幼保健院<bbr>成都医学院第一附属医院<bbr>丰城市妇幼保健院<bbr>广州医科大学附属顺德医院<bbr>淮南市第一人民医院<bbr>天津市儿童医院<bbr>四川省人民医院<bbr>西安医学院第一附属医院<bbr>武汉市第四医院<bbr>苏州大学附属第一医院<bbr>韶关市妇幼保健院<bbr>成都市郫都区人民医院<bbr>成都市新都区人民医院<bbr>济宁医学院附属医院<bbr>华中科技大学同济医学院附属同济医院<bbr>南京市口腔医院<bbr>阜新市中心医院<bbr>湘潭市妇幼保健院<bbr>成都市第五人民医院<bbr>张家界市人民医院<bbr>高唐县人民医院<bbr>上海市中医医院<bbr>白银市第一人民医院<bbr>安徽医科大学第二附属医院<bbr>南方医科大学中西医结合医院<bbr>复旦大学附属中山医院<bbr>抚顺市第四医院<bbr>普定县人民医院<bbr>上海市同济医院<bbr>桂平市人民医院<bbr>兴化市妇幼保健院<bbr>枣庄市立医院<bbr>武汉市肺科医院<bbr>上海市浦东新区周浦医院<bbr>高密市人民医院<bbr>巴彦淖尔市医院<bbr>中山市小榄人民医院<bbr>河北医科大学第二医院<bbr>徐州医科大学附属医院<bbr>武汉市普仁医院<bbr>长治医学院附属和济医院<bbr>成都市温江区人民医院<bbr>大理白族自治州人民医院<bbr>山西省儿童医院<bbr>深圳平乐骨伤科医院<bbr>宁波市第一医院<bbr>苏州市广济医院<bbr>绵竹市人民医院<bbr>黄山市人民医院<bbr>襄阳市中西医结合医院<bbr>延安大学附属医院<bbr>西安市中心医院<bbr>宁国市人民医院<bbr>重庆市肿瘤医院'
# text='山东大学齐鲁医院医疗专家到长清区人民医院指导工作3月27日下午，山东大学齐鲁医院麻醉科于金贵 、王焕亮两位专家到长清区人民医院院指导工作，这是加入省级麻醉医联体后，长清区人民医院与省级专家在家门口的第一次对接。'
#text='刘墨近日，西南医科大学麻醉学系主任、西南医科大学附属医院麻醉教研室主任王晓斌教授带领的麻醉学研究室喜迎捷报，其致力于快速缓解抑郁症患者自杀念头的“氯胺酮快速抗抑郁作用及机制研究”项目，一举斩获2017年度四川省科技进步奖科技进步类二等奖。10余年深入探索研究成果在国内推广应用在一台台成功的手术背后，除了主刀医生的精湛技术、手术护士和助手的默契配合外，也离不开麻醉医生台前幕后的保驾护航。多年来，在不断积累工作经验的同时，王晓斌注重学习，不断更新知识储备，积极参与新技术、新项目的研究，并逐渐找到了自己的主要研究方向：全身麻醉药物的作用及机制研究，并形成了两大研究方向和特色——“氯胺酮快速抗抑郁作用及机制研究”和“全身麻醉药物对术后认知功能影响研究”。尤其是对于“氯胺酮快速抗抑郁作用及机制研究”这一项目，王晓斌已有长达10余年的深入探索研究。“根据世界卫生组织公布的数据，目前抑郁症患者占全球人口的3%- 5%，已成为全球第二大常见病。传统的抗抑郁药起效慢、失败率高，尤其是对快速缓解重度抑郁症患者的治疗效果欠佳。研发快速、有效的新型抗抑郁药成为亟待解决的医学难题。”王晓斌表示。自2000年首次报道麻醉药氯胺酮具有快速有效抗抑郁作用以来，氯胺酮一直受到医学界的关注。2008年，在王晓斌的带领下，西南医科大学附属医院开始系统地研究这一领域，在多个方面首次系统、详实证实了氯胺酮的快速抗抑郁作用及其机制，研制出副作用更低和快速抗抑郁作用更明显的艾司氯胺酮和R-氯胺酮，一定程度弥补了目前传统抗抑郁药物起效慢、效果不理想等不足，对快速缓解抑郁症患者早期自杀理念等抑郁症状意义重大，对今后开发快速起效的抗抑郁新药具有重要理论价值。王晓斌还走出泸州，利用各种学术讲座等机会，积极将这一成果向外推广。“对于术前明确诊断为抑郁症的患者，或者因为其它疾病产生抑郁情绪的患者，我们在麻醉的过程中使用小剂量氯胺酮，能有效改善他们的抑郁症状或抑郁情绪。”王晓斌介绍，这一成果目前已推广应用到国内20余家大型综合及精神病专科医院，临床效果得到证实，社会效益显著。建立麻醉学科研平台打造优质科研团队任何个人的成功都离不开团队的支持，特别是在多学科交叉、注重团队配合的医疗领域更是如此。2009年，从美国留学归来后，王晓斌萌生了组建麻醉学科研平台的想法。后来，随着学科队伍的不断壮大，博士高学历人才的逐渐引进，麻醉学科研究生的不断增加，2013年，在王晓斌的牵头下，西南医科大学附属医院开始规划建立麻醉学专业研究室，并设立了专门场地。2015年，该研究室正式运行。近年来，王晓斌和团队先后共承担国家自然科学基金课题5项，省部级课题6项，第一主研完成省级成果3项，其中《氯胺酮的快速抗抑郁作用及机制研究》获2017年度四川省政府科技进步二等奖1项，四川省政府教学成果三等奖1项，泸州市科技进步二等奖1项，发表SCI论文30余篇，核心期刊论文80余篇。西南医科大学麻醉学科现为麻醉学专业医学硕士授权点，承担麻醉学和临床医学专业本科、麻醉学硕士研究生、国外留学生的临床教学和实习任务，先后培养了硕士研究生近100名；其麻醉学教学团队为省级教学团队，麻醉学专业为国家级特色建设专业。西南医科大学麻醉学教学团队中现有教授、主任医师3人，副教授、副主任医师17人，博士6人，硕士研究生导师8人，四川省突出贡献优秀专家1人，欧美等发达国家留学教师10余人；每年完成各类手术以及诊治检查麻醉35000余台次。在未来的日子里，王晓斌和他的麻醉学团队仍将坚守责任，并继续加强麻醉的基础研究，不断将基础研究成果转化应用到患者身上，做无声的生命保护神，为患者的手术安全提供更多安全与保障。新闻推荐红色基因教科书 ——读纪实文学《梁家河》有感近日，我怀着崇敬的心情，阅读了纪实文学《梁家河》一书，读后印象深刻，感慨万千。《梁家河》以朴素平实的语言讲述了习近平七年...四川新闻，讲述家乡的故事。有观点、有态度，接地气的实时新闻，传播四川正能量。看家乡事，品故乡情。家的声音，天涯咫尺。'
#text='刘墨近日，西南医科大学麻醉学系主任、西南医科大学附属医院麻醉教研室主任王晓斌教授带领的麻醉学研究室喜迎捷报，'
#text='菏泽市卫生局党委委员、副局长焦治萌同志●中华医学
#会麻醉学分会委员、天津市麻醉学会副主任委员、天津医科大学第二附属医院麻醉科主任、硕士生导师 吕国义教授●中华医学会麻醉学分会疼痛治疗专业委员会执行委员、上海市麻醉学会委员兼秘书、博士生导师 江伟教授●中华医学会麻醉学分会委员、山东省麻醉学会副主任委员、山东省中西医结合学会麻醉与镇痛专业委员会副主任委员、山东大学齐鲁医院麻醉科主任、 博士生导师 于金贵教授●山东省麻醉学会副主任委员、山东省中西医结合学会麻醉与镇痛专业委员会主任委员、山东中医药大学附属医院麻醉科主任、硕士生导师 苏帆教授 ●山东省麻醉学会委员、山东省中西医结合学会麻醉与镇痛专业委员会副主任委员、山东省千佛山医院麻醉科主任、博士生导师 王月兰教授●菏泽市中医院院长、党总支书记 郝敬忠同志让我们以热烈的掌声欢迎各位领导和教授的光临！'
#text='●菏泽市卫生局党委委员、副局长焦治萌同志●中华医学会麻醉学分会委员、天津市麻醉学会副主任委员、天津医科大学第二附属医院麻醉科主任、硕士生导师 吕国义教授●中华医学会麻醉学分会疼痛治疗专业委员会执行委员、上海市麻醉学会委员兼秘书、博士生导师 江伟教授●中华医学会麻醉学分会委员、山东省麻醉学会副主任委员、山东省中西医结合学会麻醉与镇痛专业委员会副主任委员、山东大学齐鲁医院麻醉科主任、 博士生导师 于金贵教授●山东省麻醉学会副主任委员、山东省中西医结合学会麻醉与镇痛专业委员会主任委员、山东中医药大学附属医院麻醉科主任、硕士生导师 苏帆教授 ●山东省麻醉学会委员、山东省中西医结合学会麻醉与镇痛专业委员会副主任委员、山东省千佛山医院麻醉科主任、博士生导师 王月兰教授●菏泽市中医院院长、党总支书记 郝敬忠同志让我们以热烈的掌声欢迎各位领导和教授的光临！'
#text='本报讯（通讯员王元 记者程守勤）援鄂的集结号再次吹响！继1月27日，安徽省滁州市首批支援武汉抗击新冠疫情医疗救护队出发之后，2月4日中午，滁州市第二批支援武汉抗击新冠疫情医疗救护队又整装出发。出征仪式在滁州市第一人民医院南区举行，滁州市卫健委党组书记、主任蒋玲，委党组成员、工会主任阮兵，滁州市第一人民医院党委书记、院长刘家珍、党委委员、副院长林宁，滁州市中西医结合医院院长龚建议等出席出征仪式，第二批支援武汉抗击新冠疫情医疗救护队6名队员参加出征仪式。滁州市卫健委党组书记、主任蒋玲首先代表市卫健委向出征的白衣战士们致以崇高的敬意，并转达了滁州市委书记张祥安亲切的问候和嘱托。蒋玲主任说，此次支援武汉抗击新冠疫情是一项光荣而又艰巨的任务、是一次难得的人生经历，希望队员们在出色完成任务的同时务必注意自身防护和安全，期待他们平安凯旋。第二批支援武汉医疗救护队队员、滁州市中西医结合医院脑病科护士陈月婷代表全体出征队员表态:“请各位领导、医院放心，我们一定不辱使命，争取出色完成任务，打赢这场没有硝烟的战役！”第二批支援武汉医疗救护队由1名滁州市第一人民医院医护人员和5名滁州市中西医结合医院医护人员组成，皆是来自呼吸科、重症医学科、脑病科、心血管科的骨干，他们将与来自全省的医护人员一道，奔赴湖北武汉抗击新型病毒感染的肺炎第一线，争分夺秒救治患者，发扬无私奉献精神，展现救死扶伤情怀。刘璟是来自滁州市第一人民医院呼吸内科一病区的一名护士，当她看到医院发出的号召以后，没有犹豫、第一时间就报了名。她告诉记者：“现在武汉抗击新冠疫情形势严峻，因为本身专业对口，而且有20年的护理工作经验，奔赴武汉能发挥自身的力量帮助病人战胜病魔。看到第一批支援武汉医疗救护队的同事在前方奋战，我作为第二批医疗队员奔赴武汉支援，感到振奋鼓舞，与他们并肩作战是我义不容辞的责任！”'
#text='11 月 3 日－4 日，山东省医师协会麻醉学医师分会三届一次常委会暨青年委员成立大会。参加会议的有本届麻醉学医师分会的 47 名常务委员以及新当选的61 名青年委员。会议邀请原山东大学齐鲁医院麻醉科主任、山东省医师协会麻醉学医师分会顾问类维富教授，泰安市中心医院副院长张开刚教授，北京大学人民医院麻醉科张欢主任参会。在召开的山东省医师协会麻醉学医师分会青年委员会成立大会上，选举出麻醉学医师分会第一届青年委员会主任委员 1 名、副主任委员 6 名和委员 61 名。宋良贞秘书长为新当选的主任委员、 副主任委员颁发了证书。新当选的主任委员苏帆教授主持召开了麻醉学医师分会青年委员会第一次全体委员会议。在山东省医师协会麻醉学医师分会第三届委员会第一次常务委员会议上，全体常务委员参加讨论，会上大家献计献策，各抒己见，就 19 项议题进行了充分而务实的讨论。新当选的青年委员会副主任委员列席了会议。学士讲座由泰安市中心医院麻醉科李胜德主任主持，麻醉学医师分会主任委员苏帆教授致词，齐鲁医院麻醉科主任类维富教授、于金贵教授分别发言，泰安市中心医院副院长张开刚教授参加了开幕式并讲话。（通讯员 曹云娇/文图）'
#text='山东省医学会麻醉学分会主任委员王月兰教授，市中心医院执行院长李良，淄博市医学会副会长兼秘书长张瑜，山东中医药大学附属医院迟永良教授等出席'
extract_info_()
#extraInfo.extrct_info(text_)
#extract_info_()
#df_set_class()
#text__='一位儿科医生抓紧时间休息。“儿科医院人满为患，孩子太可怜了，怎么解决?”昨天下午，在上海市十四届人大四次会议浦东新区全团审议时，上海市委书记韩正主动询问在场的上海市人大代表、上海市东方医院院长刘中民。这个“最热烈”的话题，不仅引起另一位代表的关心，也得到了儿科专业出身的沈晓明代表回应。很多医院没儿科“十三五”要解决在刘中民结束审议发言后，韩正书记接话说:“我们刘院长长期在卫生系统工作，很有经验。我有个问题想问问你。我在电视上看到儿科医院人满为患，孩子太可怜了。这个问题怎么解决，你有什么好办法?”“以前计划生育，一家生一个，所以医学院把儿科系都取消了，儿科医生来源就少了。第二个，儿科现在很大的问题就是儿科医生的收入很低，但其实儿科医生很辛苦，导致很多医生不愿意做了，很多儿科医生都转行了。”刘中民无奈地说道。“三级医院都应该有儿科，应该恢复起来，现在放开两孩了，未来十年相信儿科医生会很缺，三甲医院都要恢复儿科，你这个三甲医院的院长赞同不赞同?”韩正继续向刘中民发问。刘中民说:“我们很赞同，我们是有儿科的。我认为，一个是三甲医院要开设儿科，强化儿科的治疗概念，另外，对全科医生培养当中也要加强儿科的培养，让很多儿童的常见病可以在社区解决。”韩正回忆起小时候挂急诊，家里都是哪个医院近去哪个医院，“包括地段医院，都是有儿科的，可是现在很多医院就没有了。这个问题‘十三五’要解决。”他接着说:“有些新开设的医院没有儿科医生，市里要调剂一下。医生的培养有一个过程，全科医生也可以转。至于医生的收入，在同一个医院应该由医院统筹，不是说儿科的收入低大家就转行搞其他的。整容的收入高，所有人都搞整容去了，这不行。整容不是救命的事情啊!”医生收入问题应该努力解决“医院可以建，但没有医生啊!”这时候，市人大代表、浦东新区卫计委卫生监督所所长陈晓玲“抢话筒”插话，“现在小孩子都没人愿意学医了!500个高三学生，前400名都不愿意学医，为什么?刚才说了，儿科医生收入低;还有就是风险大。现在一个规培生博士毕业，第一年收入标准是3500元，加上年终奖最高是5000左右，但他做的事情跟住院医师是一样的。我们规培制度很好，但前景不乐观。”她的话，也引起现场许多代表的赞同。韩正对此指出，这是两个问题。“一个问题讲收入，首先医生的收入本身和社会之间的平衡，第二个是医院内部的平衡问题。据我了解，儿科医生在整个医院里收入是低的，而且风险大。因此医生不愿意去了，这就是医院内部的制度出了问题。”“这方面既然看到了问题，就要面对这个问题，必须回应，应当从制度上研究这个问题怎么解决，不能说以后再说。如果‘十三五’都没有回应就不应该了。”韩正认为，只要我们大家一起努力，他相信这个问题可以解决，从制度上、法律上和分配的制度上都可以逐步解决。韩正也坦率地说，当然解决是有过程的，特别是医生的培养是有过程的。“电视上看到儿童医院里的情景，每个做家长的都揪心。那么大的就诊量，而且还会有交叉传染的风险，挂一个号几个小时，孩子在医院里要呆六七个小时才可以看上门诊，医生少，看病的人希望和医生多说几句，没有看上的希望你赶紧看好就走。所以，这个问题是关系到下一代的，这个问题一定要解决。”韩正再次指出:“我们大家共同努力，这个问题是‘十三五’上海必须要解决的。”12下一页'
# print(text__)
# print("输出关系类别:")
# print(get_class_key_word(text__))
#text__
