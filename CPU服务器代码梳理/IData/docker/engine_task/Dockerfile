FROM continuumio/anaconda3:2019.10
WORKDIR /opt/restful/
#代码添加到/opt/restful/文件夹
ADD ./restful /opt/restful
VOLUME ["/opt/restful"]
#设置环境变量
ENV LANG C.UTF-8　　　　  # 设置语言为utf-8
ENV PATH=$PATH:/opt/conda/bin:  
ENV PYTHONPATH $PATH   　# 将python路径加入到环境变量

# RUN pip install --default-timeout=1000 -r /opt/restful/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple  --trusted-host pypi.tuna.tsinghua.edu.cn
# RUN apt-get --allow-releaseinfo-change update && apt-get install cron -y && service cron start                        #启动crontab
# RUN echo '30 1 * * * rm -rf /opt/restful/image/`date -d "yesterday" +\%Y-\%m-\%d` >> /opt/restful/run_log.log 2>&1 &' | crontab
EXPOSE 5000
#CMD ["/opt/restful/start_server.sh"]
#CMD ["/opt/restful/start_server.sh"]
ENTRYPOINT  ["python", "/opt/restful/server.py"]

#docker run -d -it --name image_detection -p 6000:6000 image_detection:1.0 /bin/sh -c "nohup /opt/conda/bin/python -u /opt/restful/image_detection.py > restful.log 2>&1 &"

# docker build -t anaconda3:jdk1.8-jupyter .

# docker run -d -it --name anaconda3 -p 8888:8888 anaconda3:jdk1.8-jupyter /bin/sh -c "/opt/conda/bin/jupyter notebook --notebook-dir=/opt/notebooks --ip='*' --port=8888 --no-browser --allow-root"
