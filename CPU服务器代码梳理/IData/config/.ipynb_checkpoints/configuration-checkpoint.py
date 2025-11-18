#!/usr/bin/env python
# coding: utf-8
import platform
import os

def get_platform():
    return platform.platform()


def is_windows():
    return get_platform().lower().startswith("windows")

def get_mysql_server():
    if is_windows():
        return 'qdmysql.pharmbrain.com'
    else:
        return "192.168.1.25"
def get_mssql_server():
    if is_windows():
        return 'qdsqlserver.pharmbrain.com'
    else:
        return "192.168.1.137"
#         return "172.19.0.2"
    
##milvus
miluvs_server_config ={
    'server_host' : '172.17.0.1',#miluvs docker's ip
    'server_port' : '19530'#miluvs default port
}


##mysql server
ai_mysql_config={
     'server_host' : get_mysql_server(),
     'server_port' : 30036,
     'user':'platform_data',
     'password':'lM0c3dHoM$K&KmY)K',
#      'default_db':'idatapharm-ai',
     'default_db':'demo'
}

##spark
spark_config={
   'master': 'local[4]',
   'app_name': 'spark-app',
   'spark_server':'thrift://192.168.1.226:9083,thrift://192.168.1.227:9083' 
}

##mssql
ai_mssql_config={
#   'server_host' : get_mssql_server(),
#   'server_port':30379,
#   'user':'sa',
#   'password':'Pass7-ifGJCi8',
#   'default_db':'master' 
  'server_host' : get_mssql_server(),
  'server_port':1433,
  'user':'sa',
  'password':'Sap123456789',
  'default_db':'master' 
}



