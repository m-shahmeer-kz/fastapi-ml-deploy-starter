# Blind-test selection log (selector run, 2026-12-06)

The tool under test (/home/claude/proj/mldeploy) was not opened.
Excluded by instruction: isathyam31/income_prediction_using_machine_learning, mpolinowski/sklearn-model-deployment, vwalkrobots/machine-learning-deployment, madhurimarawat/machine-learning-projects-in-python.

## Method
- Candidates came from WebSearch (site github.com), with queries like: "house price prediction flask model.pkl xgboost csv", "streamlit app pipeline.pkl ColumnTransformer OneHotEncoder dataset csv", "lightgbm model.pkl flask app.py csv churn", "flask app model.pkl scaler.pkl StandardScaler diabetes csv", "pipeline.joblib sklearn ColumnTransformer csv", "car price prediction LinearRegression pipeline make_column_transformer pickle quikr", "laptop price predictor pipe.pkl df.pkl", "LGBMRegressor model.pkl github csv", "krishnaik06 Deployment-flask model.pkl hiring.csv", "car dekho random forest model.pkl", "titanic flask pipeline joblib", "xgboost XGBClassifier model.pkl heart disease csv flask", "LGBMClassifier joblib streamlit", "insurance pipeline joblib", "lgbm_model.pkl".
- Each candidate: `git clone --depth 1`, then inspected without running any repo code.
- Pickle safety: ran the mandated `pickletools.genops` command (output in /tmp/blind/scans/*.opcodes.txt), plus /tmp/blind/tools/scan.py. scan.py tracks STACK_GLOBAL through the memo, skips joblib raw array bytes, and greps raw bytes for os/subprocess/socket/etc (results in /tmp/blind/scans/*.scan.txt). For joblib files, two globals show as `UNRESOLVED:None.dtype` because the scan resyncs past raw array bytes. Those are scan artefacts, not real imports. All loading went through /tmp/blind/tools/safe_load.py, a restricted Unpickler/NumpyUnpickler whose find_class raises before any import outside numpy/scipy/pandas/sklearn/joblib/xgboost/lightgbm/catboost/imblearn/builtins(minus eval/exec/getattr/...)/copyreg/collections/_codecs. Every kept model loaded under that whitelist.
- Loading happened only in throwaway uv venvs under /tmp/blind/envs/rN, which were deleted afterwards. Ground-truth scripts: /tmp/blind/gt/rN.py.
- Sealed rows: `.sample(20, random_state=2026)` on the frame the repo's own code uses (after its row filtering), then mapped back by index to the raw data-file rows with the target removed.

## Kept (10)
| id | repo | why kept |
|---|---|---|
| r1 | Rugvedrc/Smart-House-Price-Predictor | XGBRegressor (xgboost 3.0.2) + separate scaler.pkl (sklearn 1.7.0); notebook adds feature engineering (house_age, was_renovated, total_area), drops columns and applies IQR outlier filter. Data: House Price India.csv. needs_preprocessing, regression. |
| r2 | Pragadeesh-bug/house_price_prediction | XGBRegressor (xgboost 3.4.1 per version in the model) on 6 raw numeric columns; 26-row CSV. raw, regression. No sklearn version in pickle and requirements unpinned. xgboost 3.4.1 needs Python >= 3.12. |
| r3 | koustubhkotgire/Used_Car_Price_Predictor | Pipeline(ColumnTransformer OHE + LinearRegression), sklearn 1.8.0 (requirements.txt says 1.6.1, a mismatch). Cleaned_Car_data.csv (has an unnamed index column; model.py's data/ path is wrong). raw, regression. |
| r4 | Nathan-Warutere/customer_churn_prediction_ml | Pipeline(Scaler+OHE, RandomForestClassifier), sklearn 1.9.1, data/customer_churn.csv; drops customer_id only. raw, classification. |
| r5 | khushboo2609/Medical_insurance_prediction | Pipeline(OHE passthrough + RandomForestRegressor), sklearn 1.3.2, insurance.csv. raw, regression. Model file is 19.5 MB. |
| r6 | fshnkarimi/Financial-Risk-Assessment-using-LightGBM | LGBMClassifier (lightgbm 4.1.0, sklearn 1.3.0) in models/risk_assessment_model_xgb.joblib (misleading name; the repo also has a LogisticRegression model). Raw Income/Expenses columns, 3 string classes. raw, classification. |
| r7 | nayan2112/Car-Price-Prediction | RandomizedSearchCV(RandomForestRegressor), sklearn 0.23.2; notebook does drop_duplicates, year->age, get_dummies(drop_first), outlier drops; app.py builds the 8-feature vector by hand. needs_preprocessing, regression. |
| r8 | amirziai/sklearnflask | RandomForestClassifier, sklearn 0.20.3 (sklearn.externals.joblib); fillna(0) + get_dummies(dummy_na=True) + reindex to model_columns.pkl. needs_preprocessing, classification. |
| r9 | AyushAI/MLOps-Driven-Titanic-Survival-Prediction-Pipeline | Pipeline of positional ColumnTransformers + SelectKBest + DecisionTree, sklearn 1.2.1, train.csv. I first expected needs_preprocessing because the notebook drops Name/Ticket/Cabin. A check showed the fitted pipeline selects by feature_names_in_, and raw rows give identical predictions, so it is classified **raw**. |
| r10 | SaritaPhD/Diabetes-Prediction-Deployment-With-Flask | LogisticRegression + separate standardScalar.pkl, sklearn 1.2.2, Dataset/diabetes.csv. needs_preprocessing, classification. Ground truth follows application.py (scaler then predict). The notebook's zero-to-mean replacement is not in the serving path. |

## Rejected
| repo | reason |
|---|---|
| Parag000/Customer-Churn-Prediction | preprocessing_pipeline.pkl contains cloudpickle globals (custom classes/functions); not in the allowed import list. Safety reject. |
| VasishtaSerla/chubb-churn | LGBM model present, but its training data (archive/*.csv) is not in the repo. |
| poshak2004/end-to-end-ml-pipeline | No saved model file committed. |
| Navaz-Ahmad/Indian_House_price_prediction | Clone failed (repo private/removed). |
| Amaanali010/heart-disease-LightGBM | Clone failed (repo private/removed). |
| SMPY2002/Heart-Attack-Prediction-Model | XGBClassifier trained on StandardScaler output, but the scaler was never saved and app.py feeds unscaled values. Training/serving skew makes ground truth ambiguous. |
| krishnaik06/Deployment-flask | Clean old model (sklearn 0.20.2), but hiring.csv has only 8 rows, so 20 sealed rows cannot be drawn. |
| MaajidKhan/DeployMLModel-Flask | Same hiring.csv (fewer than 20 rows). |
| siddhardhan23/deploy-ml-model-as-flask-api | Valid (LogReg+scaler, 1.6.0), but the same diabetes dataset/pattern as r10. Kept r10 for the older sklearn version. |
| Donna152/car-price-prediction | Data only as a pickled DataFrame (car.pkl); no CSV/XLSX in repo. |
| harmandeepsingh2025/car_price_predictor | Valid Quikr pipeline (1.9.1) but duplicates r3's dataset/model. |
| nitesh31mishra/car_price_prediction | Valid (0.23.1 RF, CarDekho) but duplicates r7. |
| VarunV991/Car-Value-Prediction | Valid (0.22 RF) but duplicates r7's dataset/pattern. |
| KSBANA/Laptop-price-predictor | Training data stored as df.pkl (pickled DataFrame), not CSV/XLSX. |
| JensBender/loan-default-prediction | Model not committed (hosted elsewhere). |
| weztcy/Predicting-Wine-Quality-from-Physicochemical-Properties | Model file 72.9 MB (> 50 MB). |
| dhanushs-byte/Preprocessing-Features-and-Pipeline | Valid but the training data is synthesized/mutated with an RNG and injected NaNs before fit. Used as a backup only. |
| akshatkh18/Dynamic_pricing | The .pkl is a dict bundle {model, features}, not an object with predict(). Its scaling comes from a separate recovered JSON. |
| Misiker101/freight-rate-lightgbm-comparison | No saved model file committed. |
| ranjanvivesh/Streamlit-Spaceshit_Titanic, TuhinRoy07/medical-insurance-cost-prediction_machinelearning, kartiktank1011/Predict_insurance_charges, AnonymousMaaz/Hotel-Reservation-Cancellation-Prediction | Cloned/scanned as spares. Not needed once 10 meeting the diversity rules were found (TuhinRoy07 and kartiktank1011 were insurance duplicates of r5; AnonymousMaaz had no model committed). |

## Environment notes / problems
- r8: sklearn 0.20.3 has no wheels for Python >= 3.8 and uv cannot download Python 3.7. I built 0.20.3 from source on Python 3.8 (numpy 1.17.5, cython 0.29, setuptools<60). Its bundled sklearn.externals.joblib (cloudpickle) crashes on 3.8, so standalone joblib 0.14.1 was aliased as sklearn.externals.joblib. The /predict route of that repo skips fillna, so it errors on rows with NaN Age (5 of 20 sealed rows). Ground truth uses the /train-time transform.
- r2: xgboost 3.4.1 needs Python >= 3.12.
- Diversity check: XGB/LGBM = r1, r2, r6. Raw Pipelines/ColumnTransformers = r3, r4, r5, r9. Preprocessing outside the model = r1, r7, r8, r10. Regressions = r1, r2, r3, r5, r7. sklearn versions span 0.20.3, 0.23.2, 1.2.1, 1.2.2, 1.3.0, 1.3.2, 1.7.0, 1.8.0, 1.9.1. All owners are distinct.
