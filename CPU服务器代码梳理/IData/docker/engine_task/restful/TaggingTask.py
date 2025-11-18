import pandas as pd
import numpy as np

import datetime
import time
import re

from SmartEngineTaskBase import SmartEngineTaskBase
from config.db_util import *



class TaggingTask(SmartEngineTaskBase):
    """
    The TaggingTask inherits the SmartEngineTaskBase class and implements the corresponding tagging task. The main functions as follows:
        1) Convert database tables to pandas dataframes.
        2) Calculate and update data.
        3) Call the interface and insert data.
    Args:
        task(string): The name of task.
        kwargs (dict, optional): Additional keyword arguments passed along to the specific task.
    """

    def __init__(self, task, **kwargs):
        super().__init__(task=task, **kwargs)

    def trigger_task(self,df_source):
        return df_source['day_visit'] == 1 and df_source['tag_integrity'] == 0
    
    def complete_task(self,df_source):
        return df_source['tag_integrity'] == 1
    
    def create_tasks(self):
        doctor_info = self.doctor_info.fillna({'tag_integrity':0,'day_visit':0})
        df_source = doctor_info[doctor_info.apply(self.trigger_task, axis=1)]
        df_source = df_source.loc[:,['username','doctor_id','recipient_id']].drop_duplicates()
        result_list = []
        task_template = self.task_template.copy()
        for index,item in df_source.iterrows():
            username = item['username']
            doctor_id = item['doctor_id']
            recipient_id = item['recipient_id']
            id_str = username + doctor_id + str(self.current_date) + self.task
            task_template['id'] = self.MD5(id_str)
            task_template['created_by'] = username
            task_template['last_modified_by'] = username
            task_template['create_user_id'] = recipient_id
            task_template['currency_id'] = doctor_id
            task_template['recipient_id'] = recipient_id
            task_template['task_description'] = '您有一个打标签任务, 请及时完成。'
            task_template['task_info_type'] = self.task
            result_list.append(task_template.copy())
        df_result = pd.DataFrame(result_list)
        return df_result

    def update_tasks(self):
        df_source = self.doctor_info[self.doctor_info.apply(self.complete_task, axis=1)]
        df_source = df_source.loc[:,['doctor_id','recipient_id']].drop_duplicates()
        task_info = self.task_info[(self.task_info['task_info_source_type']=='SYSTEM_RECOMMEND') & (self.task_info['task_info_status_type']=='PROGRESS') & (self.task_info['task_info_type']==self.task)]
        df_result = task_info.merge(df_source,on=['doctor_id','recipient_id'],how='inner')
        df_result['task_info_status_type'] = 'COMPLETE'
        df_result['remark'] = '系统自动完成任务'
        return df_result

if __name__ == '__main__':
    task = TaggingTask('TAG_TASK')
    # task.create_tasks()
    # task.update_tasks()
    