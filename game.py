import scratchattach as sa
import requests
import time

# --- Login & connect ---
session = sa.login("zifowk", "Jesus0305")  # placeholder credentials
cloud = session.connect_cloud("1237501727")  # placeholder project ID

# --- Estimate max plain-text length that fits 256 digits after encoding ---
def max_text_length(encoded_digits_limit: int = 256) -> int:
    # On average, each character becomes ~2 digits in scratchattach encoding
    return encoded_digits_limit // 2

MAX_PLAIN_LENGTH = max_text_length(256)

# --- Fetch AI response from Pollinations (no API key required) ---
def fetch_ai_response(prompt: str) -> str:
    concise_prompt = f"{prompt}\nAnswer concisely in one or two sentences."
    encoded_prompt = requests.utils.quote(concise_prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        text = resp.text.strip()
        if not text:
            text = "The 67 Kings arent 67ing rn try again"
        # Truncate plain text BEFORE encoding to stay within limit
        if len(text) > MAX_PLAIN_LENGTH:
            text = text[:MAX_PLAIN_LENGTH].rsplit(" ", 1)[0]
    except Exception as e:
        print("API error:", e)
        text = "The 67 Kings arent 67ing rn try again"
    return text

# --- Track last sent value to avoid redundant updates ---
previous_output2 = None

# --- Handle changes to output1 ---
def handle_output1_change(new_value: str):
    global previous_output2
    print(f"output1 changed → {new_value}")

    # --- Step 1: Decode the numeric string from output1 ---
    try:
        decoded_input = sa.Encoding.decode(new_value)
        print("Decoded input:", decoded_input)
    except Exception as e:
        print("Error decoding output1:", e)
        decoded_input = "Error decoding input."

    # --- Step 2: Send decoded input text to API ---
    api_response_text = fetch_ai_response(decoded_input)
    print("API response (text):", api_response_text)

    # --- Step 3: Encode the API response to numbers ---
    encoded_response = sa.Encoding.encode(api_response_text)

    # --- Step 4: Ensure encoded response ≤ 256 digits ---
    if len(encoded_response) > 256:
        encoded_response = encoded_response[:256]
        print("Truncated encoded response to 256 digits.")

    # --- Step 5: Update output2 in Scratch if it changed ---
    if encoded_response != previous_output2:
        try:
            time.sleep(0.4)  # increased delay to reduce rate-limit issues
            cloud.set_var("output2", encoded_response)
            previous_output2 = encoded_response
            print("Sent encoded response to output2 ✅")
        except Exception as e:
            print("Error sending to Scratch:", e)
    else:
        print("Output2 unchanged, not sending.")

# --- Listen for cloud variable changes ---
events = cloud.events()

@events.event
def on_set(activity):
    if activity.var == "output1":
        handle_output1_change(activity.value)

print("Listening for changes to ☁️ output1 …")
events.start()
