# 瞳数寻物 · AI校园失物招领系统

## 功能

 捡到物品拍照上传，AI自动识别颜色、形状、文字
 失主通过关键词搜索匹配物品
 自动展示拾主联系方式，方便快速归还

## 快速启动

1. 安装依赖：`pip install -r requirements.txt`
2. 运行：`streamlit run app.py`
3. 浏览器打开 <http://localhost:8501>

## 技术栈

 前端/界面：Streamlit
 图像识别：OpenCV, PaddleOCR, scikit-learn
 数据库：SQLite
