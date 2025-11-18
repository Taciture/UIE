'''
Created on 2021/4/23
@author: 崔亿萍
'''

import pymongo
import re
import time
import sys


class Data_Dealing():
    """
       2021/4/25
       补充角色 ： 获奖嘉宾
       2021/5/6
       调整测试问题
    """

    """
       主持，致辞，发言，审评专家，点评嘉宾，颁奖嘉宾，获奖嘉宾，特邀专家，参会
    """

    words_dict = {'主持': 1,
                  '致辞': 2,
                  '发言': 3,
                  '审评专家': 4,
                  '点评嘉宾': 5,
                  '颁奖嘉宾': 6,
                  '获奖嘉宾': 7,
                  '特邀专家': 8,
                  '参会': 9
                  }
    host = "主 持|主持"
    address = "闭幕致辞|致词|致辞|致欢迎辞|致欢迎词|致开幕词"
    "发言：表示一词待定"
    speech = "发言|各抒己见|讲者|介绍|学术发言|演讲|专题讲座|主题讲座|学术讲座|总结|分享|汇报|讲话|指出|提出|要求|强调|说|呼吁|学术报告|专题报告|座谈|宣讲|讲解|高度赞扬|表示|作。。讲座|做讲座"
    "缺专家 "
    review_experts = "点评讨论专家|点评专家|专家点评|专家讨论|审评专家|专家审评|讨论专家|评委专家|专家评委|专家评审|评审专家|评审组专家"
    comment_guest = "点评|讲评|论嘉宾|评论|评选|评议|主评|对话嘉宾|互动嘉宾|讲课|评审|评委|讨论|讨论点评|讨论及总结|讨论与点评|病例讨论|讨论|答疑|讨论答疑|研讨嘉宾"
    # 颁奖 分颁奖嘉宾 和 获奖嘉宾
    "http://www.shhd.cn/sh/ArticleInfo.aspx?nid=87931"
    presenters = "颁奖|领奖"
    invited_experts = "特邀嘉宾|特邀评委|特邀荣誉专家|特邀外阜专家成员|特邀专家|特邀专家委员会主席|征询专家"

    def connect_mongo_local(self):
        client = pymongo.MongoClient("localhost", 27017)
        db = client["Doctor_Medicine_Related_DB"]
        return db

    def connect_mongo_server(self):
        uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
            'dbuser', '!qaz2wsx', '192.168.1.135', 'Doctor_Medicine_Related_DB', 'Doctor_Medicine_Related_DB')

        client = pymongo.MongoClient(uri)
        db = client.get_database("Doctor_Medicine_Related_DB")
        return db

    def deal_speech(self, content_list, doctor_name):
        role_list = []
        for doctor_content in content_list:
            # print(doctor_content)
            "先对句子以相关细的符号进行分隔（相关符号替换后）  若只有参会 则放出长句进行分隔判断（只以逗号分隔）"
            "需要按顺序排"
            doctor_name_index = doctor_content.find(doctor_name)
            if doctor_name_index - 8 < 0:
                doctor_content_ling = doctor_content[:doctor_name_index + 30]
            else:
                doctor_content_ling = doctor_content[doctor_name_index - 8:doctor_name_index + 30]
            "为颁奖单独处理的"
            doctor_content_award = doctor_content[doctor_name_index:doctor_name_index + 30]

            role = "参会"
            if re.findall(self.host, doctor_content_ling):
                role = "主持"
            elif re.findall(self.address, doctor_content_ling):
                role = "致辞"
            elif re.findall(self.speech, doctor_content):
                role = "发言"
            elif re.findall("作", doctor_content_ling) and re.findall("讲座", doctor_content_ling):  # 对 作...讲座  进行补充
                role = "发言"
            elif re.findall(self.review_experts, doctor_content):
                role = "审评专家"
            elif re.findall(self.comment_guest, doctor_content):
                role = "点评嘉宾"
            elif re.findall(self.presenters, doctor_content):
                if re.findall("领奖", doctor_content_award):
                    role = "获奖嘉宾"
                elif re.findall("颁奖", doctor_content_award) and re.findall("向|为|并|主持", doctor_content_award):
                    role = "颁奖嘉宾"
                else:
                    role = "获奖嘉宾"
            elif re.findall(self.invited_experts, doctor_content):
                role = "特邀专家"
            # print(role)
            role_list.append(role)
        return role_list

    def sort_words(self, role_list):
        num = 0
        str = ""
        for word in role_list:
            num_str = self.words_dict.get(word)
            if num == 0:
                num = num_str
                str = word
            else:
                if num_str < num:
                    num = num_str
                    str = word
        return str

    def deal_data(self):
        "本地连接"
       # db_local = self.connect_mongo_local()
        "服务器连接"
        db_server = self.connect_mongo_server()
        query = {'result_url': {'$regex': 'http'}}
        "sougou_baidu_article_society"
        "baidu_article_20210506"
        print(sys.argv[1])
        query = {'update_time':sys.argv[1]}
        #query = {'update_time':{'$regex':'2024'}}
        df = db_server['AI_RelatedPerson_Dynamic_RowData'].find(query)

        # host = "主持"
        # address = "致辞|致词"
        # speech = "发言|专题讲座|介绍|分享|学术发言|演讲"

        data_list = []
        for item in df:
            doctor_name = item['doctor_name']
            extract_content = item['extract_content']
            # print(extract_content)
            extract_content = extract_content.replace('。', '，')
            "对个别情况进行处理 "
            doctor_name_str = doctor_name + "摄"
            str_re = "带着主持人|%s" % (doctor_name_str)
            extract_content = re.sub(str_re, '', extract_content)

            "对其进行标注"
            extract_content_sign = re.sub("、|<bbr>|；", '，', extract_content)
            extract_content_sign_list = extract_content_sign.split('，')
            extract_content_sign_filter = [x for x in extract_content_sign_list if re.findall(doctor_name, x)]

            "先对句子以相关细的符号进行分隔（相关符号替换后）  若只有参会 则放出长句进行分隔判断（只以逗号分隔）"
            role_list = self.deal_speech(extract_content_sign_filter, doctor_name)

            "对其进行去重  并进行判断"
            role_list = list(set(role_list))
            "如果只有参会角色 以防漏掉 "
            if len(role_list) == 1 and "参会" in role_list:
                extract_content_list = extract_content.split('，')
                extract_content_filter = [x for x in extract_content_list if re.findall(doctor_name, x)]
                role_list = self.deal_speech(extract_content_filter, doctor_name)
                role_list = list(set(role_list))

            if len(role_list) > 1 and '参会' in role_list:
                role_list.remove('参会')
            "对活动角色的优先级进行确认"
            # print(role_list)
            role = self.sort_words(role_list)
            item['role'] = role
            if role:
                data_list.append(item)
            # print(data_list)

        "注：角色可能会有空的  如：陈明摄"
        "social_activities_one"
        "social_activities_baidu"
        'social_activities_baidu_one'
        'social_activities_baidu_all'
        'AI_RelatedPerson_Dynamic_Result_one'
        db_server['AI_RelatedPerson_Dynamic_Result'].insert_many(data_list)


if __name__ == '__main__':
    data_dealing = Data_Dealing()
    data_dealing.deal_data()
