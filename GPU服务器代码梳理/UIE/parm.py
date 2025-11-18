# -*- coding: utf-8 -*-
import argparse

class Get_Parm():

    def get_args_parser(self):

        parser = argparse.ArgumentParser()
        "dataprocess.py"
        # parser.add_argument("--save_dir", default='ernie_ckpt', type=str, help="The output directory where the model checkpoints will be written.")
        # parser.add_argument("--epochs", default=5, type=int, help="Total number of training epochs to perform.") # 原10 
        # parser.add_argument("--batch_size", default=16, type=int, help="Batch size per GPU/CPU for training.") # 原 200 调整后为64 
        # parser.add_argument("--device", default="gpu", type=str, choices=["cpu", "gpu"] ,help="The device to select to train the model, is must be cpu/gpu.")
        # parser.add_argument("--data_dir", default='entity/data', type=str, help="The folder where the dataset is located.")  #/school/data
        # "补充调参数的位置"
        # "用来输入训练数据的表名"
        # parser.add_argument("--train_table", default='AI_entity_corpus_table', type=str, help="input data to train model")
        # # "样本数据总量 训练集+验证集 "
        # # parser.add_argument("--limit_num", default=40, type=str, help="")
        # "训练集与验证集数据量的比例  即训练数据量/验证数据量"
        # parser.add_argument("--divide_scale", default='2/1', type=str, help="")
        # "用来输入预测数据的表名"
        # parser.add_argument("--predict_table", default="AI_entity_predict_table", type=str, help="")
        # "实体结果存储文件"
        # parser.add_argument("--result_txt", default="ernie_results.txt", type=str, help="")
        "类型"
        parser.add_argument("--corpus_type", type=str, required=True,help="")
        # "查询条件"
        # parser.add_argument("--query", type=str, help="")
        # "版本"
        # parser.add_argument("--edition", type=str, default="1", help="") #required=True
        
        
        "export_model"
#         "required=True"
        # parser.add_argument("--params_path", type=str,  default='ernie_ckpt/model_3125.pdparams', help="The path to model parameters to be loaded.")
        # parser.add_argument("--output_path", type=str, default='output', help="The path of model parameter in static graph to be saved.")
#         parser.add_argument("--data_dir", type=str, default="./entity/data", help="The folder where the dataset is located.")
        
        
        "run_predict.py"
        # parser.add_argument("--benchmark", type=eval, default=False, help="To log some information about environment and running.")
        # parser.add_argument("--save_log_path", type=str, default="./log_output/", help="The file path to save log.")
        # parser.add_argument('--enable_mkldnn', default=False, type=eval, choices=[True, False], help='Enable to use mkldnn to speed up when using cpu.')
        # parser.add_argument('--cpu_threads', default=10, type=int, help='Number of threads to predict when using cpu.')
        # parser.add_argument("--precision", default="fp32", type=str, choices=["fp32", "fp16", "int8"], help='The tensorrt precision.')
        # parser.add_argument('--use_tensorrt', default=False, type=eval, choices=[True, False], help='Enable to use tensorrt to speed up.')
        # parser.add_argument("--model_dir", type=str, default='output', help="The path to parameters in static graph.")
             
        "analyze_result"
        "模型工具输出表"
        # parser.add_argument("--outtable", type=str, default="AI_entity_extraction_result", help="")
        "标签输出表"
        # parser.add_argument("--label_outtable", type=str, default="AI_label_extraction_result", help="")
#         "类型"
#         parser.add_argument("--type", type=str, default="协会", help="")
#         "版本"
#         parser.add_argument("--edition", type=str, default="1", help="")
        
        "数据库表分批次数 --batch_num --update_time"
        # parser.add_argument("--batch_num", type=int, default=0, help="")
        
        # parser.add_argument("--update_time", type=str, default="", help="")       
        
        args = parser.parse_args()              
        return args
    

if __name__ == '__main__':
    get_parm = Get_Parm()
    get_parm.get_args_parser()
     








