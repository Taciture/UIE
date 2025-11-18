#!/usr/bin/env python
# coding: utf-8

pos_weight_hanlp = {
   'nhd':0.35,#疾病
   'nh':0.35, #医药疾病等健康相关名词
   'nis':0.12,#机构后缀
   'nt':0.12, #机构团体名
   'ns':0.38,  #地名
   'nz':0.4,  #其他专名
   'nsf':0.38, #音译地名
   'ntu':0.2,  #大学
   'nth':0.2,  #医院
   'nnd':0.2,  #职业
   'n':0.18    #名词
}
pos_weight = {
   'nonspecial _pos_weight':0.08,#非特定词性权重，即不在pos_weight_hanlp中的word
   'char_level_weight':0.7
}

embedding_module_paddle ={
   'word2vec_v1.0':{'name':'word2vec_skipgram','version':'1.0.0'},
   'tencent_v1.0':{'name':'tencent_ailab_chinese_embedding','version':'1.0.0'},
   'tencent_small_v1.0':{'name':'tencent_ailab_chinese_embedding_small','version':'1.0.0'},
   'word2vec_v1.1':{'name':'word2vec_skipgram','version':'1.1.0'},
}
content_weight = {
   'content_hp_weight':0.6,  #医院名称向量构成权重
   'content_address_weight':0.4 #医院地址向量构成权重
}
lexical_module_paddle = {
  'lac':'lac'
}





# def moduleinfo(name, version, author, author_email, summary, type):
#    def _wrapper(cls):
#       if not issubclass(cls, Module):
#          raise RuntimeError
#       cls._name = name
#       cls._version = version
#       cls._author = author
#       cls._author_email = author_email
#       cls._summary = summary
#       cls._type = type
#       return cls
#
#    return _wrapper