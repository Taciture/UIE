import pandas as pd

from config.db_util import *
from config.time_util import TimeUtil
from config.log_util import Logger
from model.models import *
from IPython.display import display


class DataProcess(object):
    """
    The Taskflow could convert the database tables to pandas dataframes, and calculate the Data. The main functions as follows:
        1) Convert database tables to pandas dataframes.
        2) Calculate and update data.
    Args:
        TODO
        kwargs (dict, optional): Additional keyword arguments passed along to the specific task.
    """

    
    def __init__(self):
        self.db_tools = DataBaseTools()
        self.key_tag = ['医生类别','拜访渠道偏好','合作意愿度','认知观念阶段']
        self.visit_type = ['电话拜访','线下拜访']
        self.current_date = TimeUtil.now_day()
        self.last_date = TimeUtil.get_last_date()
        self.week_start_date,self.week_end_date = TimeUtil.get_week_date()
        self.month_start_date,self.month_end_date = TimeUtil.get_month_date()

        self.classes = [ProviderDoctorInfo,ProviderSystemUserInfo,ProviderDoctorVisit,ProviderTaskInfo,ProviderDoctorActionInfo,\
                ProviderDoctorChannel,ProviderDoctorChannelConfig,ProviderDoctorTagGroup,ProviderDoctorTagTerm,ProviderDoctorCustomerTag,ProviderEngineTaskConfig]
        
        self.doctor_info = self.get_dataframe('provider_doctor_info')
        self.user_info = self.get_dataframe('provider_system_user_info')
        self.task_info = self.get_dataframe('provider_task_info')
        self.customer_tag = self.get_dataframe('provider_doctor_customer_tag')
        self.tag_group = self.get_dataframe('provider_doctor_tag_group')
        self.tag_term = self.get_dataframe('provider_doctor_tag_term')
        self.doctor_channel = self.get_dataframe('provider_doctor_channel')
        self.channel_config = self.get_dataframe('provider_doctor_channel_config')
        self.visit_info = self.get_dataframe('provider_doctor_visit')
        self.action_info = self.get_dataframe('provider_doctor_action_info')
        self.config_info = self.get_dataframe('provider_engine_task_config')

    def get_dataframe(self,table):
        '''
        Initializes the database table.
        TODO: Load data from the script.
        '''
        Logger.load_logger().info(f"Initializes the dataframe from database table [{table}]")
        query = f"select * from {table}"
        df_result = pd.DataFrame()
        
        for class_ in self.classes:
            if table == class_().__tablename__:
                df_result = class_().get_dataframe()

        try: 
            # df_result = self.db_tools.load_data2df_from_mysql(connect_type='sqlalchemy', sql=query)
            df_result = self.db_tools.load_data2df_from_mysql(connect_type='pymysql', sql=query)
        except Exception as e:
            Logger.load_logger('error').error(e)
        # print(df_result)
        return df_result

    def tag_view(self):
        '''
        Integrate the tag information.
        '''
        tag_group = self.tag_group.loc[:,['id','group_name']]
        tag_group = tag_group.rename(columns={'id': 'tag_group_id'})

        tag_term = self.tag_term.loc[:,['id','term_value','tag_group_id']]
        tag_term = tag_term.rename(columns={'id': 'tag_term_id'})

        customer_tag = self.customer_tag.loc[:,['created_by','owner_id','tag_term_id','last_modified_date']]
        customer_tag = customer_tag.rename(columns={'created_by': 'username','owner_id':'doctor_id'})

        tag_tmp = tag_group.merge(tag_term, on='tag_group_id',how='inner')
        tag_tmp = customer_tag.merge(tag_tmp, on='tag_term_id',how='left')
        # 统计标签皆为单选标签, 按照时间降序取最新打的统计标签
        tag_tmp = tag_tmp[tag_tmp.groupby(['doctor_id','username','group_name'])['last_modified_date'].rank(method="first", ascending=False)==1]
        # to get the doctor type
        tag_hcpType = tag_tmp[tag_tmp.group_name=='医生类别']
        tag_hcpType = tag_hcpType.rename(columns={"term_value": "hcp_type"}).loc[:,['doctor_id','username','hcp_type']]
        # to check whether the tag is complete
        tag_integrity = tag_tmp[tag_tmp['group_name'].isin(self.key_tag)]
        tag_integrity = pd.pivot(tag_integrity, index=['doctor_id','username'], columns='group_name', values='term_value').reset_index()
        tag_integrity['tag_integrity'] = tag_integrity.apply(lambda x: 0 if x.isnull().any() else 1, axis=1)
        tag_integrity = tag_integrity.loc[:,['doctor_id','username','tag_integrity']]

        df_result = tag_tmp[['doctor_id','username']].drop_duplicates()
        df_result = df_result.merge(tag_hcpType,on=['username','doctor_id'],how='left').merge(tag_integrity,on=['username','doctor_id'],how='left')
        df_result_reset = df_result.reset_index(drop=True)
        return df_result_reset
    
    def channel_view(self):
        '''
        Integrate the chanenl information to get the doctor phone. 
        '''
        doctor_channel = self.doctor_channel.loc[:,['doctor_id','channel_value','doctor_channel_config_id','last_modified_date']]

        channel_config = self.channel_config.loc[:,['id','channel_code']]
        channel_config = channel_config.rename(columns={'id': 'doctor_channel_config_id'})

        channel_tmp = doctor_channel.merge(channel_config, on='doctor_channel_config_id',how='inner')
        channel_view = channel_tmp.query("channel_code=='MOBILE' and channel_value != ''")
        channel_view = channel_view[channel_view.groupby(['doctor_id'])['last_modified_date'].rank(method="first", ascending=False)==1]
        channel_view = channel_view.rename(columns={"channel_value": "phone"})
        df_result = channel_view.loc[:,['doctor_id','phone']]
        df_result_reset = df_result.reset_index(drop=True)
        return df_result_reset
    
    def visit_view(self):
        '''
        Calculate recent visits and Yesterday's visit record. 
        '''
        visit_info = self.visit_info.loc[:,['id','visit_type','owner_id','owner_type','visit_time','created_by','visit_result','visit_duration']]
        visit_tmp = visit_info.rename(columns={'owner_id': 'doctor_id','created_by':'username'})
        visit_tmp['day_visit']= 0
        visit_tmp['nums_call_success_weekly']= 0
        visit_tmp['nums_offline_success_monthly']= 0
        visit_tmp_reset = visit_tmp.reset_index(drop=True)
        df_result = visit_tmp_reset.groupby(['username','doctor_id'], group_keys=False, as_index=False)\
                             .apply(lambda x: pd.Series(dict(
                                    day_visit=(x['id'][(x['visit_time'].dt.date == self.last_date) & (x['visit_type'].isin(self.visit_type))]).nunique(),
                                    nums_call_success_weekly=(x['id'][(x['visit_type'] == '电话拜访') & (x['visit_time'].dt.date >= self.week_start_date) & (x['visit_time'].dt.date < self.week_end_date)]).nunique(),
                                    nums_offline_success_monthly=(x['id'][(x['visit_type'] == '线下拜访') & (x['visit_time'].dt.date >= self.month_start_date) & (x['visit_time'].dt.date < self.month_end_date)]).nunique()))).reset_index(drop=True)
        df_result['day_visit'] = df_result['day_visit'].apply(lambda x: 1 if x>=1 else 0)
        df_result = df_result.loc[:,['doctor_id','username','day_visit','nums_call_success_weekly','nums_offline_success_monthly']]
        df_result_reset = df_result.reset_index(drop=True)
        return df_result_reset

    def call_view(self):
        '''
        Calculate recent block calls.
        '''
        visit_info = self.visit_info.loc[:,['id','visit_type','owner_id','owner_type','visit_time','created_by','visit_result','visit_duration']]
        visit_info = visit_info.rename(columns={'owner_id': 'doctor_id','created_by':'username'})

        call_tmp = visit_info.query("visit_type=='电话拜访'").copy()
        call_tmp['block_call']=''
        if not call_tmp.empty:
            call_tmp = call_tmp.sort_values(['doctor_id','username','visit_time'],ascending=[True,True,False])
            call_tmp['tag'] = call_tmp['visit_result'].apply(lambda x: 1 if x=='成功沟通' else 0)
            call_tmp = call_tmp[(call_tmp.groupby(['doctor_id','username'])['tag'].rank(method='dense')==1) & (call_tmp['tag']==0)]
            call_tmp = call_tmp.groupby(['doctor_id','username'],group_keys=False,as_index=False).apply(lambda x: pd.Series(dict(block_call=(x['id']).nunique())))
        df_result = call_tmp.loc[:,['doctor_id','username','block_call']]
        df_result_reset = df_result.reset_index(drop=True)
        return df_result_reset  

    def task_view(self):
        '''
        Check whether self-task exists.
        '''
        task_info = self.task_info.loc[:,['id','task_info_type','task_description','currency_id','recipient_id','end_time','task_info_status_type','system_recommend']]
        task_info = task_info.rename(columns={'currency_id': 'doctor_id'})
        task_info['self_task'] = 0
        task_info['weekly_phone_task'] = 0
        task_info['monthly_visit_task'] = 0
        df_result = task_info.groupby(['doctor_id','recipient_id'], group_keys=False,as_index=False).apply(lambda x:pd.Series(dict(
            self_task=(x['id'][(x['system_recommend']!='1') & (x['task_info_status_type']=='PROGRESS')]).nunique(),
            weekly_phone_task=(x['id'][(x['task_info_type'] == 'PHONE_VISIT') & (x['end_time'].dt.date >= self.week_start_date) & (x['end_time'].dt.date < self.week_end_date) & (x['task_info_status_type']=='PROGRESS')]).nunique(),
            monthly_visit_task=(x['id'][(x['task_info_type'] == 'OFFLINE_VISIT') & (x['end_time'].dt.date >= self.month_start_date) & (x['end_time'].dt.date < self.month_end_date) & (x['task_info_status_type']=='PROGRESS')]).nunique(),
            )))
        df_result['self_task'] = df_result['self_task'].apply(lambda x: 1 if x>=1 else 0)
        df_result = df_result.loc[:,['doctor_id','recipient_id','self_task','weekly_phone_task','monthly_visit_task']]
        df_result_reset = df_result.reset_index(drop=True)
        return df_result_reset
        

    def data_integration(self):
        '''
        Generate the task main data.
        '''
        user_info = self.user_info.loc[:,['username','id']]
        user_info = user_info.rename(columns={'id': 'recipient_id'})
        doctor_main = self.doctor_info.loc[:,['doctor_id','cover_illness_sales']]
        doctor_main['username'] = doctor_main['cover_illness_sales'].fillna('').map(lambda x:x.split(';'))
        task_main = doctor_main.explode('username')
        task_main = task_main.merge(user_info,on='username',how='inner')
        task_main = task_main.drop('cover_illness_sales',axis=1)

        tag_info = self.tag_view()
        channel_info = self.channel_view()
        call_info = self.call_view()
        visit_info = self.visit_view()
        task_info = self.task_view()
        df_result = task_main.merge(tag_info,on=['username','doctor_id'],how='left')\
                             .merge(channel_info,on=['doctor_id'],how='left')\
                             .merge(call_info,on=['username','doctor_id'],how='left')\
                             .merge(visit_info,on=['username','doctor_id'],how='left')\
                             .merge(task_info,on=['recipient_id','doctor_id'],how='left')
        # print(df_result[df_result['doctor_id']=='4b94a96d8dae074ecd626ca37641ad55'].to_string())
        return df_result

if __name__ == '__main__':
    process = DataProcess()
    process.data_integration()
    # process.tag_view()
    # process.channel_view()
    # process.call_view()
    # process.visit_view()
    # process.task_view()