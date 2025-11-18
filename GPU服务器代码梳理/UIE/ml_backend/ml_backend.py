import numpy as np
import os
import json
from paddlenlp import Taskflow
from uuid import uuid4
from label_studio_ml.model import LabelStudioMLBase
from dotenv import load_dotenv
load_dotenv()

def append_attrs(data, item, label_id, relation_id):

    mapp = {}
    mapp_lable = {}
    for user in data["annotations"]:
        # if user['completed_by'] == 5:
        for anno in user["result"]:
            if anno["type"] == "labels":
                label_id += 1
                id = "%s-%s"%(anno["value"]["labels"][0],str(uuid4())[:4])
                item["entities"].append(
                    {
                        "id": id,
                        "label": anno["value"]["labels"][0],
                        "start_offset": anno["value"]["start"],
                        "end_offset": anno["value"]["end"],
                    }
                )
                mapp[anno["id"]] = id
                mapp_lable[anno["id"]] = anno["value"]["labels"][0]

        for anno in user["result"]:
            if anno["type"] == "relation":
                relation_id += 1
                item["relations"].append(
                    {
                        "id": relation_id,
                        "from_id": mapp[anno["from_id"]],
                        "to_id": mapp[anno["to_id"]],
                        "type": mapp_lable[anno["to_id"]],
                    }
                )
    return item, label_id, relation_id


def convert(dataset, task_type):
    results = []
    outer_id = 0
    if task_type == "ext":
        label_id = 0
        relation_id = 0
        for data in dataset:
            outer_id += 1
            item = {"id": data["data"]["id"], "text": data["data"]["text"], "entities": [], "relations": []}
            item, label_id, relation_id = append_attrs(data, item, label_id, relation_id)
            if item['entities']:
                results.append(item)
    # for the classification task
    else:
        for data in dataset:
            outer_id += 1
            results.append(
                {
                    "id": outer_id,
                    "text": data["data"]["text"],
                    "label": data["annotations"][0]["result"][0]["value"]["choices"],
                }
            )
    return results


class MyModel(LabelStudioMLBase):
    """ Create a Label Studio-compatible ML backend server in one command
        by inheriting it from LabelStudioMLBase.
    """

    def __init__(self, **kwargs):
        """ Define and initialize required variables.
        """

        # don't forget to initialize base class...
        super(MyModel, self).__init__(**kwargs)
        # print(type(self.parsed_label_config), "parsed_label_config:", self.parsed_label_config)
        self.from_name, self.info = list(self.parsed_label_config.items())[0]
        assert self.info['type'] == 'Labels'
        assert self.info['inputs'][0]['type'] == 'Text'

        self.workdir = 'labelstudio'
        self.to_name = self.info['to_name'][0]
        self.value = self.info['inputs'][0]['value']
        # self.schema = list(self.info['labels'])
        self.schema = ['学术头衔','行政职务',{"奖项":["奖项等级",'获奖时间']},{"毕业院校":["毕业状态",'毕业时间','学位','专业']},{"医院":["科室",'工作年份','职务','职称']},{"所属协会":['协会任职']},{"期刊":['期刊任职']}]
        # self.schema = ['姓名','行政职务', {'头衔名称':['头衔职称']},{"毕业院校":["毕业状态",'毕业时间','学位','专业']},{"医院":["科室",'工作年份','职务','职称']}]
        # self.schema = [{"奖项":["奖项等级",'获奖时间']}]
        # self.schema = [{"医院":["科室",'工作年份','职务','职称']}]
        # self.schema = [{"毕业院校":["毕业状态",'毕业时间','学位','专业']}]
        # self.schema = [{"所属协会":['协会任职']}]
        # self.schema = [{"所属协会":['协会任职']},{"期刊":['期刊任职']}]
        self.model = Taskflow("information_extraction", schema=self.schema, task_path= f'./checkpoint/{self.workdir}/model_best')
    
    def predict(self, tasks, **kwargs):
        """ This is where inference happens: get predictions of tasks from your model on-the-fly while annotating.
        """
        from_name = self.from_name
        to_name = self.to_name
        model = self.model

        predictions = []
        for task in tasks:
            # print("predict task:", task)
            text = task['data'][self.value]
            uie = model(text)[0]
            # print("uie:", uie)
            
            result = []
            scores = []
            for key in uie:
                for item in uie[key]:
                    id = "%s-%s"%(key,str(uuid4())[:4])
                    result.append({
                        "id": id,
                        'from_name': from_name,
                        'to_name': to_name,
                        'type': 'labels',
                        'value': {
                            'start': item['start'],
                            'end': item['end'],
                            'score': item['probability'],
                            'text': item['text'],
                            'labels': [key]
                        }
                    })
                    if 'relations' in item:
                        for key_ in item['relations']:
                            for item_ in item['relations'][key_]:
                                id_ = "%s-%s"%(key_,str(uuid4())[:4])
                                result.append({
                                    "id": id_,
                                    'from_name': from_name,
                                    'to_name': to_name,
                                    'type': 'labels',
                                    'value': {
                                        'start': item_['start'],
                                        'end': item_['end'],
                                        'score': item_['probability'],
                                        'text': item_['text'],
                                        'labels': [key_]
                                    }
                                })
                                result.append({
                                    "type": "relation",
                                    # "labels": [key_],
                                    "to_id": id_,
                                    "from_id": id,
                                    "direction": "right"
                                    })
                    scores.append(item['probability'])
            result = sorted(result, key=lambda k: str(k["value"]["start"]) if 'value' in k else k["type"])
            mean_score = np.mean(scores) if len(scores) > 0 else 0
            print("result:", result)
            predictions.append({
                'result': result,
                # optionally you can include prediction scores that you can use to sort the tasks and do active learning.
                'score': float(mean_score),
                'model_version': 'uie-关系提取'
            })
        return predictions


    def fit(self, annotations, workdir=None, **kwargs):
        """ This is where training happens: train your model given list of annotations, 
            then returns dict with created links and resources.
        """
        dataset = convert(annotations,"ext")
        with open(f"./data/{self.workdir}/data.json", "w", encoding="utf-8") as outfile:
            for item in dataset:
                outline = json.dumps(item, ensure_ascii=False)
                outfile.write(outline + "\n")
        
        os.system(f'python proprecess.py \
            --input_file ./data/{self.workdir}/data.json \
            --save_dir ./data/{self.workdir} \
            --splits 0.8 0.1 0.1')

        # os.system(f'python finetune.py \
        #     --batch_size 8 \
        #     --train_path ./data/{self.workdir}/train.txt \
        #     --dev_path ./data/{self.workdir}/dev.txt \
        #     --save_dir ./checkpoint/{self.workdir} \
        #     --num_epochs 2 \
        #     ')
#             --init_from_ckpt f"./checkpoint/{self.workdir}/model_best/model_state.pdparams" \
        return {
            'path': self.workdir
        }
        # 释放显存
        # paddle.device.cuda.empty_cache()
        # return {'random': random.randint(1, 10)}