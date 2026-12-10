# -*- mode: python; lexical-binding: t -*-

import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

# 日本語フォントの設定
# macOS環境を想定し、Hiragino Sansを優先
try:
    import matplotlib.font_manager as fm

    fm.findfont("Hiragino Sans")
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Hiragino Sans"]
except Exception:
    try:
        fm.findfont("Meiryo")
        plt.rcParams["font.family"] = "sans-serif"
        plt.rcParams["font.sans-serif"] = ["Meiryo", "MS Gothic"]
    except Exception:
        print(
            "警告: 日本語フォントが見つかりませんでした。文字化けする可能性があります。"
        )


##
## CSVファイルを読み込む(場所ごとの気温データ)
##
@st.cache_data()
def read_temperature(place: str) -> pd.DataFrame:
    resource_dir = "csv"
    # resource_dir にあるファイルをリスト化
    files = os.listdir(resource_dir)
    # ファイル名のリストから weather_*.csv ファイルのみを抽出
    csv_files = [
        file for file in files if file.startswith(f"{place}") and file.endswith(".csv")
    ]
    # ソートする
    csv_files.sort()
    # csv ファイルを読み込みこみ、ひとつのデータフレームに結合
    df = pd.concat(
        [pd.read_csv(f"{resource_dir}/{file}") for file in csv_files], ignore_index=True
    )
    # nanを含む行を削除 （抜けはないので必要ないみたい）
    # df = df.dropna()
    return df


##
## ヒートマップを描画
##
def show_heatmap(place: str, show_type: str, temp: str = "平均気温"):
    df = read_temperature(place)

    # 選択された気温（'平均気温' または '最高気温'）の列を取り出す
    df = df[["年月日", temp]]

    # 5度刻みで色分けされるようにする
    if show_type == "5度刻み":
        df[temp] = df[temp].apply(lambda x: 5 * round(x / 5, 0))

    # ヒートマップの描画
    plt.figure(figsize=(20, 10))
    # cmapの値は、https://matplotlib.org/stable/tutorials/colors/colormaps.html から選択
    # colormap = 'jet'
    colormap = "turbo"
    min_value = -10
    max_value = 35

    sns.heatmap(
        df.pivot_table(
            index=df["年月日"].str[:4],
            columns=df["年月日"].str[5:],
            values=temp,
            aggfunc="mean",
        ),
        cmap=colormap,
        vmin=min_value,
        vmax=max_value,
    )

    # データの範囲
    first_year = int(df["年月日"].str[:4].min())
    last_year = int(df["年月日"].str[:4].max())

    # y軸のラベルは、10年ごとに表示 FIXME: y軸メモリがずれる
    # plt.yticks(ticks=range(0, last_year - first_year, 10), labels=[str(year) for year in range(first_year, last_year, 10)])
    plt.ylabel("年")

    # X軸のラベルは、月ごとに表示
    plt.xticks(
        ticks=range(12),
        labels=["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"],
    )
    plt.xlabel("月")

    return plt


##
## メインの処理 (streamlit)
##
def main() -> None:
    # ページ全体のレイアウトを設定
    st.set_page_config(layout="wide")

    # 場所をラジオボタンで選択
    from scraping import url_dic

    col_left, col_center, col_right = st.columns([1, 1, 1])

    with col_left, st.container(border=True):
        place = st.radio(
            "場所を選択してください", url_dic.keys(), index=2, horizontal=True
        )

    with col_center, st.container(border=True):
        # 気温の種類を選択（平均気温 / 最高気温）
        temp = st.radio(
            "気温の種類を選択してください",
            ["平均気温", "最高気温"],
            index=0,
            horizontal=True,
        )

    with col_right, st.container(border=True):
        # 表示方法を選択
        show_type = st.radio(
            "表示方法を選択してください",
            ["通常ヒートマップ", "5度刻み"],
            index=1,
            horizontal=True,
        )

    # タイトル（選択された気温に合わせて変化）
    st.title(f"1日の{temp}のヒートマップ")

    # ヒートマップを描画
    plt = show_heatmap(place, show_type, temp)

    # グラフを表示
    st.pyplot(plt, width="stretch")


if __name__ == "__main__":
    main()

# Local Variables:
# indent-tabs-mode: nil
# truncate-lines: t
# End:
    
