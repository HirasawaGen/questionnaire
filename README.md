# 依赖配置

本项目依赖管理使用uv，请确保您的计算机安装了uv，如果没有，请按照uv官网下载uv：

[安装 | uv 中文文档](https://uv.doczh.com/getting-started/installation/)

之后直接运行命令`uv sync`，等待依赖安装即可。

# 项目运行

之后在项目所在路径中打开终端，运行：
```cmd
uv run main.py  # 页面将在http://127.0.0.1:8000启动
```
默认ip为`127.0.0.1`，默认端口号为`8000`

如果需要修改ip或端口号，可以使用`-h`参数与`-p`参数

```cmd
uv run main.py -h 114.51.41.91  # 页面将在http://114.51.41.91:8000启动
```

```cmd
uv run main.py -p 8080  # 页面将在http://127.0.0.1:8080启动
```

```cmd
uv run main.py -h 114.51.41.91 -p 8080  # 页面将在http://114.51.41.91:8080启动
```

如果按照默认参数运行无误，终端将输出：

![image-20251109000040154](./README/image-20251109000040154.png)

打开[http://127.0.0.1:8000](http://127.0.0.1:8000)（如果你使用了`-h`或`-p`参数，那就是其他地址），可以看到：

![image-20251109000157044](./README/image-20251109000157044.png)

如果需要获取问卷统计数据，打开[http://127.0.0.1:8000/stats](http://127.0.0.1:8000/stats)，自动下载`result.csv`文件。内容大致为：

![image-20251109000436825](./README/image-20251109000436825.png)

# 修改问卷内容

如果想要修改问卷内容，请勿修改`html`文件，因为本项目使用了`jinja2`模板语言，修改`html`文件是没用的。

请打开`./questionnaires`目录，新增一个`yaml`文件，文件名随意，内容请遵循以下格式：

```yaml
-
  type: radio  # 单选题请在type字段填`radio`
  question: 这是一个单选题  # question字段填问题
  options:  # options字段填写选项
    - A 选项
    - B 选项
    - C 选项
    - 其他
-
  type: checkbox  # 多选题在type字段填`checkbox`
  question: 这是一个多选题  # 无论什么类型，这里都是填问题内容即可
  options:
    - GitHub
    - Bilibili
    - WCSDN
    - Qiita
    - StackOverflow
-
  type: text  # 文本输入题在type字段填`text`
  question: 请输入文本
  # 文本输入题不需要options字段

```

假设该文件的文件名为`test.yaml`

通过以下方式运行代码

```cmd
uv run main.py -q test
```

此时打开[http://127.0.0.1:8000](http://127.0.0.1:8000)，可以看到题目已经变得和`test.yaml`保持一致了。

![image-20251109001407064](./README/image-20251109001407064.png)

当然你也可以不新建文件，直接修改`./questionnaires/default.yaml`文件。
