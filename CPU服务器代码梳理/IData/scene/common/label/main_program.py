import pymongo
import sys,os 
# 设置包引用路径
sys.path.append('/opt/notebooks/notebooks/IData')
#引入公用包
from db_util import *
import argparse
from tqdm import tqdm
from doctor_academic_label import DoctorTecherLabel
from doctor_association_post import Doctor_Association
from doctor_administration_position import DoctorSearchInfoLabel
from doctor_title import DoctorTitle
from doctor_work_label import DoctorWorkLabel
from doctor_period_post import Doctor_Periodical
from doctor_academic_experience import DoctorAcademicLabel
from doctor_award import DoctorAward

parser = argparse.ArgumentParser()

mapping_dict = {'学术头衔':{'status':'academic_title_status','output_table':'AI_tag_academic_title'},
                '师生关系':{'status':'teastu_relation_status','output_table':'AI_tag_teastu_relation'},
                '行政职务':{'status':'administrative_post_status','output_table':'AI_tag_administrative_post'},
                '学业经历':{'status':'academic_experience_status','output_table':'AI_tag_academic_experience'},
                '工作经历':{'status':'work_experience_status','output_table':'AI_tag_work_experience'},
                '协会':{'status':'association_post_status','output_table':'AI_tag_association_post'},
                '期刊':{'status':'periodical_post_status','output_table':'AI_tag_periodical_post'},
                '获奖经历':{'status':'awards_status','output_table':'AI_tag_awards'}}

# yapf: disable
parser.add_argument("--label_type", default=None, type=str, help="The label type where the main_program will be run.")
parser.add_argument("--query_time", default=None, type=str, help="The update time from data table.")
parser.add_argument("--limit_num", default=None, type=int, help="Max size per runing.")
args = parser.parse_args()
# yapf: enable

class Main_Process():
    def __init__(self,label_type,query_time,limit_num):
       self.db_tools = DataBaseTools()
    
       self.chunksize = 100000
       self.input_table = "AI_doctor_info"
       self.predict_table = "AI_label_extraction_result"
       self.output_table = mapping_dict[label_type]['output_table']
       self.status = mapping_dict[label_type]['status']

       query = "select id,pract_experien,update_time from %s where %s is null" % (self.input_table,self.status)
       self.process_query = "%s and update_time regexp '%s'" % (query,query_time) if query_time else query
       self.query = "%s order by id limit %s" % (self.process_query,limit_num) if limit_num else self.process_query

    
    def save_table_update_status(self,label_type,df_source,df_result):
        source_ids = df_source["id"].drop_duplicates().astype(str).tolist()
        result_ids = df_result["id"].drop_duplicates().astype(str).tolist()
        diff_ids = list(set(source_ids).difference(set(result_ids)))
        self.db_tools.update2mysql('delete from %s where id in (%s)' % (self.output_table, '"%s"'%'","'.join(result_ids)))
        self.db_tools.save_data2mysql_from_df(df_result, self.output_table)
        self.db_tools.update2mysql('update %s set %s = %s where id in (%s)' % (self.input_table, self.status,'1' , '"%s"'%'","'.join(result_ids)))
        self.db_tools.update2mysql('update %s set %s = %s where id in (%s)' % (self.input_table, self.status,'-1', '"%s"'%'","'.join(diff_ids)))
        print(f"{label_type}: This batch({self.chunksize}) has been completed, {len(result_ids)} rows were extracted.")
    
def process(label_type,query_time,limit_num):
    print(f"processing label_type: {label_type}, query_time: {query_time}, limit_num: {limit_num}")
    main_process = Main_Process(label_type,query_time,limit_num)
    df = main_process.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=main_process.query)
    list_df = [df[i:i+main_process.chunksize] for i in range(0, len(df), main_process.chunksize)]

    for df_source in tqdm(list_df):
        if label_type == '获奖经历':
            "执行获奖经历标签 --算法包"
            doctoraward = DoctorAward()
            df_result = doctoraward.process(df_source)

        elif label_type == '师生关系':
            "执行师生关系标签 --算法包"
            doctortecherlabel = DoctorTecherLabel()
            df_result = doctortecherlabel.process_tea_and_stu(df_source)

        elif label_type == '学业经历':
            "执行毕业院校标签  --算法包"
            doctoracademiclabel = DoctorAcademicLabel()
            df_result = doctoracademiclabel.process(df_source)

        elif label_type == '协会':
            "执行协会标签 --样本集大"
            doctorassociationinfolabel = Doctor_Association()
            df_result = doctorassociationinfolabel.get_result(df_source,main_process.process_query)

        elif label_type == '行政职务':
            "执行学术成就、行政职务 "
            doctorsearchinfolabel = DoctorSearchInfoLabel()
            df_result = doctorsearchinfolabel.process(df_source)

        elif label_type == '学术头衔':
            "执行学术头衔"
            doctortitle = DoctorTitle()
            df_result = doctortitle.process(df_source)

        elif label_type == '工作经历':
            "执行工作经历的标签 --算法包"
            doctorworklabel = DoctorWorkLabel()
            df_result = doctorworklabel.process(df_source)
            
        elif label_type == '期刊':
            "执行学术期刊的标签 --样本集大"
            doctorperiodinfolabel = Doctor_Periodical()
            df_result = doctorperiodinfolabel.get_result(df_source,main_process.process_query)
        else:
            print('参数不匹配')
        
        if not df_result.empty:
            main_process.save_table_update_status(label_type,df_source,df_result)

    if label_type in ('协会','期刊'):
        main_process.db_tools.update2mysql("update %s set sign = 'Y' where label = '%s' and update_time = '%s'" % (main_process.predict_table,label_type,query_time))


if __name__ == '__main__':
    label_type,query_time,limit_num = args.label_type,args.query_time,args.limit_num
    if not label_type:
        label_types = [i for i in mapping_dict.keys()]
        for label_type in label_types:
            process(label_type,query_time,limit_num)
    else:
        process(label_type,query_time,limit_num)




