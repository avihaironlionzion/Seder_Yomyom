
import streamlit as st
import pandas as pd
import os
import requests
from datetime import datetime

st.set_page_config(page_title="ממליץ הלבוש שלי", page_icon="👕", layout="centered")
st.markdown("<h1 style='text-align: center; color: #4A90E2;'>👕 ממליץ הלבוש החכם שלי 👖</h1>", unsafe_allow_html=True)

# הגדרת מערכת ברירת מחדל אם אין קובץ אקסל
default_schedule = {
    'יום א': ['חינוך', 'מדעים', 'שפה', 'שפה', 'חשבון', 'כדורגל'],
    'יום ב': ['חשבון', 'מדעים', 'שפה', 'שפה', 'שפה', 'כדורסל'],
    'יום ג': ['חשבון', 'שפה', 'שורשים', 'מדעים', 'מדעים', 'טכנולוגיה'],
    'יום ד': ['אנגלית', 'ספורט', 'תורה', 'מוזיקה', 'תורה', 'כדורגל'],
    'יום ה': ['ספורט', 'חשבון', 'טכנוקידס', 'שפה', 'אומנות', 'כדורסל'],
    'יום ו': ['שפה', 'שפה', 'חשבון', 'חינוך']
}

# בדיקה אם קובץ האקסל שלכם קיים בתיקייה
schedule_file = "מערכת.xlsx"
schedule = default_schedule

def parse_schedule(df_excel):
    temp_schedule = {}
    for col in df_excel.columns:
        if "Unnamed" in str(col) or "שיעור" in str(col):
            continue
        temp_schedule[col] = df_excel[col].dropna().tolist()
    return temp_schedule

if os.path.exists(schedule_file):
    try:
        df_excel = pd.read_excel(schedule_file)
        schedule = parse_schedule(df_excel)
        st.sidebar.success("מערכת השעות נטענה בהצלחה מקובץ מערכת.xlsx!")
    except Exception as e:
        st.sidebar.error(f"שגיאה בקריאת הקובץ האוטומטי: {e}")

# העלאת קובץ אקסל ידני בממשק (אופציונלי)
st.sidebar.write("### 📂 העלאת מערכת שעות חדשה")
uploaded_file = st.sidebar.file_uploader("העלו קובץ אקסל חלופי (.xlsx)", type=["xlsx"])

if uploaded_file is not None:
    try:
        df_excel = pd.read_excel(uploaded_file)
        schedule = parse_schedule(df_excel)
        st.sidebar.success("מערכת השעות החדשה נטענה בהצלחה!")
    except Exception as e:
        st.sidebar.error(f"שגיאה בקריאת הקובץ המועלה: {e}")

# פונקציה למשיכת מזג אוויר בזמן אמת בכפר סבא מה-API של Open-Meteo
def get_live_weather():
    try:
        # קואורדינטות עבור כפר סבא, ישראל
        lat = 32.17
        lon = 34.90
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,rain,showers,weather_code&timezone=auto"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            current_data = data.get('current', {})
            temp = round(current_data.get('temperature_2m', 22))
            # בודקים אם יש גשם פעיל (rain > 0 או showers > 0)
            is_raining = current_data.get('rain', 0) > 0 or current_data.get('showers', 0) > 0
            return temp, is_raining, True
    except Exception:
        pass
    return 22, False, False

# משיכת מזג האוויר בטעינה ראשונית
live_temp, live_rain, weather_success = get_live_weather()

# ממשק משתמש ב-Streamlit
st.write("### בחרו את הנתונים להיום:")

col1, col2 = st.columns(2)

# זיהוי אוטומטי של יום השבוע הנוכחי בעברית לצורך בחירה דינמית
day_mapping = {
    0: 'יום ב', # שני
    1: 'יום ג', # שלישי
    2: 'יום ד', # רביעי
    3: 'יום ה', # חמישי
    4: 'יום ו', # שישי
    5: 'יום שבת',
    6: 'יום א'  # ראשון
}
current_day_index = datetime.today().weekday()
auto_day = day_mapping.get(current_day_index, 'יום א')

# וידוא שהיום הנוכחי אכן קיים במערכת שנטענה
if auto_day not in schedule:
    auto_day = list(schedule.keys())[0] if schedule else 'יום א'

with col1:
    day = st.selectbox('יום בשבוע:', list(schedule.keys()), index=list(schedule.keys()).index(auto_day))

with col2:
    # אם הצלחנו להביא את מזג האוויר, נגדיר אותו כברירת המחדל של הסליידר
    temperature = st.slider('טמפרטורה (C°):', min_value=0, max_value=40, value=live_temp)

# הצגת סטטוס מזג האוויר במידה ונטען בהצלחה
if weather_success:
    weather_desc = "🌧️ גשום" if live_rain else "☀️ ללא גשם"
    st.markdown(f"<p style='color: #2E7D32; font-size: 15px; font-weight: bold;'>📍 מזג אוויר עדכני בכפר סבא: {live_temp}°C | {weather_desc}</p>", unsafe_allow_html=True)
else:
    st.warning("לא הצלחנו לטעון מזג אוויר בזמן אמת, משתמשים בערכי ברירת המחדל.")

# פונקציית ההמלצה המורחבת הכוללת גשם
def get_clothing_recommendation(day, temperature, is_rainy_day):
    subjects = schedule.get(day, [])
    recommendations = []

    # 1. בדיקה לפי מזג אוויר וגשם
    if is_rainy_day:
        recommendations.append("☔ מטרייה ומעיל גשם חובה! יורד כעת גשם בכפר סבא.")
        recommendations.append("🥾 נעליים סגורות ואטומות למים (הימנעו מסנדלים או נעלי בד קלות)")
    
    if temperature < 18:
        recommendations.append("🧥 לבוש חם (מכנס ארוך, חולצה ארוכה וסוודר/ג'קט חם)")
    elif 18 <= temperature < 24:
        recommendations.append("🍂 לבוש מעבר (מכנס ארוך וחולצה קצרה, או עליונית קלה/סווטשירט)")
    else:
        if not is_rainy_day: # אם חם ואין גשם
            recommendations.append("☀️ לבוש קל וקצר (מכנס קצר וחולצה קצרה)")
        else:
            recommendations.append("👕 חולצה קצרה ומכנס ארוך דק (בגלל הגשם)")

    # 2. בדיקה לפי מערכת השעות
    has_sports = any("ספורט" in str(subj) or "גופני" in str(subj) or "כדורגל" in str(subj) or "כדורסל" in str(subj) for subj in subjects)
    if has_sports:
        recommendations.append("👟 בגדי ספורט ונעלי ספורט (יש היום פעילות גופנית/ספורט/חוג ספורטיבי!)")
    else:
        recommendations.append("🏫 לבוש רגיל (אין היום ספורט במערכת)")

    return subjects, recommendations

# חישוב ההמלצה והצגתה
subjects, recs = get_clothing_recommendation(day, temperature, live_rain)

st.markdown("--- ")
st.write(f"#### 📅 מערכת השעות להיום ({day}):")
if subjects:
    st.info(" | ".join([str(s) for s in subjects]))
else:
    st.warning("אין מקצועות רשומים ליום זה במערכת השעות.")

st.write("#### 💡 המלצות הלבוש שלנו:")
for r in recs:
    st.success(r)
