import json, sys
from datetime import timedelta

from airflow import DAG
from airflow.providers.http.operators.http import SimpleHttpOperator
from airflow.providers.http.sensors.http import HttpSensor
from airflow.utils.dates import days_ago
sys.path.append('/opt/notebooks/notebooks/airflow/scheduler/dags')
from wechat_operator import WechatOperator
from airflow.operators.python_operator import PythonOperator
from airflow.exceptions import AirflowException

def failure_callback(context):
    dagConf = context['dag_run'].conf
    taskInst = context['task_instance']
    hour = None
    print("context:",context)
    print("log_url:", taskInst.log_url)
    print("exception",context['exception'])
    if 'hour' in dagConf:
        hour = dagConf['hour']
    else:
        hour = (taskInst.execution_date + timedelta(hours=9)).strftime('%Y-%m-%d')

    message = 'AIRFLOW TASK FAILURE TIPS:\n' \
              'DAG: {}\n' \
              'Task: {}\n' \
              'date: {}\n' \
              'Reason: {}\n' \
        .format(taskInst.dag_id,
                taskInst.task_id,
                hour,context['exception'])
    return WechatOperator(
        task_id='wechat_task',
        wechat_conn_id='wechat_robot',
        message_type='text',
        message=message,
        at_all=True,
    ).execute(context)

def success_callback(context):
    dagConf = context['dag_run'].conf
    taskInst = context['task_instance']
    print("context:",context)
    print("log_url:", taskInst.log_url)
    print("exception",context['exception'])
    hour = None
    if 'hour' in dagConf:
        hour = dagConf['hour']
    else:
        hour = (taskInst.execution_date + timedelta(hours=9)).strftime('%Y-%m-%d')

    message = 'AIRFLOW TASK SUCCESS TIPS:\n' \
              'DAG: {}\n' \
              'Task: {}\n' \
              'date: {}\n' \
        .format(taskInst.dag_id,
                taskInst.task_id,
                hour)
    return WechatOperator(
        task_id='wechat_task',
        wechat_conn_id='wechat_robot',
        message_type='text',
        message=message,
        at_all=True,
    ).execute(context)


args = {'owner': 'ai_team','on_failure_callback': failure_callback, 'on_success_callback': success_callback}


with DAG(
    dag_id='run_lookup_project',
    default_args=args,
    description='run_lookup_project',
    schedule_interval=None,
    start_date=days_ago(0),
    tags=['run_lookup_project'],
) as dag:
    
    dag.doc_md = __doc__
    
    task_download_extra = SimpleHttpOperator(
        task_id='run_lookup_project',
        http_conn_id='idata_restful_interface',
        method='GET',
        endpoint='run_lookup_project',        
        headers={"Content-Type": "application/json"},
        log_response = lambda response: response.json(),
        response_check=lambda response: response.json()['result']==True,
        dag=dag,
    )
    task_download_extra

