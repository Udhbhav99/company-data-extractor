import streamlit as st
import pandas as pd
from io import BytesIO
from DataExtract import extract, drop_cols, fill_missing_values


st.title("📊 Company Data Extraction Tool")


@st.cache_data
def load_data(file):
    return extract(file)


@st.cache_data
def to_excel(df):
    output = BytesIO()

    with pd.ExcelWriter(output) as writer:
        df.to_excel(writer, index=False, sheet_name="Cleaned Data")

    return output.getvalue()


file_name = st.file_uploader("Upload Excel File", type=["xlsx"])


if file_name is not None:

    # ✅ Reset when new file uploaded
    if (
        "last_file" not in st.session_state
        or st.session_state.last_file != file_name
    ):
        st.session_state.original_df = load_data(file_name)
        st.session_state.df = st.session_state.original_df.copy()
        st.session_state.last_file = file_name


    # ⭐ FORM
    with st.form("cleaning_form"):

        selected = st.multiselect(
            "Select columns to REMOVE",
            st.session_state.df.columns
        )

        fill_na = st.checkbox(
            "Fill missing values (0 for numeric, NA for text)"
        )

        submit = st.form_submit_button("Apply Cleaning")


    if submit:

        if selected:
            st.session_state.df = drop_cols(
                st.session_state.df, selected
            )

        if fill_na:
            st.session_state.df = fill_missing_values(
                st.session_state.df
            )


    # ⭐ RESET BUTTON
    if st.button("Reset Data"):
        st.session_state.df = st.session_state.original_df.copy()


    st.divider()

    st.subheader("Preview")
    st.dataframe(st.session_state.df, use_container_width=True)

    st.divider()

    title = st.text_input(
        "Enter download file name",
        value="cleaned_data"
    )

    safe_title = title.strip() or "cleaned_data"

    excel_data = to_excel(st.session_state.df)

    st.download_button(
        label="⬇️ Download Cleaned Excel",
        data=excel_data,
        file_name=f"{safe_title}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

