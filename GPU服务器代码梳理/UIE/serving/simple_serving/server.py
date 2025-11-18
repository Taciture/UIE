# Copyright (c) 2022 PaddlePaddle Authors. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from paddlenlp import SimpleServer, Taskflow
from paddlenlp.server import BaseTaskflowHandler

# class TaskHandler(BaseTaskflowHandler):

#     @classmethod
#     def process(cls, predictor, data, parameters):
#         if data is None:
#             return {}
#         text = None
#         if "text" in data:
#             text = data["text"]
#         else:
#             return {}
#         if "schema" in parameters:
#             schema = parameters["schema"]
#             predictor.set_schema(schema)
#         return predictor(text)
    
# The schema changed to your defined schema
schema =  {"头衔名称":"头衔职称"}
# The task path changed to your best model path
# uie = Taskflow("information_extraction", schema=schema, max_seq_len=512, batch_size=8, pred_threshold=0.5, task_path="../../checkpoint/all_label/model_best/")
uie = Taskflow("information_extraction", schema=schema, max_seq_len=512, batch_size=8, pred_threshold=0.5, task_path="../../checkpoint/labelstudio/model_best/")
# uie = Taskflow("information_extraction", schema=schema, max_seq_len=512, batch_size=8, pred_threshold=0.5)
# If you want to define the finetuned uie service
app = SimpleServer()
app.register_taskflow("taskflow/UIE_extract_label", uie)