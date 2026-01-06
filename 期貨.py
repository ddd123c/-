import streamlit as st

# 設定網頁標題
st.set_page_config(page_title="期貨風險計算機", page_icon="🧮")

st.title("🧮 期貨風險試算 (精簡版)")
st.caption("無圖表模式，僅顯示關鍵數據")
st.markdown("---")

# --- 側邊欄：輸入參數 ---
st.sidebar.header("1. 合約與資金設定")

# 交易方向
position = st.sidebar.radio("交易方向", ["做多 (看漲)", "做空 (看跌)"])
is_long = True if "做多" in position else False

# 合約資訊 (預設值為小型緯穎)
price = st.sidebar.number_input("目前成交價 (Price)", value=4650.0, step=5.0)
multiplier = st.sidebar.number_input("合約規格 (股數/點值)", value=100.0, help="小型個股填100, 大台填200, 小台填50")
im = st.sidebar.number_input("原始保證金 (IM)", value=94163.0)
mm = st.sidebar.number_input("維持保證金 (MM)", value=72215.0)

st.sidebar.markdown("---")
st.sidebar.header("2. 您的資金")
deposit = st.sidebar.number_input("投入本金 (Deposit)", value=232500.0, step=1000.0)

# --- 計算邏輯 ---
if deposit > 0 and price > 0:
    contract_value = price * multiplier
    leverage = contract_value / deposit
    
    # 追繳價 (權益數 < 維持保證金)
    loss_allow_call = deposit - mm
    points_to_call = loss_allow_call / multiplier
    
    # 斷頭價 (權益數 < 原始保證金 * 25%)
    liq_threshold = im * 0.25
    loss_allow_liq = deposit - liq_threshold
    points_to_liq = loss_allow_liq / multiplier
    
    # 根據方向計算價位
    if is_long:
        call_price = price - points_to_call
        liq_price = price - points_to_liq
        buffer_pct = (points_to_call / price) * 100
    else:
        call_price = price + points_to_call
        liq_price = price + points_to_liq
        buffer_pct = (points_to_call / price) * 100
else:
    st.error("請輸入正確的金額與股價")
    st.stop()

# --- 主要顯示區 ---

# 1. 核心指標
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("真實槓桿倍數", f"{leverage:.2f} 倍")
with col2:
    st.metric("可承受波動", f"{buffer_pct:.1f}%")
with col3:
    if deposit < im:
        st.error("❌ 資金不足")
    elif leverage >= 4:
        st.error("🔴 極度危險")
    elif leverage >= 2.5:
        st.warning("🟡 警戒區域")
    else:
        st.success("🟢 安全區域")

st.markdown("---")

# 2. 關鍵價位卡片
c1, c2 = st.columns(2)
with c1:
    st.subheader("📞 盤後追繳價")
    st.caption("低於此價位需補錢")
    st.markdown(f"### ${call_price:,.0f}")
    
    if is_long:
        diff = price - call_price
        st.error(f"還能跌：{diff:,.0f} 點")
    else:
        diff = call_price - price
        st.error(f"還能漲：{diff:,.0f} 點")

with c2:
    st.subheader("☠️ 直接斷頭價")
    st.caption("觸及此價位強制平倉")
    st.markdown(f"### ${liq_price:,.0f}")
    
    if is_long:
        diff = price - liq_price
        st.error(f"還能跌：{diff:,.0f} 點")
    else:
        diff = liq_price - price
        st.error(f"還能漲：{diff:,.0f} 點")

# 3. 資金水位進度條
st.markdown("### 資金安全距離")
st.progress(min(1.0, max(0.0, buffer_pct / 50)), text=f"目前距離追繳還有 {buffer_pct:.1f}% 的緩衝空間")

st.info("💡 提示：如果「真實槓桿」控制在 2~3 倍之間，通常能承受大多數的市場波動。")
