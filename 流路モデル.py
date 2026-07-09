# -*- coding: utf-8 -*-
"""
Created on Thu Jul  9 21:09:52 2026

@author: inuta
"""

import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import io

# ページ全体のレイアウト設定
st.set_page_config(page_title="Serial Flow Diagram Generator", layout="wide")
st.title("流路モデル 自動生成ツール")
st.write("左側のサイドバーで数値を調整すると、リアルタイムで図面が更新されます。")

# サイドバーの入力インターフェース設定
st.sidebar.header("寸法パラメータ調整")
l1 = st.sidebar.slider("L1 (コネクタ1の長さ)", 10, 100, 40)
l2 = st.sidebar.slider("L2 (中央配管の長さ)", 10, 100, 50)
ln = st.sidebar.slider("Ln (コネクタ2の長さ)", 10, 100, 40)

d1 = st.sidebar.slider("φd1 (コネクタ内径)", 10, 60, 35)
d2 = st.sidebar.slider("φd2 (配管内径)", 5, 40, 15)

# 外径の自動計算（描画時の見栄えのバランス用）
D1 = d1 + 15  # コネクタ外径
D2 = d2 + 10  # 配管外径

# 描画用のキャンバス（フィギュア）を作成
fig, ax = plt.subplots(figsize=(11, 4))

# 各セグメントのX座標の計算
p_edge = 30  # 両端の配管の余白長さ
x0 = 0
x1 = p_edge
x2 = x1 + l1
x3 = x2 + l2
x4 = x3 + ln
x5 = x4 + p_edge

# ----------------------------------------
# 1. 配管セグメント（青色）の描画
# ----------------------------------------
# 左側の配管
ax.add_patch(patches.Rectangle((x0, -D2/2), p_edge, D2, edgecolor='#0066cc', facecolor='none', lw=2))
ax.plot([x0, x1], [d2/2, d2/2], color='#0066cc', linestyle=':', lw=1.5)
ax.plot([x0, x1], [-d2/2, -d2/2], color='#0066cc', linestyle=':', lw=1.5)

# 中央の配管
ax.add_patch(patches.Rectangle((x2, -D2/2), l2, D2, edgecolor='#0066cc', facecolor='none', lw=2))
ax.plot([x2, x3], [d2/2, d2/2], color='#0066cc', linestyle=':', lw=1.5)
ax.plot([x2, x3], [-d2/2, -d2/2], color='#0066cc', linestyle=':', lw=1.5)

# 右側の配管
ax.add_patch(patches.Rectangle((x4, -D2/2), p_edge, D2, edgecolor='#0066cc', facecolor='none', lw=2))
ax.plot([x4, x5], [d2/2, d2/2], color='#0066cc', linestyle=':', lw=1.5)
ax.plot([x4, x5], [-d2/2, -d2/2], color='#0066cc', linestyle=':', lw=1.5)

# ----------------------------------------
# 2. コネクタセグメント（赤色）の描画
# ----------------------------------------
# コネクタ1
ax.add_patch(patches.Rectangle((x1, -D1/2), l1, D1, edgecolor='#cc0000', facecolor='none', lw=2))
ax.plot([x1, x2], [d1/2, d1/2], color='#cc0000', linestyle=':', lw=1.5)
ax.plot([x1, x2], [-d1/2, -d1/2], color='#cc0000', linestyle=':', lw=1.5)

# コネクタ2
ax.add_patch(patches.Rectangle((x3, -D1/2), ln, D1, edgecolor='#cc0000', facecolor='none', lw=2))
ax.plot([x3, x4], [d1/2, d1/2], color='#cc0000', linestyle=':', lw=1.5)
ax.plot([x3, x4], [-d1/2, -d1/2], color='#cc0000', linestyle=':', lw=1.5)

# ----------------------------------------
# 3. 長さ方向の寸法線とラベルの追加 (L1, L2, Ln)
# ----------------------------------------
y_dim = D1/2 + 12

# L1 寸法線
ax.annotate('', xy=(x1, y_dim), xytext=(x2, y_dim), arrowprops=dict(arrowstyle='<->', color='black', lw=1))
ax.text((x1+x2)/2, y_dim + 2, '$L_1$', ha='center', va='bottom', fontsize=12)
ax.plot([x1, x1], [D1/2, y_dim+5], color='black', lw=0.5)
ax.plot([x2, x2], [D1/2, y_dim+5], color='black', lw=0.5)

# L2 寸法線
ax.annotate('', xy=(x2, y_dim), xytext=(x3, y_dim), arrowprops=dict(arrowstyle='<->', color='black', lw=1))
ax.text((x2+x3)/2, y_dim + 2, '$L_2$', ha='center', va='bottom', fontsize=12)
ax.plot([x3, x3], [D2/2, y_dim+5], color='black', lw=0.5)

# Ln 寸法線
ax.annotate('', xy=(x3, y_dim), xytext=(x4, y_dim), arrowprops=dict(arrowstyle='<->', color='black', lw=1))
ax.text((x3+x4)/2, y_dim + 2, '$L_n$', ha='center', va='bottom', fontsize=12)
ax.plot([x4, x4], [D1/2, y_dim+5], color='black', lw=0.5)

# ----------------------------------------
# 4. 内径の寸法線とラベルの追加 (phi d1, phi d2)
# ----------------------------------------
# φd1 (コネクタ1の内部に配置)
ax.annotate('', xy=((x1+x2)/2, -d1/2), xytext=((x1+x2)/2, d1/2), arrowprops=dict(arrowstyle='<->', color='black', lw=1))
ax.text((x1+x2)/2 - 1, 0, '$\phi d_1$', ha='right', va='center', fontsize=12)

# φd2 (中央配管の内部に配置)
ax.annotate('', xy=((x2+x3)/2, -d2/2), xytext=((x2+x3)/2, d2/2), arrowprops=dict(arrowstyle='<->', color='black', lw=1))
ax.text((x2+x3)/2 + 1, 0, '$\phi d_2$', ha='left', va='center', fontsize=12)

# ----------------------------------------
# 5. グラフのレイアウト調整と出力
# ----------------------------------------
ax.set_xlim(x0 - 5, x5 + 5)
ax.set_ylim(-D1/2 - 15, y_dim + 15)
ax.axis('off')  # グラフの枠線や軸目盛りを非表示にする
ax.set_aspect('equal')  # 縦横比を1:1に固定

# Streamlit上に描画した図を表示
st.pyplot(fig)

# 図のキャプションをブラウザ上に表示（文字化け対策）
st.markdown("<h3 style='text-align: center; font-family: sans-serif;'>図1 流路モデル（直列の場合）</h3>", unsafe_allow_html=True)

# 高解像度でのダウンロード機能
buf = io.BytesIO()
plt.savefig(buf, format="png", bbox_inches="tight", dpi=300)
st.sidebar.markdown("---")
st.sidebar.download_button(
    label="画像をダウンロード (PNG)",
    data=buf.getvalue(),
    file_name="flow_path_model.png",
    mime="image/png"
)