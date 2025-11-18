"""
Example of Flask RESTFul integration.
requires: `pip install flask-restful`
"""
import sys
import flask.scaffold
flask.helpers._endpoint_from_view_func = flask.scaffold._endpoint_from_view_func
from flask import Flask,jsonify
from flask_restful import Api, Resource, abort, reqparse
import paddlehub as hub
from flasgger import Swagger, swag_from
from tornado.wsgi import WSGIContainer
from tornado.httpserver import HTTPServer
from tornado.ioloop import IOLoop
from pypinyin import pinyin, lazy_pinyin, Style
# import nest_asyncio
# nest_asyncio.apply()
# if '/opt/notebooks/notebooks/restful_interface/' not in sys.path:
#     sys.path.append('/opt/notebooks/notebooks/restful_interface/')
# if '/opt/notebooks/notebooks/' not in sys.path:
#     sys.path.append('/opt/notebooks/notebooks/')
from common_util import * 
from GEProject.GEProjectProcess import * 
from IData.run.run_lookup_project import RunLookupProject
app = Flask(__name__)
api = Api(app)
app.config['SWAGGER'] = {
    'title': 'IData Restful Webservice',
    'uiversion': 2
}
app.config.update(RESTFUL_JSON=dict(ensure_ascii=False))
swag = Swagger(app)

class GEProjectAttachProcess(Resource):
    
     def __init__(self):
       self.attach_download = AttachDownload()
       self.text_extraction = TextExtraction()
       self.extra_info4GE = NewHPExtraInfo()
       self.dic={}
    
     def get(self,process_type):
        """
                download and extraction text
         ---
                tags:
                  - extraction text from attach
                parameters:
                  - in: path
                    name: process_type
                    required: False
                    description: business type
                    type: string
                responses:
                  200:
                    description: result data
                    schema:
                      result: True Or False
                      properties:
                        result:
                          type: json
                          default: {'result':True}
        """    
        try:    
            self.attach_download.del_all_dirs()    
            if process_type:
              self.attach_download.download_batchByType(process_type) 
            else:
              self.attach_download.download_batch()
            #从下载提取出文本
            self.text_extraction.extract_text_all()
            #从提取附中的文本中取科室、床位数、医院
            print("extract_info_main 开始")
            self.extra_info4GE.extract_info_main()
            print("extract_info_main 结束")
            self.dic['result']=True
        except Exception as e:
              print(e)
              self.dic['result']=False
              return jsonify(self.dic)#False  
        return jsonify(self.dic)#True
    
     def post(self,process_type):
        """
                download and extraction text
         ---
                tags:
                  - extraction text from attach
                parameters:
                 - in: path
                    name: process_type
                    required: False
                    description: business type
                    type: string
                responses:
                  200:
                    description: result data
                    schema:
                      result: True Or False
                      properties:
                        result:
                          type: json
                          default: {'result':True}
        """        
        try:    
            self.attach_download.del_all_dirs()    
            if process_type:
              self.attach_download.download_batchByType(process_type) 
            else:
              self.attach_download.download_batch()
            #从下载提取出文本
            self.text_extraction.extract_text_all()
            #从提取附中的文本中取科室、床位数、医院
            print("extract_info_main 开始")
            self.extra_info4GE.extract_info_main()
            print("extract_info_main 结束")
            self.dic['result']=True
        except Exception as e:
              print(e)
              self.dic['result']=False
              return jsonify(self.dic)#False  
        return jsonify(self.dic)#True
            
class ConvertTextPingYinFull(Resource):

    def __init__(self):
       self.common_process = CommonProcess()

    def get(self,text):
        """
                convert input text to pingyin
         ---
                tags:
                  - convert text to pingyin
                parameters:
                  - in: path
                    name: text
                    required: true
                    description: input text
                    type: string
                responses:
                  200:
                    description: result data
                    schema:
                      result: text
                      properties:
                        result:
                          type: string
                          default: pingyin
        """
        return self.common_process.conver2pingyin(text)#"".join(lazy_pinyin(text))
    def post(self,text):
        """
                        convert input text to pingyin
                 ---
                        tags:
                          - convert text to pingyin
                        parameters:
                          - in: path
                            name: text
                            required: true
                            description: input text
                            type: string
                        responses:
                          200:
                            description: result data
                            schema:
                              result: text
                              properties:
                                result:
                                  type: string
                                  default: pingyin
                """
        return self.common_process.conver2pingyin(text)#"".join(lazy_pinyin(text))


class ConvertTextPingYinFirst(Resource):

    def __init__(self):
        self.common_process = CommonProcess()

    def get(self, text):
        """
                convert input text to pingyin
         ---
                tags:
                  - convert text to pingyin
                parameters:
                  - in: path
                    name: text
                    required: true
                    description: input text
                    type: string
                responses:
                  200:
                    description: result data
                    schema:
                      result: text
                      properties:
                        result:
                          type: string
                          default: pingyin
        """
        return self.common_process.conver2pingyin(text)  # "".join(lazy_pinyin(text))

    def post(self, text):
        """
                        convert input text to pingyin
                 ---
                        tags:
                          - convert text to pingyin
                        parameters:
                          - in: path
                            name: text
                            required: true
                            description: input text
                            type: string
                        responses:
                          200:
                            description: result data
                            schema:
                              result: text
                              properties:
                                result:
                                  type: string
                                  default: pingy
                """
        return self.common_process.convert2firsts(text)


class ConvertTextPingYinFirst(Resource):

    def __init__(self):
        self.common_process = CommonProcess()

    def get(self, text):
        """
                convert input text to pingyin
         ---
                tags:
                  - convert text to pingyin(first)
                parameters:
                  - in: path
                    name: text
                    required: true
                    description: input text
                    type: string
                responses:
                  200:
                    description: result data
                    schema:
                      result: text
                      properties:
                        result:
                          type: string
                          default: pingy
        """
        return self.common_process.convert2firsts(text)  # "".join(lazy_pinyin(text))

    def post(self, text):
        """
                        convert input text to pingyin
                 ---
                        tags:
                          - convert text to pingyin(first)
                        parameters:
                          - in: path
                            name: text
                            required: true
                            description: input text
                            type: string
                        responses:
                          200:
                            description: result data
                            schema:
                              result: text
                              properties:
                                result:
                                  type: string
                                  default: pingy
                """
        return self.common_process.convert2firsts(text)


class ConvertTextPingYinInitial(Resource):

    def __init__(self):
        self.common_process = CommonProcess()

    def get(self, text):
        """
                convert input text to pingyin
         ---
                tags:
                  - convert text to pingyin(initial)
                parameters:
                  - in: path
                    name: text
                    required: true
                    description: input text
                    type: string
                responses:
                  200:
                    description: result data
                    schema:
                      result: text
                      properties:
                        result:
                          type: string
                          default: pingy
        """
        return self.common_process.convert2initials(text)  # "".join(lazy_pinyin(text))

    def post(self, text):
        """
                        convert input text to pingyin
                 ---
                        tags:
                          - convert text to pingyin(initial)
                        parameters:
                          - in: path
                            name: text
                            required: true
                            description: input text
                            type: string
                        responses:
                          200:
                            description: result data
                            schema:
                              result: text
                              properties:
                                result:
                                  type: string
                                  default: pingy
                """
        return self.common_process.convert2initials(text)


class IsPerson(Resource):

    def __init__(self):
       self.common_process = CommonProcess()


    def get(self, text):
        """
        is the input text a person's name
        ---
        tags:
          - is_person
        parameters:
          - in: path
            name: text
            required: true
            description: input text
            type: string
        responses:
          200:
            description: result data
            schema:
              text: text
              properties:
                result:
                  type: int
                  default: 1
        """
        #abort_if_todo_doesnt_exist(text)
        #return TODOS[text]
        return self.common_process.is_person(text)
    def post(self, text):
        """
        is the input text a person's name
        ---
        tags:
          - is_person
        parameters:
          - in: path
            name: text
            required: true
            description: input text
            type: string
        responses:
          200:
            description: result data
            schema:
              text: text
              properties:
                result:
                  type: int
                  default: 1
        """
        return self.common_process.is_person(text)

class ExtractPersonName(Resource):
    def __init__(self):
       self.common_process = CommonProcess()

    def get(self, text):
        """
        Extract Persen name from text
        ---
        tags:
          - extract_person_name
        parameters:
          - in: path
            name: text
            required: true
            description: input text
            type: string
        responses:
          200:
            description: result data
            schema:
              text: text
              properties:
                text:
                  type: string
                  default: ""
        """

        return self.common_process.extra_person_name(text)
    def post(self, text):
      """
        Extract Persen name from text
        ---
        tags:
          - extract_person_name
        parameters:
          - in: path
            name: text
            required: true
            description: input text
            type: string
        responses:
          200:
            description: result data
            schema:
              text: text
              properties:
                text:
                  type: string
                  default: ""
      """
      return self.common_process.extra_person_name(text)

class RunLookupProjectProcess(Resource):
    def __init__(self):
        self.rp = RunLookupProject()
        self.dic={}
        
    def get(self):
        """
        Get the similarity results of the projects from mysql
        ---
        tags:
          - LookupProject
        parameters:
          - TopN: int
            isDelta: true
        responses:
          200:
            description: result table in mysql
        """
        try:    
            #开始新建医院项目标题相似度判断
            print("run_info_main 开始")
            self.rp.run_info_main()
            print("run_info_main 结束")
            self.dic['result']=True
            self.dic['msg']='success'
        except Exception as e:
              print(e)
              self.dic['result']=False
              self.dic['msg']='ERROR - Task failed with exception: %s' % e
              return jsonify(self.dic)
        return jsonify(self.dic)
    def post(self):
        """
        Get the similarity results of the projects from mysql
        ---
        tags:
          - LookupProject
        parameters:
          - TopN: int
            isDelta: true
        responses:
          200:
            description: result table in mysql
        """
        try:    
            #开始新建医院项目标题相似度判断
            print("run_info_main 开始")
            self.rp.run_info_main()
            print("run_info_main 结束")
            self.dic['result']=True
            self.dic['msg']='success'
        except Exception as e:
              print(e)
              self.dic['result']=False
              self.dic['msg']='ERROR - Task failed with exception: %s' % e
              return jsonify(self.dic) 
        return jsonify(self.dic)


#api.add_resource(TodoList, '/todos')
api.add_resource(GEProjectAttachProcess, '/download_extraction_text/<process_type>',endpoint='download_extraction_text')
api.add_resource(ConvertTextPingYinFull, '/get_pingyin_full/<text>')
api.add_resource(ConvertTextPingYinFirst,'/get_pingyin_first/<text>')
api.add_resource(ConvertTextPingYinInitial,'/get_pingyin_initial/<text>')
api.add_resource(IsPerson, '/is_person/<text>')
api.add_resource(ExtractPersonName,'/extract_person_name/<text>')
api.add_resource(RunLookupProjectProcess,'/run_lookup_project')

api.init_app(app)
#api.add_resource(Username, '/username/<username>')
# http_server = HTTPServer(WSGIContainer(app))
# http_server.listen(5000)
# http_server.start(2)
# IOLoop.instance().start()
print('IData Restful Webservice set-up starts.')
app.run(host='0.0.0.0', port='5000',threaded=True)
