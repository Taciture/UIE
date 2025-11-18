#!/usr/bin/env python
# coding: utf-8
from configuration import ai_mysql_config
import pymysql
import re 
from sqlalchemy import create_engine
import pandas as pd

pymysql.install_as_MySQLdb()
class Connection(object):
    
    def __init__(self):
     # init mysql server config
     self.mysql_host = ai_mysql_config.get('server_host')
     self.mysql_port = ai_mysql_config.get('server_port')
     self.mysql_user = ai_mysql_config.get('user')
     self.mysql_passwd = ai_mysql_config.get('password')
     self.mysql_db = ai_mysql_config.get('default_db')
     self.connect_mysql_pymysql = None
     self.connect_mysql = None
    
    def get_mysql_connect(self,connect_type='pymysql'):
        #使用pymysql连接mysql
        if connect_type == 'pymysql':
          # 打开数据库连接
          if self.connect_mysql_pymysql is None:
             self.connect_mysql_pymysql = pymysql.connect(
                          host="".join(self.mysql_host),
                          port=int(self.mysql_port),
                          user="".join(self.mysql_user),
                          passwd="".join(self.mysql_passwd),
                          db="".join(self.mysql_db)
             )
            
        #使用sqlalchemy连接mysql
        elif connect_type == 'sqlalchemy':
            if self.connect_mysql is None:
              self.connect_mysql = create_engine('mysql+mysqldb://%s:%s@%s:%s/%s?charset=utf8mb4'% (self.mysql_user,                                                                                             self.mysql_passwd,                                                                                           self.mysql_host,                                                                                             self.mysql_port,                                                                                             self.mysql_db)
                                      )
             
        return self.connect_mysql  

class PandasTools(object):
   def __init__(self):
      pass
   def read_data2df(self,read_type,file_name):
    if read_type == 'csv':
           return pd.read_csv(self.path_data+file_name)
    elif read_type == 'excel':
           return pd.read_excel(self.path_data+file_name)
        
class DataBaseTools(Connection,PandasTools):
#class DataBaseTools(Connection):
    
    def __init__(self):
        super(DataBaseTools, self).__init__()
        #super(PandasTools, self).__init__()

    #将dataframe数据保存到mysql
    def save_data2mysql_from_df(self,df,table_name,if_exists = 'append'):
        connect = self.get_mysql_connect(connect_type='sqlalchemy')
        self.connect_mysql.connect()
        pd.io.sql.to_sql(df,table_name,self.connect_mysql,index=False,schema=self.mysql_db,if_exists = if_exists)
        #self.connect_mysql.close()
    
    #将mysql表中数据生成pandas dataframe    
    def load_data2df_from_mysql(self,connect_type,sql):
        connect = self.get_mysql_connect(connect_type=connect_type)
        self.connect_mysql.connect()
        df = pd.read_sql(sql,self.connect_mysql)
        #self.connect_mysql.close()
        return df
    
    #根据sql更新数据状态
    def update2mysql(self,sql):
       #connect = self.get_mysql_connect(connect_type='pymysql')
       self.get_mysql_connect(connect_type='pymysql')
       self.connect_mysql_pymysql.connect()
       cur = self.connect_mysql_pymysql.cursor()
       #pd.read_sql_query(sql,con = connect)  
       try:
        cur.execute(sql)               #向sql语句传递参数
        #cur.executemany(sql_update2,param)
        #cur.execute(sql_update3)
        self.connect_mysql_pymysql.commit()
       except Exception as e:
        #错误回滚
        print(e)
        self.connect_mysql_pymysql.rollback()
        print('发生错误，已经回滚')
       finally:
        self.connect_mysql_pymysql.close()
    
    