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

# Dashboard Metrics
total_return = (df['Strategy_Returns'].sum() * 100)
win_rate = len(df[df['Strategy_Returns'] > 0]) / len(df[df['Signal'] == 1]) * 100 if len(df[df['Signal'] == 1]) > 0 else 0

col1, col2, col3 = st.columns(3)
col1.metric("மொத்த லாபம்/நஷ்டம் (%)", f"{total_return:.2f}%")
col2.metric("வெற்றி விகிதம் (Win Rate)", f"{win_rate:.1f}%")
col3.metric("தற்போதைய விர்ச்சுவல் இருப்பு", f"₹{st.session_state.balance:,.2f}")

# Charts
st.subheader("📊 பிரைஸ் ஆக்ஷன் & EMA கிராஸ் ஓவர்")
st.line_chart(df.set_index('Date')[['Close', 'EMA_Fast', 'EMA_Slow']])

st.subheader("📉 RSI மொமெண்டம்")
st.line_chart(df.set_index('Date')[['RSI']])

# Data Table
st.subheader("📋 பேக் டெஸ்டிங் தரவுகள் (Backtest Data)")
st.dataframe(df.tail(20))
