# -*- coding: utf-8 -*-
"""
Created on Wed Jan  7 06:41:33 2026

@author: DON998
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# 設定網頁標題與排版
st.set_page_config(page_title="期貨風險計算機", page_icon="📊")

st.title("📊 期貨波段風險試算 (通用版)")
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

# 1. 核心指標 (Metics)
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("真實槓桿倍數", f"{leverage:.2f} 倍", delta_color="inverse")
with col2:
    st.metric("可承受波動", f"{buffer_pct:.1f}%", help="股價波動達到此百分比將面臨追繳")
with col3:
    if deposit < im:
        st.error("資金不足")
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
    st.caption("當維持率 < 100% 時")
    st.markdown(f"### ${call_price:,.0f}")
    if is_long:
        st.write(f"(下跌 {points_to_call:,.0f} 點)")
    else:
        st.write(f"(上漲 {points_to_call:,.0f} 點)")

with c2:
    st.subheader("☠️ 直接斷頭價")
    st.caption("當風險指標 < 25% 時")
    st.markdown(f"### ${liq_price:,.0f}")
    if is_long:
        st.write(f"(下跌 {points_to_liq:,.0f} 點)")
    else:
        st.write(f"(上漲 {points_to_liq:,.0f} 點)")

# 3. 資金水位視覺化 (Progress Bar)
st.markdown("### 資金耐震度分析")
risk_score = min(100, (loss_allow_call / contract_value) * 100 * 3) # 放大係數讓圖表好看點
st.progress(min(1.0, max(0.0, buffer_pct / 50)), text=f"目前距離追繳還有 {buffer_pct:.1f}% 的緩衝空間")

# 4. 簡單損益圖表 (Matplotlib)
st.markdown("### 損益情境模擬")
try:
    # 建立價格區間 (+- 20%)
    import numpy as np
    x_range = np.linspace(price * 0.8, price * 1.2, 100)
    
    # 計算損益
    if is_long:
        pnl = (x_range - price) * multiplier
    else:
        pnl = (price - x_range) * multiplier
    
    equity_curve = deposit + pnl
    
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(x_range, equity_curve, label='帳戶權益數', color='#03dac6', linewidth=2)
    
    # 畫出紅線 (維持保證金)
    ax.axhline(y=mm, color='#ffb74d', linestyle='--', label='追繳線 (MM)')
    # 畫出黑線 (斷頭線)
    ax.axhline(y=liq_threshold, color='#cf6679', linestyle='--', label='斷頭線 (25% IM)')
    
    # 標示現價
    ax.axvline(x=price, color='white', linestyle=':', alpha=0.5)
    
    # 設定圖表樣式 (暗色系)
    ax.set_facecolor('#1e1e1e')
    fig.patch.set_facecolor('#1e1e1e')
    ax.tick_params(colors='white')
    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    for spine in ax.spines.values():
        spine.set_edgecolor('#444')
    
    ax.set_xlabel("股價變化")
    ax.set_ylabel("帳戶權益數 (TWD)")
    ax.legend(facecolor='#2c2c2c', labelcolor='white')
    ax.grid(True, alpha=0.1)
    
    st.pyplot(fig)

except Exception as e:
    st.write("圖表繪製錯誤，請檢查數值")

# 底部說明
st.caption("*計算結果僅供參考，實際風險指標以期貨商系統為準。")
st.caption("*圖表中的黃色虛線代表追繳水位，紅色虛線代表斷頭水位。")