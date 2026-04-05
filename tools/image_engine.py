import requests
import time

def generate_image(prompt):
    try:
        print("🎨 Generating image...")

        url = f"https://image.pollinations.ai/prompt/{prompt}"

        filename = f"output_{int(time.time())}.png"

        img = requests.get(url).content

        with open(filename, "wb") as f:
            f.write(img)

        return filename

    except Exception as e:
        return f"❌ Image error: {str(e)}"
