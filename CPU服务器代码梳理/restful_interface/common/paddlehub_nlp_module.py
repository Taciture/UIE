#!/usr/bin/env python
# coding: utf-8
from paddlehub.reader.tokenization import load_vocab
from pypinyin import pinyin, lazy_pinyin, Style
import paddle.fluid as fluid
import paddlehub as hub
from .modul_parameter import *
from pyhanlp import *
import hanlp
import jieba
#import hanlp
class PaddleHubNLPBase(object):

    def get_words4JieBa(self):
        raise NotImplementedError()

    def get_words4PyHanlp(self):
        raise NotImplementedError()

    def get_keywords4PyHanlp(self):
        raise NotImplementedError()

    def convert_tokens_to_ids4words(self):
        raise NotImplementedError()

    def convert_tokens_to_ids(self):
        raise NotImplementedError()
        
    def get_module(self,module_name):
        raise NotImplementedError()
        
    def get_hanlp_recognizer(self):
        raise NotImplementedError()


    # model_name :'chinese-roberta-wwm-ext'
    # model_name :'tencent_ailab_chinese_embedding'
    # model_name :'word2vec_skipgram'
    def load_module(self,module_name):
        raise NotImplementedError()
        

    def get_module_context(self):
        raise NotImplementedError()
           

    def get_vocab(self, module):
        vocab = load_vocab(module.get_vocab_path())
        return vocab
    
    def get_customTokenizer(self,module):
        return hub.CustomTokenizer(vocab_file=module.get_vocab_path())

    def set_programe_env(self,module):
        module_name = module.name
        module_version = module.version
        word_ids = None
        embedding =None
        if module_name.lower().startswith("word2vec") and module_version == '1.0.0':
            word_ids = self.inputs["word_ids"]
            embedding = self.outputs["word_embs"]
        else:
            word_ids = self.inputs["text"]
            embedding = self.outputs["emb"]
        place = fluid.CPUPlace()
        exe = fluid.Executor(place)
        feeder = fluid.DataFeeder(feed_list=[word_ids], place=place)
        fluid.enable_dygraph()    # 动态图模式
        fluid.disable_dygraph()   # 静态图模式
        return exe, embedding, feeder
    

    def predict(self, text):
        pass
    
class PaddleHubNLPModule(PaddleHubNLPBase):
    
    def __init__(self):
       self.name = None
       self.version = None
       self.module =None
       self.inputs =None
       self.outputs=None
       self.program=None
       self.exe   =None
       self.embedding =None
       self.feeder=None
       self.max_seq_len = 128
       self.tokenizer = None
       self.vocab = None
       #self.hanlp_recognizer = self.get_hanlp_recognizer()
       #self.inputs,self.outputs,self.program,self.exe, self.embedding, self.feeder = self._initialization()
        
    def is_word2vec_v1(self):
       if self.module.name.lower().startswith("word2vec") and self.module.version == '1.0.0':
            return True
       else:
            return False
        
    def get_module_context(self):
        inputs, outputs, program = self.module.context(trainable=False,max_seq_len=self.max_seq_len)
        return inputs, outputs, program
    
        
    def _initialization(self):
         self.module = self.load_module(module_name=self.name,version=self.version)
         self.inputs,self.outputs,self.program = self.get_module_context()
         self.exe,self.embedding,self.feeder = self.set_programe_env(self.module)
         if self.is_word2vec_v1():
            self.vocab = self.get_vocab(self.module)
         else:
            self.tokenizer = self.get_customTokenizer(self.module)
         return self.inputs,self.outputs,self.program,self.exe,self.embedding,self.feeder,self.module,self.tokenizer
         
    
    def load_module(self,module_name,version):
       if version:
           return hub.Module(name=module_name,version=version,)
       else:
           return hub.Module(name=module_name)
        
    def get_module(self,name,version,max_seq_len):
        self.name = name,
        self.version = version
        self.max_seq_len = max_seq_len
        return self.__initialization()
        
    def get_words4JieBa(self,content):
       row_words = jieba.cut(content)
       return [w for w in row_words]
        
    def get_keywords4PyHanlp(self,content):
        return HanLP.extractKeyword(content,self.pyhanlp_keyword)
    
    def get_words4PyHanlp4List(self,content):
         return [w.word for w in HanLP.segment(content)]
        
    def get_words4PyHanlp(self,content):
         return HanLP.segment(content)#[w.word for w in HanLP.segment(content)]
        
    def get_words4PaddleHubLac(self,content):
        return  self.lac_module.lexical_analysis(texts=[content])[0].get('word') 
    
    def get_hanlp_recognizer(self):
        return hanlp.load(hanlp.pretrained.ner.MSRA_NER_BERT_BASE_ZH)
    
    def get_ner4hanlp(self,text):
        return hanlp_recognizer([list(text)])
    def text2pinyin(self,text):
         return "".join(lazy_pinyin(text))

    def text2initials(self,text):
       initinals_list = pinyin(text, style=Style.INITIALS, strict=False)
       return "".join([item[0] for item in initinals_list])
        
    def text2firsts(self,text):
       firsts_list = pinyin(text, style=Style.FIRST_LETTER, strict=False)
       return "".join([item[0] for item in firsts_list])

    def text2p_i(self,text):
        result = ''
        if len(text) >0:
            result = self.text2pinyin(text[0])+self.text2initials(text[1:])
        else:
            result = self.text2pinyin(text)
        return result
    
    def text2p_f(self,text):
        result = ''
        if len(text) >0:
            result = self.text2pinyin(text[0])+self.text2firsts(text[1:])
        else:
            result = self.text2pinyin(text)
        return result
    
    def get_text_encode(self,texts,tokenizer):
#         max_seq_len = max_seq_len if max_seq_len else self.max_seq_len
#         print(max_seq_len)
        data_dict = tokenizer.encode(text=texts,max_seq_len=self.max_seq_len)
        return data_dict#data_dict['text']
   
    
    