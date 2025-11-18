import pandas as pd
from SmartEngineTaskBase import SmartEngineTaskBase
from config.db_util import *


class OfflineDailyVisit(SmartEngineTaskBase):
    """
    The OfflineDailyVisit inherits the SmartEngineTaskBase class and implements the corresponding tagging task. The main functions as follows:
        1) Convert database tables to pandas dataframes.
        2) Calculate and update data.
        3) Call the interface and insert data.
    Args:
        task(string): The name of task.
        kwargs (dict, optional): Additional keyword arguments passed along to the specific task.
    """

    def __init__(self, task, **kwargs):
        super().__init__(task=task, **kwargs)
        self.kpi = self.config_info[(self.config_info['second_config_name']=='拜访频次') & (self.config_info['config_name']=='每月线下拜访')].loc[:,['tag_name','config_value']]
        self.kpi = self.kpi.rename(columns={'tag_name': 'hcp_type','config_value':'kpi'})
        self.block_call = self.config_info[(self.config_info['second_config_name']=='线下拜访触发条件') & (self.config_info['config_name']=='电话未接通')].config_value.values[0]

    def trigger_task(self,df_source):
        return df_source['nums_offline_success_monthly'] < df_source['kpi'] and df_source['block_call'] >= int(self.block_call) and df_source['monthly_visit_task'] == 0
    
    def create_tasks(self):
        df_result = None
        if not self.doctor_info.empty:
            doctor_info = self.doctor_info.fillna({'hcp_type':'中潜','block_call':0,'nums_offline_success_monthly':0,'monthly_visit_task':0})
            self.kpi['kpi'] = self.kpi['kpi'].astype('int')
            doctor_info = doctor_info.merge(self.kpi,on='hcp_type',how='inner')
            df_source = doctor_info[doctor_info.apply(self.trigger_task, axis=1)]
            df_source = df_source.loc[:,['username','doctor_id','recipient_id']].drop_duplicates()
            result_list = []
            task_template = self.task_template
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
                task_template['task_description'] = '您有一个线下拜访任务, 请及时完成。'
                task_template['task_info_type'] = self.task
                result_list.append(task_template.copy())
            df_result = pd.DataFrame(result_list)
        return df_result

    def update_tasks(self):
        visit_info = self.visit_info[self.visit_info['visit_type']=='线下拜访']
        visit_info['visit_time'] = pd.to_datetime(visit_info['visit_time'],errors='ignore')
        visit_info['visit_time'] = visit_info['visit_time'].dt.date
        visit_info = visit_info.loc[:,['owner_id','created_by','visit_time']].drop_duplicates()
        visit_info = visit_info.rename(columns={'owner_id': 'currency_id','created_by':'username','visit_time':'end_time'})
        task_info = self.task_info[(self.task_info['task_info_source_type']=='SYSTEM_RECOMMEND') & (self.task_info['task_info_status_type']=='PROGRESS') & (self.task_info['task_info_type']==self.task)]
        task_info['end_time'] = pd.to_datetime(task_info['end_time'],errors='ignore')
        task_info['end_time'] = task_info['end_time'].dt.date

        user_info = self.user_info.loc[:,['username','id']]
        user_info = user_info.rename(columns={'id': 'recipient_id'})
        task_info = task_info.merge(user_info,on='recipient_id',how='inner')

        df_result = task_info.merge(visit_info,on=['currency_id','username','end_time'],how='inner')
        df_result['task_info_status_type'] = 'COMPLETE'
        df_result['remark'] = '系统自动完成任务'
        return df_result

if __name__ == '__main__':
    task = OfflineDailyVisit('OFFLINE_VISIT')
    task.create_tasks()
    # task.update_tasks()