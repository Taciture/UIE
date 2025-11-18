# 基于PaddleNLP SimpleServing 的服务化部署

## 目录

- [环境准备](#环境准备)
- [Server服务启动](#Server服务启动)
- [Client请求启动](#Client请求启动)
- [服务化自定义参数](#服务化自定义参数)

## 环境准备

使用有SimpleServing功能的PaddleNLP版本(或者最新的develop版本)

```shell
pip install paddlenlp >= 2.4.4
```

## Server服务启动

```bash
paddlenlp server server:app --workers 1 --host 0.0.0.0 --port 8189
```

## Client请求启动

```bash
python client.py
```

## 服务化自定义参数

### Server 自定义参数

#### schema替换

```python
# Default schema
schema = ['出发地', '目的地', '费用', '时间']
```

#### 设置模型路径

```
# Default task_path
uie = Taskflow('information_extraction', task_path='../../../checkpoint/model_best/', schema=schema)
```

#### 多卡服务化预测

PaddleNLP SimpleServing 支持多卡负载均衡预测，主要在服务化注册的时候，注册两个Taskflow的task即可，下面是示例代码

```
uie1 = Taskflow('information_extraction', task_path='../../../checkpoint/model_best/', schema=schema, device_id=0)
uie2 = Taskflow('information_extraction', task_path='../../../checkpoint/model_best/', schema=schema, device_id=1)
service.register_taskflow('uie', [uie1, uie2])
```

### Client 自定义参数

```python
# Changed to input texts you wanted
texts = ['城市内交通费7月5日金额114广州至佛山', '5月9日交通费29元从北苑到望京搜后']
```

# 标签处理接口说明

```python
1. 启动UIE taskflow 服务
conda activate nlp
cd /home/jupyterhub_project/UIE/serving/simple_serving && paddlenlp server server:app --workers 1 --host 0.0.0.0 --port 8189
2. 启动fastapi调用处理标签入库接口
nohup /root/anaconda3/envs/chatgpt/bin/python /home/jupyterhub_project/UIE/serving/simple_serving/open_server.py > ./open_server.log  2>&1 &
3. 通过shell命令调用接口(内网)
openapi内网地址: http://192.168.1.111:8190/docs#/UIE/generate_article_taskflow_extract_label_post
调用方式
curl -X 'POST' \
  'http://192.168.1.111:8190/taskflow/extract_label' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "id": "001",
  "labels": "学术头衔,行政职务",
  "update_time": "2023-10-01"
}'

```
