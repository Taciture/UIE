import re
import cpca
import pandas as pd
from tqdm import tqdm
import sys
from LAC import LAC

sys.path.append('/opt/notebooks/notebooks/')
from IData.utils.paddlehub_embedding import Word2VecPaddleHub
from IData.config.modul_parameter import *


class CheckHosptialProject():
    def __init__(self):
        self.emb = Word2VecPaddleHub()
        self.emb.init_word2vec_v1_1()
        self.lac = LAC(mode='lac')
        self.project_querys = []
        self.project_targets = []
        self.project_query_indexs = []
        self.project_target_indexs = []
        self.project_target_deleted = []
        self.sim_vals = []

        self.specialized_department ={
         "妇幼":"妇幼|妇产|儿童|儿科|妇科|女子|小儿",
         "口腔":"口腔|牙科",
         "精神":"精神|精神病|精神病专科",
         "结核":"结核|结核病|肺结核",
         "烧伤":"烧伤|烫伤",
         "眼科":"眼科|眼病专科",
         "美容":"美容|医疗美容|整形美容",
         "肿瘤":"肿瘤|肿瘤病",
         "血液病":"血液病|血液专病",
         "肝胆病":"肝病|肝胆病|肝胆外科",
         "传染病":"传染科",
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
#          "影像科":"影像|CT|核磁|超声|MRI|放射|PET-CT",
         "心脑":"心脑",
         "心肺":"心肺",
         "胸科":"胸科|心胸内科",
         "心血管":"心血管",
         "糖尿病":"糖尿",
         "消化":"消化|胃肠",
         "骨科":"骨伤科|骨科|中医骨伤科|中西医结合骨伤|中医骨伤|中医骨科",
         "老年科":"老年干部科|老年科|老干科|干部科|老干",
#          "其他":"职业病|特殊疾病|专科",
        }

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
        self.new_hp_project ={
               # 过滤干扰的阶段
               "初步设计及施工图设计|初步设计的批复|初步设计及概算的批复|可研报告的批复|建议书的批复|设计及概算|可行性研究报告|用地预审与规划选址|环境影响报告表|设计施工一体化|总平面规划调整|规划及设计|土建及安装|施工图设计|环评批复|规划许可|环境影响":"",
               # 消歧
               "迁院建设新建|改造及扩建|迁址新建|拆除重建|箱变土建|改扩建|新建|扩建|改建|迁建":"新建",
               "应急工程|初步设计|方案设计|设计|装饰":"建设",
               "及":"和",
        }
        self.new_hp_project_ ={
                       # 过滤干扰的阶段
                       "初步设计及施工图设计|初步设计的批复|初步设计及概算的批复|可研报告的批复|建议书的批复|设计及概算|可行性研究报告|用地预审与规划选址|环境影响报告表|设计施工一体化|总平面规划调整|规划及设计|土建及安装|改造与应用|施工图设计|环评批复|规划许可|环境影响|结算审计":"",
					   # 过滤括号干扰
                       "[\(（][^\(（]{0,}[\)）]":"",
					   # 过滤干扰的词语
					   "总承包|配套|等":"",
					   "EPC|PPP":"",
                       "及":"和",
                       "提标扩能":"救治能力提升",
					   # 消歧
					   "迁院建设新建|改造及扩建|迁址新建|拆除重建|箱变土建|改扩建|新建|扩建|改建|迁建":"建设",
					   "建设施工一体化项目|设计施工项目|施工项目|建设项目|设计项目":"项目",
                       "应急工程|初步设计|方案设计|设计|装饰":"建设",
					   "开标记录|建设项目|项目工程|工程项目|工程":"项目",
                       # 除杂
                       "\(|（|\)|）|《|》|\/|、":""
        }
        
        self.serial_number_pattern = '(第[一二三四五六七八九十0〇○]{1,}(?=医院|门诊|干休所|门诊部|诊所|职工医院|铁路医院|矿山医院|卫生室|职工总医院|人民医院|部队医院|部队门诊部|总医院|厂职工医院|解放军医院|研究院|研究所)*)'
        self.branch_flag_word = "院区|东院|南院|北院|西院|分院|附院|西区|东区|南区|北区|病院|国际部"
        self.branch = "([^医院]{2,5}(?:%s))"%self.branch_flag_word 
        self.province_pattern = "(.{2})[省]"
        self.district_pattern = "(.{1,6}[市|县|自治县|区|旗]%s)"

        self.hospital_pattern_keyword = '保健院|保健所|养老院|敬老院|防疫站|健康局|附院|医院|总院|分院|中心|门诊|卫生院|院区|集团|基地|路|房'
        self.hospital_pattern = ".*(?:%s)" % self.hospital_pattern_keyword
        self.floor_flag_word = '发热|传染|综合|医技|急诊|门诊|住院|结合|内科|附属|停车|后勤|业务|诊疗|康复|急救|感染|外科|住宿'
        self.floor = "((?:%s)(?=服务楼|大楼|门诊|楼))" % (self.floor_flag_word)
        self.sub_poi_pattern = '[一二三四五ⅠⅡⅢⅣⅤ1-5][期次]'
        self.project_type_pattern = "项目|工程"
        self.poi_pattern = "(?:%s)(.+?)(?:%s)" % (self.hospital_pattern_keyword, self.project_type_pattern)
        
        self.chunk_dict = {
            "sub_poi": self.sub_poi_pattern,
            "poi": self.poi_pattern,
            "project_type": self.project_type_pattern,
        }
        print("初始化完成")

    def ch2num(self, serial_number):
        result = []
        for t in serial_number:
            if self.cn2num.get(t):
                result.append(self.cn2num.get(t))
            else:
                result.append(t)
        return "".join(result)

    def get_serial_number(self,content):
        result = []
        result_replace = []
        for tmp in re.findall(self.serial_number_pattern,content):
            result_replace.append(tmp)
            tmp = self.ch2num(tmp)
            result.append(tmp)
        result_replace = sorted(result_replace,key = lambda i:len(i),reverse=True)
        for tmp in result_replace:
            content = content.replace(tmp,'')
        return "|".join(result),content    
    
    def get_project_chunk(self, project, province, city):
        if not re.findall(self.project_type_pattern,project):
            project = re.sub('$', '项目', project) 
        project = project.replace("(","（").replace(")","）").replace("...","").upper()
        result_chunk ={
        "province":"",
        "city":"",
        "district":"",
        "hospital":"",
#         "branch":"",
        "specialized_department":"",
#         "serial_number":"",
        "sub_poi":"",
        "floor":"",
        "poi":"",
        "project_type":"",
        }
#         print('调整前',project,province,city)


        sp_dep,hospital_extract = self.get_specialized_department(project)
#         print('去除科室后',hospital_extract,sp_dep)
#         branch = self.get_branch(project)
#         print("提取院区",branch)
        project, hospital_extract = self.get_org_key_word(project)
#         print('去除医院后',hospital_extract,project)
        prov,city,district,hospital_extract =self.get_province_city_(hospital_extract,province,city)
#         print('去除省市县后',hospital_extract)

#         result_chunk["serial_number"],hospital = self.get_serial_number(hospital)
        result_chunk["province"] = prov
        result_chunk["city"] = city
        result_chunk["district"] = district
        result_chunk["specialized_department"] = sp_dep
#         result_chunk["branch"] = branch
        result_chunk["floor"] = self.get_floor(project)
        
        for key, pattern in self.chunk_dict.items():
            result_v = []
            for result_t in re.findall(pattern, project):
                result_v.append(result_t)
                project = project.replace(result_t,'')
            if len(result_v) > 0:
                result_chunk[key] = "|".join(set(result_v))
            elif key == 'poi':
                result_chunk[key] = "|".join(set(re.findall("(?:%s){0,}(.+?)(?:%s)" % (self.hospital_pattern_keyword, self.project_type_pattern), project)))
            else:
                result_chunk[key] = ''
            project = self.disambiguation(project,self.new_hp_project_)
#             print('消歧后',project)
#             print(key,result_chunk[key])
        result_chunk['hospital'] = hospital_extract
#         print(result_chunk)
#         print('拆分后',project)
#         print('--------------------------------------------------------------------------')
        return result_chunk



    def _init_chunk(self, df, province):
        df["district"] = ""
        df["hospital"] = ""
#         df["branch"] = ""
        df["specialized_department"] = ""
#         df["serial_number"] = ""
        df["sub_poi"] = ""
        df["floor"] = ""
        df["poi"] = ""
        df["project_type"] = ""
        # 拆分测试
#         df = df.query("content == '安国市医院项目(安国市卫生健康局(安国市爱国卫生运动委员会办公室))(三级医院)'")
        for i, row in tqdm(df.iterrows()):
            project_raw = str(row['content'])
            city = str(row['city'])
            try:
                result = self.get_project_chunk(project_raw, province, city)
                df.loc[i, ["province"]] = province
                df.loc[i, ["city"]] = result.get('city')
                df.loc[i, ["district"]] = result.get('district')
                df.loc[i, ["hospital"]] = result.get('hospital')
#                 df.loc[i, ["branch"]] = result.get('branch')     
                df.loc[i, ["specialized_department"]] = result.get('specialized_department')
#                 df.loc[i, ["serial_number"]] = result.get('serial_number')
                df.loc[i, ["sub_poi"]] = result.get('sub_poi')
                df.loc[i, ["floor"]] = result.get('floor')
                df.loc[i, ["poi"]] = result.get('poi')
                df.loc[i, ["project_type"]] = result.get('project_type')
            except Exception as err:
                print("Exception:%s"%err)
                print("project_raw",project_raw)
        return df

    def hp_name_process(self, hp):
        prefix_word = '医院|妇幼保健院|卫生服务中心|卫生服务站|卫生院'
        suffix_word = '科|中心|楼|室|部'
        hp_pattern = '(%s)(.{2,8})(?=%s)' % (prefix_word, suffix_word)
        if re.findall(hp_pattern, hp):
            hp_temp = re.findall(hp_pattern, hp)[0][1]
            hp_temp_suffix = re.findall(suffix_word, hp)[0]
            if hp_temp_suffix == '中心':
                hp = hp[:-(2 + len(hp_temp))]
            else:
                hp = hp.replace(hp_temp, '').replace(hp_temp_suffix, '')
        return hp

    def disambiguation(self, content, disambiguation_dict):
        for key, value in disambiguation_dict.items():
            content = re.sub(key, value, content)
        return content

    def filter_data_by_key(self, df, key, content):
        df_result = df
        content = content
        filter_list = content.split("|")
        if len(content.split("|")) > 0:
            filter_list = list(set(filter_list))
            filter_list.reverse()
        for v in filter_list:
            if re.findall('sub_poi|branch|specialized_department|serial_number|floor',key):
                df_result = df_result[df_result[key].astype('str')==v]
                break
            if v not in ['', ' ']:
                df_result = df_result[df_result[key].astype('str').str.contains(v)]
#                 print(df_result)
                break
        return df_result

    def get_specialized_department(self,content):
        for key, value in self.specialized_department.items():
            if re.findall(value, content):
                return key, re.sub(value, '', content)
        return '', content
 
    def get_province_city_(self,content,province_,city_):
        hps = []
        df  = cpca.transform([content])
        if not df.empty:
            df.fillna("",inplace=True)
            province = df["省"].tolist()[0] if df["省"].tolist()[0] else province_
            city = df["市"].tolist()[0] if df["市"].tolist()[0] else city_
            district = df["区"].tolist()[0]
            content = content.replace(province,'').replace(city,'').replace(district,'')
            content = '|'.join(list(set(content.split('|'))))
            return province,city,district,content
        return '','','',content
    
    def get_branch(self,content):
        return re.findall(self.branch_flag_word,content)[0] if re.findall(self.branch,content) else  ''
    
    def get_floor(self,content):
        content = self.disambiguation(content,self.new_hp_project_)
        return re.findall(self.floor,content)[0] if re.findall(self.floor,content) else  ''
    # Test: 尝试判断AB去省市县地址的字符互为子集的情况下, 判断同医院的概率
    def findinstr(self, str1, str2):
        str1 = self.ch2num(str1)
        str2 = self.ch2num(str2)
        str1_num = re.findall('\d+', str1)
        str2_num = re.findall('\d+', str2)
        tag_num = True if [s for s in str2_num if s in str1_num] == str2_num or [s for s in str1_num if s in str2_num] == str1_num else False
        str1 = re.sub('\d+', '', str1)
        str2 = re.sub('\d+', '', str2)
        tag_ch = True if [s for s in str2 if str1.find(s) > -1] == list(str2) or [s for s in str1 if str2.find(s) > -1] == list(str1) else False
        return True if tag_num and tag_ch else False
    
    # Test: LAC提取组织及地名, 剔除杂乱内容
    def get_org_key_word(self, content):
        result_list = []
        # 提取医院前除杂
        content = self.disambiguation(content,self.new_hp_project)
        seg_result = self.lac.run(content)
        for index, seg_sign in enumerate(seg_result[1]):
            seg_org = seg_result[0][index]
            if seg_sign == 'ORG' and re.findall(self.hospital_pattern_keyword,seg_org):
                result_list.append(seg_org)
        if not result_list:
            for result_t in re.findall(self.hospital_pattern, content):
                result_list.append(result_t)
        result_list = list(set(result_list))
        for result_org in result_list:
            if content.find(result_org) > -1:
                content = content.replace(result_org, '')
        return content,'|'.join(result_list)
    
    # Test 拆分计算相似度
    def get_chunk_keyword(self,project_hospital,target_hospital,project_poi,target_project_poi):
        project_hospital_list = list(set(project_hospital.split("|")))
        target_project_list = list(set(target_hospital.split("|")))
        project_poi_list = list(set(project_poi.split("|")))
        target_project_poi_list = list(set(target_project_poi.split("|")))
        for project_hospital in project_hospital_list:
            for project_poi in project_poi_list:
                project = project_hospital + project_poi
            
        return filter_list

    def get_recall_project(self, df_source, query_project, query_province, query_city, query_project_index, hospital):
#         if str(query_project_index) in self.project_target_deleted:
#             query_city = "无无无"
        result_chunk = self.get_project_chunk(query_project, query_province, query_city)
        query = " content!=@query_project and province==@query_province"
        # 测试
#         df_source = df_source.query("content == '芜湖市第五人民医院东侧新增用地一期门诊及医技综合楼（二级甲等）(芜湖市第五人民医院)'")
        df_source_initial = df_source.query(query)
        if not df_source_initial.empty:
            for key, val in result_chunk.items():
                if not df_source_initial.empty:
                    if key in ['poi','project_type']:
                        continue
                    df_source_initial = self.filter_data_by_key(df_source_initial, key, val)
#                                     if not val == '':
#             #                         print("key:%s val:%s"%(key,val))
#                                     df_source_initial = self.filter_data_by_key(df_source_initial, key, val)
            if not df_source_initial.empty:
                for i, row in df_source_initial.iterrows():
                    sim_value = ""
                    target_project_raw = str(row['content'])
                    target_project_index = str(row['relation_id'])
                    if (len(query_project) < 4 or len(str(row['content'])) < 4):
                        sim_value = -1
                        pass
#                     elif self.findinstr(query_project, str(row['content'])):
#                         sim_value = 1
                    else:
                        # 不包含重新计算相似度值
                        # Test 分别拆分医院及poi, 计算相似度取最高值
                        project_list = []
                        target_project_list = []
                        sim_vals = []
                        project_hospital_list = list(set(str(result_chunk.get('hospital')).split("|")))
                        target_hospital_list = list(set(str(row.get("hospital")).split("|")))
                        project_poi_list = list(set(str(result_chunk.get('poi')).split("|")))
                        target_project_poi_list = list(set(str(row.get("poi")).split("|")))
                        for project_hospital in project_hospital_list:
                            for project_poi in project_poi_list:
                                project = str(result_chunk.get('province')) + str(result_chunk.get('city')) + str(result_chunk.get('district')) + str(result_chunk.get('specialized_department')) + project_hospital + str(result_chunk.get('sub_poi')) + project_poi + str(result_chunk.get('project_type'))
                                project_list.append(project)
                        for project_hospital in target_hospital_list:
                            for project_poi in target_project_poi_list:
                                project = str(row.get("province")) + str(row.get("city")) + str(row.get("district")) + str(row.get("specialized_department")) + project_hospital + str(row.get("sub_poi")) + project_poi + str(row.get("project_type"))
                                target_project_list.append(project)
                        for project in project_list:
                            for target_project in target_project_list:
                                # test_20220111 加入拆分后包含关系的判断逻辑 
                                if target_project in project or project in target_project:
                                    sim_value = 1
                                else:
                                    sim_value = self.emb.cosine_sim(project, target_project, is_lac=True, is_only_words=False)
#                                 print(project,target_project,sim_value)
                                sim_vals.append(sim_value)
                        sim_value = max(sim_vals)

#                         print(result_chunk)
#                         project = str(result_chunk.get('hospital')) + str(result_chunk.get('poi')) + str(result_chunk.get('sub_poi')) + str(result_chunk.get('project_type'))
#                         target_project = str(row.get("hospital")) + str(row.get("poi")) + str(row.get("sub_poi")) + str(row.get("project_type"))
#                         print("project:%s,target_project:%s" %(project,target_project))
#                         print('------------------------------------------------------')
#                         sim_value = self.emb.cosine_sim(project, target_project, is_lac=True, is_only_words=False)

                    self.project_query_indexs.append(query_project_index)
                    self.project_querys.append(query_project)
                    self.project_targets.append(target_project_raw)
                    self.project_target_indexs.append(target_project_index)
                    self.sim_vals.append(sim_value)
                    if sim_value == 1:
                        self.project_target_deleted.append(target_project_index)

            else:
                self.project_targets.append('')
                self.project_target_indexs.append('')
                self.project_querys.append(query_project)
                self.project_query_indexs.append(query_project_index)
                self.sim_vals.append(-1)
        else:
            self.project_targets.append('')
            self.project_target_indexs.append('')
            self.project_querys.append(query_project)
            self.project_query_indexs.append(query_project_index)
            self.sim_vals.append(-1)

class CheckProject(CheckHosptialProject):
    def __init__(self):
        CheckHosptialProject.__init__(self)
    
    # 去除了提取第几和分院逻辑, 医院字段用裴珊人工提取
    def get_project_chunk(self, project, province, city, hospital):
        if not re.findall(self.project_type_pattern,project):
            project = re.sub('$', '项目', project) 
        project = project.replace("(","（").replace(")","）").replace("...","").upper()
        result_chunk ={
        "province":"",
        "city":"",
        "district":"",
        "hospital":"",
#         "branch":"",
        "specialized_department":"",
        "sub_poi":"",
        "floor":"",
        "poi":"",
        "project_type":"",
        }
        
#         print('调整前',project,hospital,province,city)
        sp_dep,hospital_extract = self.get_specialized_department(project)
#         print('去除科室后',hospital_extract,sp_dep)
#         branch = self.get_branch(project)
#         print("提取院区",branch)
#         project, hospital_extract = self.get_org_key_word(project)
#         print('去除医院后',hospital_extract,project)
        prov,city,district,hospital_extract =self.get_province_city_(hospital_extract,province,city)
#         print('去除省市县后',hospital_extract)

        result_chunk["province"] = prov
        result_chunk["city"] = city
        result_chunk["district"] = district
        result_chunk["specialized_department"] = sp_dep
#         result_chunk["branch"] = branch
        result_chunk["floor"] = self.get_floor(project)
        for key, pattern in self.chunk_dict.items():
            result_v = []
            for result_t in re.findall(pattern, project):
                result_v.append(result_t)
                project = project.replace(result_t,'')
            if len(result_v) > 0:
                result_chunk[key] = "|".join(set(result_v))
            elif key == 'poi':
                result_chunk[key] = "|".join(set(re.findall("(?:%s){0,}(.+?)(?:%s)" % (self.hospital_pattern_keyword, self.project_type_pattern), project)))
            else:
                result_chunk[key] = ''
#             print("开始消歧",project)
            project = self.disambiguation(project,self.new_hp_project_)
#             print('消歧后',project)
#             print(key,result_chunk[key])
        result_chunk['hospital'] = hospital
#         print(result_chunk)
#         print('拆分后',project)
#         print('--------------------------------------------------------------------------')
        return result_chunk

    def _init_chunk(self, df, province):
        df["district"] = ""
#         df["branch"] = ""
        df["specialized_department"] = ""
        df["sub_poi"] = ""
        df["floor"] = ""
        df["poi"] = ""
        df["project_type"] = ""    
        # 拆分测试
#         df = df.query("content == '安国市医院项目(安国市卫生健康局(安国市爱国卫生运动委员会办公室))(三级医院)'")
        for i, row in tqdm(df.iterrows()):
            project_raw = str(row['content'])
            city = str(row['city'])
            hospital = str(row['hospital'])
            try:
                result = self.get_project_chunk(project_raw, province, city, hospital)
                df.loc[i, ["province"]] = province
                df.loc[i, ["city"]] = result.get('city')
                df.loc[i, ["district"]] = result.get('district')
                df.loc[i, ["hospital"]] = result.get('hospital')
#                 df.loc[i, ["branch"]] = result.get('branch')     
                df.loc[i, ["specialized_department"]] = result.get('specialized_department')
                df.loc[i, ["sub_poi"]] = result.get('sub_poi')
                df.loc[i, ["floor"]] = result.get('floor')
                df.loc[i, ["poi"]] = result.get('poi')
                df.loc[i, ["project_type"]] = result.get('project_type')
            except Exception as err:
                print("Exception:%s"%err)
                print("project_raw",project_raw)
        return df
        
    def get_recall_project(self, df_source, query_project, query_province, query_city, query_project_index, hospital):
#         if str(query_project_index) in self.project_target_deleted:
#             query_city = "无无无"
        result_chunk = self.get_project_chunk(query_project, query_province, query_city, hospital)
        query = " content!=@query_project and province==@query_province and hospital==@hospital"
        # 匹配测试
#         df_source = df_source.query("content == '馆陶县人民医院传染病区建设项目'")
        df_source_initial = df_source.query(query)
        if not df_source_initial.empty:
            for key, val in result_chunk.items():
                if not df_source_initial.empty:
                    if key in ['poi','project_type']:
                        continue
                    df_source_initial = self.filter_data_by_key(df_source_initial, key, val)
#                                     if not val == '':
#             #                         print("key:%s val:%s"%(key,val))
#                                     df_source_initial = self.filter_data_by_key(df_source_initial, key, val)
            if not df_source_initial.empty:
                for i, row in df_source_initial.iterrows():
                    sim_value = ""
                    target_project_raw = str(row['content'])
                    target_project_index = str(row['relation_id'])
                    if (len(query_project) < 4 or len(str(row['content'])) < 4):
                        sim_value = -1
                        pass
#                     elif self.findinstr(query_project, str(row['content'])):
#                         sim_value = 1
                    else:
                        # 不包含重新计算相似度值
                        # Test 分别拆分医院及poi, 计算相似度取最高值
                        project_list = []
                        target_project_list = []
                        sim_vals = []
                        project_hospital_list = list(set(str(result_chunk.get('hospital')).split("|")))
                        target_hospital_list = list(set(str(row.get("hospital")).split("|")))
                        project_poi_list = list(set(str(result_chunk.get('poi')).split("|")))
                        target_project_poi_list = list(set(str(row.get("poi")).split("|")))
                        for project_hospital in project_hospital_list:
                            for project_poi in project_poi_list:
                                project = str(result_chunk.get('province')) + str(result_chunk.get('city')) + str(result_chunk.get('district')) + str(result_chunk.get('specialized_department')) + project_hospital + str(result_chunk.get('sub_poi')) + project_poi + str(result_chunk.get('project_type'))
                                project_list.append(project)
                        for project_hospital in target_hospital_list:
                            for project_poi in target_project_poi_list:
                                project = str(row.get("province")) + str(row.get("city")) + str(row.get("district")) + str(row.get("specialized_department")) + project_hospital + str(row.get("sub_poi")) + project_poi + str(row.get("project_type"))
                                target_project_list.append(project)
                        for project in project_list:
                            for target_project in target_project_list:
                                # test_20220111 加入拆分后包含关系的判断逻辑 
                                if target_project in project or project in target_project:
                                    sim_value = 1
                                else:
                                    sim_value = self.emb.cosine_sim(project, target_project, is_lac=True, is_only_words=False)
#                                 print('判断:',project,target_project,sim_value)
                                sim_vals.append(sim_value)
                        sim_value = max(sim_vals)

#                         print(result_chunk)
#                         project = str(result_chunk.get('hospital')) + str(result_chunk.get('poi')) + str(result_chunk.get('sub_poi')) + str(result_chunk.get('project_type'))
#                         target_project = str(row.get("hospital")) + str(row.get("poi")) + str(row.get("sub_poi")) + str(row.get("project_type"))
#                         print("project:%s,target_project:%s" %(project,target_project))
#                         print('------------------------------------------------------')
#                         sim_value = self.emb.cosine_sim(project, target_project, is_lac=True, is_only_words=False)

                    self.project_query_indexs.append(query_project_index)
                    self.project_querys.append(query_project)
                    self.project_targets.append(target_project_raw)
                    self.project_target_indexs.append(target_project_index)
                    self.sim_vals.append(sim_value)
                    if sim_value == 1:
                        self.project_target_deleted.append(target_project_index)

            else:
                self.project_targets.append('')
                self.project_target_indexs.append('')
                self.project_querys.append(query_project)
                self.project_query_indexs.append(query_project_index)
                self.sim_vals.append(-1)
        else:
            self.project_targets.append('')
            self.project_target_indexs.append('')
            self.project_querys.append(query_project)
            self.project_query_indexs.append(query_project_index)
            self.sim_vals.append(-1)       
        
        
        
        
        
        
if __name__ == '__main__':
    checkhp = CheckHosptial()