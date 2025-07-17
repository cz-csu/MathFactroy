#!/bin/bash

# 安装依赖
pip install sphinx sphinx-autobuild sphinx-rtd-theme sphinxcontrib-napoleon

# 生成 API 文档
cd docs || exit

sphinx-apidoc -o source ../../smt-master "../../smt-master/test*" "../../smt-master/output*"

# 构建 HTML
make clean && make html

# 启动 Web 服务器 - 使用正确的 _build/html 目录
cd build/html || exit
echo "文档已生成！访问地址：http://localhost:8001"
python -m http.server 8001