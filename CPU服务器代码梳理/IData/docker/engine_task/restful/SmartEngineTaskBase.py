import requests
import json
import datetime
import time
from hashlib import md5

from config.db_util import *
from config.configuration import dev_api_config
from config.log_util import Logger
from config.time_util import TimeUtil

from model.models import ProviderEngineTaskInfo
from DataProcess import DataProcess

class SmartEngineTaskBase(object):
    """
    Decode the dataframes to the database tables. The main functions as follows:
        1) Define a common method.
        2) Call the interface and insert data.
    Args:
        task(string): The name of task.
        kwargs (dict, optional): Additional keyword arguments passed along to the specific task.
    """
    
    def __init__(self, task='Task', **kwargs):
        self.task = task
        self.db_tools = DataBaseTools()
        self.data_tools = DataProcess()
        self.config_info = self.data_tools.config_info
        self.task_info = self.data_tools.task_info
        self.visit_info = self.data_tools.visit_info
        self.user_info = self.data_tools.user_info
        self.doctor_info = self.data_tools.data_integration()
        self.result_table = ProviderEngineTaskInfo().__tablename__

        self.duration = kwargs.get("duration", 1)
        self.current_date = TimeUtil.now_day()
        self.last_date = TimeUtil.get_last_date()
        self.week_start_date,self.week_end_date = TimeUtil.get_week_date("%Y-%m-%dT%H:%M:%S.%fZ")
        self.month_start_date,self.month_end_date = TimeUtil.get_month_date("%Y-%m-%dT%H:%M:%S.%fZ")
        self.end_time = self.current_date + datetime.timedelta(days=self.duration)
        self.task_template = self.get_tasktemplate()
        self.headers = self.getToken()

    def get_tasktemplate(self):
        task_template = ProviderEngineTaskInfo().get_dict()
        task_template['created_date'] = self.current_date
        task_template['last_modified_date'] = self.current_date
        task_template['end_time'] = self.end_time
        task_template['customer_num'] = 1
        task_template['system_recommend'] = 1
        task_template['task_info_source_type'] = 'SYSTEM_RECOMMEND'
        task_template['task_info_status_type'] = 'PROGRESS'
        return task_template
    
    def write_data(self,df_source,Type='CREATETASK'):
        Logger.load_logger().info(f"write data to database by insert or update, current type is {Type}")
        try:
            if Type == 'CREATETASK':
                self.db_tools.save_data2mysql_from_df(df_source, self.result_table)
            elif Type == 'COMPLETETASK':
                _ids = '"%s"'%'","'.join(df_source["id"].astype(str).tolist())
                self.db_tools.update2mysql('update %s set `task_info_status_type` = "%s", `remark` = "%s" where `id` in (%s) ' % ( self.result_table, 'COMPLETE' , '系统自动完成任务', _ids)) 
        except Exception as e:
            Logger.load_logger('error').error('ERROR - Write Data failed with exception: %s' % e)
        
    def getToken(self):
        url = dev_api_config['token_url']
        data = dev_api_config['token_data']
        response = requests.post(url,data=data)
        response_json = json.loads(response.text)
        token_type = response_json.get('token_type')
        access_token = response_json.get('access_token')
        token = "%s %s"%(token_type,access_token)
        headers = {"accept": "*/*","authorization": token}
        return headers

    def call_task_interface(self,df_source,Type='CREATETASK'):
        Logger.load_logger().info("call_insert_task_interface")
        result_list = []
        result_dic = {}
        try:
            create_taskUrl = dev_api_config[Type]
            headers = self.getToken()
            # print(headers)
            for index,item in df_source.iterrows():
                json_data = {
                    "CREATETASK":{
                        "currencyId": item['currency_id'],
                        "recipientId": item['recipient_id'],
                        "taskDescription": item['task_description'],
                        "taskCreateTimeType": "TODAY",
                        "endTime": item['end_time'],
                        "taskType": item['task_info_type'],
                        "systemRecommend": True,
                        },
                    "COMPLETETASK":{
                        "taskInfoId": item['id'],
                        "remark": item['remark']
                        }
                    }
                time.sleep(1)
                response = requests.post(create_taskUrl, headers=headers, json=json_data[Type])
                if response.status_code == 200:
                    content = json.loads(response.content.decode("utf-8"))
                    Logger.load_logger().info(content)
                elif response.status_code == 401:
                    headers = self.getToken()
                    response = requests.post(create_taskUrl, headers=headers, json=json_data[Type])
                else:
                    Logger.load_logger('error').error(f"Request failed with response status_code:{response.status_code}.")
                result_list.append({'taskInfoId':item['id'],'res':response.status_code,'body':response.text,'data':json_data[Type]})
        except Exception as e:
            result_dic['result']=False
            result_dic['msg']='ERROR - Task failed with exception: %s' % e 
            Logger.load_logger('error').error('ERROR - Task failed with exception: %s' % e)
        result_dic['result']=True
        result_dic['msg']=result_list
        return result_dic

    def MD5(self,encrypt_string,encoding='utf-8'):
        m = md5()
        m.update(encrypt_string.encode(encoding=encoding))
        return m.hexdigest()

if __name__ == '__main__':
    task = SmartEngineTaskBase()
    task.get_tasktemplate()