# -*- mode: python; lexical-binding: t -*-

import os

import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from matplotlib.figure import Figure

from scraping import url_dic

# 日本語フォントの設定（優先順位順）
available_fonts = {f.name for f in fm.fontManager.ttflist}
preferred_fonts = ["Hiragino Sans", "Meiryo", "MS Gothic"]

selected_font = next(
    (font for font in preferred_fonts if font in available_fonts), None
)

if selected_font is not None:
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = [selected_font]
else:
    print("警告: 日本語フォントが見つかりませんでした。文字化けする可能性があります。")


# %% 表示設定
st.set_page_config(page_title="気温ヒートマップ", page_icon="🌡️", layout="wide")


# %%CSVファイルを読み込む(場所ごとの気温データ)
@st.cache_data()
def read_temperature(place: str) -> pd.DataFrame:
    resource_dir = "csv"
    files = os.listdir(resource_dir)
    csv_files = [
        file for file in files if file.startswith(f"{place}") and file.endswith(".csv")
    ]
    csv_files.sort()
    df = pd.concat(
        [pd.read_csv(f"{resource_dir}/{file}") for file in csv_files], ignore_index=True
    )

    return df


# %% ヒートマップを描画（グラフをキャッシュ）
@st.cache_data()
def show_heatmap(place: str, show_type: str, temp: str = "平均気温") -> Figure:
    df = read_temperature(place)

    # 選択された気温（'平均気温' または '最高気温'）の列を取り出す
    df = df[["年月日", temp]]

    # 5度刻みで色分けされるようにする
    if show_type == "5度刻み":
        df[temp] = df[temp].apply(lambda x: 5 * round(x / 5, 0))

    # ピボットテーブルの作成 (行: 年, 列: 月日 MM-DD)
    pivot_df = df.pivot_table(
        index=df["年月日"].str[:4],
        columns=df["年月日"].str[5:],
        values=temp,
        aggfunc="mean",
    )

    # ヒートマップの描画
    fig, ax = plt.subplots(figsize=(20, 10))
    colormap = "turbo"
    min_value = -10
    max_value = 35

    sns.heatmap(
        pivot_df,
        cmap=colormap,
        vmin=min_value,
        vmax=max_value,
        ax=ax,
    )

    ax.set_ylabel("年")

    # X軸の目盛を各月の中央位置に設定し「1月〜12月」と表示
    tick_positions = []
    month_labels = []
    for m in range(1, 13):
        m_str = f"{m:02d}-"
        cols_m = [
            i for i, col in enumerate(pivot_df.columns) if str(col).startswith(m_str)
        ]
        if cols_m:
            pos = (cols_m[0] + cols_m[-1]) / 2 + 0.5
            tick_positions.append(pos)
            month_labels.append(f"{m}月")

    ax.set_xticks(tick_positions)
    ax.set_xticklabels(month_labels, rotation=0)
    ax.set_xlabel("月")

    return fig


# %% メインの処理
def main() -> None:

    # サイドバーにコントロールを配置
    st.sidebar.header("設定")
    place = st.sidebar.radio("場所を選択してください", list(url_dic.keys()), index=2)
    temp = st.sidebar.radio(
        "気温の種類を選択してください", ["平均気温", "最高気温"], index=0
    )
    show_type = st.sidebar.radio(
        "表示方法を選択してください", ["通常ヒートマップ", "5度刻み"], index=1
    )

    # タイトル（選択された気温に合わせて変化）
    st.title(f"🌡️ 1日の{temp}のヒートマップ")

    # ヒートマップを描画
    fig = show_heatmap(place, show_type, temp)

    # グラフを表示
    st.pyplot(fig, width="stretch")


# %%
if __name__ == "__main__":
    main()

# Local Variables:
# indent-tabs-mode: nil
# truncate-lines: t
# End:
