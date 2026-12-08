import os
import time
import urllib.parse
import folium
from geopy.exc import GeocoderTimedOut
from geopy.geocoders import Nominatim
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

# 設定網頁標題與版面
st.set_page_config(page_title="長照與社福資源整合地圖", page_icon="🤝", layout="wide")

# 取得與 app.py 同一層目錄的 CSV 檔案路徑
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "welfare_resources.csv")

# 預設完整名冊（當 CSV 檔案不存在、空白或欄位不符時自動建立）
DEFAULT_DATA = [
    {
        "資源類別": "長照A單位 (個管中心)",
        "單位名稱": "衛生福利部桃園醫院 (A單位)",
        "行政區": "桃園區",
        "地址": "桃園市桃園區中山路1492號",
        "電話": "03-3699721",
        "服務時間": "週一至週五 08:00-17:00",
        "服務內容": "照顧計畫擬定、長照資源連結、居家醫療轉介",
        "緯度": 24.9789,
        "經度": 121.2683,
    },
    {
        "資源類別": "長照A單位 (個管中心)",
        "單位名稱": "敏盛綜合醫院 (A單位)",
        "行政區": "桃園區",
        "地址": "桃園市桃園區經國路168號",
        "電話": "03-3179599",
        "服務時間": "週一至週五 08:30-17:30",
        "服務內容": "照顧計畫擬定、出院準備銜接長照",
        "緯度": 25.0163,
        "經度": 121.3023,
    },
    {
        "資源類別": "長照A單位 (個管中心)",
        "單位名稱": "中壢天晟醫院 (A單位)",
        "行政區": "中壢區",
        "地址": "桃園市中壢區延平路155號",
        "電話": "03-4629292",
        "服務時間": "週一至週五 08:00-17:00",
        "服務內容": "失智照護轉介、照顧計畫擬定、輔具資源連結",
        "緯度": 24.9628,
        "經度": 121.2255,
    },
    {
        "資源類別": "長照A單位 (個管中心)",
        "單位名稱": "聯新國際醫院 (A單位)",
        "行政區": "平鎮區",
        "地址": "桃園市平鎮區廣泰路77號",
        "電話": "03-4941234",
        "服務時間": "週一至週五 08:00-17:00",
        "服務內容": "照顧計畫擬定、社區資源連結、出院準備服務",
        "緯度": 24.9472,
        "經度": 121.2057,
    },
    {
        "資源類別": "長照A單位 (個管中心)",
        "單位名稱": "國軍桃園總醫院 (A單位)",
        "行政區": "龍潭區",
        "地址": "桃園市龍潭區中興路168號",
        "電話": "03-4799595",
        "服務時間": "週一至週五 08:00-17:00",
        "服務內容": "榮民與一般民眾長照個管、照顧計畫擬定",
        "緯度": 24.8819,
        "經度": 121.2291,
    },
    {
        "資源類別": "長照A單位 (個管中心)",
        "單位名稱": "衛生福利部桃園醫院新屋分院 (A單位)",
        "行政區": "新屋區",
        "地址": "桃園市新屋區新福二路6號",
        "電話": "03-4971989",
        "服務時間": "週一至週五 08:00-17:00",
        "服務內容": "偏鄉長照資源連結、居家醫療整合照護",
        "緯度": 24.9735,
        "經度": 121.1045,
    },
    {
        "資源類別": "輔具與無障礙資源",
        "單位名稱": "桃園市輔具資源中心 (北區)",
        "行政區": "桃園區",
        "地址": "桃園市桃園區縣府路51號",
        "電話": "03-3318236",
        "服務時間": "週一至週五 08:00-17:00",
        "服務內容": "輔具評估、租借、維修、居家無障礙環境改善諮詢",
        "緯度": 24.9934,
        "經度": 121.3011,
    },
    {
        "資源類別": "輔具與無障礙資源",
        "單位名稱": "桃園市輔具資源中心 (南區)",
        "行政區": "中壢區",
        "地址": "桃園市中壢區新明路7號",
        "電話": "03-4919002",
        "服務時間": "週一至週五 08:00-17:00",
        "服務內容": "南區輔具評估、二手輔具媒合與維修服務",
        "緯度": 24.9585,
        "經度": 121.2148,
    },
    {
        "資源類別": "家庭與弱勢社福中心",
        "單位名稱": "桃園區家庭服務中心",
        "行政區": "桃園區",
        "地址": "桃園市桃園區民安路102號",
        "電話": "03-3328355",
        "服務時間": "週一至週五 08:00-17:00",
        "服務內容": "脆家訪視、急難救助申請、經濟弱勢與家庭支持",
        "緯度": 24.9961,
        "經度": 121.3125,
    },
    {
        "資源類別": "家庭與弱勢社福中心",
        "單位名稱": "中壢區家庭服務中心",
        "行政區": "中壢區",
        "地址": "桃園市中壢區元化路159號",
        "電話": "03-4225205",
        "服務時間": "週一至週五 08:00-17:00",
        "服務內容": "脆弱家庭支持服務、急難紓困、社福諮詢轉介",
        "緯度": 24.9602,
        "經度": 121.2248,
    },
    {
        "資源類別": "家庭與弱勢社福中心",
        "單位名稱": "八德區家庭服務中心",
        "行政區": "八德區",
        "地址": "桃園市八德區興豐路262號",
        "電話": "03-3686353",
        "服務時間": "週一至週五 08:00-17:00",
        "服務內容": "弱勢家庭個案管理、物資協助與福利諮詢",
        "緯度": 24.9312,
        "經度": 121.2845,
    },
    {
        "資源類別": "失智照護與據點",
        "單位名稱": "林口長庚失智共同照護中心",
        "行政區": "龜山區",
        "地址": "桃園市龜山區復興街5號",
        "電話": "03-3281200",
        "服務時間": "週一至週五 08:30-17:00",
        "服務內容": "失智症確診轉介、家屬照顧者支持團體、諮詢衛教",
        "緯度": 25.0615,
        "經度": 121.3676,
    },
    {
        "資源類別": "日間照顧與B/C據點",
        "單位名稱": "楊梅區秀才日間照顧中心",
        "行政區": "楊梅區",
        "地址": "桃園市楊梅區秀才路851號",
        "電話": "03-4781122",
        "服務時間": "週一至週五 07:30-18:00",
        "服務內容": "失智失能長輩日間照顧、生活自立訓練",
        "緯度": 24.9015,
        "經度": 121.1422,
    },
    {
        "資源類別": "身障與精神復健資源",
        "單位名稱": "伊甸基金會桃園分事務所",
        "行政區": "八德區",
        "地址": "桃園市八德區介壽路一段908號",
        "電話": "03-3663411",
        "服務時間": "週一至週五 08:30-17:30",
        "服務內容": "身心障礙者個案管理、社區日間作業設施",
        "緯度": 24.9565,
        "經度": 121.2982,
    },
    {
        "資源類別": "食物銀行與物資救助",
        "單位名稱": "安得烈慈善協會桃園辦事處",
        "行政區": "中壢區",
        "地址": "桃園市中壢區環中東路二段790號",
        "電話": "03-4560880",
        "服務時間": "週一至週五 09:00-18:00",
        "服務內容": "弱勢家庭膳食食物箱、長輩營養物資發放轉介",
        "緯度": 24.9482,
        "經度": 121.2465,
    },
]

CATEGORY_COLORS = {
    "長照A單位 (個管中心)": "blue",
    "日間照顧與B/C據點": "green",
    "失智照護與據點": "purple",
    "輔具與無障礙資源": "orange",
    "家庭與弱勢社福中心": "red",
    "身障與精神復健資源": "cadetblue",
    "食物銀行與物資救助": "pink",
    "其他社福資源": "gray",
}


# 地址轉經緯度函式
def geocode_address(address):
    try:
        geolocator = Nominatim(user_agent="a_case_manager_map_v4")
        location = geolocator.geocode(address, timeout=5)
        if location:
            return location.latitude, location.longitude
    except GeocoderTimedOut:
        pass
    return 24.9936, 121.3010  # 若定位失敗回傳預設座標


# 儲存資料回本地 CSV 檔案 (永久保存)
def save_csv_data(df):
    cols_to_save = [
        "資源類別",
        "單位名稱",
        "行政區",
        "地址",
        "電話",
        "服務時間",
        "服務內容",
        "緯度",
        "經度",
    ]
    df[cols_to_save].to_csv(CSV_PATH, index=False, encoding="utf-8-sig")


# 讀取本地 CSV 檔案 (支援自動偵測 Big5/UTF-8 編碼與欄位防呆)
def load_csv_data():
    if os.path.exists(CSV_PATH) and os.path.getsize(CSV_PATH) > 0:
        df = None
        for enc in ["utf-8-sig", "utf-8", "cp950", "big5"]:
            try:
                df = pd.read_csv(CSV_PATH, encoding=enc)
                break
            except Exception:
                continue

        if df is None or df.empty:
            df = pd.DataFrame(DEFAULT_DATA)
            save_csv_data(df)
            return df

        # 清除欄位名稱前後可能誤按的空白
        df.columns = df.columns.str.strip()

        # 檢查核心欄位是否存在，若缺少則寫入預設名冊避免報錯
        if "地址" not in df.columns or "單位名稱" not in df.columns:
            df = pd.DataFrame(DEFAULT_DATA)
            save_csv_data(df)
            return df

        # 補齊其他選填欄位
        for col, default_val in [
            ("資源類別", "其他社福資源"),
            ("行政區", "桃園區"),
            ("電話", "無資料"),
            ("服務時間", "週一至週五 08:00-17:00"),
            ("服務內容", "無詳細說明"),
            ("緯度", None),
            ("經度", None),
        ]:
            if col not in df.columns:
                df[col] = default_val

        # 若 CSV 中有尚未轉換經緯度的地址，自動補抓並存檔
        need_save = False
        for idx, row in df.iterrows():
            if pd.isna(row["緯度"]) or pd.isna(row["經度"]):
                lat, lon = geocode_address(str(row["地址"]))
                df.at[idx, "緯度"] = lat
                df.at[idx, "經度"] = lon
                need_save = True
                time.sleep(0.5)

        if need_save:
            save_csv_data(df)
        return df
    else:
        df = pd.DataFrame(DEFAULT_DATA)
        save_csv_data(df)
        return df


# 初始化資料到 session_state
if "resource_df" not in st.session_state:
    st.session_state.resource_df = load_csv_data()

st.title("🤝 長照 A 個管與社福資源整合平台")
st.markdown(
    "整合 A 單位、B/C 級長照站、輔具中心、社福中心與弱勢補助資源（已自動連動 `welfare_resources.csv`）。"
)

# --- 側邊欄：資源條件篩選 ---
st.sidebar.header("🔍 資源條件篩選")

all_categories = ["全部資源類別"] + list(CATEGORY_COLORS.keys())
selected_category = st.sidebar.selectbox("選擇社福資源類別", all_categories)

all_districts = ["全部行政區"] + sorted(
    list(st.session_state.resource_df["行政區"].dropna().astype(str).unique())
)
selected_district = st.sidebar.selectbox("選擇行政區", all_districts)

keyword = st.sidebar.text_input(
    "關鍵字搜尋", placeholder="輸入單位名稱、輔具、急難救助..."
)

st.sidebar.divider()

# --- 側邊欄：手動新增資源 (寫入 CSV 永久保存) ---
with st.sidebar.expander("➕ 手動新增社福資源", expanded=False):
    with st.form("add_resource_form", clear_on_submit=True):
        new_category = st.selectbox(
            "資源類別*", list(CATEGORY_COLORS.keys())
        )
        new_name = st.text_input(
            "單位名稱*", placeholder="例如：XX區公所社會課"
        )
        new_district = st.text_input("行政區*", placeholder="例如：桃園區")
        new_address = st.text_input(
            "完整地址*", placeholder="例如：桃園市桃園區縣府路7號"
        )
        new_phone = st.text_input("聯絡電話", placeholder="例如：03-3348058")
        new_hours = st.text_input("服務時間", value="週一至週五 08:00-17:00")
        new_desc = st.text_area("服務內容說明", placeholder="簡述服務項目...")

        if st.form_submit_button(
            "確認新增並寫入名冊", use_container_width=True
        ):
            if new_name and new_district and new_address:
                with st.spinner("正在定位地址並寫入 CSV 檔案..."):
                    lat, lon = geocode_address(new_address)
                    new_row = pd.DataFrame([
                        {
                            "資源類別": new_category,
                            "單位名稱": new_name,
                            "行政區": new_district,
                            "地址": new_address,
                            "電話": new_phone if new_phone else "無資料",
                            "服務時間": new_hours,
                            "服務內容": (
                                new_desc if new_desc else "無詳細說明"
                            ),
                            "緯度": lat,
                            "經度": lon,
                        }
                    ])
                    st.session_state.resource_df = pd.concat(
                        [st.session_state.resource_df, new_row],
                        ignore_index=True,
                    )
                    save_csv_data(st.session_state.resource_df)
                st.success(f"已將「{new_name}」永久儲存至名冊！")
                st.rerun()
            else:
                st.error("請填寫帶有 * 號的必填欄位。")

# --- 側邊欄：名冊管理與重新載入 ---
with st.sidebar.expander("📂 名冊匯入 / 備份管理", expanded=False):
    if st.button("🔄 重新讀取本地 CSV 檔案", use_container_width=True):
        st.session_state.resource_df = load_csv_data()
        st.success("已重新載入最新資料！")
        st.rerun()

    uploaded_file = st.file_uploader("批次覆蓋匯入新 CSV", type=["csv"])
    if uploaded_file is not None:
        if st.button("確認匯入並覆蓋現有名冊", use_container_width=True):
            try:
                imported_df = pd.read_csv(uploaded_file)
                save_csv_data(imported_df)
                st.session_state.resource_df = load_csv_data()
                st.success("匯入並更新成功！")
                st.rerun()
            except Exception as e:
                st.error(f"匯入失敗：{e}")

    csv_export = st.session_state.resource_df.to_csv(index=False).encode(
        "utf-8-sig"
    )
    st.download_button(
        label="📥 下載備份名冊 (CSV)",
        data=csv_export,
        file_name="welfare_resources_backup.csv",
        mime="text/csv",
        use_container_width=True,
    )

# --- 資料過濾與主畫面渲染 ---
df = st.session_state.resource_df.copy()
df["Google地圖連結"] = df.apply(
    lambda row: (
        f"https://google.com{urllib.parse.quote(str(row['地址']))}"
    ),
    axis=1,
)

if selected_category != "全部資源類別":
    df = df[df["資源類別"] == selected_category]

if selected_district != "全部行政區":
    df = df[df["行政區"] == selected_district]

if keyword:
    mask = (
        df["單位名稱"].astype(str).str.contains(keyword, case=False, na=False)
        | df["地址"].astype(str).str.contains(keyword, case=False, na=False)
        | df["服務內容"].astype(str).str.contains(keyword, case=False, na=False)
        | df["資源類別"].astype(str).str.contains(keyword, case=False, na=False)
    )
    df = df[mask]

col1, col2 = st.columns([1.1, 1])

with col1:
    st.subheader(f"📋 資源列表 (共 {len(df)} 筆)")
    if df.empty:
        st.warning("找不到符合條件的資源。")
    else:
        for idx, row in df.iterrows():
            with st.container(border=True):
                top_col1, top_col2 = st.columns([4, 1])
                with top_col1:
                    st.caption(f"🏷️ {row['資源類別']} | {row['行政區']}")
                with top_col2:
                    if st.button(
                        "🗑️ 刪除", key=f"del_{idx}", help="從名冊中刪除此筆資料"
                    ):
                        st.session_state.resource_df = (
                            st.session_state.resource_df.drop(idx).reset_index(
                                drop=True
                            )
                        )
                        save_csv_data(st.session_state.resource_df)
                        st.rerun()

                st.markdown(f"### {row['單位名稱']}")
                st.write(f"**📍 地址：** {row['地址']}")
                st.write(
                    f"**📞 電話：** `{row['電話']}` ｜ **⏰ 時間：** {row['服務時間']}"
                )
                st.write(f"**💡 服務內容：** {row['服務內容']}")
                st.link_button(
                    "🗺️ 開啟 Google 地圖導航",
                    row["Google地圖連結"],
                    use_container_width=True,
                )

with col2:
    st.subheader("🗺️ 社福資源分布地圖")
    if not df.empty:
        center_lat = df["緯度"].astype(float).mean()
        center_lon = df["經度"].astype(float).mean()
        zoom_level = 13 if selected_district != "全部行政區" else 11

        m = folium.Map(location=[center_lat, center_lon], zoom_start=zoom_level)

        for _, row in df.iterrows():
            pin_color = CATEGORY_COLORS.get(row["資源類別"], "blue")
            popup_html = f"""
            <div style="font-family: Arial; width: 220px;">
                <span style="font-size:11px; color:#555;">[{row['資源類別']}]</span>
                <h4 style="margin:3px 0 6px 0;">{row['單位名稱']}</h4>
                <p style="margin:2px 0; font-size:13px;"><b>電話：</b>{row['電話']}</p>
                <p style="margin:2px 0; font-size:13px;"><b>地址：</b>{row['地址']}</p>
                <p style="margin:4px 0; font-size:12px; color:#333;">{row['服務內容']}</p>
                <a href="{row['Google地圖連結']}" target="_blank" style="display:inline-block; margin-top:6px; padding:5px 10px; background-color:#1a73e8; color:white; text-decoration:none; border-radius:4px; font-size:12px;">開啟 Google 地圖</a>
            </div>
            """
            folium.Marker(
                location=[float(row["緯度"]), float(row["經度"])],
                popup=folium.Popup(popup_html, max_width=250),
                tooltip=f"[{row['資源類別']}] {row['單位名稱']}",
                icon=folium.Icon(color=pin_color, icon="info-sign"),
            ).add_to(m)

        st_folium(m, width="100%", height=650)
    else:
        st.info("目前無資料可顯示於地圖上。")
