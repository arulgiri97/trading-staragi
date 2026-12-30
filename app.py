import streamlit as st
import pandas as pd
import numpy as np

# Page Configuration
st.set_page_config(
    page_title="Namakkal Trading Lab",
    page_icon="📈",
    layout="wide"
)

# Session State for Virtual Wallet & Portfolio
if 'balance' not in st.session_state:
    st.session_state.balance = 100000.0  # ₹1,00,000 Virtual Money
if 'portfolio' not in st.session_state:
    st.session_state.portfolio = {}

st.title("📈 நாமக்கல் டிரேடிங் & ஸ்ட்ரேட்டஜி லேப்")
st.write("EMA மற்றும் RSI குறிகாட்டிகளுடன் கூடிய விர்ச்சுவல் டிரேடிங் பிளாட்ஃபார்ம்.")

# Sidebar Settings
st.sidebar.header("⚙ அமைப்புகள்")

index_choice = st.sidebar.selectbox(
    "குறியீட்டைத் தேர்ந்தெடுக்கவும்:",
    ["Nifty 50", "Sensex", "Bank Nifty", "Fin Nifty"]
)

ema_fast = st.sidebar.slider("Fast EMA Period", min_value=5, max_value=30, value=20)
ema_slow = st.sidebar.slider("Slow EMA Period", min_value=30, max_value=100, value=50)

# Virtual Wallet Display
st.sidebar.markdown("---")
st.sidebar.subheader("💰 விர்ச்சுவல் கணக்கு")
st.sidebar.metric(label="தற்போதைய இருப்பு", value=f"₹{st.session_state.balance:,.2f}")

# Data Generator Function
@st.cache_data
def load_market_data(name, f_ema, s_ema):
    np.random.seed(hash(name) % 2**32)
    dates = pd.date_range(end=pd.Timestamp.today(), periods=100, freq='B')
    
    base_prices = {"Nifty 50": 24000, "Sensex": 79000, "Bank Nifty": 51500, "Fin Nifty": 23500}
    start_p = base_prices.get(name, 20000)
    
    returns = np.random.normal(0.0005, 0.012, 100)
    prices = start_p * (1 + returns).cumprod()
    
    df = pd.DataFrame({'Date': dates, 'Close': prices})
    
    # Technical Indicators
    df['EMA_Fast'] = df['Close'].ewm(span=f_ema, adjust=False).mean()
    df['EMA_Slow'] = df['Close'].ewm(span=s_ema, adjust=False).mean()
    
    # RSI Calculation
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    df['RSI'] = df['RSI'].fillna(50)
    
    return df

df = load_market_data(index_choice, ema_fast, ema_slow)
current_price = df['Close'].iloc[-1]

# Main Dashboard Layout
st.subheader(f"📊 {index_choice} சார்ட் மற்றும் குறிகாட்டிகள்")
st.metric(label="தற்போதைய விலை", value=f"₹{current_price:,.2f}")

# Chart Visualization
st.line_chart(df.set_index('Date')[['Close', 'EMA_Fast', 'EMA_Slow']])
st.line_chart(df.set_index('Date')[['RSI']])

# Paper Trading Section
st.markdown("---")
st.subheader("🛒 விர்ச்சுவல் வர்த்தகம் (Paper Trading)")

col1, col2 = st.columns(2)

with col1:
    st.write("### பங்குகள் வாங்குதல்")
    trade_qty = st.number_input("எண்ணிக்கை (Quantity)", min_value=1, value=50)
    total_cost = trade_qty * current_price
    
    if st.button("🚀 Buy (வாங்கு)"):
        if st.session_state.balance >= total_cost:
            st.session_state.balance -= total_cost
            st.session_state.portfolio[index_choice] = st.session_state.portfolio.get(index_choice, 0) + trade_qty
            st.success(f"வெற்றிகரமாக வாங்கப்பட்டது! 

செலவு: ₹{total_cost:,.2f}")
        else:
            st.error("கணக்கில் போதிய பணம் இல்லை!")

with col2:
    st.write("### உங்களது போர்ட்ஃபோலியோ")
    st.write(st.session_state.portfolio if st.session_state.portfolio else "பங்குகள் ஏதுமில்லை.")
    
    

if st.button("🔄 போர்ட்ஃபோலியோவை மீட்டமை"):
        st.session_state.balance = 100000.0
        st.session_state.portfolio = {}
        st.success("மீட்டமைக்கப்பட்டது!"
