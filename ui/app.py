import streamlit as st
import pandas as pd
import joblib
import json
import os
import plotly.graph_objects as go
import base64

# --- CUSTOM PALETTE ---
CUSTOM_PALETTE = {
    'primary': '#102a6b',
    'secondary': '#cca273',  # Amber Sand / High Risk Color
    'accent1': '#015185',
    'accent2': '#5990c0',  # Light Blue / Low Risk Color
    'accent3': '#fcedd3',  # Lighter Beige / Moderate Risk Color
    'colors': ['#102a6b', '#cca273', '#015185', '#5990c0', '#fcedd3']
}


# --- HELPER FUNCTION FOR LOGO ---
def get_base64_image(image_path):
    """Convert image to base64 for embedding in HTML"""
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except Exception as e:
        print(f"Error loading image from {image_path}: {e}")
        return None


# --- STREAMLIT CONFIG AND STYLING ---
st.set_page_config(
    page_title="CardioSense - Heart Disease Prediction",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom CSS for UI styling
st.markdown(
    f"""
    <style>

    /* Hide Streamlit branding */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{visibility: hidden;}}

    .block-container {{
        padding-top: 0rem !important;
    }}

    /* General Background */
    .stApp {{
        background: linear-gradient(135deg, {CUSTOM_PALETTE['accent3']} 0%, #e8f1f8 50%, {CUSTOM_PALETTE['accent2']} 100%);
        color: {CUSTOM_PALETTE['primary']};
    }}

    /* Title and Header Color */
    h1, h2, h3 {{
        color: {CUSTOM_PALETTE['primary']} !important;
        font-weight: 600;
    }}

    .header-banner h1 {{
        color: white !important;
    }}

    /* Primary Button Styling */
    .stButton>button {{
        background-color: {CUSTOM_PALETTE['primary']};
        color: white;
        border: none;
        padding: 12px 32px;
        text-align: center;
        text-decoration: none;
        display: inline-block;
        font-size: 16px;
        font-weight: 600;
        margin: 4px 2px;
        cursor: pointer;
        border-radius: 8px;
        transition: all 0.3s ease;
        width: 100%;
    }}

    .stButton>button:hover {{
        background-color: {CUSTOM_PALETTE['accent1']};
        color: white;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        transform: translateY(-2px);
    }}

    /* Input Labels - MUCH BIGGER AND BOLDER */
    .stTextInput label, .stSelectbox label, .stNumberInput label {{
        font-weight: 800 !important;
        color: {CUSTOM_PALETTE['primary']} !important;
        font-size: 18px !important;
        margin-bottom: 10px !important;
        letter-spacing: 0.3px !important;
    }}

    /* Input fields */
    .stNumberInput input {{
        background-color: white !important;
        border: 2px solid #8a9099 !important;
        border-radius: 8px !important;
        color: {CUSTOM_PALETTE['primary']} !important;
        padding: 14px 16px !important;
        font-size: 18px !important;
        font-weight: 700 !important;
        height: 52px !important;
    }}

    /* Placeholder text */
    .stNumberInput input::placeholder {{
        color: {CUSTOM_PALETTE['accent2']} !important;
        opacity: 1 !important;
        font-weight: 600 !important;
        font-size: 17px !important;
    }}

    /* Override number input container - MAKE BUTTONS WHITE */
    .stNumberInput > div > div {{
        background-color: white !important;
    }}

    .stNumberInput > div > div > div {{
        background-color: white !important;
    }}

    /* FIXED: Make +/- buttons WHITE with visible symbols */
    .stNumberInput button {{
        background-color: white !important;
        color: {CUSTOM_PALETTE['primary']} !important;
        border: 1px solid #8a9099 !important;
        border-radius: 6px !important;
    }}

    .stNumberInput button:hover {{
        background-color: #f0f0f0 !important;
        color: {CUSTOM_PALETTE['primary']} !important;
    }}

    /* Make the +/- symbols more visible */
    .stNumberInput button svg {{
        color: {CUSTOM_PALETTE['primary']} !important;
        fill: {CUSTOM_PALETTE['primary']} !important;
    }}

    /* Focus state for inputs */
    .stNumberInput input:focus {{
        border-color: {CUSTOM_PALETTE['primary']} !important;
        box-shadow: 0 0 0 3px rgba(16, 42, 107, 0.15) !important;
    }}

    /* SELECT BOX - Simplified and Working */
    div[data-testid="stSelectbox"] {{
        background-color: transparent !important;
    }}

    div[data-testid="stSelectbox"] > div {{
        background-color: white !important;
    }}

    /* Streamlit's select wrapper */
    div[data-testid="stSelectbox"] [data-baseweb="select"] {{
        background-color: white !important;
    }}

    /* Main select display box */
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div {{
        background-color: white !important;
        border: 2px solid #8a9099 !important;
        border-radius: 8px !important;
        padding: 14px 16px !important;
        min-height: 52px !important;
        display: flex !important;
        align-items: center !important;
    }}

    /* Selected value text - DARK BLUE */
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div > div {{
        color: {CUSTOM_PALETTE['primary']} !important;
        font-weight: 700 !important;
        font-size: 17px !important;
        line-height: 1.4 !important;
        display: flex !important;
        align-items: center !important;
    }}

    /* Placeholder when nothing selected - LIGHT BLUE */
    div[data-testid="stSelectbox"] [data-baseweb="select"] input {{
        color: {CUSTOM_PALETTE['accent2']} !important;
        font-weight: 600 !important;
        font-size: 17px !important;
        line-height: 1.4 !important;
    }}

    /* "Select..." placeholder text - LIGHT BLUE like number inputs */
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div > div:first-child {{
        color: {CUSTOM_PALETTE['accent2']} !important;
        font-weight: 600 !important;
    }}

    /* Only make it dark blue when actual value is selected (not "Select...") */
    div[data-testid="stSelectbox"] [data-baseweb="select"]:not([aria-expanded="true"]) > div > div:not(:empty):not([class*="placeholder"]) {{
        color: {CUSTOM_PALETTE['primary']} !important;
        font-weight: 700 !important;
    }}

    /* Dropdown arrow icon */
    div[data-testid="stSelectbox"] [data-baseweb="select"] svg {{
        color: {CUSTOM_PALETTE['primary']} !important;
    }}

    /* Focus state */
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within {{
        border-color: {CUSTOM_PALETTE['primary']} !important;
        box-shadow: 0 0 0 3px rgba(16, 42, 107, 0.15) !important;
    }}

    /* Dropdown menu */
    [data-baseweb="popover"] {{
        background-color: white !important;
        border: 1px solid #8a9099 !important;
        border-radius: 8px !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
        z-index: 9999 !important;
    }}

    [data-baseweb="menu"] {{
        background-color: white !important;
    }}

    /* Dropdown options */
    [role="option"] {{
        background-color: white !important;
        color: {CUSTOM_PALETTE['primary']} !important;
        padding: 14px 16px !important;
        font-size: 16px !important;
        font-weight: 600 !important;
        cursor: pointer !important;
    }}

    /* First option (Select...) - LIGHT BLUE */
    [role="option"]:first-child {{
        color: {CUSTOM_PALETTE['accent2']} !important;
    }}

    /* Hovered option */
    [role="option"]:hover {{
        background-color: #e8f4f8 !important;
        color: {CUSTOM_PALETTE['primary']} !important;
    }}

    /* Selected option in dropdown */
    [role="option"][aria-selected="true"] {{
        background-color: #e8f4f8 !important;
        color: {CUSTOM_PALETTE['primary']} !important;
        font-weight: 700 !important;
    }}

    /* Form title */
    .form-title {{
        text-align: center;
        color: {CUSTOM_PALETTE['primary']};
        font-size: 32px;
        font-weight: 700;
        margin-bottom: 40px;
        margin-top: 30px;
    }}

    /* Stat boxes */
    .stat-box {{
        text-align: center;
        padding: 20px;
        border-radius: 8px;
        background: white;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin: 10px 0;
    }}

    .stat-box h4 {{
        font-size: 32px;
        font-weight: 700;
        margin: 0;
        padding: 0;
    }}

    .stat-box p {{
        font-size: 14px;
        color: #666;
        margin: 5px 0 0 0;
    }}

    /* Chart titles */
    .chart-title {{
        color: {CUSTOM_PALETTE['primary']};
        font-size: 20px;
        font-weight: 600;
        margin-bottom: 10px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- LOAD MODEL AND METADATA ---
if os.path.exists("CardioSense/Notebooks/models/"):
    MODEL_DIR = "CardioSense/Notebooks/models/"
    DATA_DIR = "CardioSense/Notebooks/data/"
elif os.path.exists("Notebooks/models/"):
    MODEL_DIR = "Notebooks/models/"
    DATA_DIR = "Notebooks/data/"
else:
    MODEL_DIR = "models/"
    DATA_DIR = "data/"

model_path = os.path.join(MODEL_DIR, "final_model.pkl")
feature_names_path = os.path.join(MODEL_DIR, "feature_names.pkl")
metadata_path = os.path.join(MODEL_DIR, "model_info.json")
x_scaled_path = os.path.join(DATA_DIR, "X_scaled.csv")
y_path = os.path.join(DATA_DIR, "y.csv")


@st.cache_resource
def load_assets():
    try:
        if not os.path.exists(MODEL_DIR):
            return None, None, None, None
        if not os.path.exists(model_path):
            return None, None, None, None
        model = joblib.load(model_path)

        if not os.path.exists(feature_names_path):
            feature_names = None
        else:
            feature_names = joblib.load(feature_names_path)

        if feature_names is None and os.path.exists(x_scaled_path):
            X_scaled = pd.read_csv(x_scaled_path)
            feature_names = X_scaled.columns.tolist()

        if not os.path.exists(metadata_path):
            metadata = {'accuracy': 0.85}
        else:
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)

        if os.path.exists(x_scaled_path):
            X_scaled = pd.read_csv(x_scaled_path)
            scaler_params = {
                'mean': X_scaled.mean().to_dict(),
                'std': X_scaled.std().to_dict()
            }
        else:
            scaler_params = None

        return model, feature_names, metadata, scaler_params
    except Exception as e:
        return None, None, None, None


model, feature_names, metadata, scaler_params = load_assets()


# --- HELPER FUNCTIONS ---
def scale_input(input_df, scaler_params):
    if scaler_params is None:
        return input_df
    scaled_df = input_df.copy()
    for col in scaled_df.columns:
        if col in scaler_params['mean'] and col in scaler_params['std']:
            mean = scaler_params['mean'][col]
            std = scaler_params['std'][col]
            if std > 0:
                scaled_df[col] = (scaled_df[col] - mean) / std
    return scaled_df


def get_risk_category(probability):
    if probability >= 0.60:
        color = CUSTOM_PALETTE['secondary']
        level = "High Risk"
        message = "Immediate consultation with your healthcare professional is strongly recommended."
    elif probability >= 0.30:
        color = CUSTOM_PALETTE['accent3']
        level = "Moderate Risk"
        message = "Consider lifestyle modifications and regular check-ups with your healthcare provider."
    else:
        color = CUSTOM_PALETTE['accent2']
        level = "Low Risk"
        message = "Maintain a healthy lifestyle and continue routine preventive care."
    advice = "Please go to your nearest healthcare professional for more advice on health improvement or lifestyle changes."
    return level, f"{probability:.0%}", color, f"{message} {advice}"


# --- APP LAYOUT ---
# Top Banner
logo_paths = [
    "ui/CardioSense Logo.png",
    "CardioSense Logo.png",
    "ui/logo.png",
    "CardioSense/ui/CardioSense Logo.png"
]

logo_loaded = False
logo_base64 = None

for logo_path in logo_paths:
    if os.path.exists(logo_path):
        logo_base64 = get_base64_image(logo_path)
        if logo_base64:
            logo_loaded = True
            break

if logo_loaded and logo_base64:
    st.markdown(
        f"""
        <div class="header-banner" style='display: flex; align-items: center; padding: 10px 10px; background-color: #161d44; color: white; margin: 0; width: 100vw; position: relative; left: 50%; right: 50%; margin-left: -50vw; margin-right: -50vw; margin-top: -50; box-sizing: border-box;'>
            <img src='data:image/png;base64,{logo_base64}' style='height: 180px; margin-right: 35px;'/>
            <div style='text-align: left;'>
                <h1 style='color: white !important; margin: 0; padding: 0; font-size: 64px; font-weight: 700; line-height: 1;'>CardioSense</h1>
                <p style='margin: 8px 0 0 0; padding: 0; font-size: 35px; color: {CUSTOM_PALETTE['accent2']}; line-height: 1.2;'>
                    When your heart <span style='color: {CUSTOM_PALETTE['secondary']};'>speaks</span>, 
                    we <span style='color: {CUSTOM_PALETTE['secondary']};'>listen</span>.
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("<br>", unsafe_allow_html=True)

# Heart Disease Risk Assessment Section
st.markdown("<h2 class='form-title'>Heart Disease Risk Assessment</h2>", unsafe_allow_html=True)

# Center the form inputs
_, form_col, _ = st.columns([1, 3, 1])

with form_col:
    # Define dropdowns with empty defaults
    SEX_OPTIONS = ['Select...', 'Male', 'Female']
    CHEST_PAIN_OPTIONS = ['Select...', 'Typical Angina', 'Atypical Angina', 'Non-Anginal Pain', 'Asymptomatic']
    REST_ECG_OPTIONS = ['Select...', 'Normal', 'ST-T wave abnormality', 'Left ventricular hypertrophy']
    EXERCISE_ANGINA_OPTIONS = ['Select...', 'No', 'Yes']
    ST_SLOPE_OPTIONS = ['Select...', 'Upsloping', 'Flat', 'Downsloping']
    FBS_OPTIONS = ['Select...', 'No', 'Yes']

    if 'show_modal' not in st.session_state:
        st.session_state.show_modal = False
    if 'prediction_result' not in st.session_state:
        st.session_state.prediction_result = None
    if 'patient_history' not in st.session_state:
        st.session_state.patient_history = []

    user_data_input = {}
    input_validation_passed = True


    def validate_number(key, value, min_val, max_val, error_message):
        global input_validation_passed
        if value is None or not (min_val <= value <= max_val):
            if value is not None:
                st.error(error_message)
            input_validation_passed = False
        user_data_input[key] = value


    # Row-by-row layout
    col1, col2 = st.columns(2)

    with col1:
        age_val = st.number_input("Age", min_value=18, max_value=120, value=None, step=1, key="age_input",
                                  placeholder="Enter age")
        user_data_input['age'] = age_val
    with col2:
        sex_val = st.selectbox("Sex", options=SEX_OPTIONS, key="sex_input")
        user_data_input['sex'] = None if sex_val == 'Select...' else (1 if sex_val == 'Male' else 0)

    col1, col2 = st.columns(2)
    with col1:
        cp_val = st.selectbox("Chest Pain Type", options=CHEST_PAIN_OPTIONS, key="cp_input")
        cp_map = {'Typical Angina': 1, 'Atypical Angina': 2, 'Non-Anginal Pain': 3, 'Asymptomatic': 4}
        user_data_input['cp'] = None if cp_val == 'Select...' else cp_map[cp_val]
    with col2:
        trestbps_input = st.number_input("Resting Blood Pressure (mmHg)", min_value=80, max_value=200, value=None,
                                         step=1, key="bp_input", placeholder="Enter blood pressure")
        validate_number('trestbps', trestbps_input, 80, 200, "Blood Pressure must be between 80 and 200 mmHg.")

    col1, col2 = st.columns(2)
    with col1:
        chol_input = st.number_input("Cholesterol (mg/dl)", min_value=50, max_value=600, value=None, step=1,
                                     key="chol_input", placeholder="Enter cholesterol")
        validate_number('chol', chol_input, 50, 600, "Cholesterol must be between 50 and 600 mg/dl.")
    with col2:
        fbs_val = st.selectbox("Fasting Blood Sugar > 120 mg/dl", options=FBS_OPTIONS, key="fbs_input")
        user_data_input['fbs'] = None if fbs_val == 'Select...' else (0 if fbs_val == 'No' else 1)

    col1, col2 = st.columns(2)
    with col1:
        restecg_val = st.selectbox("Resting ECG", options=REST_ECG_OPTIONS, key="restecg_input")
        ecg_map = {'Normal': 0, 'ST-T wave abnormality': 1, 'Left ventricular hypertrophy': 2}
        user_data_input['restecg'] = None if restecg_val == 'Select...' else ecg_map[restecg_val]
    with col2:
        thalach_input = st.number_input("Maximum Heart Rate", min_value=70, max_value=220, value=None, step=1,
                                        key="hr_input", placeholder="Enter heart rate")
        validate_number('thalach', thalach_input, 70, 220, "Maximum Heart Rate must be between 70 and 220.")

    col1, col2 = st.columns(2)
    with col1:
        exang_val = st.selectbox("Exercise Induced Angina", options=EXERCISE_ANGINA_OPTIONS, key="exang_input")
        user_data_input['exang'] = None if exang_val == 'Select...' else (0 if exang_val == 'No' else 1)
    with col2:
        oldpeak_input = st.number_input("ST Depression (Oldpeak)", min_value=0.0, max_value=6.2, value=None, step=0.1,
                                        format="%.1f", key="oldpeak_input", placeholder="Enter ST depression")
        validate_number('oldpeak', oldpeak_input, 0.0, 6.2, "ST Depression must be between 0.0 and 6.2.")

    # ST Slope + Thal in the same row
    col1, col2 = st.columns(2)

    with col1:
        slope_val = st.selectbox("ST Slope", options=ST_SLOPE_OPTIONS, key="slope_input")
        slope_map = {'Upsloping': 1, 'Flat': 2, 'Downsloping': 3}
        user_data_input['slope'] = None if slope_val == 'Select...' else slope_map[slope_val]

    with col2:
        thal_val = st.selectbox(
            "Thalassemia (thal)",
            options=['Select...', 'Normal', 'Fixed Defect', 'Reversible Defect'],
            key="thal_input"
        )
        thal_map = {'Normal': 1, 'Fixed Defect': 2, 'Reversible Defect': 3}
        user_data_input['thal'] = None if thal_val == 'Select...' else thal_map[thal_val]

    # CA alone in its own row
    col1, _ = st.columns(2)

    with col1:
        ca_val = st.selectbox(
            "Major Vessels Colored (ca)",
            options=['Select...', 0, 1, 2, 3],
            key="ca_input"
        )
        user_data_input['ca'] = None if ca_val == 'Select...' else ca_val

    st.markdown("<br>", unsafe_allow_html=True)
    _, btn_col, _ = st.columns([2, 1, 2])
    with btn_col:
        if st.button("Analyze Risk", key="predict_button"):
            if None in user_data_input.values():
                st.error("Please fill in all fields.")
            elif not input_validation_passed:
                st.error("Please correct the errors above.")
            elif model is None:
                st.error("Model not loaded. Please refresh the page.")
            else:
                try:
                    # Create input dataframe
                    input_df = pd.DataFrame([user_data_input])

                    # Align features with the model's expected features
                    if feature_names is not None:
                        # Add any missing features with 0
                        for col in feature_names:
                            if col not in input_df.columns:
                                input_df[col] = 0

                        # Reorder columns to match training data exactly
                        input_df = input_df[feature_names]

                    # Scale the input using the same parameters from training
                    input_scaled = scale_input(input_df, scaler_params) if scaler_params else input_df

                    # Make prediction
                    probability = model.predict_proba(input_scaled)[0][1]

                    # Store result and show modal
                    st.session_state.show_modal = True
                    st.session_state.prediction_result = get_risk_category(probability)
                    st.rerun()

                except Exception as e:
                    st.error(f"An error occurred during prediction: {str(e)}")
                    with st.expander("Show error details"):
                        import traceback

                        st.code(traceback.format_exc())

# --- RISK ASSESSMENT POP-UP/MODAL ---
if st.session_state.show_modal and st.session_state.prediction_result is not None:
    level, score, color, message = st.session_state.prediction_result
    st.markdown(
        f"""
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(0, 0, 0, 0.5); z-index: 10000; display: flex; justify-content: center; align-items: center;">
            <div style="background-color: white; padding: 30px; border-radius: 15px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); text-align: center; width: 80%; max-width: 400px;">
                <h2 style="color: {CUSTOM_PALETTE['primary']}; margin-bottom: 20px;">{level}</h2>
                <p style="font-size: 16px; margin-bottom: 30px;">{message}</p>
                <div style="margin-bottom: 20px;">
                    <span style="font-size: 18px; font-weight: bold; color: {CUSTOM_PALETTE['primary']};">Risk Score</span>
                    <div style="font-size: 48px; font-weight: bolder; color: {color}; margin-top: 5px;">{score}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

if st.button("Close", key="close_modal_button"):
        st.session_state.show_modal = False
        st.rerun()

# --- PATIENT HISTORY SECTION ---
if len(st.session_state.patient_history) > 0:
    st.markdown("---")
    st.markdown("<h1 style='text-align: center; margin: 40px 0 30px 0;'>Patient Assessment History</h1>",
                unsafe_allow_html=True)

    # Display each patient
    for idx, patient in enumerate(st.session_state.patient_history):
        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown(
                f"""
                <div style='background-color: white; padding: 25px; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin-bottom: 20px;'>
                    <h3 style='color: {CUSTOM_PALETTE['primary']}; margin-bottom: 15px;'>Patient #{idx + 1}</h3>
                    <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 10px;'>
                        <p><strong>Age:</strong> {patient['input']['age']}</p>
                        <p><strong>Sex:</strong> {'Male' if patient['input']['sex'] == 1 else 'Female'}</p>
                        <p><strong>Blood Pressure:</strong> {patient['input']['trestbps']} mmHg</p>
                        <p><strong>Cholesterol:</strong> {patient['input']['chol']} mg/dl</p>
                        <p><strong>Max Heart Rate:</strong> {patient['input']['thalach']}</p>
                        <p><strong>ST Depression:</strong> {patient['input']['oldpeak']}</p>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col2:
            st.markdown(
                f"""
                <div style='background-color: white; padding: 25px; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin-bottom: 20px; text-align: center;'>
                    <h3 style='color: {patient['color']}; margin-bottom: 10px;'>{patient['level']}</h3>
                    <div style='font-size: 48px; font-weight: bolder; color: {patient['color']};'>{patient['score']}</div>
                    <p style='margin-top: 15px; font-size: 14px; color: #666;'>Risk Score</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    # Clear history button
    if st.button("Clear All Patient History", key="clear_history"):
        st.session_state.patient_history = []
        st.rerun()

# --- DATA INSIGHTS SECTION ---
st.markdown("---")
st.markdown("<h1 style='text-align: center; margin: 40px 0 30px 0;'>Heart Disease Data Insights</h1>",
            unsafe_allow_html=True)

total_samples = 303
high_risk_count = 139
low_moderate_risk_count = 164

box1, box2, box3, box4 = st.columns(4)
with box1:
    st.markdown(
        f"""<div class='stat-box'><h4 style='color: {CUSTOM_PALETTE['primary']};'>{total_samples}</h4><p>Total Samples</p></div>""",
        unsafe_allow_html=True)
with box2:
    st.markdown(
        f"""<div class='stat-box'><h4 style='color: {CUSTOM_PALETTE['secondary']};'>{high_risk_count}</h4><p>High Risk</p></div>""",
        unsafe_allow_html=True)
with box3:
    st.markdown(
        f"""<div class='stat-box'><h4 style='color: {CUSTOM_PALETTE['accent2']};'>{low_moderate_risk_count}</h4><p>Low/Mod Risk</p></div>""",
        unsafe_allow_html=True)
with box4:
    accuracy = metadata.get('accuracy', 0.85) if metadata else 0.85
    st.markdown(
        f"""<div class='stat-box'><h4 style='color: {CUSTOM_PALETTE['accent2']};'>{accuracy:.2%}</h4><p>Model Accuracy</p></div>""",
        unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Charts
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown(f"<h3 class='chart-title'>Age Distribution by Risk Level</h3>", unsafe_allow_html=True)
    age_groups = ["20-40", "41-55", "56-65", "66+"]
    high_risk_counts = [24, 31, 47, 37]
    low_risk_counts = [58, 49, 23, 34]
    fig = go.Figure(data=[
        go.Bar(name='High Risk', x=age_groups, y=high_risk_counts, marker_color=CUSTOM_PALETTE['secondary']),
        go.Bar(name='Low/Moderate Risk', x=age_groups, y=low_risk_counts, marker_color=CUSTOM_PALETTE['accent2'])
    ])
    fig.update_layout(
        barmode='group',
        xaxis_title="Age Group",
        yaxis_title="Count of Individuals",
        height=450,
        showlegend=True,
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(family="Arial, sans-serif", size=13, color=CUSTOM_PALETTE['primary']),
        legend=dict(orientation="h", yanchor="top", y=1.12, xanchor="center", x=0.5,
                    font=dict(size=13, color=CUSTOM_PALETTE['primary'])),
        margin=dict(l=50, r=50, t=60, b=50),
        hoverlabel=dict(
            bgcolor="white",
            font_size=16,
            font_family="Arial",
            font_color=CUSTOM_PALETTE['primary'],
            bordercolor=CUSTOM_PALETTE['primary']
        )
    )
    fig.update_xaxes(showgrid=False, showline=True, linewidth=1, linecolor='lightgray',
                     title_font=dict(size=14, color=CUSTOM_PALETTE['primary']),
                     tickfont=dict(size=12, color=CUSTOM_PALETTE['primary']))
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#f0f0f0', showline=True, linewidth=1, linecolor='lightgray',
                     title_font=dict(size=14, color=CUSTOM_PALETTE['primary']),
                     tickfont=dict(size=12, color=CUSTOM_PALETTE['primary']))

    config = {
        'modeBarButtonsToRemove': ['zoom2d', 'pan2d', 'select2d', 'lasso2d', 'zoomIn2d', 'zoomOut2d', 'autoScale2d',
                                   'resetScale2d'],
        'displaylogo': False
    }
    st.plotly_chart(fig, width='stretch', config=config)

with chart_col2:
    st.markdown(f"<h3 class='chart-title'>Risk Factors Analysis</h3>", unsafe_allow_html=True)
    labels = ['High Cholesterol', 'Other Factors']
    values = [53.24, 46.76]
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=.35,
        marker=dict(
            colors=[CUSTOM_PALETTE['accent1'], CUSTOM_PALETTE['accent3']],
            line=dict(color='white', width=3)
        ),
        textinfo='label+percent',
        textfont=dict(size=16),
        insidetextorientation='radial',
        textposition='inside'
    )])

    fig.update_traces(
        textfont_color=['white', CUSTOM_PALETTE['primary']],
        pull=[0.05, 0]
    )

    fig.update_layout(
        height=450,
        showlegend=True,
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(family="Arial, sans-serif", size=13, color=CUSTOM_PALETTE['primary']),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5,
            font=dict(size=13, color=CUSTOM_PALETTE['primary'])
        ),
        margin=dict(l=20, r=20, t=20, b=70),
        hoverlabel=dict(
            bgcolor="white",
            font_size=16,
            font_family="Arial",
            font_color=CUSTOM_PALETTE['primary'],
            bordercolor=CUSTOM_PALETTE['primary']
        )
    )

    config = {
        'modeBarButtonsToRemove': ['zoom2d', 'pan2d', 'select2d', 'lasso2d', 'zoomIn2d', 'zoomOut2d', 'autoScale2d',
                                   'resetScale2d'],
        'displaylogo': False
    }
    st.plotly_chart(fig, width='stretch', config=config)

st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown(
    f"<div style='text-align: center; padding: 20px; font-size: 13px; color: {CUSTOM_PALETTE['primary']};'>© 2024 CardioSense | Advanced Heart Disease Prediction Platform</div>",
    unsafe_allow_html=True)