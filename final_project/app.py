# Импортируем необходимые библиотеки.

import os
import joblib
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

#настраиваем вкладку страницы
st.set_page_config(
    page_title="Профилактическое обслуживание | Машиностроение",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# кешируем основные большие файлы артефактов полученные при обучении подели и примеры для симуляции
@st.cache_resource
def load_artifacts():
    rf_model = joblib.load("artifacts/rf_model.pkl")
    scaler_main = joblib.load("artifacts/scaler_main.pkl")
    kmeans_fe = joblib.load("artifacts/kmeans_fe.pkl")
    scaler_clust = joblib.load("artifacts/scaler_clust.pkl")
    config = joblib.load("artifacts/model_config.pkl")
    
    df_mann = pd.read_csv("artifacts/mann_whitney_results.csv")
    df_eval = pd.read_csv("artifacts/eval_comparison.csv")
    df_imp = pd.read_csv("artifacts/feature_importance.csv")
    df_risk = pd.read_csv("artifacts/risk_summary.csv")
    df_demo = pd.read_csv("artifacts/demo_samples.csv")
    
    return rf_model, scaler_main, kmeans_fe, scaler_clust, config, df_mann, df_eval, df_imp, df_risk, df_demo

try:
    rf_model, scaler_main, kmeans_fe, scaler_clust, config, df_mann, df_eval, df_imp, df_risk, df_demo = load_artifacts()
except Exception as e:
    st.error(f"Ошибка загрузки артефактов из папки 'artifacts/'. Детали: {e}")
    st.stop()


st.sidebar.title("⚙️ Профилактическое обслуживание")
st.sidebar.markdown("**ИИ-платформа профилактического обслуживания оборудования**")
st.sidebar.divider()

# формируем меню выбора страници
page = st.sidebar.radio(
    "Выберите раздел платформы:",
    [
        "1. О проекте и Разведочный анализ (EDA)",
        "2. Аналитика моделей и Зона риска ТОиР",
        "3. Онлайн-диагностика станка (Симулятор)"
    ]
)

st.sidebar.divider()
st.sidebar.info(
    "**Стек проекта:** Python, Scikit-Learn, LightGBM, CatBoost, Pandas, Streamlit.\n\n"
    "**Горизонт прогноза:** 24 часа до отказа (failure_next_24h)."
)
# содержание 1й страницы
if page == "1. О проекте и Разведочный анализ (EDA)":
    st.title("🏭 Платформа ИИ для профилактического обслуживания оборудования")
    st.markdown(
        "**Тема проекта:** *Машиностроительная промышленность: Платформа с использованием ИИ для определения "
        "неисправностей и обслуживания на основе данных машинного обучения еще до того, как они привели к остановке и замене оборудования.*"
    )
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Объем телеметрии", "395 520 ч.", "95 единиц оборудования")
    col2.metric("Доля отказов (Таргет)", "0.89%", "3 524 предаварийных часа")
    col3.metric("Окно агрегации", "6 часов", "Скользящие std и средние")
    col4.metric("Горизонт прогноза", "24 часа", "Раннее предупреждение")
    
    st.divider()
    st.subheader("1. Управленческая и инженерная задача")
    st.write(
        "Внезапные поломки станков с ЧПУ, промышленных роботов и термических печей приводят к простою конвейера "
        "и дорогостоящему аварийному ремонту. Система анализирует почасовые агрегаты датчиков (температуру, вибрацию, "
        "обороты шпинделя, потребляемую мощность и частоту пусков) и выявляет скрытые паттерны деградации узлов за 24 часа до отказа."
    )
    
    st.subheader("2. Статистическая проверка гипотез (U-тест Манна-Уитни)")
    st.write(
        "Из-за экстремального дисбаланса классов (0.89% отказов) для проверки значимости признаков применялся "
        "непараметрический U-критерий Манна-Уитни. Доказано, что перед поломкой статистически значимо растут "
        "частота циклов «старт-стоп» (start_count) и волатильность оборотов (rpm_std)."
    )
    
    col_t, col_img = st.columns([1, 1.4])
    with col_t:
        st.dataframe(df_mann, use_container_width=True, hide_index=True)
    with col_img:
        if os.path.exists("artifacts/eda_violinplots.png"):
            st.image("artifacts/eda_violinplots.png", caption="Скрипичные диаграммы (Violinplots) распределения датчиков")
# содержание 2й страницы
elif page == "2. Аналитика моделей и Зона риска ТОиР": 
    st.title("📊 Аналитика моделей и Диагностика парка оборудования")
    
    st.subheader("1. Сравнение алгоритмов машинного обучения (на отложенной выборке Test_Eval)")
    st.write(
        "Обучение проводилось на хронологической выборке (60% данных) с применением балансировки Random Under-Sampling (1:5) "
        "и добавлением синтетического признака технологического режима (regime_cluster из кластеризации K-Means).  \n"
        "Не смотря на то, что лидирует модель MLP.   \n"
        "Random Forest является 'белым ящиком' и позовляет просматривать весапризнаков и объяснять их. у Random Forest выше метрика Recall.  \n"
        "MLP в свою очередь является 'черным ящиком' и не дает прямой интерпретации весов.   \n"
        "Поэтому для дальнейшей работы выбираем Random Forest"
    )
    
    col_m1, col_m2 = st.columns([1.2, 1])
    with col_m1:
        st.dataframe(df_eval, use_container_width=True, hide_index=True)
        st.success(f"🏆 Выбранная модель для продакшена: Random Forest (ROC-AUC = {df_eval.iloc[0]['ROC-AUC']}, порог тревоги = {config['threshold']})")
    
    with col_m2:
        fig, ax = plt.subplots(figsize=(6, 3.8))
        sns.barplot(x='Важность', y='Признак', data=df_imp, palette='viridis', ax=ax)
        ax.set_title("Важность признаков в модели Random Forest")
        ax.set_xlabel("Относительный вклад")
        ax.set_ylabel("")
        st.pyplot(fig)
        
    st.divider()
    st.subheader("2. Прогноз на новых данных производства (Test_Prod) и Рекомендации для ТОиР")
    st.write("Модель проанализировала 79 104 станко-часа без разметки и выявила 4 916 предупреждений (6.21%).")
    
    machine_types = ["Все типы оборудования"] + sorted(df_risk['machine_type'].unique().tolist())
    selected_type = st.selectbox("Фильтр по типу оборудования:", machine_types)
    
    if selected_type == "Все типы оборудования":
        filtered_risk = df_risk
    else:
        filtered_risk = df_risk[df_risk['machine_type'] == selected_type]
        
    st.dataframe(filtered_risk, use_container_width=True, hide_index=True)
    
    with st.expander("📋 Открыть сводный регламент рекомендаций для главного механика"):
        st.markdown(
            "- **Парк промышленных роботов (№1–№4):** Главный триггер — всплеск циклов пуска-остановки (start_count) в связке с ростом вибрации (vib_std). Рекомендация: оптимизировать управляющие программы и провести ревизию редукторов.\n"
            "- **Станки с ЧПУ (Фрезерный №1, Токарный №3):** Пиковый риск по заводу до 57.1%. Причина — нестабильность скорости вращения (rpm_std). Рекомендация: внеплановая диагностика шпиндельных подшипников и приводов подач.\n"
            "- **Сварочные роботы (№2, №4):** Риск отказа 50.3%–52.0%. Причина — частые пуски на фоне температурных скачков (temp_std) и вибрации. Рекомендация: проверка системы охлаждения и креплений горелки.\n"
            "- **Промышленные термические печи (№1–№4):** Скачки циклов включения (start_count) и нестабильность оборотов вентиляторов обдува. Рекомендация: ревизия клапанов подачи и приводов вентиляторов."
        )
# содержание 3й страницы
elif page == "3. Онлайн-диагностика станка (Симулятор)":
    st.title("🔍 Онлайн-диагностика станка (Инференс модели)")
    st.write("Введите текущие показатели датчиков за последние 6 часов или загрузите готовый сценарий для оценки риска отказа в ближайшие 24 часа.")
    
    if 'sim_values' not in st.session_state:
        st.session_state.sim_values = {
            'start_count': 0, 'rpm_std': 45.0, 'vib_std': 0.08,
            'temp_std': 1.8, 'power_avg': 1.2, 'press_trend': 0.05,
            'rpm_avg': 2450.0, 'temp_avg': 68.0, 'vib_avg': 2.5
        }
# Быстрые пресеты загрузки сценария    
    st.subheader("1. Быстрая загрузка сценария (Симуляция)")
    col_b1, col_b2, col_b3 = st.columns([1, 1, 1.5])
#  пресет штатной работы    
    with col_b1:
        if st.button("🟢 Пресет: Штатная работа", use_container_width=True):
            st.session_state.sim_values = {
                'start_count': 0, 'rpm_std': 35.0, 'vib_std': 0.06,
                'temp_std': 1.4, 'power_avg': 0.9, 'press_trend': 0.02,
                'rpm_avg': 2460.0, 'temp_avg': 67.5, 'vib_avg': 2.48
            }
# пресет состояния износа             
    with col_b2:
        if st.button("🔴 Пресет: Предаварийный износ", use_container_width=True):
            st.session_state.sim_values = {
                'start_count': 4, 'rpm_std': 115.0, 'vib_std': 0.45,
                'temp_std': 4.8, 'power_avg': 3.6, 'press_trend': -1.8,
                'rpm_avg': 2250.0, 'temp_avg': 89.0, 'vib_avg': 4.1
            }
# Выбор среза из  данных  базы данных
    with col_b3:
        sample_idx = st.selectbox(
            "Или выберите реальный срез из тестовой выборки завода (Test_Prod):",
            options=range(len(df_demo)),
            format_func=lambda i: f"{df_demo.loc[i, 'machine_name']} | {df_demo.loc[i, 'snapshot_time']} (Риск: {df_demo.loc[i, 'failure_probability']*100:.1f}%)"
        )
        if st.button("📥 Загрузить показатели выбранного станка", use_container_width=True):
            row = df_demo.loc[sample_idx]
            st.session_state.sim_values = {
                'start_count': int(row['start_count']), 'rpm_std': float(row['rpm_std']),
                'vib_std': float(row['vib_std']), 'temp_std': float(row['temp_std']),
                'power_avg': float(row['power_avg']), 'press_trend': float(row['press_trend']),
                'rpm_avg': float(row['rpm_avg']), 'temp_avg': float(row['temp_avg']),
                'vib_avg': float(row['vib_avg'])
            }
# настройка пресета слайдерами
    st.divider()
    st.subheader("2. Параметры датчиков оборудования (за скользящее окно 6 часов)")
    
    c1, c2, c3 = st.columns(3)
    with c1:
        start_count = st.slider("Количество запусков (start_count)", 0, 7, int(st.session_state.sim_values['start_count']))
        rpm_std = st.slider("Волатильность оборотов (rpm_std)", 0.0, 150.0, float(st.session_state.sim_values['rpm_std']), step=1.0)
        vib_std = st.slider("Волатильность вибрации (vib_std)", 0.0, 1.5, float(st.session_state.sim_values['vib_std']), step=0.01)
    with c2:
        temp_std = st.slider("Волатильность температуры (temp_std)", 0.0, 10.0, float(st.session_state.sim_values['temp_std']), step=0.1)
        power_avg = st.slider("Средняя мощность (power_avg, кВт)", 0.1, 5.0, float(st.session_state.sim_values['power_avg']), step=0.1)
        press_trend = st.slider("Тренд давления (press_trend)", -5.0, 5.0, float(st.session_state.sim_values['press_trend']), step=0.1)
    with c3:
        st.markdown("**Базовые средние (для кластеризации режима):**")
        rpm_avg = st.number_input("Средние обороты (rpm_avg)", 1500.0, 3000.0, float(st.session_state.sim_values['rpm_avg']), step=10.0)
        temp_avg = st.number_input("Средняя температура (temp_avg, °C)", 50.0, 210.0, float(st.session_state.sim_values['temp_avg']), step=1.0)
        vib_avg = st.number_input("Средняя вибрация (vib_avg)", 1.0, 7.0, float(st.session_state.sim_values['vib_avg']), step=0.1)

    clust_input = pd.DataFrame([[power_avg, rpm_avg, temp_avg, vib_avg]], columns=config['cluster_cols'])
    clust_scaled = scaler_clust.transform(clust_input)
    regime_cluster = int(kmeans_fe.predict(clust_scaled)[0])
    
    model_input = pd.DataFrame(
        [[start_count, rpm_std, vib_std, temp_std, power_avg, press_trend, regime_cluster]],
        columns=config['features']
    )
    model_input_scaled = scaler_main.transform(model_input)
    
    failure_prob = float(rf_model.predict_proba(model_input_scaled)[0, 1])
    threshold = config['threshold']
    is_alert = failure_prob >= threshold
# Результаты работы ИИ модели.
    st.divider()
    st.subheader("3. Результат диагностики ИИ-платформы")
    
    res_c1, res_c2, res_c3 = st.columns([1, 1, 2])
    with res_c1:
        st.metric("Вероятность отказа (24ч)", f"{failure_prob * 100:.1f}%", f"Порог тревоги: {threshold * 100:.0f}%")
    with res_c2:
        regime_names = {
            0: "Кластер 0 (Штатный: легкий)",
            1: "Кластер 1 (Штатный: силовой)",
            2: "Кластер 2 (Переходный / Риск)",
            3: "Кластер 3 (Вибро-аномалия)"
        }
        st.metric("Технологический режим", f"Режим №{regime_cluster}", regime_names.get(regime_cluster, ""))
    with res_c3:
        if is_alert:
            st.error("🚨 СТАТУС: ВЫСОКИЙ РИСК ОТКАЗА (ТРЕВОГА)")
            reasons = []
            if start_count >= 2:
                reasons.append("частые циклы пуска-остановки (start_count)")
            if rpm_std > 75:
                reasons.append("нестабильность оборотов привода (rpm_std)")
            if vib_std > 0.2:
                reasons.append("повышенная волатильность вибрации (vib_std)")
            if temp_std > 3.0:
                reasons.append("температурные скачки (temp_std)")
            reason_text = ", ".join(reasons) if reasons else "совокупное отклонение параметров телеметрии"
            st.write(f"**Рекомендация ТОиР:** Назначить внеплановую диагностику узлов. Выявлены факторы риска: {reason_text}.")
        else:
            st.success("✅ СТАТУС: ШТАТНАЯ РАБОТА (НОРМА)")
            st.write("**Рекомендация ТОиР:** Оборудование работает в штатном режиме. Внеплановое вмешательство не требуется.")
