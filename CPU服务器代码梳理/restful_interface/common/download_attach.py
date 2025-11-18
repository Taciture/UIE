import os
import hashlib
import requests

class DownloadDecompressionAttach():
    
    def __init__():
         self.parent_path = './attach'
         self.attach_type_dict={
                "doc":".doc|.docx",
                "pdf":".pdf",
                "img":".jpg|.JPG|.jpeg|.png",
                "xlsx":".xlsx|.xls",
                "rar":".rar|.RAR",
                "zip":".zip|.ZIP",
                "other":"",
                "uncompressed":""
                }
         self.__init_dir()
    #初始化不同类型下载文件夹
    def _init_dir(self):
        for doc_type in self.attach_type_dict.keys():
            file_path = '%s/%s'%(self.parent_path,doc_type)
            if not os.path.exists(file_path):
                os.mkdir(parent_path)
    #下载附件
    def download_attach(self,url, savepath,attach_type):
        try:
              # filename不可动
              filename = hashlib.md5(url.encode()).hexdigest() + '.%s'%attach_type
              r = requests.get(url, headers=self.headers,verify=False,timeout=15)
              with open(savepath + '/' + filename, "wb") as code:
                        code.write(r.content)
                        code.close()
        except Exception as e:
              print(e)
              with open(r'%s/log/download_error_%s_url.txt'%(self.parent_path,attach_type), 'a') as f:
                        f.write(url + '\n')
                        f.close()
                        
    #取得附件类型
    def get_attach_type(self,attach_url):
        for key,value in self.attach_type_dict.items():
          if re.findall(value,attach_url):
              return key
        return "other"
    #根据附件类型，得取附件存储路径
    def get_attach_savepath(self,attach_url):
        attach_url_md5 = hashlib.md5(attach_url.encode()).hexdigest()
        attach_type = self.get_attach_type(attach_url)#根据url判断附件类型
        path = "%s/%s/%s/"%(self.parent_path,attach_type,attach_url_md5)
        if not os.path.exists(path):
            os.mkdir(path)
            return parent_path
    #根据附件类型，得取附件存储路径
    def get_attach_savepath(self,attach_type,attach_url_md5):
        path = "%s/%s/%s/"%(self.parent_path,attach_type,attach_url_md5)
        if not os.path.exists(path):
            os.mkdir(path)
            return parent_path
    def download_decompression_batch(self,attach_urls):
        for attach_url in attach_urls:
            attach_type = self.get_attach_type(attach_url)#根据url判断附件类型
            save_path = self.get_attach_savepath(attach_type)#生成附件下载保存路径
            self.download_attach(attach_url, savepath=save_path,attach_type=attach_type)#下载保存附件
        self.decompression()
    #依据处理类型下载对应类型的附件(如：新建医院、IB)    
    def download_batchByType(self,process_type):
        df = self.load_attach_url2df(process_type)
        for index,row in tqdm(df.iterrows()):
            attach_url = row["attach_url"]#附件链接
            attach_url_md5 = row["attach_url_md5"]#附件url md5
            type_ = row["type"]#数据类型
            attach_type = self.get_attach_type(attach_url)#根据url判断附件类型
            save_path = self.get_attach_savepath(attach_type,attach_url_md5)#生成附件下载保存路径
            self.download_attach(attach_url, savepath=save_path,attach_type=attach_type)#下载保存附件
        self.decompression()
    #解压下载文件（RAR、ZIP）        
    def decompression(self):
        uncompressed_parent_path = '%s/uncompressed/'%self.parent_path
        if not os.path.isdir(uncompressed_parent_path):
             os.mkdir(uncompressed_parent_path)
        for compress_type in ['rar','zip']:
          dir_path = '%s/%s/'%(self.parent_path,compress_type)
          if os.path.exists(dir_path):
            file_name_list = os.listdir(dir_path)
            _command = self.compression_command_dict.get(compress_type)
            print("_command:%s"%_command)
            for file_name in file_name_list:
                file_name_path = os.path.join(dir_path, file_name)
                uncompressed_path = uncompressed_parent_path + file_name[:-4]
                print("uncompressed_path:%s"%uncompressed_path)
                if os.path.isfile(file_name_path):
                    if file_name.endswith('.zip'):
                          os.system(_command%(uncompressed_path,file_name_path))
                    elif  file_name.endswith('.rar'):
                        print(uncompressed_path)
                        if not os.path.exists(uncompressed_path):
                            os.mkdir(uncompressed_path)
                        os.system(_command%(file_name_path,uncompressed_path))
                    else:
                        print("不是文件", file_name_path)