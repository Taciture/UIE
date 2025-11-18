# import requests
# import json
# def getToken():
#     url = "https://qdkeycloak.pharmbrain.com/auth/realms/3sbioinc/protocol/openid-connect/token"
#     data = {"username":"qd3sbioinc","grant_type":"password","client_id":"public-login-client","client_secret":"","login_type":"password","password":"48iZNomXj3YZjK4O"}
#     response = requests.post(url,data=data)
#     response_json = json.loads(response.text)
#     token_type = response_json.get('token_type')
#     access_token = response_json.get('access_token')
#     token = "%s %s"%(token_type,access_token)
#     headers = {"accept": "*/*","authorization": token}
#     print(headers)

# getToken()

# import requests

# headers = {'accept': '*/*', 'authorization': 'Bearer eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJ2UXR6eGVlMTVHVGhIcTFJZFVqd25fMlZMYWZfMDRUN1A2WUdXdC1ndEdRIn0.eyJleHAiOjE2OTIzMjQ5OTEsImlhdCI6MTY5MjMyNDY5MSwianRpIjoiMmEzMGUxMmQtN2YzYS00NzFiLTkwMjctNjRjYjU4NGI4YmE4IiwiaXNzIjoiaHR0cHM6Ly9xZGtleWNsb2FrLnBoYXJtYnJhaW4uY29tL2F1dGgvcmVhbG1zLzNzYmlvaW5jIiwiYXVkIjoiYWNjb3VudCIsInN1YiI6Ijk5M2I5NmVkLTBkZTUtNGJiOC1iZTQ3LTMxNDA3NDM2YTA0MSIsInR5cCI6IkJlYXJlciIsImF6cCI6InB1YmxpYy1sb2dpbi1jbGllbnQiLCJzZXNzaW9uX3N0YXRlIjoiZDM5Y2RhZTgtMDAzNy00N2M0LWI2MDMtZGI3NjNmNDlhNzllIiwiYWNyIjoiMSIsImFsbG93ZWQtb3JpZ2lucyI6WyIqIl0sInJlYWxtX2FjY2VzcyI6eyJyb2xlcyI6WyJkZWZhdWx0LXJvbGVzLTNzYmlvaW5jIiwib2ZmbGluZV9hY2Nlc3MiLCJ1bWFfYXV0aG9yaXphdGlvbiJdfSwicmVzb3VyY2VfYWNjZXNzIjp7ImFjY291bnQiOnsicm9sZXMiOlsibWFuYWdlLWFjY291bnQiLCJtYW5hZ2UtYWNjb3VudC1saW5rcyIsInZpZXctcHJvZmlsZSJdfX0sInNjb3BlIjoiZW1haWwgcHJvZmlsZSIsInNpZCI6ImQzOWNkYWU4LTAwMzctNDdjNC1iNjAzLWRiNzYzZjQ5YTc5ZSIsImVtYWlsX3ZlcmlmaWVkIjpmYWxzZSwibmFtZSI6IueuoeeQhuWRmOi0puWPtyIsInByZWZlcnJlZF91c2VybmFtZSI6InFkM3NiaW9pbmMiLCJnaXZlbl9uYW1lIjoi566h55CG5ZGY6LSm5Y-3In0.qjiL4bVHKqq7-Lh__VgLBdrl_5aDc5wecpWf_TSIWXSvytHHUYhie1Q0cnbhxssS_WVvTCmAN6LtbZqEuom7gNmaXq4TfFBYPmxTfHZIHNaiRYTKjHOGz3sFWG0LMxulBSXH912qdIqstQXPTmS0PO9mEdWwMC9UAL_4IG_rgUNlXsNgtWNCHuCjJMTk_hC5MYuMcpD1NrnOt_BZivGt2Zk0ikDo7AfaPWtR2zYwZXzSh8uGZQkl2oP9DMNDxjT6S5ArxCL4CmdUKJzW_V_Cd105awKPNXvP70ChK98egb2Iea8fNQ5aR0wMjotaTMHZUqbfMi-FJkcYApFi0msYvw'}

# json_data = {
#     'endTime': '2023-08-18T18:00:00',
#     'productIdList': [],
#     'taskCreateTimeType': 'TODAY',
#     'taskType': 'PHONE_VISIT',
#     'taskRemindTimeType': 'MINUTES',
#     'times': '30',
#     'recipientId': '853992b8-3a16-4ec1-9fd8-50d737676a10',
#     'taskDescription': '蒋湘欣测试接口创建任务2',
#     # 'task_info_source_type':'SYSTEM_RECOMMEND',
#     # 'taskInfoSourceType':'SYSTEM_RECOMMEND',
#     'currencyId': 'f9048f18-9741-405b-8e9a-58184a6e345f',
# }
# try:
#     response = requests.post('https://qdgateway.pharmbrain.com/API-TASK/task/create', headers=headers, json=json_data)
# except Exception as e:
#     print(e)
# print(response)