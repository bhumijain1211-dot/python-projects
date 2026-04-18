import streamlit as st

st.set_page_config(page_title="Calculator", page_icon="🧮", layout="centered")

st.title("🧮 Simple Calculator")
st.markdown("Enter two numbers and choose an operation.")

col1, col2 = st.columns(2)

with col1:
    num1 = st.number_input("First Number", value=0.0, format="%.4f")

with col2:
    num2 = st.number_input("Second Number", value=0.0, format="%.4f")

operation = st.selectbox(
    "Select Operation",
    ["Addition (+)", "Subtraction (-)", "Multiplication (×)", "Division (÷)"]
)

if st.button("Calculate", use_container_width=True):
    if operation == "Addition (+)":
        result = num1 + num2
        symbol = "+"
    elif operation == "Subtraction (-)":
        result = num1 - num2
        symbol = "-"
    elif operation == "Multiplication (×)":
        result = num1 * num2
        symbol = "×"
    elif operation == "Division (÷)":
        if num2 == 0:
            st.error("❌ Error: Cannot divide by zero!")
            st.stop()
        result = num1 / num2
        symbol = "÷"

    st.success(f"✅ {num1} {symbol} {num2} = **{round(result, 6)}**")

    st.markdown("---")
    st.metric(label="Result", value=round(result, 6))