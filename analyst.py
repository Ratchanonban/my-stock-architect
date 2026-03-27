import yfinance as yf
import pandas as pd
from textblob import TextBlob
from datetime import datetime
from streamlit_gsheets import GSheetsConnection
import streamlit as st

# รายชื่อหุ้นที่คุณต้องการติดตาม
TICKERS = ["NVDA", "TSM", "AMZN", "ARM", "ASML", "ABBV", "CRWD"]

def get_analysis(symbol):
    try:
        tk = yf.Ticker(symbol)
        info = tk.info
        
        # 1. Sustainable Growth (ROE * Retention)
        roe = info.get('returnOnEquity', 0)
        payout = info.get('payoutRatio', 0)
        g = min(roe * (1 - payout), 0.15)
        
        # 2. Target Price (15% CAGR + 10% MoS)
        eps = info.get('trailingEps', 0)
        pe_exit = info.get('forwardPE', 15)
        if eps <= 0: return None
        
        target = ((eps * (1 + g)**5) * pe_exit) / (1.15**5)
        target_mos = round(target * 0.90, 2)
        
        # 3. Sentiment Analysis
        news = tk.news[:3]
        score = sum([TextBlob(n['title']).sentiment.polarity for n in news]) / len(news) if news else 0
        sentiment = "Positive" if score > 0.1 else "Negative" if score < -0.1 else "Neutral"
        
        return {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "symbol": symbol,
            "target": target_mos,
            "current": info.get('currentPrice'),
            "upside": round(((target_mos / info.get('currentPrice')) - 1) * 100, 1),
            "sentiment": sentiment
        }
    except:
        return None

if __name__ == "__main__":
    results = [get_analysis(s) for s in TICKERS]
    results = [r for r in results if r is not None]
    df_new = pd.DataFrame(results)
    
    # ส่วนนี้จะใช้เชื่อมต่อกับ Google Sheets เพื่อบันทึกข้อมูล
    # (เมื่อรันผ่าน GitHub Actions จะส่งข้อมูลไปที่ Sheet ของคุณ)
    print("Analysis Complete for:", TICKERS)
    # หมายเหตุ: การบันทึกเข้า Sheets จริงจะทำผ่านฟังก์ชันของ Streamlit ในขั้นตอนถัดไป