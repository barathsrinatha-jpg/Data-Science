# Medical Appointment No-Show Prediction and Demand Forecasting

A rehabilitation clinic in southern Brazil (CER) has about 31.8% no-shows and a very different number of appointments every day.
In this project I built two models and one Streamlit app:

1. **No-show prediction (classification):** gives every appointment a risk score.
2. **Demand forecasting (regression):** predicts the number of appointments per day, for all specialties and for every specialty.
3. **Streamlit app:** module 1 is the no-show risk form, module 2 is the demand forecast.

## Files

| File | What it is |
|---|---|
| `Medical_Appointments_Project_Fixed.ipynb` | Final notebook: preprocessing, EDA, feature engineering, models, evaluation, business impact |
| `Medical_Appointments_Project.ipynb` | My first version of the notebook |
| `app.py` | Streamlit app |
| `Medical_appointment_data.csv` | The data (109,593 rows, 26 columns) |
| `models/` | Saved models (`no_show_model.joblib`, `demand_models.joblib`) |
| `reports/`, `charts/` | Result tables and charts of the notebook |
| `requirements.txt` | Python packages |

## Setup and how to run

```bash
pip install -r requirements.txt
jupyter notebook Medical_Appointments_Project_Fixed.ipynb     # Kernel > Restart and Run All (1 to 2 minutes)
streamlit run app.py
```
The saved models are already in the repository, so the app also runs without running the notebook.

## Preprocessing (what I did to the data)

* `no_show`: yes / no changed to 1 / 0.
* `specialty`, `disability`, `place`: missing values became a group `unknown`. The Portuguese specialty names were translated.
* `place`: only 13 cities are real (written in capital letters); the other 26,000 names look fake, so they became `other place`.
* `age` (21% missing): filled with the median, and a column `age_missing` was added. Weather (2% missing): filled with the median.

## Feature engineering

Month, day of the week and weekend from the date; `health_score` (number of conditions); 3 interaction features (`weekend_x_hour`, `age_x_health_score`, `child_x_companion`); text columns changed to 0/1 columns with `pd.get_dummies`.
For the forecast: the appointments yesterday, 7 days ago and the average of the last 7 days, plus the weather of the day.

## Models

* **No-show (classification):** 80/20 stratified split, class weights for the imbalance, 3 algorithms (Logistic Regression, Random Forest, XGBoost). XGBoost has the best F1 and ROC-AUC.
* **Demand (regression):** chronological split (first 80% of the days for training, last 20% for testing), 3 algorithms (Linear Regression, Random Forest, XGBoost). Random Forest has the lowest errors. The same steps are repeated for every specialty.

## Results against the project targets

| Model | Metric | Target | Result |
|---|---|---|---|
| No-show (XGBoost) | ROC-AUC | > 0.75 | **0.788 (reached)** |
| No-show (XGBoost) | F1 (no-show class) | > 0.70 | 0.639 (not reached); average F1 of both classes 0.71 |
| No-show (XGBoost) | Precision / Recall | - | 0.52 / 0.82 |
| Forecast (Random Forest) | R2 | > 0.65 | 0.617 (not reached) |
| Forecast (Random Forest) | MAPE | < 20% | 638% (not reached) |
| Forecast (Random Forest) | MAE / RMSE | - | 100 / 176 appointments per day |

The MAPE is very high because many days have only a few appointments, and the data has periods with almost no appointments (since 3 April 2021 only about 4 per day). All 3 no-show models stop around F1 0.64.

## Business impact

* **No-show reduction:** the High risk group (score 0.6 or more) is 41% of the appointments but has 71% of the no-shows. If reminders work for 10% / 20% / 30% of those no-shows, the no-shows go down by 7% / 14% / 21% (the success rates are assumptions).
* **Staffing:** the forecast has 57% less error than planning with the average day (about 10 specialists per day instead of 23, assuming 10 appointments per specialist).
* **Deployment:** the models are small and a prediction takes milliseconds, so the app can run on a normal computer. The models must be retrained with new data, and a weather forecast is needed for real future days.

## Streamlit app

![App](charts/streamlit_app.jpg)

* **No-show risk:** a form with validation, the risk score, the risk level and the prediction time (a spinner is shown while it calculates).
* **Demand forecast:** choose the specialty, the start date and the number of days; shows a chart, a table and the number of specialists.
* **Insights:** model results, main findings and the charts.

## Data dictionary (short)

| Column | Meaning |
|---|---|
| `no_show` | yes / no (target) |
| `gender`, `age`, `under_12_years_old`, `over_60_years_old`, `disability`, `patient_needs_companion` | patient |
| `specialty`, `appointment_time` (hour), `appointment_shift`, `appointment_date_continuous` | appointment |
| `place` | city of the patient |
| `Hipertension`, `Diabetes`, `Alcoholism`, `Handcap` | health conditions (0/1) |
| `Scholarship`, `SMS_received` | social benefit, SMS reminder (0/1) |
| `average_temp_day`, `max_temp_day`, `average_rain_day`, `max_rain_day`, `rain_intensity`, `heat_intensity`, `rainy_day_before`, `storm_day_before` | weather |

## Limits
* The data has periods with almost no appointments, probably not recorded.
* The weather values are the same for the whole day, so they may also work as a "date label" for the model.
* The reminder success rates and the 10 appointments per specialist are my assumptions.
