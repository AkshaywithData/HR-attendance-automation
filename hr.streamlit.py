
import streamlit as st
import pandas as pd
st.set_page_config(
    page_title="HR attendance Dashboard",
    page_icon="👨",
    layout="wide"
)

st.title("👨‍💼 HR Attendance Dashboard")

st.caption("Interactive Employee Attendance Analytics")

df = pd.read_excel(
    "Data/Clean Files/Attendance_Combined_Cleaned.xlsx"
)
# Convert Excel time fraction to hours  
df["Working_Hours"] = df["Working_Hours"] * 24
df["Date"] = pd.to_datetime(df["Date"])

## attendance status
df["Status"] = (df["In_Time"].notna() & df["Out_Time"].notna()).map(
    ({True:"Present", False:"Absent"})
)

st.sidebar.header("🔍 Filters")

date_range = st.sidebar.date_input("Select Date Range", 
                                   value=(df["Date"].min().date(),
                                          df["Date"].max().date())
)

employees = ["All"] + sorted(
    df["Employee"].dropna().unique().tolist()
)
    
selected_employee = st.sidebar.selectbox(
    "Select Employee",
    employees
)

# Apply filters
if len(date_range) == 2:
    start_date, end_date = date_range

    df = df[
        (df["Date"].dt.date >= start_date) &
        (df["Date"].dt.date <= end_date)
    ]
if selected_employee != "All":
    df = df[df["Employee"] == selected_employee]
   
## kpi calculations
total_employees = df["Employee"].nunique()

total_present = (df["Status"] == "Present").sum()

total_absent = (df["Status"] == "Absent").sum()

attendance_percent = (
    total_present / len(df) * 100
    if len(df) > 0 else 0
)

total_late_days = (df["Late_Minutes"] > 0).sum()

total_ot_hours = df["Overtime_Minutes"].sum() / 60\

avg_working_hours = df["Working_Hours"].mean()


# KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("👥 Employees", total_employees)
col2.metric("✅ Present Records", total_present)
col3.metric("❌ Absent Records", total_absent)
col4.metric("📊 Attendance %", f"{attendance_percent:.2f}%")

col5, col6, col7 = st.columns(3)
col5.metric("⏰ Late Days", total_late_days)
col6.metric("⌛ OT Hours", round(total_ot_hours, 2))
col7.metric(
    "🕒 Avg Working Hours",
    round(avg_working_hours, 2)
)

st.divider()


# Attendance trend
st.subheader("📈 Daily Attendance Trend")

daily_attendance = (
    df.groupby("Date")["Status"]
    .apply(lambda x: (x == "Present").sum())
)

st.line_chart(daily_attendance)

# Employee working hours
st.subheader("👨‍💼 Employee Working Hours")

employee_hours = (
    df.groupby("Employee")["Working_Hours"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

st.bar_chart(employee_hours)

# Overtime analysis
st.subheader("⌛ Employee Overtime")

employee_ot = (
    df.groupby("Employee")["OT_Hours"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)
st.bar_chart(employee_ot)


# Data table
st.subheader("📋 Attendance Records")

st.dataframe(df, use_container_width=True)