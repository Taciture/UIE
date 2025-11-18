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
import logging
import cv2
import cv2 as cv
import numpy as np
from skimage import filters, io
import numpy as np
import os
import pandas as pd
import requests
from requests.adapters import HTTPAdapter 
import datetime
from PIL import Image
# import nest_asyncio
from skimage.measure import compare_ssim
#from log import logger
import time,re
'''
引擎文件下载地址
https://github.com/opencv/opencv/tree/master/data/haarcascades
参考实例：
https://blog.csdn.net/kht123kht/article/details/113807774
'''
app = Flask(__name__)
import logging
import logging.handlers
import os

  
LOG_FILE = "run_log.log"
ERROR_LOG = "error_log.log"
logging.basicConfig(filename=LOG_FILE,
                    filemode="w",
                    format="[%(levelname)s] %(asctime)s [%(filename)s:%(lineno)d, %(funcName)s] %(message)s",
                    level=logging.INFO)
# log_info = logging.basicConfig(filename=ERROR_LOG,
#                     filemode="w",
#                     format="[%(levelname)s] %(asctime)s [%(filename)s:%(lineno)d, %(funcName)s] %(message)s",
#                     level=logging.INFO)
time_hdls = logging.handlers.TimedRotatingFileHandler(LOG_FILE, when='D', interval=1, backupCount=7)
logging.getLogger().addHandler(time_hdls)

 
  
#logging.info("hello world")
  

class DetectionUtil():
    def __init__(self):
       #self.common_process = CommonProcess()
       self.DARK_THRES_PIXEL = 20
       self.DARK_THRES_PERCENT = 0.90
       # 20220722版参数为50
       self.QUALITY_THRES = 20
       #导入人脸级联分类器引擎
       #face_cascade = cv2.CascadeClassifier('./img_xml/haarcascade_frontalface_default.xml')
       self.face_cascade = cv2.CascadeClassifier()
       self.face_cascade.load('./opencv_xml/haarcascade_frontalface_default.xml')
       #导入人眼级联分类器引擎
       self.eye_cascade = cv2.CascadeClassifier('./opencv_xml/haarcascade_eye.xml')
       self.image = None
       # 20220726_jxx 判断指定logo的相似度
       self.IMAGE_SIM = 0.7
       self.image_compare = cv2.imread('./sampleSnapshot_134061_1.jpg',0)
       self.gray_compare = cv2.cvtColor(cv2.imread('./sampleSnapshot_134061_1.jpg'), cv2.COLOR_BGR2GRAY)

    
    def load_image(self,image_path):
      #img = cv2.imread(image_path)
      self.image = None
      try:
           self.image = cv2.imread(image_path)
           #image = io.imread(image_path)
      except Exception as e:
           logging.error("load image error")
           raise DetectException(e)
      return self.image
    def find_face(self,image_path):
        #startTime =time.time()
        #image = self.load_image(image_path)
        #image = cv2.imread(image_path)
        try:
            gray = cv2.cvtColor(self.image,cv2.COLOR_BGR2GRAY)  
            #face_cascade返回人脸坐标列表，1.3为放大比例，5为重复识别次数
            #2022.7.21  face_cascade.detectMultiScale(gray,1.05,5)
            faces = self.face_cascade.detectMultiScale(gray,1.1,5)
        except Exception as e:
            logging.error("find face error!")
            raise Exception(e)
        #endTime =time.time()
        #print("单张识别耗时: {:.2f}秒".format(endTime - startTime))
        return True if len(faces) > 0 else False
    # def find_face(self,image_path):
    #         #image = self.load_image(image_path)
    #     #image = cv2.imread(image_path)
    #     gray = cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)  
    #     #face_cascade返回人脸坐标列表，1.3为放大比例，5为重复识别次数
    #     faces = self.face_cascade.detectMultiScale(gray,1.03,5)
    #     return True if len(faces) > 0 else False
    def detection(self,image_path):
        self.load_image(image_path)
        result = False if self.unqualified_detection(self.image) else True
        # 20220726_jxx 指定logo为无效图案
        result = self.compare_image(self.image) if result==True else result
        # 20220722_jxx 取消识别人脸功能
#         result = self.unqualified_detection(self.image)
#         if result==True:
#            result = self.find_face(image_path)
#            #result = True if self.find_face(image_path) else result
#            #print("%simage is face:%s"%(image_path,self.find_face(image_path)))
#            return result
#         else:
#            return True
        return result

        
    
    def detection_face(self,image_path):
        self.load_image(image_path)
        result = self.find_face(image_path)
        return result
    
    def detection_black_white_pic(self,image_path):
         image = self.load_image(image_path)
         result =  self.unqualified_detection(self.image)
#          result = False if self.unqualified_detection(self.image) else True
           #print("%simage is face:%s"%(image_path,self.find_face(image_path)))
         

         return result

    def unqualified_detection(self, image):
        """black screen or low quality."""
#         image = self.load_image(image_path)
#         try:
#             image = io.imread(image_path)
#         except Exception as e:
#             raise DetectException(e)
        try: 
            image = self.image[:, :, ::-1]
            gray_image = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
            row, col = gray_image.shape[:2]
            pixel_count = row*col
            dark_condition = (gray_image <self.DARK_THRES_PIXEL)

            dark_array = gray_image[dark_condition]
#             print(dark_array.size / pixel_count)
#             print(dark_array.size / pixel_count >= self.DARK_THRES_PERCENT)
            if dark_array.size / pixel_count >= self.DARK_THRES_PERCENT:
                return True
            # 20220729_jxx 取消图片低质判断
#             quality = self.genengrad_detection(image)
#             print(quality)
#             if quality < self.QUALITY_THRES:
#                 return True
            return False
        except Exception as e:
            logging.error("Error detecting black and white image!")
            raise Exception(e)
    def _preprocess_image(self, image):
        re_img = cv.resize(image, (900, 900), interpolation=cv.INTER_CUBIC)
        gray_image = cv.cvtColor(re_img, cv.COLOR_BGR2GRAY)
        image_matrix = np.matrix(gray_image)
        return image_matrix

    def genengrad_detection(self, image):
        matrix =self._preprocess_image(image)
        return np.sqrt(np.sum(filters.sobel(matrix)**2))
    
    def compare_image(self,image):
#         print(self.image_compare.shape)
#         print('======')
        (W, H) = self.image_compare.shape
        # 重置图片大小，下面的compare_ssim 是指接受大小相同的图表对比
        imageB1 = cv2.resize(image, (H, W))
        # 图片灰度处理
        grayA = self.gray_compare
        grayB = cv2.cvtColor(imageB1, cv2.COLOR_BGR2GRAY)
        (score, diff) = compare_ssim(grayA, grayB, full=True)
        result = False if score > self.IMAGE_SIM else True
#         print('sims:', score)
        return result
    
    def down_image(self,date,meetingId,url):
        headers = {"User-Agent":"Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/45.0.2454.101 Safari/537.36",
              "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9",
               "Accept-Encoding":"gzip, deflate",
              "Host":"1302336623.vod2.myqcloud.com",
              "Upgrade-Insecure-Requests":"1",
              "Cache-Control":"max-age=0",
              "Connection":"keep-alive"}
        s = requests.Session()
        s.mount('http://', HTTPAdapter(max_retries=3))
        s.mount('https://', HTTPAdapter(max_retries=3))
        #response = requests.get(url,headers=headers,timeout=15)
        response = s.get(url,headers=headers,timeout=15)
#         with open('./tmp.jpg','wb') as f:
#                  f.write(response.content)
        # 20220729_jxx 并发下载图片至对应文件夹
        try:
            image_id = url.replace('/','_').replace(":",'')
            dirpath = './image/%s/%s' % (date,meetingId)
            if not os.path.exists(dirpath):
                os.makedirs(dirpath)
            with open(os.path.join(dirpath, image_id), 'wb') as f:
                f.write(response.content)
        except Exception as e:
            raise requests.exceptions.RequestException(e)


detectionUtil = DetectionUtil()
@app.route('/detection/api/v1/detectionImage', methods=['POST'])
def detection():
    logging.info("Requesting the following:/detection/api/v1/detectionImage")
    startTime =time.time()
    date = str(datetime.date.today())
    result = []
    if request.json:
        imageUrls = request.json['imageUrls']
        meetingId = request.json['meetingId']
        logging.info("meetingId:%s,imageUrls:%d"%(meetingId,len(imageUrls)))
        for imageUrl in imageUrls:
            try:  
              image_id = imageUrl.replace('/','_').replace(":",'')
#               image_path = './tmp.jpg'
              image_path = './image/%s/%s/%s' % (date,meetingId,image_id)
              detectionUtil.down_image(date,meetingId,imageUrl)
              detection_result = detectionUtil.detection(image_path)
              result.append({'imageUrl':imageUrl,'isEffective':detection_result,'isDownload':True})
              logging.info("result:%s"%({'imageUrl':imageUrl,'isEffective':detection_result,'isDownload':True}))
            except requests.exceptions.RequestException as e:
              logging.error("download image error url:%s"%imageUrl)
              result.append({'imageUrl':imageUrl,'isEffective':True,'isDownLoad':False})
            except Exception as e:
              logging.error("detection image error url:%s"%imageUrl)
              raise Exception(e)
              #result.append({'imageUrl':imageUrl,'isEffective':'error'})
           
    endTime =time.time()
    #print((endTime-startTime).seconds)
    logging.info("耗时: {:.2f}秒".format(endTime - startTime))
    return jsonify({"result":result})
@app.route('/detection/api/v1/detectionFace', methods=['POST'])
def detection_face():
    startTime =time.time()
    date = str(datetime.date.today())
    result = []
    if request.json:
        imageUrls = request.json['imageUrls']
        meetingId = request.json['meetingId']
        for imageUrl in imageUrls:
            detectionUtil.down_image(date,meetingId,imageUrl)
            detection_result = detectionUtil.detection_face(image_path)
            result.append({'imageUrl':imageUrl,'isEffective':detection_result})
    endTime =time.time()
    #print((endTime-startTime).seconds)
    print("耗时: {:.2f}秒".format(endTime - startTime))
    return jsonify({"result":result})
@app.route('/detection/api/v1/detectionBlackWhite', methods=['POST'])
def detection_black_white_pic():
    date = str(datetime.date.today())
    result = []
    if request.json:
        imageUrls = request.json['imageUrls']
        meetingId = request.json['meetingId']
        for imageUrl in imageUrls:
            detectionUtil.down_image(date,meetingId,imageUrl)
            detection_result = detectionUtil.detection_black_white_pic(image_path)
            result.append({'imageUrl':imageUrl,'isEffective':detection_result})
    return jsonify({"result":result})
api = Api(app)

api.init_app(app)
    #api.add_resource(Username, '/username/<username>')
http_server = HTTPServer(WSGIContainer(app))
    #http_server = HTTPServer(app)
http_server.listen(6000)
http_server.start(8)

# nest_asyncio.apply()
IOLoop.instance().start()


