# -*- coding: utf-8 -*-
import logging
import re
from typing import Union, List
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, Body
import sys
from ExtractLabel import ExtractLabel

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)


# 定义输入输出Schema
class Input(BaseModel):
    id: str
    labels: str
    update_time: str

class Output(BaseModel):
    id: str
    labels: str
    update_time: str
    msg: dict


# demo 配置
ext = ExtractLabel()
# 配置访问权限
# router = APIRouter(dependencies=[
#     Depends(Permissions(roles=["admin", "developer", "marketer"]))
# ])
router = APIRouter()

# 配置访问规则
@router.post("/taskflow/extract_label", tags=["UIE"], response_model=List[Output],description='''处理模型返回的接口数据，并导入数据库''')
async def generate_article(inputs: Input):
    try:
        id = inputs.id
        labels = inputs.labels
        update_time = inputs.update_time
        label_list = labels.split(',')
        for label_type in label_list:
            logger.info(f"Filter data by tag, deal with {label_type} now!")
            cli = ExtractLabel(label_type=label_type,update_time=update_time)
            result = cli.run_predict()
        output = [{"id":id,"labels":labels,"update_time":update_time,"msg":result}]
        return output
    except Exception as e:
        logger.error(str(e))
        raise HTTPException(
            detail=str(e),
            status_code=500)  # Must be 403 because 401 logs out gui
