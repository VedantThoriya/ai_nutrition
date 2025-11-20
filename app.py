import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
from PIL import Image
import time  # only used to simulate progress steps; you can remove time.sleep if your real steps are sync/API calls

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

def get_gemini_response(prompt, mime_type, bytes_data):
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(
        contents=[
            {
                "role": "user",
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": mime_type,
                            "data": bytes_data
                        }
                    }
                ]
            }
        ]
    )
    return response.text

# --- initialize session state
if "loading" not in st.session_state:
    st.session_state.loading = False
if "last_response" not in st.session_state:
    st.session_state.last_response = None

st.set_page_config(page_title="AI Nutritionist")
st.header("AI Nutritionist")

uploaded_file = st.file_uploader("Upload food image...", type=["jpg", "jpeg", "png"])

if uploaded_file:
    img = Image.open(uploaded_file)
    st.image(img, caption="Uploaded Image", width='stretch')

# Show different button text when loading and disable double clicks
col1, col2 = st.columns([1, 3])
with col1:
    if st.session_state.loading:
        # show a disabled placeholder button (visual only)
        st.button("Processing...", disabled=True)
    else:
        submit_clicked = st.button("Tell me about the total calories")

prompt = """
You are an expert nutritionist. Analyze the food items in the image and reply ONLY in the following structured format:

### 🍽️ Food Items & Estimated Calories
1. <Food Item 1> - <Calories>
2. <Food Item 2> - <Calories>
3. ...

### 🔥 Total Calories
<total calorie estimate>

### 🧪 Nutrient Breakdown (Approx %)
- Carbohydrates: X%
- Protein: X%
- Fats: X%
- Fiber: X%
- Sugar: X%
- Other nutrients: X%

### 🩺 Health Analysis
Is this meal healthy? Provide a short (3–4 lines) explanation ONLY.

IMPORTANT:
- Do NOT write long paragraphs.
- Do NOT add extra advice unless requested.
- Keep everything concise and structured.
"""

# If user clicked submit (and we are not already loading), run the analysis
if ("submit_clicked" in locals() and submit_clicked) and not st.session_state.loading:
    if not uploaded_file:
        st.warning("Please upload an image before submitting.")
        st.stop()

    # set loading flag so UI updates immediately (prevents re-submission)
    st.session_state.loading = True

    # progress placeholder and spinner
    progress_bar = st.progress(0)
    status_text = st.empty()

    try:
        status_text.text("Preparing image...")
        # optional small pause to show progress; remove in production
        time.sleep(0.2)
        progress_bar.progress(10)

        status_text.text("Reading image bytes...")
        bytes_data = uploaded_file.getvalue()
        mime_type = uploaded_file.type
        time.sleep(0.2)
        progress_bar.progress(30)

        status_text.text("Sending to Gemini for analysis (this may take a few seconds)...")
        # here you can update progress if you have internal steps; for external API call we show an intermediate progress
        progress_bar.progress(60)

        # actual API call (blocking)
        response_text = get_gemini_response(prompt, mime_type, bytes_data)

        # finished
        progress_bar.progress(100)
        status_text.text("Done.")

        # store and show result
        st.session_state.last_response = response_text
        st.subheader("AI Nutrition Analysis")
        st.write(response_text)

    except Exception as e:
        # show detailed error so you can debug
        st.error("An error occurred while analyzing the image:")
        st.exception(e)

    finally:
        # cleanup UI state
        time.sleep(0.25)
        progress_bar.empty()
        status_text.empty()
        st.session_state.loading = False
