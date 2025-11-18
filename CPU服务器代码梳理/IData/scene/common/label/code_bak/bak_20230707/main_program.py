import pymongo
import sys

from doctor_academic_label import DoctorTecherLabel
from doctor_association_post import Doctor_Association
from doctor_search_info_Label import DoctorSearchInfoLabel
from doctor_title import DoctorTitle
from doctor_work_label import DoctorWorkLabel
from doctor_period_post import Doctor_Periodical
from doctor_academic_year_state_label import DoctorAcademicLabel

class Main_Process():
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

    def print_help(self):
        print("usage: python mongodb2hive_auto.py <command> [options] [args]")
        print("Available commands:")
        print("    -import   Mongodb data imported into hive database ")

if __name__ == '__main__':

    main_process = Main_Process()

    if len(sys.argv) < 2:
        main_process.print_help()
    else:
        connect_sign = int(sys.argv[1])
        query_time = sys.argv[2]
        label_type = sys.argv[3]
        limit_num = int(sys.argv[4])
        skip_num = int(sys.argv[5])

    if connect_sign == 0:
       db = main_process.get_mongodb_conn_local()   #本地连接
    elif connect_sign == 1:
       db = main_process.get_mongodb_conn_server()  #外网服务器连接
    else:
       db = main_process.get_mongodb_conn_inner_server()   #内网服务器连接

#     input_table = "algorithm_doctor_info"  # 输入表
    input_table = "algorithm_doctor_info"  # 输入表
    query = {'update_time': {'$regex':'%s'%query_time}}  # 输入表条件
#     query = {}
    if label_type == '学术标签':
        "执行学术标签"
        doctoracademiclabel = DoctorTecherLabel()
        output_table = "AI_algorithm_result_academic_label"  # 结果表
        doctoracademiclabel.process_academic_label(input_table=input_table, query = query, output_table = output_table,
                                                   db=db, limit_num=limit_num, skip_num=skip_num)
    elif label_type == '师生关系':
        "执行师生关系标签 --算法包"
        doctortecherlabel = DoctorTecherLabel()
        output_table = "AI_algorithm_result_teastu_relation"
        doctortecherlabel.process_tea_and_stu4mongodb(input_table=input_table,query = query,output_table = output_table
                                                        ,db=db,limit_num=limit_num,skip_num=skip_num)
    elif label_type == '毕业院校':
        "执行毕业院校标签  --算法包"
        doctoracademiclabel = DoctorAcademicLabel()
        output_table = "AI_algorithm_result_graduate_school"
        doctoracademiclabel.process_academy4mongodb(input_table=input_table,query = query,output_table = output_table
                                                    ,db=db,limit_num=limit_num,skip_num=skip_num)
    elif label_type == '协会':
        "执行协会标签 --样本集大"
        doctorassociationinfolabel = Doctor_Association(query=query)
        output_table = "AI_algorithm_result_association"
        doctorassociationinfolabel.get_result()
        
    elif label_type == '行政职务':
        "执行学术成就、行政职务 "
        doctorsearchinfolabel = DoctorSearchInfoLabel()
        output_table = "AI_algorithm_result_administrative_post"
        doctorsearchinfolabel.process(input_table=input_table,query = query,output_table = output_table
                                                    ,db=db,limit_num=limit_num,skip_num=skip_num)
    elif label_type == '学术头衔':
        "执行学术头衔"
        doctortitle = DoctorTitle()
        output_table = "AI_algorithm_result_academic_title"
        doctortitle.process(input_table=input_table,query = query,output_table = output_table
                                               ,db=db,limit_num=limit_num,skip_num=skip_num)
    elif label_type == '工作经历':
        "执行工作经历的标签 --算法包"
        doctorworklabel = DoctorWorkLabel()
        output_table = "AI_algorithm_result_work_experience"
        doctorworklabel.process_academy4mongodb(input_table=input_table,query = query,output_table = output_table
                                               ,db=db,limit_num=limit_num,skip_num=skip_num)
    elif label_type == '期刊':
        "执行学术期刊的标签 --样本集大"
        doctorperiodinfolabel = Doctor_Periodical(query=query)
        output_table = "AI_algorithm_result_periodical_post"
        doctorperiodinfolabel.get_result()
    else:
        print('参数不能为空')



