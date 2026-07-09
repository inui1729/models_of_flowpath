# -*- coding: utf-8 -*-
"""
Created on Thu Jul  9 21:09:52 2026

@author: inuta
"""

# -*- coding: utf-8 -*-
"""
Created on Thu Jul  9 21:09:52 2026

@author: inuta
"""

# -*- coding: utf-8 -*-
"""
Created on Thu Jul  9 21:09:52 2026

@author: inuta
"""

# -*- coding: utf-8 -*-
"""
Created on Thu Jul  9 21:09:52 2026

@author: inuta
"""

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
st.title("可変流路モデル 自動生成・編集ツール")
st.write("要素を好きなだけ追加・削除し、文字の変更や並び替え（移動）を左側のパネルで行えます。")

# 数式のフォントを「Cambria Math」に変更する設定
plt.rcParams['mathtext.fontset'] = 'cm'  # Computer Modern / Cambria調
plt.rcParams['font.family'] = 'Cambria'  # 標準テキスト用（環境にあれば適用）

# ----------------------------------------
# セッション状態（データの保持）の初期化
# ----------------------------------------
if "components" not in st.session_state:
    # 初期状態として [直管, 継手, 直管, 継手, 直管] を用意
    st.session_state.components = [
        {"type": "Pipe (青)", "length": 30, "inner_d": 15, "label": r"$\phi d_2$", "l_label": ""},
        {"type": "Connector (赤)", "length": 40, "inner_d": 35, "label": r"$\phi d_1$", "l_label": r"$L_1$"},
        {"type": "Pipe (青)", "length": 50, "inner_d": 15, "label": r"$\phi d_2$", "l_label": r"$L_2$"},
        {"type": "Connector (赤)", "length": 40, "inner_d": 35, "label": r"$\phi d_1$", "l_label": r"$L_n$"},
        {"type": "Pipe (青)", "length": 30, "inner_d": 15, "label": r"$\phi d_2$", "l_label": ""},
    ]

# ----------------------------------------
# サイドバー：要素の編集・追加・削除・並び替え
# ----------------------------------------
st.sidebar.header("🔧 流路構成・編集パネル")

# 図全体のタイトル変更機能
diagram_title = st.sidebar.text_input("図のタイトル変更", value="図1 流路モデル（直列の場合）")

st.sidebar.subheader("各要素の個別パラメータ")
new_components = []

for i, comp in enumerate(st.session_state.components):
    with st.sidebar.expander(f"要素 {i+1}: {comp['type']} の編集", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            length = st.number_input(f"長さ (L)", min_value=5, max_value=200, value=int(comp['length']), key=f"len_{i}")
            inner_d = st.number_input(f"内径 (d)", min_value=5, max_value=100, value=int(comp['inner_d']), key=f"id_{i}")
        with col2:
            l_label = st.text_input(f"長さラベル", value=comp['l_label'], key=f"llab_{i}")
            label = st.text_input(f"内径ラベル", value=comp['label'], key=f"lab_{i}")
        
        # 移動（並び替え）機能
        col_up, col_down, col_del = st.columns(3)
        move_up = col_up.button("⬅️ 前へ移動", key=f"up_{i}")
        move_down = col_down.button("➡️ 次へ移動", key=f"down_{i}")
        delete_comp = col_del.button("❌ 削除", key=f"del_{i}")
        
        updated_comp = {"type": comp['type'], "length": length, "inner_d": inner_d, "label": label, "l_label": l_label}
        new_components.append(updated_comp)

# セッション状態に数値を反映
st.session_state.components = new_components

# 並び替え・削除のロジック実行
for i in range(len(st.session_state.components)):
    if st.session_state.get(f"up_{i}") and i > 0:
        st.session_state.components[i], st.session_state.components[i-1] = st.session_state.components[i-1], st.session_state.components[i]
        st.rerun()
    if st.session_state.get(f"down_{i}") and i < len(st.session_state.components) - 1:
        st.session_state.components[i], st.session_state.components[i+1] = st.session_state.components[i+1], st.session_state.components[i]
        st.rerun()
    if st.session_state.get(f"del_{i}"):
        st.session_state.components.pop(i)
        st.rerun()

# 要素の新規追加
st.sidebar.markdown("---")
st.sidebar.subheader("➕ 要素を追加")
col_add_p, col_add_c = st.sidebar.columns(2)
if col_add_p.button("直管 (青) を追加"):
    st.session_state.components.append({"type": "Pipe (青)", "length": 40, "inner_d": 15, "label": r"$\phi d_2$", "l_label": ""})
    st.rerun()
if col_add_c.button("継手 (赤) を追加"):
    st.session_state.components.append({"type": "Connector (赤)", "length": 40, "inner_d": 35, "label": r"$\phi d_1$", "l_label": ""})
    st.rerun()


# ----------------------------------------
# 描画処理 (Matplotlib)
# ----------------------------------------
fig, ax = plt.subplots(figsize=(12, 5))

current_x = 0
max_y_dim = 40  # 寸法線の表示位置の最大値を追う

# 全要素をループして1つずつ描画していく
for i, comp in enumerate(st.session_state.components):
    L = comp['length']
    d = comp['inner_d']
    
    # 見栄え用の外径計算
    if comp['type'] == "Connector (赤)":
        D = d + 15
        edge_color = '#cc0000'
    else:
        D = d + 10
        edge_color = '#0066cc'
        
    # 外枠（実線）の描画
    ax.add_patch(patches.Rectangle((current_x, -D/2), L, D, edgecolor=edge_color, facecolor='none', lw=2))
    
    # 内径（点線）の描画
    ax.plot([current_x, current_x + L], [d/2, d/2], color=edge_color, linestyle=':', lw=1.5)
    ax.plot([current_x, current_x + L], [-d/2, -d/2], color=edge_color, linestyle=':', lw=1.5)
    
    # 1. 長さ方向の寸法線 (L_label)
    if comp['l_label']:
        y_dim = D/2 + 12
        if y_dim > max_y_dim:
            max_y_dim = y_dim
        ax.annotate('', xy=(current_x, y_dim), xytext=(current_x + L, y_dim), 
                    arrowprops=dict(arrowstyle='<->', color='black', lw=1))
        ax.text(current_x + L/2, y_dim + 2, comp['l_label'], ha='center', va='bottom', fontsize=13)
        # 補助引き出し線
        ax.plot([current_x, current_x], [D/2, y_dim+4], color='black', lw=0.5)
        ax.plot([current_x + L, current_x + L], [D/2, y_dim+4], color='black', lw=0.5)
        
    # 2. 内径方向の寸法線 (Label)
    if comp['label']:
        ax.annotate('', xy=(current_x + L/2, -d/2), xytext=(current_x + L/2, d/2), 
                    arrowprops=dict(arrowstyle='<->', color='black', lw=1))
        # 青直管なら右側、赤継手なら左側に文字を少しずらして重なりを避ける
        if comp['type'] == "Connector (赤)":
            ax.text(current_x + L/2 - 1, 0, comp['label'], ha='right', va='center', fontsize=13)
        else:
            ax.text(current_x + L/2 + 1, 0, comp['label'], ha='left', va='center', fontsize=13)
            
    current_x += L

# キャンバスの表示範囲と比率を設定
ax.set_xlim(-10, current_x + 10)
ax.set_ylim(-max_y_dim, max_y_dim + 15)
ax.axis('off')
ax.set_aspect('equal')

# 画面に描画
st.pyplot(fig)

# タイトル表示
st.markdown(f"<h3 style='text-align: center; font-family: sans-serif;'>{diagram_title}</h3>", unsafe_allow_html=True)

# 高解像度でのダウンロード機能
buf = io.BytesIO()
plt.savefig(buf, format="png", bbox_inches="tight", dpi=300)
st.sidebar.markdown("---")
st.sidebar.download_button(
    label="💾 高解像度PNGをダウンロード",
    data=buf.getvalue(),
    file_name="custom_flow_path.png",
    mime="image/png"
)