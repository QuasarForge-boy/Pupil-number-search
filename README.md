# 瞳数寻物 · Pupil-number-search

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white)](#技术栈)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web%20UI-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](#技术栈)
[![OpenCV](https://img.shields.io/badge/OpenCV-CV-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](#技术栈)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=flat-square&logo=sqlite&logoColor=white)](#技术栈)

> 融合 AI 图像识别与数据统计的校园失物招领系统，适用于高校、园区、图书馆等场景，提升失物找回效率。

---

## 🖼️ 系统界面实机预览

<table>
  <tr>
    <td width="33.3%">
      <img src="docs/preview/register.jpg" alt="招领登记界面" width="100%" /><br />
      <sub><b>失物 / 招领登记</b> — 拍照上传自动识别特征</sub>
    </td>
    <td width="33.3%">
      <img src="docs/preview/filter-list.jpg" alt="多维度物品筛选列表" width="100%" /><br />
      <sub><b>多维检索列表</b> — 关键词 + 颜色 / 形状联合筛选</sub>
    </td>
    <td width="33.3%">
      <img src="docs/preview/dashboard.jpg" alt="统计看板与报表导出" width="100%" /><br />
      <sub><b>数据统计看板</b> — 交互式分布图表与 Excel 导出</sub>
    </td>
  </tr>
</table>

---

## ✨ 核心功能

- **AI 自动特征提取**：拾主拍照上传物品照片，系统自动识别物品的颜色、形状与表面文字标签。
- **多维度检索匹配**：失主可通过关键词搜索及多维度组合筛选（颜色 + 形状）快速定位失物。
- **快速联系归还**：匹配成功后自动展示拾主联系方式，缩短归还链路。
- **统计看板与导出**：提供交互式统计图表分析，并支持将记录数据导出为 Excel。

---

## 🛠️ 技术栈

| 层级 | 技术选型 |
| :--- | :--- |
| 前端与交互界面 | Streamlit |
| 图像识别与 OCR | OpenCV, PaddleOCR, scikit-learn |
| 数据存储 | SQLite |

---

## 📁 项目结构

```text
Pupil-number-search/
├── app.py             # Streamlit 主应用入口
├── api.py             # 接口模块
├── utils/             # 工具函数与识别处理模块
├── docs/              # 项目文档
├── video/             # 演示视频资源
└── requirements.txt   # Python 依赖清单
```

---

## 🚀 快速启动

1. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```
2. 启动应用：
   ```bash
   streamlit run app.py
   ```
3. 在浏览器中打开：<http://localhost:8501>
