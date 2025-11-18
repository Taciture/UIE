from __future__ import print_function
from flask import Flask,jsonify
from flask import request
from flask_restful import Api, Resource, abort, reqparse
from flask_restful.reqparse import RequestParser
from flasgger import Swagger, swag_from
from sympy import im
from tornado.wsgi import WSGIContainer
from tornado.httpserver import HTTPServer
from tornado.ioloop import IOLoop
import requests
import time
# import nest_asyncio

from config.log_util import Logger
from TaggingTask import TaggingTask
from TelDailyVisit import TelDailyVisit
from OfflineDailyVisit import OfflineDailyVisit

# 注册flask app
app = Flask(__name__)

def run_info(task):
    startTime =time.time()
    df_update = task.update_tasks()
    # df_insert = task.create_tasks()
    # task.write_data(df_update,"COMPLETETASK")
    # task.write_data(df_insert,"CREATETASK")
    # update_res = task.call_task_interface(df_update,"COMPLETETASK")
    # insert_res = task.call_task_interface(df_insert,"CREATETASK")
    # endTime =time.time()
    # Logger.load_logger().info("耗时: {:.2f}秒".format(endTime - startTime))
    # return {update_res,insert_res}
    from IPython.display import display
    print("update data")
    display(df_update)
    # print("insert data")
    # display(df_insert)
    result_dic={}
    result_dic['result']=True
    result_dic['msg']="success"
    return result_dic

@app.route('/SmartEngineTask/api/v1/TaggingTask', methods=['POST'])
def TaggingTask():
    Logger.load_logger().info("Requesting the following:/SmartEngineTask/api/v1/TaggingTask")
    task = TaggingTask('TAG_TASK')
    result_dic = run_info(task)
    return jsonify(result_dic)

@app.route('/SmartEngineTask/api/v1/OfflineDailyVisit', methods=['POST'])
def detection_face():
    Logger.load_logger().info("Requesting the following:/SmartEngineTask/api/v1/OfflineDailyVisit")
    task = OfflineDailyVisit('OFFLINE_VISIT')
    result_dic = run_info(task)
    return jsonify(result_dic)

@app.route('/SmartEngineTask/api/v1/TelDailyVisit', methods=['POST'])
def detection_black_white_pic():
    Logger.load_logger().info("Requesting the following:/SmartEngineTask/api/v1/TelDailyVisit")
    task = TelDailyVisit('PHONE_VISIT')
    result_dic = run_info(task)
    return jsonify(result_dic)

api = Api(app)

api.init_app(app)
app.run(host='0.0.0.0', port='6000',threaded=True)

# http_server = HTTPServer(WSGIContainer(app))
# http_server.listen(6000)
# http_server.start(1)
# # nest_asyncio.apply()
# IOLoop.instance().start()


