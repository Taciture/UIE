import re
import cpca
import pandas as pd
from tqdm import tqdm
import sys
sys.path.append('/opt/notebooks/notebooks/')
from IData.utils.paddlehub_embedding  import Word2VecPaddleHub
from IData.config.modul_parameter import *
class CheckHosptial():
    def __init__(self):
#         self.df_lookup_hp = self.read_data4excel('./test_doc/lookup_未匹配上库中的医院名称.xlsx')
#         self.df_lookup_hp.fillna('',inplace=True)
#         print("初始化df_lookup_hp")
#         self.df_source_hp = self.read_data4excel('./test_doc/source_库中的医院名称.xlsx')
#         self.df_source_hp.fillna('',inplace=True)
#         print("初始化df_source_hp")
        #self.province_list = province_list = ['上海市','天津市 ','重庆市','北京市']
        self.city_dict={
        "河北省":"石家庄|唐山|秦皇岛|邯郸|邢台|保定|张家口|承德|沧州|廊坊|衡水",
        "山西省":"太原|大同|阳泉|长治|晋城|朔州|晋中|运城|忻州|临汾|吕梁",
        "内蒙古自治区":"呼和浩特|包头|乌海|赤峰|通辽|鄂尔多斯|呼伦贝尔|巴彦淖尔|乌兰察布|兴安|锡林郭勒|阿拉善",
        "天津市":"和平|河东|河西|南开|河北|红桥|东丽|西青|津南|北辰|武清|宝坻|滨海新|滨海|宁河|静海|蓟州",
        "天津直辖市":"和平|河东|河西|南开|河北|红桥|东丽|西青|津南|北辰|武清|宝坻|滨海新|滨海|宁河|静海|蓟州",
        "辽宁省":"沈阳|大连|鞍山|抚顺|本溪|丹东|锦州|营口|阜新|辽阳|盘锦|铁岭|朝阳",
        "吉林省":"长春|吉林|四平|辽源|通化|白山|松原|白城|延边朝鲜族自治州|延边",
        "黑龙江省":"哈尔滨|齐齐哈尔|鸡西|鹤岗|双鸭山|大庆|伊春|佳木斯|七台河|牡丹江|黑河|绥化|大兴安岭",
        "上海市":"黄浦|徐汇|长宁|静安|普陀|虹口|杨浦|闵行|宝山|嘉定|浦东新|金山|松江|青浦|奉贤|崇明",
        "上海直辖市":"黄浦|徐汇|长宁|静安|普陀|虹口|杨浦|闵行|宝山|嘉定|浦东新|金山|松江|青浦|奉贤|崇明",
        "江苏省":"南京|无锡|徐州|常州|苏州|南通|连云港|淮安|盐城|扬州|镇江|泰州|宿迁",
        "安徽省":'合肥|芜湖|蚌埠|淮南|马鞍山|淮北|铜陵|安庆|黄山|滁州|阜阳|宿州|六安|亳州|池州|宣城',
        "福建省":"福州|厦门|莆田|三明|泉州|漳州|南平|龙岩|宁德",
        "甘肃省":"嘉峪关|兰州|金昌|白银|天水|武威|张掖|平凉|酒泉|庆阳|定西|陇南|临夏回族|甘南藏族|临夏|甘南",
        "广东省":"广州|韶关|深圳|珠海|汕头|佛山|江门|湛江|茂名|肇庆|惠州|梅州|汕尾|河源|阳江|清远|潮州|揭阳|云浮|中山|东莞",
        "广西壮族自治区":"南宁|柳州|桂林|梧州|北海|防城港|钦州|贵港|玉林|百色|贺州|河池|来宾|崇左",
        "贵州省":"贵阳|六盘水|遵义|安顺|毕节|铜仁|黔西南布依族苗族|黔东南苗族侗族|黔南布依族苗族",
        "海南省":"海口|三亚|三沙",
        "河南省":"郑州|开封|洛阳|平顶山|安阳|鹤壁|新乡|焦作|濮阳|许昌|漯河|三门峡|南阳|商丘|信阳|周口|驻马店",
        "湖北省":"武汉|黄石|十堰|宜昌|襄阳|鄂州|荆门|孝感|荆州|黄冈|咸宁|随州|恩施土家族苗族|恩施",
        "湖南省":"长沙|株洲|湘潭|衡阳|邵阳|岳阳|常德|张家界|益阳|郴州|永州|怀化|娄底|湘西土家族苗族|湘西",
        "江西省":"南昌|景德镇|萍乡|九江|新余|鹰潭|赣州|吉安|宜春|抚州|上饶",
        "宁夏回族自治区":"银川|石嘴山|吴忠|固原|中卫",
        "青海省":"西宁|海东|海北藏族|黄南藏族|海南藏族|果洛藏族|玉树藏族|海西蒙古族藏族|海北|黄南|果洛|玉树|海西|海南",
        "山东省":"济南|青岛|淄博|枣庄|东营|烟台|潍坊|济宁|泰安|威海|日照|莱芜|临沂|德州|聊城|滨州|菏泽",
        "陕西省":"西安|铜川|宝鸡|咸阳|渭南|延安|汉中|榆林|安康|商洛",
        "四川省":"成都|自贡|攀枝花|泸州|德阳|绵阳|广元|遂宁|内江|乐山|南充|眉山|宜宾|广安|达州|雅安|巴中|资阳|阿坝藏族羌族|甘孜藏族|凉山彝族|阿坝|甘孜|凉山",
        "西藏自治区":"拉萨|昌都|山南|日喀则|那曲|阿里|林芝",
        "新疆维吾尔自治区":"乌鲁木齐|克拉玛依|吐鲁番|哈密|昌吉|博尔塔拉|巴音郭楞|阿克苏|克孜勒苏柯尔克孜|喀什|和田|伊犁哈萨克|塔城|阿勒泰",
        "云南省":"昆明|曲靖|玉溪|保山|昭通|丽江|普洱|临沧|楚雄|红河|文山|西双版纳|大理|德宏|怒江傈|迪庆|怒江",
        "浙江省":"杭州|宁波|温州|嘉兴|湖州|绍兴|金华|衢州|舟山|台州|丽水",
        "重庆市":"重庆|万州|涪陵|渝中|大渡口|江北|沙坪坝|九龙坡|南岸|北碚|綦江|大足|渝北|巴南|黔江|长寿|江津|合川|永川|南川|璧山|铜梁|潼南|荣昌|开州|梁平|武隆|城口|丰都|垫江|忠县|云阳|奉节|巫山|巫溪|石柱|秀山|酉阳|彭水",
        "重庆直辖市":"重庆|万州|涪陵|渝中|大渡口|江北|沙坪坝|九龙坡|南岸|北碚|綦江|大足|渝北|巴南|黔江|长寿|江津|合川|永川|南川|璧山|铜梁|潼南|荣昌|开州|梁平|武隆|城口|丰都|垫江|忠县|云阳|奉节|巫山|巫溪|石柱|秀山|酉阳|彭水",
        "北京市":"东城|西城|宣武|崇文|朝阳|丰台|海淀|延庆|昌平|顺义|房山|平谷|密云|通州|门头沟|大兴|怀柔",
        "北京直辖市":"东城|西城|宣武|崇文|朝阳|丰台|海淀|延庆|昌平|顺义|房山|平谷|密云|通州|门头沟|大兴|怀柔",
        "台湾省":"",
        "默认省":"",
        "澳门特别行政区":"",
        "香港特别行政区":"",
        }
        self.emb = Word2VecPaddleHub()
        self.emb.init_word2vec_v1_1()
        self.hospital_querys = []
        self.hospital_targets = []
        self.hospital_query_indexs = []
        self.hospital_target_indexs = []
        self.hospital_target_deleted = []
        self.hospital_std_ = []
        self.hospital_target_std = []
        self.is_contained = []
        self.sim_vals = []
        self.reasons = []
        self.results = []
        self.directly_under_pattern ="|".join(['上海市','天津市','重庆市','北京市','上海','天津','重庆','北京'])
        self.hospital_type_dic = {
            "部队医院":"中国人民解放军|解放军|武装警察|武警|空军|海军|陆军|火箭军|军医|兵团|军工|兵器|部队",
            '卫生室':'医务室|卫生室|中心卫生院|中心卫生所|中心卫生站|中心卫生服务中心|卫生院|卫生所|卫生站|卫生服务站|卫生站|服务站|服务中心|卫生服务中心|卫生健康服务站|卫生中心',
            '疾控中心':'疾病控制中心|疾控中心|疾病预防|预防控制中心|防控中心|防治中心|防治所|防治站',
            '保建中心':'诊断中心|诊疗中心|保健所|保健院|保健服务中心|保健站|保健总站|疗养院|休养所|养老康复中心|康复中心|疗养',
            '诊所':'诊所|诊疗所|门诊部|综合门诊部',
            '计划生育机构':'保健计划生育服务站|计划生育服务中心|计划服务站|计划生育服务站|计划生育中心',
            "急救中心":"急救中心医院|120急救中心|120急救站|急救中心|急救站|紧急救援|急诊|抢救中心|紧急医疗救援",
            "职工医院":"职工医院|铁路医院|矿山医院|职工|职工总医院",
            "血站":"血站|血液站|血液",
            "中医骨伤医院":"骨伤科|骨科|中医骨伤科|中西医结合骨伤|中医骨伤|中西医结合|中医医院|中西医|中医院",
            "其他":"研究院|研究所",
            '医院':'(.*(?:中心|治疗基地|诊疗基地)$)|(医院|总医院|总院|本院|分院)',           
       }
        self.army_services = {
        "武警":"武装警察|武警|武装武警察",            
        "空军":"空军",
        "海军":"海军",
        "陆军":"陆军|解放军",
        "火箭军":"火箭军",
        "炮兵":"炮兵"    
        }
        self.military_region = ""
#         self.serial_number_pattern ='([一二三四五六七八九十O〇]{1,}[医院|门诊|干休所|门诊部|诊所|职工医院|铁路医院|矿山医院|职工总医院|人民医院])'
#        self.serial_number_pattern = '([第]?[一二三四五六七八九十0〇]{1,})'
        self.serial_number_pattern = '([第]*[一二三四五六七八九十0〇○]{1,}(?=医院|门诊|干休所|门诊部|诊所|职工医院|铁路医院|矿山医院|卫生室|职工总医院|人民医院|部队医院|部队门诊部|总医院|厂职工医院|解放军医院|研究院|研究所)*)'
#         self.hospital_name = '([第]?[一二三四五六七八九十O〇]{1,}(?=医院|门诊|干休所|门诊部|诊所|职工医院|铁路医院|矿山医院|职工总医院|人民医院)|[第]?\d{1,})'
        self.cn2num ={"〇":"0",
                      "一":"1",
                      "二":"2",
                      "三":"3",
                      "四":"4",
                      "五":"5",
                      "六":"6",
                      "七":"7",
                      "八":"8",
                      "九":"9",
                      "零":"0",
                      "○":"0"
                     }
        self.specialized_department ={
         "妇幼":"妇幼|妇产|儿童|儿科|妇科|女子|小儿",
         "口腔":"口腔|牙科",
         "精神":"精神|精神病|精神病专科",
         "结核":"结核|结核病|肺结核",
         "烧伤":"烧伤|烫伤",
         "眼科":"眼科",
         "美容":"美容|医疗美容|整形美容",
         "其他":"职业病|特殊疾病|专科",
         "肿瘤":"肿瘤|肿瘤病",
         "血液病":"血液病|血液专病",
         "肝胆病":"肝病|肝胆病|肝胆外科",
         "传染病":"传染病",
         "戒毒":"戒毒|强制隔离戒毒",
         "肾病":"肾病|肾脏病|泌尿",
         "肛肠":"肛肠|肛肠专科",
         "结石科":"结石|结石科|结石病",
         "男科":"男科|男子",
         "耳鼻喉":"耳鼻喉|耳鼻|耳鼻咽喉",
         "皮肤性病":"皮肤病|皮肤性病科",
         "生殖":"生殖|生殖卫生|生殖医学",
         "癫痫病":"癫痫病",
         "白癜风":"白癜风",
         "代谢病":"代谢病",
         "外科":"普外科|脑处科|胸外科|外科",
         "内科":"心内科|神经内科|内科",
         "药科":"药物|药学|药物临床",
         "影像科":"影像|CT|核磁|超声|MRI|放射|PET-CT",
         "心脑":"心脑",
         "心肺":"心肺",
         "心血管":"心血管",
         "糖尿病":"糖尿",
         "消化":"消化|胃肠",
         #中医骨科":"骨伤科|骨科|中医骨伤科|中西医结合骨伤|中医骨伤|中西医结合|中医医院|中西医|中医院",
        }
              
        self.village_key_word = "村|村镇|庄镇|庄"
        self.brahcn_flag_word = "院区|东院|南院|北院|西院|分院|附院|西区|东区|南区|北区|国际部"
        self.branch = "([^医院]{2,5}(?:%s))"%self.brahcn_flag_word 
        self.province_pattern = "(.{2})[省]"
        self.city_pattern = "(.{2}[市|区])"
        self.city_pattern_ = "(.{2,5}[市|盟])"
        self.district_pattern = "(.{1,6}[市|县|自治县|区|旗]%s)"
        #self.town_pattern="(.{2,8}[乡|乡镇|镇])"
        self.town_pattern="(.{2,8}(?:乡镇|乡|镇))"
        self.village_pattern = "(.{1,5}(?:%s))"%self.village_key_word
        self.community_pattern = "(.{2,19}(?:街道社区|街道南区社区|街道东区社区|街道北区社区|街道西区社区|社区|街道办事处|街道办事处社区|街道办事处区|生产队|生产大队))"
        self.org_pattern = "集团有限公司|有限公司|部队|大学|集团公司|研究所|医学院|公司|研究会|协会|学会"
        self.division_dict={        
        "province":self.province_pattern,
        "city":self.city_pattern_,
        "district":self.district_pattern,
        "town":self.town_pattern,
        "village":self.village_pattern,
        "community":self.community_pattern
        }

        print("初始化完成")
     
    def process_division(self,content,province):
        result = {}
        prov,city,district,_ = self.get_province_city_(content)
        for key,val in self.division_dict.items():
            result_tmp = []
            if key == 'province':
                result[key] = prov
                content = content.replace("省",'').replace(prov,'')
            if key == 'city':
                result[key] = city
                content = content.replace(city,'').replace(city[:-1],'')
            if key == 'district':
                result[key] = district
                content = content.replace(district,'').replace(district[:-1],'')
            if re.findall(val,content):
                temp = list(set(re.findall(val,content)))
                for v in temp:
                    if key == "community":
                        if re.findall("社区|办事处|办事处区|街道",v):
                          c_t  = []
                          for  split_word in re.findall("社区|办事处|办事处区|街道",v):
                            if v.find(split_word) > -1:
                                for t in v.split(split_word):
                                    if not t == '':
                                       c_t.append(t)
                          v = "|".join(c_t)
                    result_tmp.append(v)
                    content = content.replace(v,'').replace(v[:-1],'').replace(district,'').replace(district[:-1],'').replace("省",'').replace(prov,'')
                result[key] = "|".join(result_tmp) if len(result_tmp) > 0 else ''
        return content,result
                
    def read_data4excel(self,path,sheet_name):
        return pd.read_excel(path,sheet_name=sheet_name)
        
    def get_hospital_type(self,content):
        hospital_type = ''
        replace_words = []
        for key,value in self.hospital_type_dic.items():
            if re.findall(value,content):
                temp = list(set(re.findall(value,content)))
                if key in ['医院']:
                   replace_words.append(temp[0][0])
                   replace_words.append(temp[0][1])
                else:
                   replace_words= temp           
                for p in replace_words:
                    if content.find(p) > -1:
                        content = content.replace(p,'')
                return key,content
        return '',content
    
    def ch2num(self,serial_number):
        result = []
        for t in serial_number:
            if self.cn2num.get(t):
                result.append(self.cn2num.get(t))
            else:
                result.append(t)
        return "".join(result)
    
    def check_serial_number(self,query_serial_number,target_serial_number):
        if query_serial_number == "第一" or target_serial_number == "第一":
            return True
        if self.ch2num(query_serial_number) == self.ch2num(target_serial_number):
            return True
        else:
            return False
    def get_hp_type_sp_dep(self,hospital_raw):
        sp_dep,hospital = self.get_specialized_department(hospital_raw)
        hp_type,hospital = self.get_hospital_type(hospital)
        if sp_dep=='中医骨科':
            hp_type="医院"
        return sp_dep,hp_type,hospital
    def _init_chunk(self,df,province):
        df["specialized_department"]=""
        df["serial_number"]=""
        df["army_services"]=""
        df["org"]=""
        df["village"]=""
        df["community"]=""
        df["branch"]=""
        df["hp_type"]=""
        df["key_word"]=""
        df["town"]=""
        for i,row in tqdm(df.iterrows()):
            hospital_raw = str(row['hospital'])
            hospital = self.hp_name_process(hospital_raw)
            # TEST_20220119_蒋湘欣 去_省市县处理
            result =  self.get_chunk_(re.sub('_.+?(?:市|区|州|县|盟)$','',hospital.replace("("," ").replace(")"," ").replace("（"," ").replace("）"," ")),province)
            df.loc[i,["province"]] = province
            df.loc[i,["city"]] = str(row['city']) if len(row['city'])>0 else result.get('city')
            df.loc[i,["district"]] = str(row['district']) if len(row['district'])>0 else result.get('district')
            df.loc[i,["specialized_department"]] = result.get('specialized_department')
            df.loc[i,["serial_number"]] = result.get('serial_number')
            df.loc[i,["army_services"]] = result.get('army_services')
            df.loc[i,["org"]] = result.get('org')
            df.loc[i,["village"]] = result.get('village')
            df.loc[i,["community"]] = result.get('community')
            df.loc[i,["branch"]] = result.get('branch')
            df.loc[i,["hp_type"]] = result.get('hp_type')
            df.loc[i,["key_word"]] = result.get('key_word')
            df.loc[i,["town"]] = result.get('town')
            df.loc[i,["hospital"]] = hospital_raw
        return df    
            
        
    def get_chunk_(self,hospital,province):
        result_chunk = {
        "specialized_department":"",
        "serial_number":"",
        "army_services":"",
        "org":"",
        "village":"",
        "community":"",
        "branch":"",
        "hp_type":"",
        "key_word":"",
        "town":"",
        "province":"",
        "city":"",
        "district":"",
        }
        sp_dep,hp_type,hospital = self.get_hp_type_sp_dep(hospital)
        hospital,div_dict =self.process_division(hospital,province)
        for key,val in div_dict.items():
                 result_chunk[key] = val
        result_chunk["serial_number"],hospital = self.get_serial_number(hospital)
        #sp_dep,hp_type,hospital = self.get_hp_type_sp_dep(hospital)
        #result_chunk["specialized_department"],_ = self.get_specialized_department(hospital)
        result_chunk["specialized_department"] = sp_dep
        result_chunk["army_services"] = self.get_army_services(hospital)
        hospital,org = self.get_org(hospital)
        result_chunk["org"]= org
        #hospital,hp_type = self.get_hospital_type(hospital)
        #print(hospital,hp_type)
        result_chunk["hp_type"] = hp_type
        branch = self.get_branch(hospital)
        result_chunk["branch"] = branch
        result_chunk["key_word"]=hospital
        return result_chunk
    
    def hp_name_process(self,hp):
        prefix_word = '医院|妇幼保健院|卫生服务中心|卫生服务站|卫生院'
        suffix_word = '科|中心|楼|室|部'
        hp_pattern = '(%s)(.{2,8})(?=%s)'%(prefix_word,suffix_word)
        if re.findall(hp_pattern,hp):
           hp_temp= re.findall(hp_pattern,hp)[0][1]
           hp_temp_suffix = re.findall(suffix_word,hp)[0]
           if hp_temp_suffix == '中心':
              hp = hp[:-(2+len(hp_temp))]
           else:
               hp = hp.replace(hp_temp,'').replace(hp_temp_suffix,'')
        return hp
        
           
    def get_serial_number(self,content):
        result = []
        result_replace = []
        for tmp in re.findall(self.serial_number_pattern,content):
            if tmp != "第一":
                #content = content.replace(tmp,'')
                result_replace.append(tmp)
            tmp = self.ch2num(tmp)
            result.append(tmp)
#         tmp = re.findall(self.serial_number_pattern,content)[0] if re.findall(self.serial_number_pattern,content) else ''
#         tmp = self.ch2num(tmp)
#         if tmp != "第一":
#             content = content.replace(tmp,'')
        result_replace = sorted(result_replace,key = lambda i:len(i),reverse=True)
        for tmp in result_replace:
            content = content.replace(tmp,'')
        return "|".join(result),content
    
    def get_army_services(self,content):
        for key,value in self.army_services.items():
            if re.findall(value,content):
                return key
        return ''
    
    def get_branch(self,content):
        #if re.findall(self.branch,content):
            
        return re.findall(self.brahcn_flag_word,content)[0] if re.findall(self.branch,content) else  ''
    
    def get_specialized_department(self,content):
        for key,value in self.specialized_department.items():
            if re.findall(value,content):
                #print(value)
                for p in re.findall(value,content):
                     for c in re.findall("医院|诊所|职工医院|门诊部",content):
                          if content[len(content)-len(c):] == c:
                              content = content.replace(p,'').replace("科","")
                              return key,content
                          else:
                              content = content.replace(p,'').replace("科","")
                              return '',content
        return '',content
    
    def get_province_city_(self,content):
        df  = cpca.transform([content])
        if not df.empty:
            df.fillna("",inplace=True)
            province = df["省"].tolist()[0]
            city = df["市"].tolist()[0]
            district = df["区"].tolist()[0]
            content = content.replace(province,'').replace(city,'')
            return province,city,district,content
        return '','','',content
    
    def get_province(self,content):
        result_province = ''
        for p in re.findall(self.province_pattern,content):
            if "省" in p:
                result_province = p
                content = content.replace(p,'')
        return content,result_province

    
    def get_city(self,content):
        result_city = ''
        for p in re.findall(self.city_pattern,content):
            if "市" in p:
                result_city = p
            if not '社区' in p:
                content = content.replace(p,'')
        return content,result_city
    def get_city4prov(self,content,prov):
        city_pattern = self.city_pattern_%(self.city_dict.get(prov))
        result_city = None
        for p in re.findall(city_pattern,content):
            if "市" in p:
                result_city = p
            if not '社区' in p:
                content = content.replace(p,'')
        return content,result_city
    
    def get_community(self,content):
        result_community_list = []
        for p in re.findall(self.community_pattern,content):
                print(p)
                result_community_list.append(p.replace("街道社区","|").replace("街道办事处社区","|").replace("社区","|"))
                content = content.replace(p,'')
        return content, "|".join(result_community_list) if len(result_community_list) >0 else ''
    
    def get_org(self,content):
        result_org = ''
        result_list = []
        if re.findall(self.org_pattern,content):
            result_list = list(set(re.findall(self.org_pattern,content)))
            for p in result_list:
                if content.find(p) > -1:
                    result_org = content[:content.index(p)+len(p)]
                    content = content.replace(result_org,'')
        return content,result_org

    def filter_data(self,df,content):
        df_result = df
        content = content
        filter_list =  content.split("|")
        if len(content.split("|")) > 0:
           filter_list=list(set(filter_list))
           filter_list.reverse()
        for v in filter_list:
           if v not in ['',' ']:
                 df_result = df_result[df_result.hospital.str.contains(v)]
                 break
        return df_result
    
    def filter_data_by_key(self,df,key,content):
        df_result = df
        content = content
        filter_list =  content.split("|")
        if len(content.split("|")) > 0:
           filter_list=list(set(filter_list))
           filter_list.reverse()
        for v in filter_list:
           if v not in ['',' ']:
                df_result = df_result[df_result[key].astype('str').str.contains(v)]
                #print(df_result) 
                break
        return df_result

    
    def filter_data_by_field(self,df,field):
        df_result = df
        query = " %s=='' "%field
        return df.query(query)
    
    def filter_village(self,df,vaillage):
        df_result = df
        vaillage = vaillage
        filter_list =  vaillage.split("|")
        if len(vaillage.split("|")) > 0:
           filter_list=list(set(filter_list))
           filter_list.reverse()
        for v in filter_list:
           if v not in ['']:
                 df_result = df_result[df_result.hospital.str.contains(v)]
                 break
        return df_result
        
    def filter_community(self,df,community):
        df_result = df
        filter_list = community.split("|")
        if len(community.split("|")) > 0:
           filter_list=list(set(filter_list)) 
           filter_list.reverse()
        for c in  filter_list:
          if c not in ['']:
              #if not df_result[df_result.community.str.contains(c)].empty:  
                 #df_result = df_result[df_result.community.str.contains(c)]
                 df_result = df_result[df_result.hospital.str.contains(c)]
                 break

        return df_result

    def filter_key_word(self,df,key_word):
        key_word_cut = self.emb.get_words4JieBa(key_word)
        key_word = "".join(list(dict.fromkeys(key_word_cut)))
        df_list = []
        filter_word = ['乡','镇','村','县','市','区','乡镇','医院',"大学","病","中心","总公司","公司","总医院","中国","集团","有限公司",""," "]
        df_result = df
        if len(key_word_cut) > 0:
                key_word_cut.reverse()
                for cut_word in key_word_cut :
                    if len(cut_word) > 1 and  cut_word not in filter_word:
                       #print("cut_word:%s"%cut_word)
                       df_temp = df_result[df_result['hospital'].str.contains(cut_word)]
                       df_list.append(df_temp)
                if len(df_list) > 0:
                    df_result = pd.concat(df_list)
                else:
                    df_result = df
        else:
                 df_result = df
        return df_result
    
    
    def get_recall_hospital_alias(self,df_source,query_hospital,query_province,query_city,query_district,hp_std,query_hospital_index):
        #过滤同一标准名下其他别名不进入召回
        df_source = df_source.query(" hospital_std!=@hp_std")
        self.get_recall_hospital(df_source,query_hospital,query_province,query_city,query_district,query_hospital_index,hp_std)  
        
        
    def get_recall_hospital(self,df_source,query_hospital,query_province,query_city,query_district,query_hospital_index,query_hospital_std):
#          if str(query_hospital_index) in self.hospital_target_deleted or str(query_hospital_index) in self.hospital_target_indexs:
         # TEST_蒋湘欣_20220117 临时跑新增匹配标准名需求 注释跑过相同医院逻辑
#          if str(query_hospital_index) in self.hospital_target_deleted:
#                 query_district = "无无无"
         hospital = str(query_hospital).replace("("," ").replace(")"," ").replace("（"," ").replace("）"," ").replace("-+-"," ").replace('_%s'%query_city,'').replace("[","  ").replace("]","  ").replace("?","")
         hospital = self.hp_name_process(hospital)
         df_source.fillna('',inplace=True) 
         result_chunk = self.get_chunk_(hospital,query_province)
        
         query = " hospital!=@query_hospital and province==@query_province and district==@query_district"
         df_source_initial = df_source.query(query)
        
         city = query_city if len(query_city)>0 else result_chunk.get("city")
         district =  query_district if len(query_district)>0 else result_chunk.get("district")
         community = result_chunk.get("community")
         town = result_chunk.get("town")
         village = result_chunk.get("village")
         serial_number = result_chunk.get("serial_number")
         org = result_chunk.get("org")
         specialized_department = result_chunk.get("specialized_department")
         army_services = result_chunk.get("army_services")
         hp_type = result_chunk.get("hp_type")
         key_word = result_chunk.get("key_word")

#          print(result_chunk)
#          print("city:%s district:%s town:%s community:%s village:%s "%(city,district,town,community,village))
#          print("hp_type:%s"%hp_type)
#          print("key_word:%s"%key_word)

         if not df_source_initial.empty:
            #限制医院类型
            df_source_initial = df_source_initial[df_source_initial.hp_type==hp_type]
            df_source_initial = df_source_initial[df_source_initial.specialized_department==specialized_department]
#            print(df_source_initial)
            #过滤关键词
#            df_source_initial = self.filter_key_word(df_source_initial,key_word)
#            print(df_source_initial)
#             if hp_type  == "":
#                 df_source_initial = df_source_initial[df_source_initial.hp_type==hp_type]
#             if hp_type == "职工医院":
#                key_word = org+key_word
#            if hp_type == "部队医院":
#                army_services = self.get_army_services(key_word)
#                print(army_services)
#               if army_services:
#                  df_source_initial = df_source_initial[df_source_initial.army_services==army_services]

#               if serial_number: 
#                  df_source_initial = df_source_initial[df_source_initial.serial_number==serial_number]
               
#             if hp_type in ['急救中心',"疾控中心"]:
#                if village:
#                   df_source_initial = self.filter_village(df_source_initial,village)
#                if community:
#                   df_source_initial = self.filter_community(df_source_initial,community) 
            #if hp_type in ["卫生室","保建中心","诊所","医院","职工医院","中医骨伤医院","计划生育机构",""]:
            if hp_type in self.hospital_type_dic.keys():    
               #print(result_chunk)
               for key,val in result_chunk.items():
                 if not df_source_initial.empty:
                   # TEST_蒋湘欣_20220117 临时跑新增匹配标准名需求 + 'key_word  以岭相似度需求_20220529 + 'community', 'town'
                   if key in ['province','city','district','key_word']:
#                    if key in ['province','city','district','key_word','community','town']:
#                    if key == 'province' or key == 'city' or key == 'district':
                         continue 
                   if not val == '' :
                       #print("key:%s val:%s"%(key,val))
                       #sdf_source_initial = self.filter_data(df_source_initial,val)
                       df_source_initial = self.filter_data_by_key(df_source_initial,key,val)
                   #else:
                      #df_source_initial = self.filter_data_by_field(df_source_initial,key)
#                    print("key:%s val:%s"%(key,val))
#                    print("------")               
               #if serial_number: 
               #   df_source_initial = df_source_initial[df_source_initial.serial_number==serial_number]
            if not df_source_initial.empty:
                for i,row in df_source_initial.iterrows():
                    sim_value = ""
                    target_hp_raw = str(row['hospital'])
                    target_hp_index = str(row['_id'])
                    if query_hospital_std:
                        target_hp_std = str(row['hospital_std'])
                    target_hp = self.hp_name_process(target_hp_raw)
                    result_chunk_target = self.get_chunk_(target_hp.replace("("," ").replace(")"," ").replace("（"," ").replace("）"," ").replace("-+-"," ").replace('_%s'%query_city,'').replace("[","  ").replace("]","  ").replace("?",""),query_province)
                    if query_hospital in str(row['hospital']) or str(row['hospital']) in query_hospital:
                        sim_value = 1
                    else:
                        #不包含重新计算相似度值
                        hospital = query_province+city+district+community+town+village+org+serial_number+key_word+hp_type
                        target_hp = query_province+result_chunk_target.get("city")+result_chunk_target.get("district")+result_chunk_target.get("community")
                        target_hp = target_hp+result_chunk_target.get("town")+result_chunk_target.get("village")+result_chunk_target.get("org")+result_chunk_target.get("serial_number")+result_chunk_target.get("key_word")+result_chunk_target.get("hp_type")

                        sim_value = self.emb.cosine_sim(hospital,target_hp,is_lac=True,is_only_words=False)
#                         print("hospital:%s"%hospital)
#                         print("target_hp:%s"%target_hp)
#                         print("target_hp_raw",target_hp_raw)
#                         print(sim_value)
#                         print("------")
                    
                    self.hospital_query_indexs.append(query_hospital_index)
                    self.hospital_querys.append(query_hospital)
                    self.hospital_targets.append(target_hp_raw)
                    self.hospital_target_indexs.append(target_hp_index)
                    if query_hospital_std:
                        self.hospital_std_.append(query_hospital_std)
                        self.hospital_target_std.append(target_hp_std)
                    self.sim_vals.append(sim_value)
                    self.is_contained.append("")
                    if sim_value == 1:
                        self.hospital_target_deleted.append(target_hp_index)

            else:
                self.hospital_targets.append('')
                self.hospital_target_indexs.append('')
                self.hospital_querys.append(query_hospital)
                self.hospital_query_indexs.append(query_hospital_index)
                if query_hospital_std:
                    self.hospital_std_.append(query_hospital_std)
                    self.hospital_target_std.append('')
                self.sim_vals.append(-1)
                if str(query_hospital_index) in self.hospital_target_deleted:
                            self.is_contained.append("已经匹配")
                else:
                            self.is_contained.append("")
         else:
            self.hospital_targets.append('')
            self.hospital_target_indexs.append('')
            self.hospital_querys.append(query_hospital)
            self.hospital_query_indexs.append(query_hospital_index)
            if query_hospital_std:
                self.hospital_std_.append(query_hospital_std)
                self.hospital_target_std.append('')
            self.sim_vals.append(-1)
            if str(query_hospital_index) in self.hospital_target_deleted:
                            self.is_contained.append("已经匹配")
            else:
                            self.is_contained.append("")
            #print("--------")

#             df_result = pd.DataFrame({"query_hospital":self.hospital_querys,
#                                       "target_hospital":self.hospital_targets,
#                                       "sim_val":self.sim_vals})
#             return df_result
#             print("结果：")
#             print(df_result)
         for x in locals().keys():
             del locals()[x]

if __name__ == '__main__':     
      checkhp =  CheckHosptial() 