# Transaction-fraud-detection
A Streamlit dashboard for transaction fraud detection using rule-based risk scoring

# 🛡️ Transaction Fraud Detection Dashboard

An interactive **Transaction Fraud Detection Dashboard** built with Python and Streamlit. The application analyses financial transaction records, identifies suspicious activity using rule-based detection techniques, and assigns risk scores to help prioritise transactions for investigation.

The project demonstrates practical applications of data analysis, anomaly detection, risk scoring, and interactive dashboard development.

---

## 1. Project Overview

Financial institutions process large volumes of transactions every day. Detecting suspicious activity manually can be time-consuming and challenging.

This project provides an interactive system that analyses transaction records against predefined fraud indicators.

The application evaluates transactions using four detection rules:

- Unusually high transaction amounts.
- High transaction frequency within 24 hours.
- Unknown transaction locations.
- Transactions occurring during unusual hours.

Each transaction receives a risk score based on the indicators it triggers. Transactions are then classified into Low, Medium, or High risk categories.

**Objective:** To demonstrate how transaction data can be analysed to identify suspicious patterns and support fraud investigation.

**Important:** This is a rule-based detection prototype. A high-risk classification indicates suspicious activity requiring review; it does not prove that a transaction is fraudulent.

---

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data cleaning, manipulation, and analysis |
| NumPy | Numerical calculations and statistical analysis |
| Streamlit | Interactive web dashboard |
| GitHub | Source code management and project hosting |
| Streamlit Community Cloud | Application deployment |

---

## 3. Dataset Description

The application uses a transaction dataset stored in CSV format.

The dataset contains the following fields:

| Column | Description |
|---|---|
| `transaction_id` | Unique transaction identifier |
| `timestamp` | Date and time of the transaction |
| `amount_kes` | Transaction amount in Kenyan shillings |
| `merchant_category` | Merchant category |
| `location` | Transaction location |
| `payment_method` | Payment method used |
| `device_type` | Device used for the transaction |
| `transaction_type` | Type of transaction |
| `account_age_days` | Age of the account in days |
| `transactions_last_24h` | Number of transactions in the previous 24 hours |
| `failed_attempts_last_24h` | Number of failed attempts in the previous 24 hours |
| `is_fraud` | Existing fraud label in the dataset |

The application validates the presence of six required columns:

- `transaction_id`
- `timestamp`
- `amount_kes`
- `location`
- `transactions_last_24h`
- `is_fraud`

The other dataset columns are retained and can be viewed in the transaction investigation section.

**Note:** The existing `is_fraud` column is required by the application but is not used in calculating risk scores or triggering detection rules.

---

## 4. How the System Works

The application follows a sequence of data preparation, fraud indicator detection, risk scoring, and transaction investigation.

### Step 1: Data Loading

The application loads transaction records from a CSV file using Pandas.

The dataset is copied into a working DataFrame so that the original loaded data remains separate from subsequent processing.

### Step 2: Data Preprocessing

Before analysing transactions, the application prepares important fields.

This includes:

1. Converting timestamps into datetime format using `pd.to_datetime()`.
2. Converting transaction amounts into numerical values.
3. Converting transaction velocity values into numerical values.
4. Removing records with missing or invalid timestamps, transaction amounts, or transaction velocity values.

This ensures that the required fields can be used in the detection calculations.

### Step 3: Fraud Indicator Detection

The system evaluates each transaction using four detection indicators.

#### A. Unusually High Transaction Amounts

The application uses a modified Z-score method based on the Median Absolute Deviation (MAD) to identify unusually large transactions.

First, transaction amounts are transformed using the natural logarithm:

```python
log_amount = np.log1p(df["amount_kes"])
```

The median and Median Absolute Deviation are then calculated:

```python
median = log_amount.median()

mad = (log_amount - median).abs().median()
```

The modified Z-score is calculated as:

```python
amount_z = 0.6745 * (log_amount - median) / mad
```

Negative scores are clipped to zero.

The application also handles cases where MAD is zero or missing to avoid division by zero.

A transaction triggers the amount detection flag when:

```python
df["amount_z"] >= z_thr
```

The default threshold is **4.0**, and users can adjust it through the sidebar.

**Purpose:** Identify transaction amounts that are unusually high compared with the overall dataset distribution.

#### B. Transaction Velocity Detection

The system examines the existing `transactions_last_24h` field.

It compares the number of transactions recorded within the previous 24 hours against a configurable threshold.

```python
df["transactions_last_24h"] >= vel_thr
```

The default threshold is **4 transactions**.

Users can adjust the threshold between 2 and 15 through the dashboard sidebar.

**Purpose:** Identify transactions associated with unusually high transaction frequency.

**Limitation:** The application uses the transaction count already provided in the dataset. It does not independently calculate transaction velocity from historical transaction timestamps.

#### C. Unknown Location Detection

The application checks whether the transaction location is recorded as `Unknown`.

```python
df["location"].eq("Unknown")
```

When this condition is true, the geographical risk indicator is triggered.

**Purpose:** Identify transactions with unknown location information that may require additional verification.

**Limitation:** This is a simple missing-location indicator. The system does not use GPS coordinates, detect impossible travel, or calculate geographical distances.

#### D. Unusual Transaction Time Detection

The application extracts the hour from each transaction timestamp.

Transactions occurring between midnight and 4:00 AM trigger the night activity indicator.

```python
df["timestamp"].dt.hour.between(0, 4)
```

**Purpose:** Identify transactions occurring during potentially unusual hours.

The significance of these transactions depends on the customer's normal transaction behaviour.

---

## 5. Risk Scoring System

After evaluating the four detection indicators, the application calculates a risk score for each transaction.

Each triggered indicator contributes a configurable number of points.

### Default Risk Weights

| Detection Indicator | Default Points |
|---|---:|
| Unusually high amount | 30 |
| High transaction velocity | 25 |
| Unknown location | 20 |
| Night activity | 15 |
| **Maximum default score** | **90** |

The risk score is calculated by adding the points associated with the triggered indicators.

Conceptually:

```text
Risk Score =
    Amount Flag × Amount Weight
  + Velocity Flag × Velocity Weight
  + Location Flag × Location Weight
  + Night Flag × Night Weight
```

Each detection flag is converted into a numerical value:

- `1` when the indicator is triggered.
- `0` when the indicator is not triggered.

The resulting score is capped at 100.

### Configurable Risk Weights

The sidebar allows users to adjust the points assigned to each detection indicator.

Each weight can be adjusted between 0 and 100.

This makes it possible to experiment with different risk-scoring configurations and examine how they affect transaction classifications.

**Note:** The default weights add up to 90, so the maximum possible default score is 90. The score can reach 100 under other weight configurations.

---

## 6. Risk Classification

Once a transaction receives its risk score, it is assigned a risk category.

| Risk Score | Classification |
|---|---|
| 0–39 | Low Risk |
| 40–69 | Medium Risk |
| 70–100 | High Risk |

### Understanding the Risk Categories

**Low Risk**

Transactions with relatively few or no triggered indicators.

**Medium Risk**

Transactions with suspicious signals that may require additional review.

**High Risk**

Transactions with higher combined risk scores that should receive greater investigation priority.

The risk classification boundaries are fixed in the current application.

These classifications represent rule-based risk levels, not predicted probabilities of fraud.

---

## 7. Dashboard Features

The application includes four main dashboard sections and an interactive sidebar.

### A. Investigation Overview

Displays key transaction statistics through five KPI metrics:

- Total Transactions
- High Risk Transactions
- Medium Risk Transactions
- Flagged Transactions
- High Risk Amount

The overview also contains visualisations:

- Risk Distribution
- Detection Flags
- High-Risk Transactions Over Time
- Transaction Amount Distribution

### B. Flagged Transactions

Displays transaction records according to their risk classifications.

Users can filter transactions by:

- High Risk
- Medium Risk
- Low Risk

The default selection displays High and Medium risk transactions.

The table includes:

- Transaction ID
- Timestamp
- Transaction Amount
- Location
- Risk Score
- Risk Level
- Reasons for Flagging

Users can download the currently selected risk-level records as a CSV file.

### C. Transaction Ranking

Displays the 50 transactions with the highest calculated risk scores.

Transactions are sorted in descending order of risk score.

This allows investigators to prioritise records with higher risk scores.

### D. Transaction Investigation

Allows users to select an individual transaction using its transaction ID.

The investigation section displays:

- Risk Score
- Risk Level
- Transaction Amount
- Number of Transactions in the Previous 24 Hours
- Reasons for Flagging
- Individual Detection Signals
- Complete Available Transaction Information

This section helps users understand which detection rules contributed to a transaction's risk score.

### E. Investigation Controls

The sidebar provides interactive controls for adjusting detection rules and risk scoring.

**Detection Rules:**

- Unusual Amount Threshold
- Transactions in 24 Hours Threshold

**Risk Scoring:**

- Amount Points
- Velocity Points
- Unknown Location Points
- Night Activity Points

Changes to these controls update the detection results and dashboard metrics.

---

## 8. Project Structure

The repository contains the following files:

```text
transaction-fraud-detection/
│
├── fraud_dashboard.py
├── transaction_fraud_sample.csv
├── police_chase.gif
├── requirements.txt
└── README.md
```

### File Descriptions

| File | Description |
|---|---|
| `fraud_dashboard.py` | Main Streamlit application |
| `transaction_fraud_sample.csv` | Transaction dataset |
| `police_chase.gif` | Animated dashboard header |
| `requirements.txt` | Required Python dependencies |
| `README.md` | Project documentation |

---

## 9. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- pip package manager.
- Git (optional).

### Step 1: Clone the Repository

Replace `YOUR-USERNAME` with your GitHub username.

```bash
git clone https://github.com/YOUR-USERNAME/transaction-fraud-detection.git
```

### Step 2: Navigate to the Project Directory

```bash
cd transaction-fraud-detection
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
streamlit run fraud_dashboard.py
```

The application should open automatically in your browser.

If it does not, navigate to:

```text
http://localhost:8501
```

---

## 10. Deployment

The application can be deployed using Streamlit Community Cloud.

### Deployment Steps

1. Upload the project files to a GitHub repository.
2. Visit https://share.streamlit.io/
3. Sign in using your GitHub account.
4. Select the transaction fraud detection repository.
5. Select `fraud_dashboard.py` as the main application file.
6. Deploy the application.

Ensure that the dataset and GIF are included in the repository.

The application must use project-relative file paths instead of local computer paths.

---

## 11. Limitations

The current application is a rule-based prototype with the following limitations:

1. It uses predefined detection rules rather than a trained machine learning model.
2. Transaction velocity is taken from the existing dataset rather than independently calculated.
3. Unknown location is used as a simple geographical risk indicator.
4. The amount anomaly threshold is based on the overall dataset distribution.
5. The night activity rule uses a fixed time window between midnight and 4:00 AM.
6. Risk scores are rule-based values, not probabilities of fraud.
7. A legitimate transaction may be flagged, while a fraudulent transaction may not trigger any detection rule.
8. The application does not currently calculate precision, recall, F1-score, or a confusion matrix.

---

## 12. Future Improvements

Potential improvements include:

- Implement machine learning models such as Random Forest, Decision Trees, and XGBoost.
- Compare rule-based detection with machine learning predictions.
- Evaluate detection performance using precision, recall, F1-score, and confusion matrices.
- Introduce customer-level transaction behaviour analysis.
- Implement more advanced anomaly detection techniques.
- Improve geographical fraud detection using reliable location data.
- Introduce real-time transaction monitoring.
- Develop more advanced investigation and reporting capabilities.

---

## 13. Disclaimer

This project is developed for educational, demonstration, and portfolio purposes.

It is not a production-ready banking fraud prevention system. Its risk scores and classifications should be treated as indicators for further investigation rather than definitive fraud decisions.

---

## 14. Author

**Project:** Transaction Fraud Detection Dashboard

**Framework:** Streamlit

**Programming Language:** Python

**Libraries:** Pandas, NumPy

**Project Focus:**
- Data Analysis
- Fraud Detection
- Anomaly Detection
- Risk Scoring
- Interactive Data Visualisation
