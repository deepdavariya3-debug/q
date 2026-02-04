import streamlit as st
import pandas as pd
import io
from barcode import Code128
from barcode.writer import ImageWriter
import zipfile

# --- CONFIGURATION ---
st.set_page_config(page_title="Bulk Barcode Generator", page_icon="📦", layout="wide")

st.title("📦 Bulk Barcode Generator (Fiverr Tool)")
st.markdown("### Upload Excel/CSV -> Download ZIP of Barcodes")

# --- 1. FILE UPLOAD ---
uploaded_file = st.file_uploader("Upload CSV File", type=["csv"])

if uploaded_file is not None:
    # ફાઈલ વાંચો
    df = pd.read_csv(uploaded_file)
    st.write("Data Preview:", df.head())
    
    # કોલમ પસંદ કરો (જેના બારકોડ બનાવવા હોય)
    column_name = st.selectbox("Select Column for Barcode:", df.columns)
    
    # બટન
    if st.button(f"Generate Barcodes for {len(df)} Items 🚀"):
        
        # Zip ફાઈલ મેમરીમાં બનાવવા માટે
        zip_buffer = io.BytesIO()
        
        # Progress Bar (જેથી યુઝરને ખબર પડે કામ ચાલુ છે)
        progress_bar = st.progress(0)
        
        # --- LOOP: દરેક પ્રોડક્ટ માટે બારકોડ બનાવો ---
        with zipfile.ZipFile(zip_buffer, "w") as zf:
            total_items = len(df)
            
            for index, row in df.iterrows():
                code_text = str(row[column_name])
                
                # ખાલી ડેટા હોય તો છોડી દો
                if code_text.strip() == "" or code_text == "nan":
                    continue
                
                try:
                    # 1. બારકોડ ઈમેજ બનાવો
                    rv = io.BytesIO()
                    Code128(code_text, writer=ImageWriter()).write(rv)
                    
                    # 2. તેને Zip માં નાખો (Image Name = Code Name)
                    # writestr નો ઉપયોગ કરીને ડાયરેક્ટ મેમરીમાંથી ઝિપમાં નાખીએ છીએ
                    zf.writestr(f"{code_text}.png", rv.getvalue())
                    
                except Exception as e:
                    st.error(f"Error for {code_text}: {e}")
                
                # Progress Bar અપડેટ કરો
                progress_bar.progress((index + 1) / total_items)
        
        # --- DOWNLOAD BUTTON ---
        zip_buffer.seek(0)
        
        st.success("✅ All Barcodes Generated Successfully!")
        
        st.download_button(
            label="📥 Download All Barcodes (ZIP)",
            data=zip_buffer,
            file_name="barcodes.zip",
            mime="application/zip"
        )

else:
    st.info("👈 કૃપા કરીને CSV ફાઈલ અપલોડ કરો. (જેમાં Product Code નું લિસ્ટ હોય)")

# --- SIDEBAR: SAMPLE DATA ---
st.sidebar.header("કેવી ફાઈલ જોઈએ?")
st.sidebar.write("તમારી CSV ફાઈલમાં એક કોલમ હોવો જોઈએ, જેમ કે:")
example_data = pd.DataFrame({'SKU_CODE': ['PROD-001', 'PROD-002', 'PROD-003']})
st.sidebar.dataframe(example_data)