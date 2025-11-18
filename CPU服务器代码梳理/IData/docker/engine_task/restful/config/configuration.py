#!/usr/bin/env python
# coding: utf-8

## dev token
dev_api_config={
    'token_url':'https://qdkeycloak.pharmbrain.com/auth/realms/demo/protocol/openid-connect/token',
    "token_data":{"username":"qddemo","grant_type":"password","client_id":"public-login-client","client_secret":"","login_type":"password","password":"qddemoqwe!"},
    # 'token_url':'https://qdkeycloak.pharmbrain.com/auth/realms/3sbioinc/protocol/openid-connect/token',
    # "token_data":{"username":"qd3sbioinc","grant_type":"password","client_id":"public-login-client","client_secret":"","login_type":"password","password":"48iZNomXj3YZjK4O"},
    'CREATETASK':'https://qdgateway.pharmbrain.com/API-TASK/task/create',
    'COMPLETETASK':'https://qdgateway.pharmbrain.com/API-TASK/task/complete'
}

## prd token (待确认)
prd_api_config={
    'token_url':'https://qdkeycloak.pharmbrain.com/auth/realms/3sbioinc/protocol/openid-connect/token',
    "token_data":{"username":"qd3sbioinc","grant_type":"password","client_id":"public-login-client","client_secret":"","login_type":"password","password":"48iZNomXj3YZjK4O"},
    'CREATETASK':'https://qdgateway.pharmbrain.com/API-TASK/task/create',
    'COMPLETETASK':'https://qdgateway.pharmbrain.com/API-TASK/task/complete'
}

## dev mysql server
dev_mysql_config={
     'server_host' : 'qdmysql.pharmbrain.com',
     'server_port' : 30036,
     # 'user':'platform_dev',
     # 'password':'C#4k$nB&17xpYs%9219',
     # 'default_db':'demo'
     'user':'platform_data',
     'password':'lM0c3dHoM$K&KmY)K',
     'default_db':'demo'
}

##prd mysql server
prd_mysql_config={
     'server_host' : 'idata-pharm.mysql.database.chinacloudapi.cn',
     'server_port' : 3306,
     'user':'adminroot@idata-pharm',
     'password':'C#2k$NB&17xpYs%9219',
     'default_db':'demo'
}

