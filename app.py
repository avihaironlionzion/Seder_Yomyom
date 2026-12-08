
import streamlit as st

# הגדרת כותרת האפליקציה
st.set_page_config(page_title="ממליץ הלבוש שלי", page_icon="👕", layout="centered")
st.markdown("<h1 style='text-align: center; color: #4A90E2;'>👕 ממליץ הלבוש החכם שלי 👖</h1>", unsafe_allow_html=True)

# פונקציית ההמלצה
def get_clothing_recommendation(day, temperature):
    schedule = {
        'ראשון': ['מתמטיקה', 'אנגלית', 'תנך'],
        'שני': ['מדעים', 'היסטוריה', 'ספרות'],
        'שלישי': ['חינוך גופני', 'אמנות', 'חשבון'],
        'רביעי': ['אנגלית', 'לשון', 'גאוגרפיה'],
        'חמישי': ['חינוך גופני', 'מוזיקה', 'מדעים']
    }
    
    subjects = schedule.get(day, [])
    recommendations = []
    
    # 1. בדיקה לפי מזג אוויר
    if temperature < 18:
        recommendations.append("🧥 לבוש חם (מכנס ארוך, חולצה ארוכה וסוודר/ג'קט)")
    elif 18 <= temperature < 24:
        recommendations.append("🍂 לבוש מעבר (מכנס ארוך וחולצה קצרה, או עליונית קלה)")
    else:
        recommendations.append("☀️ לבוש קל וקצר (מכנס קצר וחולצה קצרה)")
        
    # 2. בדיקה לפי מערכת השעות
    has_sports = "חינוך גופני" in subjects
    if has_sports:
        recommendations.append("👟 בגדי ספורט ונעלי ספורט (יש היום שיעור חינוך גופני!)")
    else:
        recommendations.append("🏫 לבוש רגיל (אין היום ספורט במערכת)")
        
    return subjects, recommendations

# ממשק משתמש ב-Streamlit
st.write("### בחרו את הנתונים להיום:")

col1, col2 = st.columns(2)

with col1:
    day = st.selectbox('יום בשבוע:', ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי'])

with col2:
    temperature = st.slider('טמפרטורה (C°):', min_value=0, max_value=40, value=22)

# חישוב ההמלצה והצגתה
subjects, recs = get_clothing_recommendation(day, temperature)

st.markdown("--- ")
st.write(f"#### 📅 מערכת השעות להיום ({day}):")
st.info(" | ".join(subjects))

st.write("#### 💡 המלצות הלבוש שלנו:")
for r in recs:
    st.success(r)
