import tempfile
from pathlib import Path
import streamlit as st
from liteparse import LiteParse, models

# Configure page
st.set_page_config(page_title="LiteParse OCR", layout="wide")
st.title("LiteParse OCR")

# Cache model loading and parser initialization
@st.cache_resource
def load_parser(output_format: str, dpi: int):
    models.pull("ocria-nano")
    return LiteParse(
        ocr_enabled=True,
        ocr_backend="ocria-nano",
        output_format=output_format,
        dpi=dpi,
        continue_on_page_error=True,
    )

# Sidebar settings
with st.sidebar:
    st.header("Settings")
    output_format = st.selectbox("Output Format", ["markdown", "text", "json"], index=0)
    pdf_dpi = st.slider("PDF DPI", min_value=72, max_value=600, value=250, step=10)

# File uploader
uploaded_files = st.file_uploader(
    "Upload PDF or Image files",
    type=["pdf", "png", "jpg", "jpeg", "webp", "tiff"],
    accept_multiple_files=True,
)

# Run OCR when files are uploaded and button is clicked
if uploaded_files and st.button("Run OCR", type="primary"):
    with st.spinner("Loading model and initializing parser..."):
        parser = load_parser(output_format, pdf_dpi)

    extensions = {
        "markdown": ".md",
        "text": ".txt",
        "json": ".json",
    }
    extension = extensions.get(output_format, ".txt")

    for uploaded_file in uploaded_files:
        st.divider()
        st.subheader(f"File: {uploaded_file.name}")

        with st.spinner(f"Processing {uploaded_file.name}..."):
            try:
                # Save uploaded file temporarily for LiteParse
                suffix = Path(uploaded_file.name).suffix
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                    tmp_file.write(uploaded_file.getbuffer())
                    tmp_path = tmp_file.name

                # Parse document
                result = parser.parse(tmp_path)
                extracted_text = (
                    result.text if hasattr(result, "text") else str(result)
                )

                # Clean up temp file
                Path(tmp_path).unlink(missing_ok=True)

                # Display output
                if output_format == "markdown":
                    st.markdown(extracted_text)
                elif output_format == "json":
                    st.json(extracted_text)
                else:
                    st.text(extracted_text)

                # Download button
                output_name = f"{Path(uploaded_file.name).stem}_ocr{extension}"
                st.download_button(
                    label=f"Download {output_name}",
                    data=extracted_text.encode("utf-8"),
                    file_name=output_name,
                    mime="text/plain",
                    key=f"dl_{uploaded_file.name}",
                )

            except Exception as e:
                st.error(f"Error processing {uploaded_file.name}: {e}")