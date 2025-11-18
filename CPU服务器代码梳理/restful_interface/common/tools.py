#!/usr/bin/env python
# coding: utf-8
# import sys
# sys.path.append(r'/opt/notebooks/notebooks/restful_interface/Label')
import pymongo


class Connect_Mongo():
    "外网服务器连接"
    def get_mongodb_conn_server(self):
        mongodb_host = "221.215.48.85"
        mongodb_db = "Doctor_Medicine_Related_DB"
        mongodb_user = "dbuser"
        mongodb_pwd = "!qaz2wsx"
        uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
            mongodb_user, mongodb_pwd, mongodb_host, mongodb_db, mongodb_db)
        mongodb_conn = pymongo.MongoClient(uri)
        db = mongodb_conn['Doctor_Medicine_Related_DB']
        return db


    "内网服务器连接"
    def get_mongodb_conn_inner_server(self):
        mongodb_host = "192.168.1.135"
        mongodb_db = "Doctor_Medicine_Related_DB"
        mongodb_user = "dbuser"
        mongodb_pwd = "!qaz2wsx"
        uri = "mongodb://%s:%s@%s/%s?authSource=%s&authMechanism=SCRAM-SHA-1" % (
            mongodb_user, mongodb_pwd, mongodb_host, mongodb_db, mongodb_db)
        mongodb_conn = pymongo.MongoClient(uri)
        db = mongodb_conn['Doctor_Medicine_Related_DB']
        return db


    "本地服务器"
    def get_mongodb_conn_local(self):
        client = pymongo.MongoClient("localhost", 27017)
        db = client['Doctor_Medicine_Related_DB']
        return db