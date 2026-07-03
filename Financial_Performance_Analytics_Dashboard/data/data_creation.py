import numpy as np
import pandas as pd

# Set random seed for reproducibility
np.random.seed(42)

# =====================================================================
# 1. SETUP PARAMETERS & DIMENSIONS
# =====================================================================

years = [2024, 2025]
months = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]

departments = [
    "Finance",
    "Human Resources",
    "IT",
    "Sales",
    "Marketing",
    "Operations",
    "Procurement",
    "Customer Support",
]

cost_centres = [
    "Payroll",
    "Travel",
    "Software",
    "Office Supplies",
    "Utilities",
    "Training",
]

expense_categories = [
    "Salaries",
    "Technology",
    "Administration",
    "Marketing",
    "Operations",
]

# Total targets (~1000 rows per sheet)
# 2 years * 12 months * 8 departments * 2-3 combinations yields roughly 1000 rows.
# We will generate a base combination grid and expand dynamically.

# =====================================================================
# 2. BUSINESS LOGIC MAPPING WEIGHTS
# =====================================================================


# Helper function to get base weight based on business rules
def get_base_budget(dept, cc, cat, month):
    # Default baseline budget
    base = 15000.0

    # HR spends mostly on Salaries / Payroll
    if dept == "Human Resources" and cat == "Salaries":
        base = 85000.0
    elif dept == "Human Resources" and cc != "Payroll":
        base = 4000.0

    # IT spends heavily on Technology and Software
    if dept == "IT" and cat == "Technology":
        base = 120000.0
    elif dept == "IT" and cc == "Software":
        base = 65000.0

    # Operations has consistently high operational expenses
    if dept == "Operations" and cat == "Operations":
        base = 140000.0

    # Sales has high travel and payroll
    if dept == "Sales" and cc == "Travel":
        base = 45000.0
    if dept == "Sales" and cat == "Salaries":
        base = 95000.0

    # Marketing spends more during Q4 (Oct, Nov, Dec)
    if dept == "Marketing" and cat == "Marketing":
        if month in ["October", "November", "December"]:
            base = 110000.0
        else:
            base = 40000.0

    # Training expenses increase in March and July across all departments
    if cc == "Training":
        if month in ["March", "July"]:
            base = 25000.0
        else:
            base = 5000.0

    # Finance has stable spending, slightly lower overall operational costs
    if dept == "Finance":
        base = 35000.0 if cat == "Salaries" else 8000.0

    return base


# =====================================================================
# 3. BASE DATA GENERATION
# =====================================================================

rows = []

for year in years:
    for month in months:
        for dept in departments:

            # Generate 5–8 financial transactions each month
            num_transactions = np.random.randint(5, 9)

            for _ in range(num_transactions):

                # Choose one random cost centre
                cc = np.random.choice(cost_centres)

                # Assign expense category logically
                if cc == "Payroll":
                    cat = "Salaries"

                elif cc == "Software":
                    cat = "Technology"

                elif cc == "Office Supplies":
                    cat = "Administration"

                elif cc == "Travel":
                    if dept in ["Sales", "Marketing"]:
                        cat = "Marketing"
                    else:
                        cat = "Administration"

                elif cc == "Utilities":
                    cat = "Operations"

                else:
                    cat = np.random.choice(expense_categories)

                # Generate realistic budget
                base_budget = get_base_budget(dept, cc, cat, month)

                budget_noise = np.random.uniform(-0.03, 0.03)

                budget = round(base_budget * (1 + budget_noise), 2)

                # Actual amount follows realistic variance
                r = np.random.rand()

                if r <= 0.70:
                    variance = np.random.uniform(-0.05, 0.05)

                elif r <= 0.90:
                    variance = np.random.uniform(0.06, 0.20)

                else:
                    variance = np.random.uniform(-0.20, -0.06)

                actual = round(budget * (1 + variance), 2)

                rows.append(
                    {
                        "Year": year,
                        "Month": month,
                        "Department": dept,
                        "Cost Centre": cc,
                        "Expense Category": cat,
                        "Budget Amount": budget,
                        "Actual Amount": actual,
                    }
                )

df_master = pd.DataFrame(rows)

print("Total Generated Records :", len(df_master))

# Split into distinct Budget and Actuals frames
df_budget = df_master[
    [
        "Year",
        "Month",
        "Department",
        "Cost Centre",
        "Expense Category",
        "Budget Amount",
    ]
].copy()
df_actuals = df_master[
    [
        "Year",
        "Month",
        "Department",
        "Cost Centre",
        "Expense Category",
        "Actual Amount",
    ]
].copy()

# Ensure we have ~1000 records per sheet (trim or sample if matrix expansion is slightly over)
# Ensure we have exactly 1000 records per sheet by allowing replacement if the baseline population is under 1000
df_budget = df_budget.sample(n=1000, random_state=42).reset_index(drop=True)

df_actuals = df_actuals.sample(n=1000, random_state=24).reset_index(drop=True)

# =====================================================================
# 4. INTRODUCE DATA QUALITY ISSUES (FOR POWER BI ETL TESTING)
# =====================================================================

def inject_dirty_data(df, value_col):
    # Fix: Explicitly cast the numeric column to 'object' type 
    # so Pandas allows mixing strings and numbers in the same column.
    df[value_col] = df[value_col].astype(object)

    # A. Mixed capitalization & formatting spaces in textual fields
    # Modify Department Column
    df.loc[df.sample(frac=0.05).index, "Department"] = df["Department"].sample(
        frac=0.05
    ) + "   "
    df.loc[df.sample(frac=0.03).index, "Department"] = df["Department"].str.upper()

    # Create inconsistent Human Resources department names
    hr_mask = df["Department"].str.strip() == "Human Resources"
    hr_indices = df[hr_mask].index
    if len(hr_indices) > 0:
        # Change some to 'HR'
        hr_to_short = np.random.choice(
            hr_indices, size=int(len(hr_indices) * 0.3), replace=False
        )
        df.loc[hr_to_short, "Department"] = "HR"
        # Change some to 'Human Resource'
        hr_remaining = list(set(hr_indices) - set(hr_to_short))
        hr_to_singular = np.random.choice(
            hr_remaining, size=int(len(hr_remaining) * 0.2), replace=False
        )
        df.loc[hr_to_singular, "Department"] = "Human Resource"

    # Extra spaces in Cost Centre
    df.loc[df.sample(frac=0.04).index, "Cost Centre"] = (
        "  " + df["Cost Centre"] + " "
    )

    # B. Introduce about 2% missing values (NaNs) across columns
    for col in df.columns:
        nan_indices = df.sample(frac=0.02).index
        df.loc[nan_indices, col] = np.nan

    # C. Store a few numeric values as text instead of numbers (approx 1-2%)
    num_to_text_indices = df.dropna(subset=[value_col]).sample(n=15).index
    df.loc[num_to_text_indices, value_col] = df.loc[
        num_to_text_indices, value_col
    ].apply(lambda x: f"${x:,.2f}")

    # D. Inject about 1% duplicate rows
    dup_rows = df.sample(n=10)
    df = pd.concat([df, dup_rows], ignore_index=True)

    # Shuffle the dataset to hide duplicate patterns
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    return df


# Apply dirty logic transforms
df_budget_dirty = inject_dirty_data(df_budget, "Budget Amount")
df_actuals_dirty = inject_dirty_data(df_actuals, "Actual Amount")

# =====================================================================
# 5. SAVE WORKBOOK
# =====================================================================

output_file = "Financial_Budget_vs_Actual.xlsx"

with pd.ExcelWriter(output_file, engine="xlsxwriter") as writer:
    df_budget_dirty.to_excel(writer, sheet_name="Budget", index=False)
    df_actuals_dirty.to_excel(writer, sheet_name="Actuals", index=False)

print(f"Dataset successfully created and exported to: {output_file}")
print(f"Budget Sheet Shape: {df_budget_dirty.shape}")
print(f"Actuals Sheet Shape: {df_actuals_dirty.shape}")