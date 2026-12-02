# Streamlit app: Medical appointments (module 1: no-show risk, module 2: demand forecast)
# Run the notebook first (it saves the models), then:  streamlit run app.py

import math
import time
from datetime import date

import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Clinic Appointments", layout="wide")

risk_info = joblib.load("models/no_show_model.joblib")
demand_info = joblib.load("models/demand_models.joblib")
last_date = pd.Timestamp(demand_info["last_date"])

st.title("Clinic Appointments")

tab1, tab2, tab3 = st.tabs(["No-show risk", "Demand forecast", "Insights"])

# ---------------------------------------------------------------- module 1: no-show risk
with tab1:
    st.subheader("How likely is it that the patient will not come?")
    choices = risk_info["choices"]
    with st.form("risk_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            age = st.number_input("Age", min_value=0, max_value=110, value=10)
            gender = st.selectbox("Gender", choices["gender"])
            disability = st.selectbox("Disability", choices["disability"])
            city = st.selectbox("City", choices["place"])
            companion = st.checkbox("Needs a companion")
        with c2:
            specialty = st.selectbox("Specialty", choices["specialty"])
            appointment_date = st.date_input("Appointment date", value=date(2021, 5, 20))
            hour = st.slider("Hour of the appointment", 7, 18, 9)
            sms = st.checkbox("SMS reminder sent")
            scholarship = st.checkbox("Has a scholarship")
        with c3:
            hypertension = st.checkbox("Hypertension")
            diabetes = st.checkbox("Diabetes")
            alcoholism = st.checkbox("Alcoholism")
            handicap = st.checkbox("Handicap")
            rain = st.selectbox("Rain", list(risk_info["rain_values"]), index=list(risk_info["rain_values"]).index("no_rain"))
            heat = st.selectbox("Temperature", list(risk_info["heat_values"]), index=list(risk_info["heat_values"]).index("mild"))
            storm = st.checkbox("Storm or rain the day before", value=True)
        submitted = st.form_submit_button("Calculate risk")

    if submitted:
        try:
            with st.spinner("Calculating..."):
                start = time.time()
                day = pd.Timestamp(appointment_date)
                score_row = {"age": age, "age_missing": 0, "appointment_time": hour, "under_12_years_old": int(age < 12),
                             "over_60_years_old": int(age >= 60), "patient_needs_companion": int(companion),
                             "average_temp_day": risk_info["heat_values"][heat]["average_temp_day"],
                             "max_temp_day": risk_info["heat_values"][heat]["max_temp_day"],
                             "average_rain_day": risk_info["rain_values"][rain]["average_rain_day"],
                             "max_rain_day": risk_info["rain_values"][rain]["max_rain_day"],
                             "rainy_day_before": int(storm), "storm_day_before": int(storm),
                             "Hipertension": int(hypertension), "Diabetes": int(diabetes), "Alcoholism": int(alcoholism),
                             "Handcap": int(handicap), "Scholarship": int(scholarship), "SMS_received": int(sms),
                             "month": day.month, "day_of_week": day.dayofweek, "is_weekend": int(day.dayofweek >= 5),
                             "gender": gender, "specialty": specialty, "disability": disability, "place": city,
                             "rain_intensity": rain, "heat_intensity": heat}
                score_row["health_score"] = score_row["Hipertension"] + score_row["Diabetes"] + score_row["Alcoholism"] + score_row["Handcap"]
                score_row["weekend_x_hour"] = score_row["is_weekend"] * hour                                # interaction features
                score_row["age_x_health_score"] = age * score_row["health_score"]
                score_row["child_x_companion"] = score_row["under_12_years_old"] * score_row["patient_needs_companion"]

                data = pd.get_dummies(pd.DataFrame([score_row]), columns=risk_info["text_columns"])
                data = data.reindex(columns=risk_info["columns"], fill_value=0).astype(float)     # same columns as in the training
                score = float(risk_info["model"].predict_proba(data)[0, 1])
                seconds = time.time() - start

            level = "High" if score >= 0.6 else ("Medium" if score >= 0.4 else "Low")
            st.metric("Risk score (probability of a no-show)", str(round(score * 100)) + " %")
            st.progress(score)
            if level == "High":
                st.error("High risk: call the patient and send a reminder.")
            elif level == "Medium":
                st.warning("Medium risk: send a reminder.")
            else:
                st.success("Low risk: a normal reminder is enough.")
            st.caption("Prediction time: " + str(round(seconds * 1000)) + " ms")

            # chart: the risk score of this patient next to the real no-show rate of the risk groups
            groups = pd.read_csv("reports/risk_groups.csv", index_col=0)["no_show_rate"]
            chart = pd.DataFrame({"No-show %": [round(score * 100), groups["Low"], groups["Medium"], groups["High"]]},
                                 index=["1 This patient (risk score)", "2 Low risk group", "3 Medium risk group", "4 High risk group"])   # numbers keep the order
            st.bar_chart(chart)
            st.caption("The bars of the groups are the real no-show rates in the past data.")
        except Exception as error:
            st.error("The risk could not be calculated. Please check the inputs. (" + str(error) + ")")

# ---------------------------------------------------------------- module 2: demand forecast
with tab2:
    st.subheader("How many appointments will there be?")
    c1, c2, c3, c4 = st.columns(4)
    scope = c1.selectbox("Specialty", ["All specialties"] + list(demand_info["specialty_models"]))
    start_after = c2.date_input("Forecast the days after", value=date(2021, 3, 1), min_value=date(2020, 2, 1), max_value=last_date.date())
    days = c3.slider("Number of days", 1, 30, 14)
    capacity = c4.number_input("Appointments per specialist per day", min_value=1, max_value=50, value=10)

    if scope == "All specialties":
        model, history = demand_info["overall_model"], demand_info["history"]["all"]
    else:
        model, history = demand_info["specialty_models"][scope], demand_info["history"][scope]
    st.write("Appointments per day before the chosen date (last 120 days)")
    st.line_chart(history[:pd.Timestamp(start_after)].tail(120))

    if st.button("Forecast"):
        try:
            with st.spinner("Forecasting..."):
                values = list(history[:pd.Timestamp(start_after)].values)       # the appointments until the chosen date
                day, rows = pd.Timestamp(start_after), []
                for _ in range(days):
                    day = day + pd.Timedelta(days=1)
                    if day in demand_info["weather_history"].index:
                        weather = demand_info["weather_history"].loc[day].to_dict()                    # real weather of that day
                    else:
                        weather = demand_info["weather_by_month"].loc[day.month].to_dict()              # typical weather of the month
                    features = {"day_of_week": day.dayofweek, "month": day.month, "day_of_month": day.day,
                                "is_weekend": int(day.dayofweek >= 5), "lag_1": values[-1], "lag_7": values[-7],
                                "rolling_7": float(np.mean(values[-7:])), **weather}
                    prediction = max(float(model.predict(pd.DataFrame([features])[demand_info["features"]])[0]), 0)
                    values.append(prediction)         # the prediction is "yesterday" for the next day
                    rows.append({"Date": day, "Forecast": round(prediction)})
            result = pd.DataFrame(rows).set_index("Date")
            result["Actual"] = history.reindex(result.index)
            result["Specialists needed"] = [math.ceil(v / capacity) for v in result["Forecast"]]

            st.metric("Total forecast for the period", int(result["Forecast"].sum()))
            st.line_chart(result[["Forecast", "Actual"]])
            st.dataframe(result)
            st.caption("The data has almost no appointments after 2 April 2021, so forecasts that start near the end of the data are very low.")
        except Exception as error:
            st.error("The forecast could not be made. Please change the inputs. (" + str(error) + ")")

# ---------------------------------------------------------------- insights
with tab3:
    st.subheader("Main findings")
    st.write("* The place is the most important factor for no-shows (fake looking place names have about 50% no-shows, real cities about 9%).")
    st.write("* Missing specialty, physiotherapy and psychotherapy have more no-shows. SMS reminders do not change the no-show rate.")
    st.write("* The patients with a High risk score (0.6 or more) are 41% of the appointments but have 71% of the no-shows.")
    st.write("* Thursday is the busiest day and Sunday the quietest. Psychotherapy, speech therapy and physiotherapy are the biggest specialties.")

    st.subheader("No-show: what matters?")
    c1, c2 = st.columns(2)
    c1.image("charts/feature_importance.png", caption="Top factors for no-show")
    c2.image("charts/confusion_matrix.png", caption="Confusion matrix of the best model")
    st.image("charts/eda_no_show_groups.png", caption="No-show rate by group")

    st.subheader("Demand: patterns and forecast")
    st.image("charts/eda_daily_demand.png", caption="Appointments per day, by weekday and by month")
    st.image("charts/eda_specialty_city.png", caption="Appointments by specialty and by city")
    c3, c4 = st.columns(2)
    c3.image("charts/forecast_vs_actual.png", caption="Forecast and real values in the test period")
    c4.image("charts/forecast_feature_importance.png", caption="Features used by the forecast model")

    st.subheader("Model results")
    st.write("No-show models")
    st.dataframe(pd.read_csv("reports/classification_results.csv", index_col=0), width="stretch")
    st.write("Forecast models")
    st.dataframe(pd.read_csv("reports/forecast_results.csv", index_col=0), width="stretch")
