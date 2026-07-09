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
import numpy as np

# ページ全体のレイアウト設定
st.set_page_config(page_title="Branch Flow Diagram Generator", layout="wide")
st.title("可変流路モデル 自動生成・編集ツール（分流・曲がり対応版）")
st.write("エルボ（曲がり）やチーズ（分岐）を含む複雑な流路を左側のパネルで簡単に組み立てられます。")

# 数式のフォントを「Cambria Math」調に変更する設定
plt.rcParams['mathtext.fontset'] = 'cm'
plt.rcParams['font.family'] = 'Cambria'

# ----------------------------------------
# セッション状態（データの保持）の初期化
# ----------------------------------------
if "components" not in st.session_state:
    # 初期状態として分岐と曲がりのある構成を用意
    st.session_state.components = [
        {"type": "Pipe (青)", "length": 40, "inner_d": 15, "label": r"$\phi d_1$", "l_label": ""},
        {"type": "Tee (チーズ)", "length": 30, "inner_d": 15, "label": "", "l_label": ""},
        {"type": "Pipe (青)", "length": 40, "inner_d": 15, "label": r"$\phi d_2$", "l_label": ""},
        {"type": "Elbow (エルボ)", "length": 30, "inner_d": 15, "label": "", "l_label": ""},
        {"type": "Pipe (青)", "length": 40, "inner_d": 15, "label": r"$\phi d_3$", "l_label": ""},
    ]

# ----------------------------------------
# サイドバー：要素の編集・追加・削除・並び替え
# ----------------------------------------
st.sidebar.header("🔧 流路構成・編集パネル")

# 図全体のタイトル変更機能
diagram_title = st.sidebar.text_input("図のタイトル変更", value="図1 流路モデル（分流・曲がりの場合）")

st.sidebar.subheader("各要素の個別パラメータ")
new_components = []

for i, comp in enumerate(st.session_state.components):
    with st.sidebar.expander(f"要素 {i+1}: {comp['type']} の編集", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            length = st.number_input(f"長さ/サイズ", min_value=5, max_value=200, value=int(comp['length']), key=f"len_{i}")
            inner_d = st.number_input(f"内径 (d)", min_value=5, max_value=100, value=int(comp['inner_d']), key=f"id_{i}")
        with col2:
            l_label = st.text_input(f"長さラベル", value=comp['l_label'], key=f"llab_{i}")
            label = st.text_input(f"内径ラベル", value=comp['label'], key=f"lab_{i}")
        
        # 移動・削除機能
        col_up, col_down, col_del = st.columns(3)
        move_up = col_up.button("⬅️ 前へ移動", key=f"up_{i}")
        move_down = col_down.button("➡️ 次へ移動", key=f"down_{i}")
        delete_comp = col_del.button("❌ 削除", key=f"del_{i}")
        
        updated_comp = {"type": comp['type'], "length": length, "inner_d": inner_d, "label": label, "l_label": l_label}
        new_components.append(updated_comp)

# セッション状態に反映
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

# 要素の新規追加パネル
st.sidebar.markdown("---")
st.sidebar.subheader("➕ 要素を追加")
col_a1, col_a2 = st.sidebar.columns(2)
if col_a1.button("直管 (青)"):
    st.session_state.components.append({"type": "Pipe (青)", "length": 40, "inner_d": 15, "label": "", "l_label": ""})
    st.rerun()
if col_a2.button("継手 (赤)"):
    st.session_state.components.append({"type": "Connector (赤)", "length": 30, "inner_d": 30, "label": "", "l_label": ""})
    st.rerun()

col_a3, col_a4 = st.sidebar.columns(2)
if col_a3.button("エルボ (赤)"):
    st.session_state.components.append({"type": "Elbow (エルボ)", "length": 30, "inner_d": 15, "label": "", "l_label": ""})
    st.rerun()
if col_a4.button("チーズ (赤)"):
    st.session_state.components.append({"type": "Tee (チーズ)", "length": 30, "inner_d": 15, "label": "", "l_label": ""})
    st.rerun()


# ----------------------------------------
# 描画処理 (Matplotlib 2D 座標系計算)
# ----------------------------------------
fig, ax = plt.subplots(figsize=(10, 8))

# 描画関数定義
def draw_element(ax, comp, start_pos, direction):
    """向き(direction)に合わせて要素を描画し、次の結合点と新しい向きを返す"""
    x, y = start_pos
    L = comp['length']
    d = comp['inner_d']
    
    # 外径計算
    if "Pipe" in comp['type']:
        D = d + 10
        color = '#0066cc'
    else:
        D = d + 15
        color = '#cc0000'
        
    dx, dy = direction
    perp_x, perp_y = -dy, dx # 進行方向に垂直なベクトル
    
    if comp['type'] in ["Pipe (青)", "Connector (赤)"]:
        # 通常の直線区間
        # 四角形の左下基準点を計算
        corner_x = x - (D/2) * perp_x
        corner_y = y - (D/2) * perp_y
        if dx == 0: # 垂直方向
            ax.add_patch(patches.Rectangle((corner_x - (D if dy<0 else 0)*dx, corner_y if dy>0 else corner_y+L*dy), D, L, edgecolor=color, facecolor='none', lw=2))
        else: # 水平方向
            ax.add_patch(patches.Rectangle((corner_x if dx>0 else corner_x+L*dx, corner_y), L, D, edgecolor=color, facecolor='none', lw=2))
            
        # 内径点線
        ax.plot([x + (d/2)*perp_x, x + L*dx + (d/2)*perp_x], [y + (d/2)*perp_y, y + L*dy + (d/2)*perp_y], color=color, linestyle=':', lw=1.5)
        ax.plot([x - (d/2)*perp_x, x L*dx - (d/2)*perp_x], [y - (d/2)*perp_y, y + L*dy - (d/2)*perp_y], color=color, linestyle=':', lw=1.5)
        
        # ラベル描画
        if comp['label']:
            ax.text(x + (L/2)*dx + (d/2+5)*perp_x, y + (L/2)*dy + (d/2+5)*perp_y, comp['label'], ha='center', va='center', fontsize=12)
        if comp['l_label']:
            ax.text(x + (L/2)*dx - (D/2+8)*perp_x, y + (L/2)*dy - (D/2+8)*perp_y, comp['l_label'], ha='center', va='center', fontsize=12)
            
        return (x + L*dx, y + L*dy), direction, []

    elif comp['type'] == "Elbow (エルボ)":
        # 90度曲がり継手（外枠と交差する点線を描画）
        ax.add_patch(patches.Rectangle((x - D/2, y - D/2), D, D, edgecolor=color, facecolor='none', lw=2))
        # 内部の点線が交差する処理
        ax.plot([x - d/2, x - d/2], [y - D/2, y + d/2], color=color, linestyle=':', lw=1.5)
        ax.plot([x - D/2, x + d/2], [y + d/2, y + d/2], color=color, linestyle=':', lw=1.5)
        
        # 進行方向を常に「上」に90度曲げるロジック
        next_dir = (perp_x, perp_y)
        return (x + (D/2)*dx + (D/2)*next_dir[0], y + (D/2)*dy + (D/2)*next_dir[1]), next_dir, []

    elif comp['type'] == "Tee (チーズ)":
        # T字分岐継手（直進ルートと、垂直に分岐するルートを生成）
        ax.add_patch(patches.Rectangle((x - D/2, y - D/2), D, D, edgecolor=color, facecolor='none', lw=2))
        # 内部の分岐点線
        ax.plot([x - D/2, x + D/2], [y + d/2, y + d/2], color=color, linestyle=':', lw=1.5)
        ax.plot([x - D/2, x + D/2], [y - d/2, y - d/2], color=color, linestyle=':', lw=1.5)
        ax.plot([x - d/2, x - d/2], [y - D/2, y + D/2], color=color, linestyle=':', lw=1.5)
        ax.plot([x + d/2, x + d/2], [y - D/2, y + D/2], color=color, linestyle=':', lw=1.5)
        
        # 分流ルートの情報（位置と下方向へのベクトル）をストックして返す
        branch_info = {
            "pos": (x + (D/2)*perp_x, y + (D/2)*perp_y),
            "dir": (perp_x, perp_y)
        }
        # メインルートはそのまま直進
        return (x + D*dx, y + D*dy), direction, [branch_info]

# --- 描画ループの実行 ---
pos = (0, 0)
direction = (1, 0) # 最初は右向きにスタート
branches = []

for comp in st.session_state.components:
    pos, direction, new_branches = draw_element(ax, comp, pos, direction)
    if new_branches:
        branches.extend(new_branches)

# 分流（チーズから枝分かれした側）の配管を簡易的に自動延長描画
for b in branches:
    bx, by = b['pos']
    bdx, bdy = b['dir']
    # 分流先に20mmの直管（青）をデモ描画
    ax.add_patch(patches.Rectangle((bx - 10 if bdx==0 else bx, by if bdy>0 else by + 20*bdy), 20 if bdx!=0 else 20, 20 if bdy!=0 else 20, edgecolor='#0066cc', facecolor='none', lw=2))
    ax.text(bx + 15*bdx, by + 15*bdy, "分流ルート", ha='center', va='center', fontsize=10, color='#0066cc')

# レイアウトの自動リサイズ設定
ax.relim()
ax.autoscale_view()
ax.axis('off')
ax.set_aspect('equal')

# 画面に表示
st.pyplot(fig)
st.markdown(f"<h3 style='text-align: center; font-family: sans-serif;'>{diagram_title}</h3>", unsafe_allow_html=True)

# ダウンロード処理
buf = io.BytesIO()
plt.savefig(buf, format="png", bbox_inches="tight", dpi=300)
st.sidebar.markdown("---")
st.sidebar.download_button(
    label="💾 高解像度PNGをダウンロード",
    data=buf.getvalue(),
    file_name="branch_flow_path.png",
    mime="image/png"
)