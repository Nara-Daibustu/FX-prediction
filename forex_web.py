

import streamlit as st
import feedparser
import plotly.graph_objects as go
import pandas as pd

# --- 1. ページ全体の設定 ---
st.set_page_config(
    page_title="USD/JPY センチメント分析",
    page_icon="💴",
    layout="wide" # 画面を広く使う設定
)

# カスタムCSS（見た目を整える魔法）
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
    .bull-text { color: #d62728; font-weight: bold; }
    .bear-text { color: #1f77b4; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- 2. 分析ロジック（キーワード設定） ---
BULLISH_FACTORS = {
    '利上げ': '🇺🇸 金利上昇', '好調': '🇺🇸 指標改善', '円安': '🇯🇵 トレンド継続',
    '介入なし': '🇯🇵 介入懸念後退', 'インフレ': '🇺🇸 引き締め',
    '上昇': '📈 テクニカル', '底堅い': '💪 押し目買い'
}
BEARISH_FACTORS = {
    '利下げ': '🇺🇸 金利低下', '介入': '🇯🇵 介入警戒', '円高': '🇯🇵 調整局面',
    'リセッション': '🇺🇸 景気後退', '後退': '🇺🇸 指標悪化',
    '下落': '📉 利確売り', '警戒': '⚠️ 高値警戒'
}

def get_data():
    rss_url = "https://news.google.com/rss/search?q=ドル円+予想&hl=ja&gl=JP&ceid=JP:ja"
    feed = feedparser.parse(rss_url)
    bull_news = []
    bear_news = []

    for entry in feed.entries[:30]: # 分析数を30件に増量
        title = entry.title
        link = entry.link
        found_bull = [reason for k, reason in BULLISH_FACTORS.items() if k in title]
        found_bear = [reason for k, reason in BEARISH_FACTORS.items() if k in title]

        if len(found_bull) > len(found_bear):
            bull_news.append({'title': title, 'reason': found_bull, 'link': link})
        elif len(found_bear) > len(found_bull):
            bear_news.append({'title': title, 'reason': found_bear, 'link': link})
            
    return bull_news, bear_news

# --- 3. メイン画面の構築 ---

st.title("💴 USD/JPY 市場センチメント")
st.markdown("ニュースの見出しから**「市場の雰囲気（強気 vs 弱気）」**をAI解析します。")

if st.button('🔄 今の市場を再分析する', use_container_width=True):
    st.rerun()

with st.spinner('最新ニュースを収集中...'):
    bull_list, bear_list = get_data()

# 集計
bull_count = len(bull_list)
bear_count = len(bear_list)
total = bull_count + bear_count

if total > 0:
    # --- A. 勝敗の判定 ---
    st.markdown("### 📊 現在の勢力図")
    
    # データを計算
    bull_pct = (bull_count / total) * 100
    bear_pct = (bear_count / total) * 100

    # プロっぽい帯グラフを作成 (Plotly)
    fig = go.Figure()
    
    # 売り（青）のバー
    fig.add_trace(go.Bar(
        y=['Sentiment'], x=[bear_count], name='売り圧力 (円高)',
        orientation='h', marker=dict(color='#1f77b4', line=dict(width=0)), # 青
        text=f"{bear_pct:.1f}%", textposition='auto'
    ))
    
    # 買い（赤）のバー
    fig.add_trace(go.Bar(
        y=['Sentiment'], x=[bull_count], name='買い圧力 (円安)',
        orientation='h', marker=dict(color='#d62728', line=dict(width=0)), # 赤
        text=f"{bull_pct:.1f}%", textposition='auto'
    ))

    fig.update_layout(
        barmode='stack', 
        height=100, 
        margin=dict(l=0, r=0, t=0, b=0),
        xaxis=dict(showticklabels=False, showgrid=False, zeroline=False),
        yaxis=dict(showticklabels=False, showgrid=False, zeroline=False),
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # メトリクス表示（カード風）
    c1, c2, c3 = st.columns([1, 1, 2])
    
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size:14px; color:gray;">売り材料 (Bear)</div>
            <div style="font-size:24px; color:#1f77b4; font-weight:bold;">{bear_count} 件</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size:14px; color:gray;">買い材料 (Bull)</div>
            <div style="font-size:24px; color:#d62728; font-weight:bold;">{bull_count} 件</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        # 判定コメント
        if bull_count > bear_count:
            st.info(f"💡 **円安（買い）優勢**\n\n「{bull_list[0]['reason'][0]}」などの話題が多く、上昇圧力が強い状態です。")
        elif bear_count > bull_count:
            st.info(f"💡 **円高（売り）優勢**\n\n「{bear_list[0]['reason'][0]}」などの話題が多く、上値が重い状態です。")
        else:
            st.warning("⚖️ **拮抗中**\n\n売り買いの材料が同じくらい出ており、方向感が定まっていません。")

    st.markdown("---")

    # --- B. ニュース詳細リスト ---
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🐻 売り材料 (円高要因)")
        if not bear_list:
            st.caption("現在、目立った売り材料はありません。")
        for item in bear_list:
            with st.expander(f"📉 {item['title']}", expanded=False):
                st.write(f"**検知された理由:** {', '.join(item['reason'])}")
                st.markdown(f"[記事を読む]({item['link']})")

    with col2:
        st.subheader("🐂 買い材料 (円安要因)")
        if not bull_list:
            st.caption("現在、目立った買い材料はありません。")
        for item in bull_list:
            with st.expander(f"📈 {item['title']}", expanded=False):
                st.write(f"**検知された理由:** {', '.join(item['reason'])}")
                st.markdown(f"[記事を読む]({item['link']})")

else:
    st.error("ニュースが取得できませんでした。時間をおいて再実行してください。")

