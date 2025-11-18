#coding:utf-8
import pandas as pd
from lxml import etree
from io import StringIO, BytesIO
from tqdm import tqdm
# from paddlenlp.embeddings import TokenEmbedding
# from LAC import LAC
import re
#from birdseye import eye 
#embedding_str = 'w2v.baidu_encyclopedia.target.word-ngram.2-2.dim300' #百度百科
#embedding_str = "w2v.baidu_encyclopedia.target.word-word.dim300"#
#wordemb = TokenEmbedding(embedding_str)
#print(wordemb.cosine_sim("国王", "王后"))
# lac = LAC()
# lac.load_customization('C:\work\/vscode_workspace\project_\customer_dict.txt', sep=None)
text = '<p>一、项目编号：BYZC2020-J1-00067-WDMN</p> <p>计划编号：BYZC2020-J1-02441-001，BYZC2020-J1-02443-001，BYZC2020-J1-02444-001</p> <p>二、项目名称：医疗设备采购</p> <p>三、成交信息：</p> <p>A分标</p> <p>成交供应商名称：广西福安康科技有限公司<a href="javascript:;" class="company-name-flag" lay-id="0FBE1F80260B32655D9370F9ECBC65804714C72B53EA7F50272638441C5F121F41787A302CCEDE2BC81CC210209E95A5"><i class="iconfont icon-gongsi"><span class="ie-only">&#xe600;</span></i>企业信息</a></p> <p>成交供应商地址：南宁市青秀区厢竹大道7号天立东方大厦B座1508号</p> <p>成交金额：贰拾玖万玖仟贰佰元整（￥299200.00元）</p> <p>B分标</p> <p>成交供应商名称：广西南宁利之康医疗设备有限公司</p> <p>成交供应商地址：南宁市青秀区开泰路63号5栋2号</p> <p>成交金额：捌拾肆万陆仟元整（￥846000.00元）</p> <p>C分标</p> <p>成交供应商名称：广西芝华医疗器械有限公司</p> <p>成交供应商地址：南宁市兴宁区昆仑大道169号金桥农产品批发市场27号楼16B号一、二楼</p> <p>成交金额：捌拾肆万陆仟元整（￥846000.00元）</p> <p>四、主要标的信息：</p> <table cellspacing="1" cellpadding="0" style="background: #ccc;" border="0" >  <tr style="background: #FBFDFE;" > <td><p>分标</p></td> <td><p>货物名称</p></td> <td><p>品牌</p></td> <td><p>规格型号</p></td> <td><p>数量</p></td> <td><p>单价（元）</p></td> </tr> <tr style="background: #FBFDFE;" > <td><p>A</p></td> <td><p>麻醉机</p></td> <td><p>科曼</p></td> <td><p>AX-700</p></td> <td><p>1台</p></td> <td><p>299200.00</p></td> </tr> <tr style="background: #FBFDFE;" > <td><p>B</p></td> <td><p>医用诊断X射线机</p></td> <td><p>珠海普利德</p></td> <td><p>PLD8000A</p></td> <td><p>1台</p></td> <td><p>846000.00</p></td> </tr> <tr style="background: #FBFDFE;" > <td><p>C</p></td> <td><p>智能超高清内窥镜图像处理系统</p></td> <td><p>史克斯</p></td> <td><p>HJ-60、HJ-30</p></td> <td><p>1套</p></td> <td><p>846000.00</p></td> </tr>  </table> <p>五、评审专家名单：李玉冰、陆文俊、磨凌华（业主评委）</p> <p>六、代理服务收费标准及金额：A分标：肆仟肆佰捌拾捌元整（￥4488.00）；B分标：壹万贰仟陆佰玖拾元整（￥12690.00）；C分标：壹万贰仟陆佰玖拾元整（￥12690.00）。</p> <p>收费标准：本项目成交服务费按计价格[2002]1980号文件规定收取，由成交供应商向采购代理机构支付。</p> <p>七、公告期限：自本公告发布之日起1个工作日。</p> <p>八、其他补充事宜：公告媒体：www.ccgp.gov.cn（中国政府采购网）、www.zfcg.gxzf.gov.cn (广西壮族自治区政府采购网)、zfcg.nanning.gov.cn（南宁市政府采购网）、www.nnggzy.org.cn（南宁市公共资源交易中心网）。</p> <p>九、凡对本次公告内容提出询问，请按以下方式联系。</p> <p></p> <p>名称：宾阳县人民医院</p> <p>地址：宾阳县宾州镇仁爱街137号</p> <p>联系方式：磨凌华；0771-8221116</p> <p>2、采购代理机构信息</p> <p>名称：广西万盯卯招标咨询有限公司<a href="javascript:;" class="company-name-flag" lay-id="26F07783FA5CAB9A7A245469571ACCE701BAE889B21EE792ABEC20D320706C31039B7BA621357E46226BC7C32CA7B00C"><i class="iconfont icon-gongsi"><span class="ie-only">&#xe600;</span></i>企业信息</a></p> <p>地址：南宁市仙葫大道西184号B区2号楼</p> <p>联系方式：</p> <p>3、项目联系方式</p> <p>项目联系人：陆梅珍、陆义春</p> <p>电话：0771-5841135</p> <p></p> <p>广西万盯卯招标咨询有限公司<a href="javascript:;" class="company-name-flag" lay-id="26F07783FA5CAB9A7A245469571ACCE701BAE889B21EE792ABEC20D320706C31039B7BA621357E46226BC7C32CA7B00C"><i class="iconfont icon-gongsi"><span class="ie-only">&#xe600;</span></i>企业信息</a></p> <p>                                                                                                  2020年12月31日</p> <p><br></p>'

from LAC import LAC
lac = LAC()
hp_key_list=[
'疗养院', 
'保健中心', 
'保健站', 
'保健总站', 
'预防控制中心', 
'防控中心', 
'医务室',
'防治中心', 
'防治所', 
'专科中心', 
'疾控中心',
 '疾病控制中心', 
'防治站',
'计划生育服务站',
 '计生服务站', 
'护理部', 
'防治站', 
'计划生育服务站', 
'计生服务站', 
'护理部', 
'精神病院', 
'保健院',
'妇幼院',
'卫生院',
'卫生站',
'卫生服务站',
'卫生服务中心',
'医院', 
'东院', 
'西院', 
'南院', 
'北院', 
'本院', 
'院区', 
'附院', 
'总院', 
'分院'    
]
hp_key_word="|".join(hp_key_list)
def extract_word(content):
    #content = content.replace(' ','/')
    content = content.split(' ')
    lac_result = lac.run(content)
    for i,item in enumerate(lac_result):
                #text = texts[i]
                #text = content
                words = item[0]
                tags = item[1]
                for i,word in enumerate(words):
                  print("word:%s,tag:%s"%(word,tags[i]))
    print("------")
                #print(tags)

#print(df_temp)

#etree.fromstring(text)
#html = etree.HTML(text)
#html.
# print(html)
find_key_part4word_dict={
    '主要标的信息':'品牌',
    '成交情况':'产品'
}
extra_process_dict={
'主要标的信息':{'供应商名称':['企业名称','供应商名称'],
               '产品':['名称','货物名称'],
               '品牌':['品牌','  品牌','货物品牌'],
               '型号':['规格要求','货物型号','规格型号'],
               '数量':['数量/单位','货物数量','数量'],
               '价格':['单价（元）/优惠率','货物单价(元)','单价（元）'],
               '金额':[]},
'成交情况':{'供应商名称':['成交供应商名称','供应商名称','预成交供应'],
            '产品':['货物服务名称','服务名称','采购内容'],
            '品牌':[''],
            '型号':[''],
            '数量':[''],
            '价格':[''],
            '金额':['成交结果','成交结果（元）','中标价格','成交金额','成交金额（万元）','金额（元）','金额(元)'],
}    
}
product_name=['MR','磁共振','核磁','超声','B超','彩超','多普勒','呼吸机','麻醉机','麻醉仪','麻醉呼吸机','x射线计算机断层扫描系统','CT']




# class project_item():
#     self.project_code = ''
#     self.vendor=''
#     self.product_name = ''
#     self.brand =''
#     self.model = ''
#     self.unit_price = 0
#     self.quantity   = 0
#     self.amount = 0

parser = etree.HTMLParser(encoding='utf-8')
def get_xpath_html(content):
    html_ = etree.parse(StringIO(content),parser=parser)
    return html_
def is_valid(content,product):
    #html_ = etree.parse(StringIO(content),parser=parser)
    result_ = content.xpath('//*[contains(text(),"%s")]'%product)
    return True if result_ else False
def extra_project_code(html_,content,product):
   
    project_code_str = None
    tag_list = ['td','p','div']
    filter_key_word = ['项目编号','项目编码']
    xpath_template = '//%s[contains(text(),"%s")]/.'
    
    xpath_content = ''
    # for tag in tag_list:
    #     xpath_content += xpath_template%(tag,filter_key_word)
    # xpath_content = xpath_content[:-1]
    xpath_content = "|".join([ xpath_template%(tag,key_word) for tag in tag_list for key_word in filter_key_word ])
    
    if is_valid(html_,product):
        
        if re.findall(r'(\（["项目编号:"].*?\）)',content):
                print(re.findall(r'(\（["项目编号:"].*?\）)',content))
                split_list =project_code_str = re.findall(r'(\（["项目编号:"].*?\）)',content)[0].replace("（",'').replace("）","").split(":")
                if len(split_list) > 1 :
                  project_code_str = split_list[1]
        elif re.findall(r'<p>(.*?)项目编号：(.*?)</p> <p>计划编号：',content):
            project_code_str = re.findall(r'<p>(.*?)项目编号：(.*?)</p> <p>计划编号：',content)[1]
        elif re.findall(r' 项目编号:(.*)? 采购方式' ,content):
                project_code_str = re.findall(r' 项目编号:(.*)? 采购方式',content)[0].replace(" 采购方式","").split(":")[0]
        elif re.findall(r'（采购计划编号）:(.*)? 三、',content):
                project_code_str = re.findall(r'（采购计划编号）:(.*)? 三、',content)[0].replace("（采购计划编号）","").replace("三、","").split(":")[0]
        else:
            result_project_code_tag = html_.xpath(xpath_content)
            #print(result_project_code_tag)
            project_code_list = []
            if result_project_code_tag:
                tag_text = result_project_code_tag[0].xpath('.//text()')
                project_code_list = tag_text[0].split(":")
                project_code_list.remove('') if '' in project_code_list else False
                project_code_list.remove(' ') if ' ' in project_code_list else False
                sibling_count = result_project_code_tag[0].xpath('.//../*')
                project_code_parse = None
                if len(sibling_count) > 1:
                        project_code_parse = result_project_code_tag[0].xpath('.//following-sibling::*[1]/./text()')
                elif len(sibling_count) == 1:
                        project_code_parse = result_project_code_tag[0].xpath('.//../following-sibling::*[1]/p/./text()')
                if project_code_parse:
                            project_code_list.append(project_code_parse[0])
               
            if len(project_code_list) > 1:
                project_code_str = project_code_list[1]
 
    return project_code_str

def extra_project_info(content,product):
    vendor = '' #供应商名称
    #product = ''#产品
    brand = ''#品牌
    model = ''#型号
    unit_price = 0#单价
    quantity = 0#数量
    amount = 0#金额
    
    tag_list = ['td','p','td/p']
    filed_list = ["供应商名称","产品","品牌","型号","价格","数量","金额"]
    #filter_key_word = '项目编号'
    xpath_template = '//%s[contains(text(),"%s")]/.|'
    sub_tag_list = ['td','td/p']
    result = []
    for key,value in extra_process_dict.items():
        xpath_content = ''
        data_dict = {}
        padding_dict = {}
        for tag in tag_list:
            xpath_content += xpath_template%(tag,key)
        xpath_content = xpath_content[:-1]
        current_node = content.xpath(xpath_content)
        #print("current_node:%s"%key)
        #print(current_node)
        if current_node:
            #vendor = value.get('供应商名称')
            find_key_part4word = value.get(find_key_part4word_dict.get(key))
            current_node=current_node[0]
            xpath_content_list = ['//%s[contains(text(),"%s")]/.'%(tag,v) for v in find_key_part4word for tag in sub_tag_list ]
            xpath_content = "|".join(xpath_content_list)
            #print(xpath_content)
            _element = content.xpath(xpath_content)
            filed_index_dict = {}
            data_list = []
            if _element:
                _table = list(_element[0].iterancestors('table'))
                #print(_table)
                is_filed_key = ['']
                filter_content = ['详见文件','详见合同','详见附件','详细配置见标书内容','详见招标文件']
                for i,e_tr in enumerate(_table[0].iterchildren()):
                    e_tr_list = e_tr.xpath('.//text()')
                    #print(e_tr_list)
                    for v_i,e_td in enumerate(e_tr.iterchildren()):
                                    e_td_text = str(e_td.text).strip()
                                    e_td_text_list = e_td.xpath('.//text()')
                              
                                    filed_index = v_i
                                    #if not e_td_text:
                                    #if e_td_text in ['None','']:
                                    for s_tag_i,s_tag in enumerate(e_td.iterchildren()):
                                            if s_tag.tag in 'p':
                                              #print(s_tag.text)      
                                              e_td_text = str(s_tag.text).strip()
                                            elif s_tag.tag == 'br':
                                              e_td_text += str(s_tag.text).strip()                                      #print("e_tr:%d e_td_text:%s"%(i,e_td_text))
                                    #if e_td.getchildren():
                                    #判断 以下两种结构中是否包含所需要的产品 
                                    if not e_tr.xpath('.//td[contains(text(),"%s")]|.//td/p[contains(text(),"%s")]'%(product,product)): 
                                        for filed in filed_list:
                                            if e_td_text in value.get(filed):
                                                filed_index_dict[filed_index]=filed
                                                is_filed_key.append(str(e_td.text).strip())
                                                break
                                            #else:
                                            #    padding_dict[filed]=''
                                    else:
                                        if e_td_text not in filter_content :
                                            #if not e_td_text:
                                            if  e_td_text in ['None','']:
                                                for s_tag_i,s_tag in enumerate(e_td.iterchildren()):
                                                   if s_tag.tag == 'table':
                                                      for s_tr_i,s_tr in  enumerate(s_tag.iterchildren()):
                                                          for s_table4td_i,s_table4td_ in enumerate(s_tr.iterchildren()):
                                                              #print(content)
                                                              if s_table4td_i == 0:
                                                                  data_dict['供应商名称']=s_table4td_.text
                                                                  #del padding_dict['供应商名称']
                                                              elif s_table4td_i == 2:
                                                                  data_dict['金额']=s_table4td_.text
                                                                  #del padding_dict['金额']
                                            else:
#                                                 print(e_td_text)
#                                                 print(filed_index)
#                                                 print(filed_index_dict.get(filed_index))
#                                                 print("######")
                                                if filed_index_dict.get(filed_index):
                                                    data_dict[filed_index_dict.get(filed_index)]=e_td_text

                #将未取的数据填充为''
                if len(data_dict)>0:
                    for key in set(filed_list).difference(set(data_dict.keys())):
                        data_dict[key]=''
                    data_list.append(data_dict)
                    result.append(data_dict)        


 
#             print("data_dict:")
#             print(data_list)
#             print(result)
#             print("--------")
        
    return result    

def extra_hp(content):
          lac_result = lac.run([content])
          result = []
          for i,item in enumerate(lac_result):
            #text = content
            words = item[0]
            tags = item[1]
            for t_i,tag in enumerate(tags):
                if tag in ['ORG'] and re.findall(hp_key_word,words[t_i]):
                    result.append(words[t_i])
          return "/".join(list(set(result)))
           
        

count = 1
def parse_html(content):
    #content =  content.replace('<bbr>','')
    content =  content.replace('<bbr>','')
    content =  content.replace('：',':')
    html_ = etree.parse(StringIO(content),parser=parser)
    ib_project_info = {}
    #product_list =['麻醉','超声']
    product_list = product_name
    project_code_list = []
    project_info_list = []
    for product in product_list:
        if is_valid(html_,product):
            print(product)
        # if project_code:
        #     ib_project_info['project_code'] = project_code
            if re.findall(r'主要标的信息|成交情况',content):
            #if re.findall(r'SCIT-FT（Z）-2020110003',content):
                #提取项目编号
                project_code = extra_project_code(html_,content,product)
                project_code_list.append(project_code)
            #    print("项目编号:%s"%project_code)
            #if re.findall('儿童麻醉',content):
                #print(re.findall(r'主要标的信息',content))
                #print(product)
                project_info_list.append(extra_project_info(html_,product))
                #count +=1
                #print("--------------------------")
            #print(count)
            #print(content)
            # print(ib_project_info)
            #print("-----")
    return project_code_list,project_info_list
def process_content(df):
    url_list = []
    content_list = []
    project_code_list = []
    project_info_list = []
    hp_list = []
    for index,row in tqdm(df.iterrows()):
        url = row['url']
        content = row['content']
        url_list.append(url)
        content_list.append(content)
        project_codes,project_infos=parse_html(content)
        print(project_infos)
        #project_code_list.append(list(set(project_codes)) if len(project_codes) else [])
        #project_info_list.append(list(set(project_infos)) if len(project_infos) else [])
        project_code_list.append(project_codes)
        project_info_list.append(project_infos)
        hp_list.append(extra_hp(content))
    df_result = pd.DataFrame({'url':url_list,
                      'content':content_list,
                      'project_code':project_code_list,
                      'project_info':project_info_list,
                      'hospital':hp_list })
    return df_result
        
#print(extract_word(text))
#四川省麻醉机数据_20210428  含html的麻醉机数据_20210419
#parse_html(text)
df = pd.read_excel('./data/测试数据.xlsx')
df_temp = df
df_temp.fillna('<html></html>',inplace=True)

df_result = process_content(df_temp)
# df_result.to_csv('./data/GE_IB_测试数据.csv',index=False)
# print(df_result)
#df_temp.html_content.apply(parse_html)
#df_temp.head(10).content.apply(extract_word)
#df_temp.html_content.apply(parse_html)
#df_temp['project_is_true'] = df_temp.html_content.apply(parse_html)
#df_temp['project_code'] = df_temp.html_content.apply(parse_html)
#df_temp.to_excel('./result_excel_.xlsx',index=False)
# #df_temp = df.loc[:,['html_content']]
# print(df_temp)
#print(result)