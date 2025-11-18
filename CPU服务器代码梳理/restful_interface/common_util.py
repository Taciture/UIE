import paddlehub as hub
from pypinyin import pinyin, lazy_pinyin, Style
class CommonProcess():

    def __init__(self):
        self.lac_module = hub.Module(name='lac')

    def is_person(self,text):
        # # 是否为人名的词性标识
        pos_flag = ['PER', 'nr']
        tag = self.lac_module.lexical_analysis(texts=[text])[0]
        flag = (1 if set(tag.get('tag', None)) <= set(
            pos_flag) else 0) if tag.get('tag', None) else 0
        return flag

    def extra_person_name(self,text):
        # # 提取文本为的姓名
        text_result = self.lac_module.lexical_analysis(texts=[text])[0]
        pos_flag = ['PER', 'nr']
        words = text_result.get('word')
        result = []
        for index, tag in enumerate(text_result.get('tag', None)):
            if tag in pos_flag:
                result.append(words[index])
        return " ".join(result)

    def conver2pingyin(self,text):
        return "".join(lazy_pinyin(text))
    
    def conver2pingyin_test(self,text):
        return "".join('test'+text)

    def text2initials(self, text):
        initinals_list = pinyin(text, style=Style.INITIALS, strict=False)
        return "".join([item[0] for item in initinals_list])

    def text2firsts(self, text):
        firsts_list = pinyin(text, style=Style.FIRST_LETTER, strict=False)
        return "".join([item[0] for item in firsts_list])

    #转换为首字母（'Y'为不声母）
    def convert2initials(self, text):
        result = ''
        if len(text) > 0:
            result = self.conver2pingyin(text[0]) + self.text2initials(text[1:])
        else:
            result = self.conver2pingyin(text)
        return result

    # 转换为首字母
    def convert2firsts(self, text):
        result = ''
        if len(text) > 0:
            result = self.conver2pingyin(text[0]) + self.text2firsts(text[1:])
        else:
            result = self.conver2pingyin(text)
        return result

config ={ #将类写成字典的形式存储
#   'dev':CommonProcess,
#   'pro':ProductionConfig,
   'common_process':CommonProcess
}

