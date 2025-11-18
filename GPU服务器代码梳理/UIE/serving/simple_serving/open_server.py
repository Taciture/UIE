from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import os
from dotenv import load_dotenv
# import py_eureka_client.eureka_client as eureka_client
load_dotenv() 
import sys
sys.path.append("/home/jupyterhub_project/UIE")
from serving.simple_serving import uie_endpoint

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger('main')

# 创建上下文管理器
@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    logger.info(f"IData Restful Webservice set-up starts.")
    yield
    # shutdown
    logger.info(f"IData Restful Webservice stop.")

# 创建应用
app = FastAPI(
    title="IData Restful Webservice",
    description="This is a restful api document of IData Restful Webservice.",
    version= "3.0.0",
    contact={
        "name": "禅道入口",
        "url": "https://zentao.pharmbrain.com/zentao/my-work-task.htmlzen"
    },
    lifespan=lifespan
)

# 配置访问规则
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(uie_endpoint.router)

@app.get("/health")
def read_health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8190)
    # uvicorn.run("open_server:app", host="0.0.0.0", port=8190, reload=True)
    

