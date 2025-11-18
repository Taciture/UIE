#!/usr/bin/env python
# coding: utf-8
from .configuration import miluvs_server_config
from milvus import Milvus, IndexType, MetricType, Status
class MilvusToolsBase(object):

    def get_milvus_client(self):
        raise NotImplementedError()

    def create_collection(self, param):
        raise NotImplementedError()

    def drop_collection(self, collection_name):
        raise NotImplementedError()

    def create_partition(self, collection_name, partition_name):
        raise NotImplementedError()

    def create_index(self, collection_name, index_type, index_param):
        raise NotImplementedError()

    def drop_partition(self, collection_name, partition_name):
        raise NotImplementedError()

    def show_partitions(self, collection_name):
        raise NotImplementedError()

    def insert_vector(self, collection_name, partition_name, vectors, ids):
        raise NotImplementedError()

    def has_partition(self, collection_name, partition_name):
        raise NotImplementedError()

    def count_entities(self, collection_name):
        raise NotImplementedError()
    
class MilvusTools(MilvusToolsBase):

    def __init__(self):
        self.server_host = miluvs_server_config.get('server_host')
        self.server_port = miluvs_server_config.get('server_port')
        self.client = None
 
    def get_milvus_client(self):
        if self.client:
            pass
        else:
            
            self.client = Milvus(host=self.server_host, port=self.server_port)
        return self.client


    def get_collection_param(self, collection_name, dimension, index_file_size,metric_type):
        """  create collection param
            param:
            collection_name 集合名称
            dimension 维度 default:128
            index_file_size 向量索引文件大小 default:1024
            metric_type 向量索引类型:default:IP IP为内积（内积正则归一化后与cosin值相似）, L2为欧式距离
        """
        dimension = dimension if dimension else 128
        index_file_size = index_file_size if index_file_size else 1024
        metric_type = metric_type if metric_type else MetricType.IP
        param = {'collection_name': collection_name,
                 'dimension': dimension,
                 'index_file_size': index_file_size,
                 'metric_type': metric_type}
        return param

    def create_collection(self, param):
        _, ok = self.get_milvus_client().has_collection(param.get('collection_name'))
        result = ''
        if not ok:
            result = self.get_milvus_client().create_collection(param.get('collection_name'))
        return result

    def drop_collection(self, collection_name):
        return self.get_milvus_client().drop_collection(collection_name)

    def create_partition(self, collection_name, partition_name):
        result = self.get_milvus_client().create_partition(collection_name, partition_name)
        return result

    def drop_partition(self, collection_name, partition_name):
        return self.get_milvus_client().drop_partition(collection_name, partition_name)

    def show_partitions(self, collection_name):
        _, partitions = self.get_milvus_client().list_partitions(collection_name)
        return partitions

    def has_partition(self, collection_name, partition_name):
        status, ok = self.get_milvus_client().has_partition(collection_name, partition_name)
        return status, ok

    def insert_vectors(self, collection_name, partition_name, vectors, ids):
        result = self.get_milvus_client().insert(collection_name, vectors, partition_tag=partition_name, ids=ids)
        return result

    def create_index(self, collection_name, index_type, index_param):
        index_type = index_type if index_type else IndexType.FLAT
        result = self.get_milvus_client().create_index(collection_name, index_type, index_param)
        return result

    def count_entities(self, collection_name):
        return self.get_milvus_client().count_entities(collection_name)
    
    def search4partition(self,collection_name,partition_name,query_vectors,topK):    
         status,result = self.get_milvus_client().search(collection_name=collection_name,partition_tags=partition_name,query_records=query_vectors,top_k=topK)
         return status,result     
         
    def search(self,collection_name,query_vectors,topK):
         status,result = self.get_milvus_client().search(collection_name=collection_name,query_records=query_vectors,top_k=topK)
         return status,result



