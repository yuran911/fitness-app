import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(page_title="Мій Тренувальний Щоденник", page_icon="🏋️‍♂️", layout="centered")
st.title("🏋️‍♂️ Мій Розумний Щоденник Full Body")

@st.cache_data
def load_training_data(selected_day):
    current_folder = os.path.dirname(os.path.abspath(__file__))
    day_file_map = {"День I": "День_I.csv", "День II": "День_II.csv", "День III": "День_III.csv"}
    
    day_file_path = os.path.join(current_folder, day_file_map[selected_day])
    yearly_file_path = os.path.join(current_folder, "рік тренувань.csv")
    
    if not os.path.exists(day_file_path) or not os.path.exists(yearly_file_path):
        st.error("❌ Перевір, чи всі CSV файли знаходяться в одній папці з app.py")
        return None, None

    try:
        day_df = pd.read_csv(day_file_path, sep=';', encoding='utf-8')
        yearly_df = pd.read_csv(yearly_file_path, sep=';', encoding='utf-8')
        day_df.columns = [str(c).strip() for c in day_df.columns]
        yearly_df.columns = [str(c).strip() for c in yearly_df.columns]
        return day_df, yearly_df
    except Exception as e:
        st.error(f"Помилка зчитування CSV: {e}")
        return None, None

# --- ПАНЕЛЬ КЕРУВАННЯ ---
col1, col2 = st.columns(2)
with col1:
    selected_week = st.selectbox("📅 Обери тиждень:", options=[f"Тиж.{i}" for i in range(1, 9)], index=0)
with col2:
    selected_day = st.selectbox("💪 Обери день тренування:", options=["День I", "День II", "День III"], index=0)

day_df, yearly_df = load_training_data(selected_day)

if day_df is not None and yearly_df is not None:
    # Очищення та збір вправ з обраного дня
    day_ex_col = day_df.columns[0]
    raw_exercises = day_df[day_ex_col].dropna().astype(str).str.strip().tolist()
    all_exercises = [ex for ex in raw_exercises if ex and "вправа" not in ex.lower() and "кардіо" not in ex.lower()]
    
    # Розумний підбір 7 вправ (по 1 першій вправі на кожну групу)
    groups_keywords = {
        "груди": "(груди)", "спина": "(спина)", "ноги": "(ноги)", 
        "біцепс": "(біцепс)", "трицепс": "(трицепс)", "плечі": "(плечі)", "прес": "(прес)"
    }
    
    # Спеціальний алгоритм розумної ротації ніг, щоб вправи не дублювалися кожен день
    if selected_day == "День I":
        leg_exercise = [ex for ex in all_exercises if "присідання гак" in ex.lower()]
    elif selected_day == "День II":
        leg_exercise = [ex for ex in all_exercises if "жим платформи" in ex.lower()]
    else:  # День III
        leg_exercise = [ex for ex in all_exercises if "згинання ніг" in ex.lower()]

    smart_7_exercises = []
    
    # Збираємо вправи по черзі за групами м'язів
    for key, label in groups_keywords.items():
        if key == "ноги" and leg_exercise:
            smart_7_exercises.append(leg_exercise[0])
        else:
            # Беремо найпершу доступну вправу цієї групи з файлу
            matched = [ex for ex in all_exercises if label in ex.lower()]
            if matched:
                smart_7_exercises.append(matched[0])

    # Збираємо словник для пошуку ваг у річному плані
    yearly_lookup = {}
    exercise_col_name = yearly_df.columns[0] 
    for _, row in yearly_df.iterrows():
        ex_name_raw = str(row[exercise_col_name]).strip()
        if ex_name_raw:
            yearly_lookup[ex_name_raw.lower()] = row

    st.markdown("---")
    st.markdown(f"### 📋 Твій розумний план на **{selected_day}** ({selected_week})")

    user_results = {}

    # Виводимо рівно 7 відібраних вправ
    for idx, ex_name in enumerate(smart_7_exercises):
        recommendation = "Не вказано"
        matched_row = yearly_lookup.get(ex_name.lower())
        
        if matched_row is not None and selected_week in yearly_df.columns:
            val = matched_row[selected_week]
            if pd.notna(val):
                recommendation = str(val).strip()

        # Красиве форматування ваги
        if "/" in recommendation:
            try:
                w_part, r_part = recommendation.split('/')
                r_clean = r_part.replace('х', '').replace('x', '').strip()
                if w_part.startswith('+') or w_part == '0':
                    weight_display = f"**{w_part} кг (дод. вага)** на **{r_clean}** повт."
                else:
                    weight_display = f"**{w_part} кг** на **{r_clean}** повт."
            except:
                weight_display = f"**{recommendation}**"
        else:
            weight_display = f"**{recommendation}**"

        muscle_group = ex_name.split("(")[-1].replace(")", "").upper().strip() if "(" in ex_name else "ВПРAВA"

        with st.container():
            st.markdown(f"🥇 **{ex_name}** | <span style='color:#FF4B4B; font-weight:bold;'>{muscle_group}</span>", unsafe_allow_html=True)
            st.write(f"📈 **Робоча вага за планом:** {weight_display}")
            
            c1, c2, c3 = st.columns(3)
            with c1: p1 = st.checkbox("Підхід 1", key=f"ch_{selected_day}_{idx}_p1")
            with c2: p2 = st.checkbox("Підхід 2", key=f"ch_{selected_day}_{idx}_p2")
            with c3: p3 = st.checkbox("Підхід 3", key=f"ch_{selected_day}_{idx}_p3")
                
            res_text = st.text_input(
                "Реальний результат:", 
                key=f"in_{selected_day}_{idx}_res", 
                placeholder="Наприклад: 65кг на 12, 12, 11", 
                label_visibility="collapsed"
            )
            
            user_results[ex_name] = {
                "План": recommendation,
                "Підходи": f"{'1' if p1 else '0'}/{'1' if p2 else '0'}/{'1' if p3 else '0'}",
                "Факт": res_text if res_text else "Виконано"
            }
            st.markdown("---")

    # Автоматичне виведення правильного кардіо з файлу дня
    cardio_row = [ex for ex in raw_exercises if "кардіо" in ex.lower()]
    cardio_text = cardio_row[0] if cardio_row else "Кардіо: 10-15 хв легке/прогулянка"
    st.markdown(f"🏃‍♂️ **{cardio_text}**")

    # --- ЗБЕРЕЖЕННЯ ---
    if st.button("✅ Зафіксувати 7 вправ у лог", use_container_width=True):
        log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "training_log.csv")
        current_date = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        new_records = []
        for ex, data in user_results.items():
            new_records.append({
                "Дата": current_date, "Тиждень": selected_week, "День": selected_day,
                "Вправа": ex, "План (вага/повт)": data["План"],
                "Підходи (1=так)": data["Підходи"], "Факт (результат)": data["Fact" if "Fact" in data else "Факт"]
            })
            
        new_df = pd.DataFrame(new_records)
        if os.path.exists(log_file):
            new_df.to_csv(log_file, mode='a', index=False, header=False, sep=';', encoding='utf-8')
        else:
            new_df.to_csv(log_file, mode='w', index=False, header=True, sep=';', encoding='utf-8')
            
        st.success(f"🔥 Тренування зафіксовано в лог-файл!")
        st.balloons()

    # --- ІСТОРІЯ ---
    st.markdown("### 📜 Історія твоїх тренувань")
    log_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "training_log.csv")
    if os.path.exists(log_file_path):
        try:
            history_df = pd.read_csv(log_file_path, sep=';', encoding='utf-8')
            st.dataframe(history_df.iloc[::-1], use_container_width=True)
        except:
            st.info("Файл історії створюється...")