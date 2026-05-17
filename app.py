import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from api import (
    ensure_ready,
    add_lost_item,
    add_found_item,
    get_dashboard_data,
    get_all_items,
    get_item_by_id,
    search_items,
    resolve_item,
    delete_item,
    match_items,
    get_filter_options,
    export_items_excel,
    get_chart_data,
)

ensure_ready()

st.set_page_config(page_title="瞳数寻物 - 校园失物招领", page_icon="🔍", layout="wide")

PAGES = ["首页", "失物登记", "招领登记", "物品列表", "📊 统计看板"]

if "page" not in st.session_state:
    st.session_state.page = "首页"
if "filter_color" not in st.session_state:
    st.session_state.filter_color = "全部"
if "filter_shape" not in st.session_state:
    st.session_state.filter_shape = "全部"


def render_sidebar():
    with st.sidebar:
        st.title("🔍 瞳数寻物")
        st.caption("AI 驱动的校园失物招领平台")
        st.divider()
        for p in PAGES:
            if st.button(p, key=f"nav_{p}", use_container_width=True,
                         type="primary" if st.session_state.page == p else "secondary"):
                st.session_state.page = p
                st.rerun()
        st.divider()
        st.caption("📌 筛选条件（物品列表生效）")
        opts = get_filter_options()
        color = st.selectbox(
            "颜色", ["全部"] + opts["colors"],
            index=0 if st.session_state.filter_color == "全部"
                   else (["全部"] + opts["colors"]).index(st.session_state.filter_color)
            if st.session_state.filter_color in ["全部"] + opts["colors"] else 0,
            key="sidebar_color"
        )
        shape = st.selectbox(
            "形状", ["全部"] + opts["shapes"],
            index=0 if st.session_state.filter_shape == "全部"
                   else (["全部"] + opts["shapes"]).index(st.session_state.filter_shape)
            if st.session_state.filter_shape in ["全部"] + opts["shapes"] else 0,
            key="sidebar_shape"
        )
        if color != st.session_state.filter_color or shape != st.session_state.filter_shape:
            st.session_state.filter_color = color
            st.session_state.filter_shape = shape
            st.rerun()
        st.divider()
        st.caption("📥 数据导出")
        if st.button("📥 导出数据报表", key="export_btn", use_container_width=True):
            with st.spinner("正在生成报表..."):
                path = export_items_excel()
                if path is None:
                    st.warning("暂无数据可导出")
                else:
                    with open(path, "rb") as f:
                        st.download_button(
                            label="⬇️ 下载 Excel 报表",
                            data=f,
                            file_name="失物招领报表.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            key="download_btn",
                            use_container_width=True,
                        )


def render_home():
    st.title("📊 数据概览")
    data = get_dashboard_data()
    stats = data["stats"]

    cols = st.columns(4)
    cols[0].metric("📝 失物登记", stats["total_lost"])
    cols[1].metric("🎁 招领登记", stats["total_found"])
    cols[2].metric("✅ 已解决", stats["resolved"])
    cols[3].metric("⏳ 待处理", stats["total_lost"] + stats["total_found"] - stats["resolved"])

    st.divider()
    st.subheader("🔍 快速搜索")
    query = st.text_input("输入关键词（颜色、物品名、特征文字等）", key="home_search")
    if query:
        results = search_items(query)
        if results:
            st.success(f"找到 {len(results)} 条匹配记录")
            _render_item_cards(results)
        else:
            st.info("未找到匹配记录")

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("📝 最新失物")
        for item in data["recent_lost"]:
            with st.expander(f"{item['name']} - {item['color']} ({item['created_at'][:10]})"):
                st.write(f"类别：{item['category'] or '未识别'} | 形状：{item.get('shape') or '未知'}")
                st.write(f"特征文字：{item['extracted_text'] or '无'}")
                st.write(f"描述：{item['description'] or '无'}")
    with col_b:
        st.subheader("🎁 最新招领")
        for item in data["recent_found"]:
            with st.expander(f"{item['name']} - {item['color']} ({item['created_at'][:10]})"):
                st.write(f"类别：{item['category'] or '未识别'} | 形状：{item.get('shape') or '未知'}")
                st.write(f"特征文字：{item['extracted_text'] or '无'}")
                st.write(f"描述：{item['description'] or '无'}")


def render_add_form(item_type: str):
    label = "失物" if item_type == "lost" else "招领"
    st.title(f"{'📝' if item_type == 'lost' else '🎁'} {label}登记")

    with st.form(f"{item_type}_form"):
        name = st.text_input("物品名称 *", placeholder="如：蓝色保温杯、黑色钱包")
        contact = st.text_input("联系方式 *", placeholder="手机号/微信/QQ")
        description = st.text_area("补充描述", placeholder="物品的更多细节...")
        uploaded = st.file_uploader("上传图片（可选）", type=["png", "jpg", "jpeg"])
        submitted = st.form_submit_button("提交登记", use_container_width=True)

    if submitted:
        if not name or not contact:
            st.error("请至少填写物品名称和联系方式")
            return

        with st.spinner("正在分析图片..."):
            if item_type == "lost":
                item_id = add_lost_item(name, contact, description, uploaded)
            else:
                item_id = add_found_item(name, contact, description, uploaded)

        item = get_item_by_id(item_id)
        st.success(f"✅ {label}登记成功！")
        st.info(
            f"**AI 分析结果**\n\n"
            f"- 主色调：{item['color'] or '未识别'}\n"
            f"- 形状：{item.get('shape') or '未识别'}\n"
            f"- 类别：{item['category'] or '未识别'}\n"
            f"- 提取文字：{item['extracted_text'] or '无'}"
        )

        st.divider()
        st.subheader("🔗 潜在匹配")
        matches = match_items(item_id)
        if matches:
            _render_item_cards(matches)
        else:
            st.info("暂未发现匹配项，我们会持续为您匹配")


def render_item_list():
    st.title("📋 物品列表")
    tab_lost, tab_found = st.tabs(["📝 失物列表", "🎁 招领列表"])

    for tab, item_type in [(tab_lost, "lost"), (tab_found, "found")]:
        with tab:
            col_q, col_b = st.columns([3, 1])
            with col_q:
                query = st.text_input("搜索", key=f"search_{item_type}", placeholder="关键词搜索...")
            with col_b:
                resolved = st.checkbox("含已解决", key=f"resolved_{item_type}")

            if query:
                items = search_items(
                    query, item_type=item_type,
                    color=st.session_state.filter_color if st.session_state.filter_color != "全部" else None,
                    shape=st.session_state.filter_shape if st.session_state.filter_shape != "全部" else None,
                )
            else:
                items = get_all_items(
                    item_type=item_type,
                    color=st.session_state.filter_color if st.session_state.filter_color != "全部" else None,
                    shape=st.session_state.filter_shape if st.session_state.filter_shape != "全部" else None,
                )

            if not resolved:
                items = [i for i in items if not i["is_resolved"]]

            st.caption(f"共 {len(items)} 条记录")
            _render_item_cards(items, show_actions=True)


def _render_item_cards(items, show_actions=False):
    if not items:
        return
    cols = st.columns(min(3, len(items)))
    for i, item in enumerate(items):
        with cols[i % 3]:
            status = "✅" if item["is_resolved"] else "⏳"
            type_label = "失物" if item["item_type"] == "lost" else "招领"
            with st.container(border=True):
                st.caption(f"{status} {type_label} | {item['created_at'][:10]}")
                st.subheader(item["name"])
                if item["color"]:
                    st.write(f"🎨 {item['color']}")
                if item.get("shape"):
                    st.write(f"🔷 {item['shape']}")
                if item["category"]:
                    st.write(f"📂 {item['category']}")
                if item["extracted_text"]:
                    st.write(f"🔤 {item['extracted_text'][:50]}..." if len(item["extracted_text"]) > 50 else f"🔤 {item['extracted_text']}")
                if item["description"]:
                    st.write(f"📝 {item['description']}")
                if item["contact_info"]:
                    st.write(f"📞 {item['contact_info']}")
                if item["image_path"]:
                    st.image(item["image_path"], use_container_width=True)

                if show_actions and not item["is_resolved"]:
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        if st.button("✅ 解决", key=f"resolve_{item['id']}"):
                            resolve_item(item["id"])
                            st.rerun()
                    with c2:
                        if st.button("🔗 匹配", key=f"match_{item['id']}"):
                            with st.spinner("匹配中..."):
                                matches = match_items(item["id"])
                                if matches:
                                    st.success(f"找到 {len(matches)} 个潜在匹配")
                                    _render_item_cards(matches)
                                else:
                                    st.info("无匹配项")
                    with c3:
                        if st.button("🗑️ 删除", key=f"del_{item['id']}"):
                            delete_item(item["id"])
                            st.rerun()


def render_stats():
    st.title("📊 统计看板")
    data = get_chart_data()

    if not data["color_counts"] and not data["shape_counts"]:
        st.info("暂无数据，请先登记物品")
        return

    st.subheader("🎨 不同颜色物品数量")
    color_df = sorted(data["color_counts"].items(), key=lambda x: x[1], reverse=True)
    fig_colors = px.pie(
        names=[c[0] for c in color_df],
        values=[c[1] for c in color_df],
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set3,
    )
    fig_colors.update_traces(textinfo="label+percent")
    st.plotly_chart(fig_colors, use_container_width=True)

    st.subheader("🔷 不同形状物品数量")
    shape_df = sorted(data["shape_counts"].items(), key=lambda x: x[1], reverse=True)
    fig_shapes = px.bar(
        x=[s[0] for s in shape_df],
        y=[s[1] for s in shape_df],
        labels={"x": "形状", "y": "数量"},
        color=[s[1] for s in shape_df],
        color_continuous_scale="Viridis",
    )
    st.plotly_chart(fig_shapes, use_container_width=True)

    st.subheader("📈 近7天每日新登记数量")
    fig_trend = go.Figure()
    fig_trend.add_trace(
        go.Scatter(
            x=data["days"], y=data["daily_lost"],
            mode="lines+markers", name="失物",
            line=dict(color="coral", width=2),
            marker=dict(size=8),
        )
    )
    fig_trend.add_trace(
        go.Scatter(
            x=data["days"], y=data["daily_found"],
            mode="lines+markers", name="招领",
            line=dict(color="teal", width=2),
            marker=dict(size=8),
        )
    )
    fig_trend.update_layout(
        xaxis_title="日期", yaxis_title="登记数量",
        hovermode="x unified", legend=dict(orientation="h", y=1.1),
    )
    st.plotly_chart(fig_trend, use_container_width=True)


render_sidebar()

if st.session_state.page == "首页":
    render_home()
elif st.session_state.page == "失物登记":
    render_add_form("lost")
elif st.session_state.page == "招领登记":
    render_add_form("found")
elif st.session_state.page == "物品列表":
    render_item_list()
elif st.session_state.page == "📊 统计看板":
    render_stats()
