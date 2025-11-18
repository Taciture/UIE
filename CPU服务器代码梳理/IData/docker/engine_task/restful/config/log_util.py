import os
import time
import logging.config

"""
 #配置日志文件
 """
# 日志文件不存在，创建
if not os.path.isdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs')):
    os.mkdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs'))

class Logger(object):

    standard_format = '[%(asctime)s:%(levelname)s:task_id:%(name)s in %(filename)s:%(pathname)s:%(lineno)d]' \
                      '>>>:%(message)s'
    simple_format = '[%(levelname)s][%(asctime)s][%(filename)s:%(lineno)d]%(message)s'

    error_format = '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'

    # log文件的全路径
    logfile_dir = os.path.dirname(os.path.abspath(__file__))  # logs文件的目录
    logfile_path = os.path.join(logfile_dir, 'logs', 'info.log')
    error_logfile_path = os.path.join(logfile_dir, 'logs', 'error.log')

    logging_dic = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'standard': {
                'format': standard_format
            },
            'simple': {
                'format': simple_format
            },
            'error': {
                'format': error_format
            },
        },
        'filters': {},
        # 日志的执行者
        'handlers': {
            # 打印到终端的日志
            'console': {
                'level': 'DEBUG',
                'class': 'logging.StreamHandler',  # 打印到屏幕
                'formatter': 'simple'
            },
            # 打印到文件的日志,收集info及以上的日志
            'default': {
                'level': 'DEBUG',
                'class': 'logging.handlers.RotatingFileHandler',  # 保存到文件,日志轮转
                'formatter': 'standard',
                'filename': logfile_path,  # 日志文件
                'maxBytes': 1024 * 1024 * 20,  # 日志大小 5M
                'backupCount': 15,
                'encoding': 'utf-8',  # 日志文件的编码，再也不用担心中文log乱码了
            },
            # 只保存出现错误及以上的日志
            'error': {
                'level': 'ERROR',
                'class': 'logging.FileHandler',  # 保存到文件，没有分割文件的功能
                'formatter': 'error',
                'filename': error_logfile_path,
                'encoding': 'utf-8',
            },
        },
        # 日志的生产者
        'loggers': {
            # logging.getLogger(__name__)拿到的logger配置,
            # 空的指定对象，在不指定的情况下，默认使用该对象中的handlers
            '': {
                'handlers': ['default', 'console'],  # 这里把上面定义的两个handler都加上，即log数据既写入文件又打印到屏幕
                'level': 'INFO',  # loggers(第一层日志级别关限制)--->handlers(第二层日志级别关卡限制)
                'propagate': False,  # 默认为True，向上（更高level的logger）传递，通常设置为False即可，否则会一份日志向上层层传递
            },
            'error': {
                'handlers': ['error', ],
                'level': 'DEBUG',
                'propagate': False,
            },
        },
    }

    #调用日志对象
    @classmethod
    def load_logger(cls,logger_name=None):    #传入一个日志的类型，名称为loggers中的，如果没有默认''
        logging.config.dictConfig(cls.logging_dic)  # 导入上面定义的logging配置
        logger = logging.getLogger(logger_name)  # 生成一个log实例变量对应日志配置中的%(name)s
        return logger  #返回一个日志对象，可以直接调用