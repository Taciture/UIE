import json
from datetime import timedelta

from airflow import DAG
from airflow.providers.http.operators.http import SimpleHttpOperator
from airflow.providers.http.sensors.http import HttpSensor
from airflow.utils.dates import days_ago
args = {'owner': 'ai_team'}

with DAG(
    dag_id='extract_doctor_association',
    default_args=args,
    description='extract_doctor_association',
    schedule_interval=None,
    start_date=days_ago(0),
    tags=['extract_doctor_association'],
) as dag:


    # dag = DAG(
    #     dag_id='download_attach_extra',
    #     default_args={
    #         'retries': 1,
    #         'retry_delay': timedelta(minutes=5),
    #     },
    #     tags=['download_extract'],
    #     start_date=days_ago(2),
    # )

    dag.doc_md = __doc__

    # task_post_op, task_get_op and task_put_op are examples of tasks created by instantiating operators
    # [START howto_operator_http_task_post_op]
    task_download_extra = SimpleHttpOperator(
        task_id='extract_doctor_association',
        http_conn_id='idata_restful_interface',
        method='GET',
        endpoint='extract_doctor_association/NEW_HP',        
        headers={"Content-Type": "application/json"},
        response_check=lambda response: response.json()['result'] == True,
        dag=dag,
    )

    # [END howto_operator_http_task_del_op]
    # [START howto_operator_http_http_sensor_check]
#     task_http_sensor_check = HttpSensor(
#         task_id='http_sensor_check',
#         http_conn_id='idata_restful_interface',
#         endpoint='',
#         request_params={},
#         method='GET',
#         response_check=lambda response: "httpbin" in response.sta,
#         poke_interval=5,
#         dag=dag,
#     )
    # [END howto_operator_http_http_sensor_check]
    #task_http_sensor_check >> task_download_extra
    task_download_extra 