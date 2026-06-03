#使用官方python镜像作为基础镜像
FROM python:3.12-slim

#设置工作目录
WORKDIR /app

#复制requirements.txt文件到工作目录
COPY requirements.txt .

#安装依赖
RUN pip install --no-cache-dir -r requirements.txt

#复制当前目录下的所有文件到工作目录
COPY . .

#暴露端口
EXPOSE 8000

#运行应用
CMD ["python","-m","uvicorn","main:app","--host","0.0.0.0","--port","8000"]

RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple