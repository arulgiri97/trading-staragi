import streamlit as st
import pandas as pd
import numpy as np

# Page Configuration
st.set_page_config(page_title='Sowdhu Trading Lab', layout='wide')

if 'balance' not in st.session_state:
    st.session_state.balance = 100000.0

st.title('📈 Sowdhu Trading Lab - Professional Strategy')

# Sidebar Settings
st.sidebar.header('⚙ ஸ்ட்ரேட்டஜி அமைப்புகள்')
index_choice = st.sidebar.selectbox('குறியீடு:', ['Nifty 50', 'Sensex', 'Bank Nifty', 'Fin Nifty'])
ema_fast = st.sidebar.slider('Fast EMA', 5, 30, 20)
ema_slow = st.sidebar.slider('Slow EMA', 30, 100, 50)
rsi_val = st.sidebar.slider('RSI Entry Level', 40, 70, 60)

# Data Generator & Backtest Engine
@st.cache_data
def run_backtest(name, f_ema, s_ema, r_entry):
    np.random.seed(42)
    dates = pd.date_range(end=pd.Timestamp.today(), periods=200, freq='B')
    prices = 20000 * (1 + np.random.normal(0.0005, 0.012, 200)).cumprod()
    df = pd.DataFrame({'Date': dates, 'Close': prices})
    
    # Indicators
    df['EMA_Fast'] = df['Close'].ewm(span=f_ema).mean()
    df['EMA_Slow'] = df['Close'].ewm(span=s_ema).mean()
    
    # RSI
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    df['RSI'] = 100 - (100 / (1 + (gain/loss)))
    
    # Backtest Logic
    df['Signal'] = 0
    df.loc[(df['EMA_Fast'] > df['EMA_Slow']) & (df['RSI'] > r_entry), 'Signal'] = 1 # Buy
    df['Returns'] = df['Close'].pct_change()
    df['Strategy_Returns'] = df['Signal'].shift(1) * df['Returns']
    
    return df

df = run_backtest(index_choice, ema_fast, ema_slow, rsi_val)

# Metrics Calculation
total_return = (df['Strategy_Returns'].sum() * 100)
trade_count = len(df[df['Signal'] == 1])
win_rate = len(df[df['Strategy_Returns'] > 0]) / trade_count * 100 if trade_count > 0 else 0

# Dashboard Metrics
col1, col2, col3 = st.columns(3)
col1.metric("மொத்த லாபம்/நஷ்டம் (%)", f"{total_return:.2f}%")
col2.metric("வெற்றி விகிதம் (Win Rate)", f"{win_rate:.1f}%")
col3.metric("டிரேட்களின் எண்ணிக்கை", trade_count)

# --- புதிய அம்சம்: Copy Summary Section ---
st.markdown("---")
st.subheader("📋 ஸ்ட்ரேட்டஜி ரிப்போர்ட் (Copy for Agent)")

# ரிப்போர்ட் தயாரித்தல்
summary_report = f"""
--- Sowdhu Trading Lab Report ---
Index: {index_choice}
Settings: Fast EMA({ema_fast}), Slow EMA({ema_slow}), RSI Entry({rsi_val})
Results:
- Total Returns: {total_return:.2f}%
- Win Rate: {win_rate:.1f}%
- Total Trades: {trade_count}
---------------------------------
"""

# Text Area to copy easily
st.text_area("கீழே உள்ள ரிப்போர்ட்டை அப்படியே காப்பி செய்து ஏஜெண்டிற்கு அனுப்பவும்:", value=summary_report, height=150)

# Charts
st.markdown("---")
st.subheader("📊 பிரைஸ் ஆக்ஷன் & EMA கிராஸ் ஓவர்")
st.line_chart(df.set_index('Date')[['Close', 'EMA_Fast', 'EMA_Slow']])

st.subheader("📉 RSI மொமெண்டம்")
st.line_chart(df.set_index('Date')[['RSI']])
