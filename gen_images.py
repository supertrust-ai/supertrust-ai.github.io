# 用本機生圖模組（gen_portrait，key 從它自己的 config 讀，不印）生圖。用法：先設環境變數 GEN_PORTRAIT_DIR＝生圖模組 gen_portrait.py 所在資料夾，再 python gen_images.py [name ...]
import sys, os, io
GP_DIR = os.environ["GEN_PORTRAIT_DIR"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "img")
sys.path.insert(0, GP_DIR)
os.chdir(GP_DIR)
import gen_portrait as gp
from PIL import Image
STYLE = ("Photorealistic professional corporate photography, natural soft daylight, clean bright tones with navy blue and white palette, "
         "shallow depth of field, high-end financial services brand look, no text, no logos, no watermark. ")
JOBS = {
 "hero-debt":   ("16:9", "A Taiwanese man in his 30s, neat short hair, light blue shirt, sitting at a bright white desk by a window, looking thoughtfully at a laptop, holding a pen, coffee mug, calm and hopeful mood. Subject on the right third, plenty of clean bright space on the left."),
 "hero-knowledge": ("16:9", "Taipei city skyline with Taipei 101 under clear blue sky with light clouds, modern buildings, bright daytime, wide angle. Tower on the right third, open sky on the left."),
 "hero-about":  ("16:9", "Looking up at a modern glass office tower in Taipei with blue sky reflections, clean architectural lines, bright day. Building on the right side, open sky on the left."),
 "hero-consult": ("16:9", "A friendly Taiwanese female financial consultant in her early 30s, shoulder-length dark hair, beige blazer over white blouse, warm confident smile, arms relaxed, standing in a bright modern office. Subject on the right third, bright blurred office background on the left."),
 "meeting":     ("4:3", "A Taiwanese female consultant in a navy blazer smiling and explaining documents to a middle-aged Taiwanese man and a younger colleague at a white table in a bright modern office meeting room, laptop and papers, trustworthy friendly atmosphere."),
 "art-calc":    ("4:3", "Close-up of a calculator, a pen and printed financial statements on a white desk, bright soft light, tidy composition."),
 "art-credit":  ("4:3", "A young Taiwanese woman in a white blouse sitting at a bright desk thinking while looking at a laptop, soft natural light, calm."),
 "art-docs":    ("4:3", "Close-up of a hand signing a loan application form with a pen on a clean white desk, documents and a clipboard, bright light."),
 "art-budget":  ("4:3", "A Taiwanese man in his 40s in a shirt reviewing monthly bills and a notebook at a home desk with a laptop, slightly concerned but focused, bright room."),
 "cta-city":    ("21:9", "Wide panoramic view of Taipei city skyline with Taipei 101 and a river bridge at golden-blue daytime, bright clear sky, calm and optimistic, lots of sky."),
}
key = gp.api_key()
for name in (sys.argv[1:] or JOBS):
    ar, p = JOBS[name]
    out = os.path.join(OUT, name + ".jpg")
    if os.path.exists(out) and not sys.argv[1:]: continue
    try:
        data = gp.call_gemini(STYLE + p, key, aspect=ar)
        img = Image.open(io.BytesIO(data)).convert("RGB")
        w = 1600 if ar in ("16:9", "21:9") else 900
        if img.width > w: img = img.resize((w, round(img.height * w / img.width)), Image.LANCZOS)
        img.save(out, "JPEG", quality=82, optimize=True, progressive=True)
        print("ok", name, img.size, os.path.getsize(out) // 1024, "KB", flush=True)
    except Exception as e:
        print("FAIL", name, type(e).__name__, str(e)[:200], flush=True)
