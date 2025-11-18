#!/usr/bin/env python
# coding: utf-8
from configuration import ai_mysql_config,spark_config,ai_mssql_config
import pymysql
import re 
from sqlalchemy import create_engine
import pandas as pd
import pyodbc
pymysql.install_as_MySQLdb()
class Connection(object):
    
    def __init__(self):
     """
        
     """
     # init mysql server config
     self.mysql_host = ai_mysql_config.get('server_host')
     self.mysql_port = ai_mysql_config.get('server_port')
     self.mysql_user = ai_mysql_config.get('user')
     self.mysql_passwd = ai_mysql_config.get('password')
     self.mysql_db = ai_mysql_config.get('default_db')
     self.connect_mysql_pymysql = None
     self.connect_mysql = None
     # init spark server config
     self.spark_master = spark_config.get('master')
     self.spark_app_name = spark_config.get('app_name')
     self.spark_server = spark_config.get('spark_server')
     self.spark_session = None
     # init mssql server config
     self.mssql_server = ai_mssql_config.get('server_host')
     self.mssql_port = ai_mssql_config.get('server_port')
     self.mssql_user = ai_mssql_config.get('user')
     self.mssql_passwd = ai_mssql_config.get('password')
     self.mssql_db = ai_mssql_config.get('default_db')
     self.connect_mssql = None


        
    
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
    
    def get_spark_connect(self):
        self.spark_session = SparkSession.builder \
            .master(self.spark_master) \
            .appName(self.spark_app_name) \
            .config("hive.metastore.uris", self.spark_server) \
            .enableHiveSupport()\
            .getOrCreate()
        return self.spark_session
    
    #取得msqql的连接并返回conn
    def get_mssql_connect(self):
       #if not self.connect_mssql:
       print("self:%s"%(self.connect_mssql))
       if self.connect_mssql is None:
           print('DRIVER={ODBC Driver 17 for SQL Server};SERVER='+self.mssql_server+',%d'%self.mssql_port+';DATABASE='+self.mssql_db+';UID='+self.mssql_user+';PWD='+ self.mssql_passwd)
           self.connect_mssql = pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER='+self.mssql_server+',%d'%self.mssql_port+';DATABASE='+self.mssql_db+';UID='+self.mssql_user+';PWD='+ self.mssql_passwd)
       return self.connect_mssql
    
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

    def load_table_df4hive(self,table_name):
         return self.spark_session.read.table(table_name)
        
    def load_data_df4HSQL(self,sql):   
        return self.spark_session.sql(sql)
    
    def load_csv_df4spark(self,file):
         return self.spark_session.read.csv(file, header=True, inferSchema=True)
        
    def get_sparkDF(self,values,cols):
        return self.spark_session.createDataFrame(values, cols)
    
    def load_data2df_from_mssql(self,sql):
        connect = self.get_mssql_connect()
        #print(connect)
        #self.connect_mssql
        df = pd.read_sql(sql,self.connect_mssql)
        #self.connect_mysql.close()
        return df
    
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
        
    #将dataframe数据保存到mssql
    def save_data2mssql_from_df(self,df,sql):
        con = self.get_mssql_connect()
        cur = con.cursor()
        for index,row in df.iterrows():
            data = []
            for col in df.columns:
                data.append(row[col])
            data_t =tuple(data)
            cur.execute(sql,data_t)
        conn.commit()
        con.close()
        
        

    
    