import streamlit as st
import pandas as pd
import numpy as np

# Page Configuration - புதிய பெயர் "Shout Trading Lab"
st.set_page_config(page_title='Shout Trading Lab', layout='wide')

if 'balance' not in st.session_state:
    st.session_state.balance = 100000.0

if 'portfolio' not in st.session_state:
    st.session_state.portfolio = {}

# அப்ளிகேஷன் தலைப்பு மாற்றம்
st.title('📈 Shout Trading Lab')

st.write('EMA மற்றும் RSI குறிகாட்டிகளுடன் கூடிய விர்ச்சுவல் டிரேடிங் பிளாட்ஃபார்ம்்.')

st.sidebar.header('⚙ அமைப்புகள்')

index_choice = st.sidebar.selectbox('குறியீடு:', ['Nifty 50', 'Sensex', 'Bank Nifty', 'Fin Nifty'])

ema_fast = st.sidebar.slider('Fast EMA', 5, 30, 20)
ema_slow = st.sidebar.slider('Slow EMA', 30, 100, 50)

st.sidebar.markdown('---')
st.sidebar.metric('விர்ச்சுவல் இருப்பு', f'₹{st.session_state.balance:,.2f}')

@st.cache_data
def get_data(name, f_ema, s_ema):
    np.random.seed(hash(name) % 2**32)
    dates = pd.date_range(end=pd.Timestamp.today(), periods=100, freq='B')
    prices = 20000 * (1 + np.random.normal(0.0005, 0.01, 100)).cumprod()
    df = pd.DataFrame({'Date': dates, 'Close': prices})
    df['EMA_Fast'] = df['Close'].ewm(span=f_ema).mean()
    df['EMA_Slow'] = df['Close'].ewm(span=s_ema).mean()
    return df

df = get_data(index_choice, ema_fast, ema_slow)

curr_price = df['Close'].iloc[-1]

st.metric('தற்போதைய விலை', f'₹{curr_price:,.2f}')

st.line_chart(df.set_index('Date')[['Close', 'EMA_Fast', 'EMA_Slow']])

qty = st.number_input('பங்குகள் எண்ணிக்கை', min_value=1, value=50)

if st.button('Buy'):
    cost = qty * curr_price
    if st.session_state.balance >= cost:
        st.session_state.balance -= cost
        st.session_state.portfolio[index_choice] = st.session_state.portfolio.get(index_choice, 0) + qty
        st.success('வெற்றிகரமாக வாங்கப்பட்டது!')
    else:
        st.error('போதிய பணமில்லை!')

st.write('போர்ட்ஃபோலியோ:', st.session_state.portfolio)
