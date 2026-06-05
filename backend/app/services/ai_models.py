"""Tiered AI image enhancement engine with improved quality.

Tiers:
  low  -> OpenCV-only (fast, low RAM): LANCZOS upscale, bilateral denoise, basic sharpen, AWB
  mid  -> OpenCV + skimage + Haar face detection + adaptive denoise + CLAHE + restoration suite
  high -> Real-ESRGAN/GFPGAN paths (when GPU available); falls back to mid if libs missing
"""
import io
import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
from app.services.gpu_manager import gpu_manager
from app.utils.logger import log

# Optional libs (loaded lazily)
_HIGH_TIER_LOADED = False
_realesrgan = None
_gfpgan = None


def _load_pil(path):
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGB")
    return img


def _pil_to_cv(pil):
    arr = np.array(pil.convert("RGB"))
    return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)


def _cv_to_pil(cv_img):
    rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb)


# ---------- Enhanced Upscale ----------
def upscale(pil_img, scale=2, model="lanczos"):
    """Enhanced CPU-friendly upscale with quality improvements."""
    if scale not in (2, 3, 4, 6, 8):
        scale = 2
    w, h = pil_img.size
    nw, nh = w * scale, h * scale
    
    cv_img = _pil_to_cv(pil_img)
    
    # Step 1: Pre-processing - denoise to remove artifacts before upscaling
    cv_img = cv2.bilateralFilter(cv_img, 5, 50, 50)
    
    # Step 2: Multi-step upscaling for better quality (instead of one big jump)
    current = cv_img
    current_w, current_h = w, h
    
    while current_w < nw or current_h < nh:
        # Calculate next step (max 2x at a time for quality)
        next_w = min(current_w * 2, nw)
        next_h = min(current_h * 2, nh)
        
        # Use INTER_CUBIC for intermediate steps, LANCZOS for final
        if next_w == nw and next_h == nh:
            current = cv2.resize(current, (next_w, next_h), interpolation=cv2.INTER_LANCZOS4)
        else:
            current = cv2.resize(current, (next_w, next_h), interpolation=cv2.INTER_CUBIC)
        
        current_w, current_h = next_w, next_h
    
    # Step 3: Post-processing enhancement
    # Apply CLAHE for better local contrast
    lab = cv2.cvtColor(current, cv2.COLOR_BGR2LAB)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    lab[:, :, 0] = clahe.apply(lab[:, :, 0])
    current = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    
    # Step 4: Smart sharpening - edge-aware unsharp mask
    gaussian = cv2.GaussianBlur(current, (0, 0), 2.0)
    sharpened = cv2.addWeighted(current, 1.5, gaussian, -0.5, 0)
    
    # Step 5: Blend sharpened with original to avoid over-sharpening
    result = cv2.addWeighted(sharpened, 0.7, current, 0.3, 0)
    
    # Step 6: Final noise reduction pass
    result = cv2.bilateralFilter(result, 5, 35, 35)
    
    out = _cv_to_pil(result)
    return out


# ---------- Face detect & enhanced restoration ----------
_face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)


def detect_faces(pil_img):
    cv_img = _pil_to_cv(pil_img)
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    faces = _face_cascade.detectMultiScale(gray, 1.2, 5, minSize=(40, 40))
    return [{"x": int(x), "y": int(y), "w": int(w), "h": int(h)} for (x, y, w, h) in faces]


def restore_faces(pil_img, skin_smooth=50, eye_enhance=True):
    """Enhanced face restoration with better skin smoothing and detail preservation."""
    cv_img = _pil_to_cv(pil_img)
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    faces = _face_cascade.detectMultiScale(gray, 1.2, 5, minSize=(40, 40))
    out = cv_img.copy()
    
    for (x, y, w, h) in faces:
        # Expand ROI slightly for better blending
        pad = int(w * 0.1)
        x1 = max(0, x - pad)
        y1 = max(0, y - pad)
        x2 = min(cv_img.shape[1], x + w + pad)
        y2 = min(cv_img.shape[0], y + h + pad)
        
        roi = out[y1:y2, x1:x2].copy()
        
        # Step 1: Enhanced bilateral filter for skin smoothing (preserves edges)
        d = max(5, int(15 * (skin_smooth / 100)))
        sigma_color = 50 + int(skin_smooth * 0.5)
        sigma_space = 50 + int(skin_smooth * 0.5)
        smoothed = cv2.bilateralFilter(roi, d=d, sigmaColor=sigma_color, sigmaSpace=sigma_space)
        
        # Step 2: Apply a second pass with edge-preserving filter
        smoothed = cv2.edgePreservingFilter(smoothed, flags=1, sigma_s=40, sigma_r=0.4)
        
        # Step 3: Create a mask for face area (ellipse shape)
        mask = np.zeros((y2-y1, x2-x1), dtype=np.float32)
        center = ((x2-x1)//2, (y2-y1)//2)
        axes = ((x2-x1)//2 - pad//2, (y2-y1)//2 - pad//2)
        cv2.ellipse(mask, center, axes, 0, 0, 360, 1.0, -1)
        mask = cv2.GaussianBlur(mask, (21, 21), 0)
        mask = np.stack([mask] * 3, axis=-1)
        
        # Step 4: Blend smoothed with original using mask
        alpha = skin_smooth / 100
        roi_blend = (smoothed * mask * alpha + roi * (1 - mask * alpha)).astype(np.uint8)
        
        if eye_enhance:
            # Eye region enhancement (upper third of face)
            eye_h = (y2-y1) // 3
            eye_roi = roi_blend[0:eye_h, :]
            
            # Sharpen eyes
            kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]]) / 1.0
            sharp = cv2.filter2D(eye_roi, -1, kernel)
            
            # Apply CLAHE to eye region for better contrast
            lab = cv2.cvtColor(sharp, cv2.COLOR_BGR2LAB)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4))
            lab[:, :, 0] = clahe.apply(lab[:, :, 0])
            sharp = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
            
            roi_blend[0:eye_h, :] = cv2.addWeighted(sharp, 0.4, eye_roi, 0.6, 0)
        
        out[y1:y2, x1:x2] = roi_blend
    
    return _cv_to_pil(out), len(faces)


def blur_faces(pil_img, mode="gaussian"):
    cv_img = _pil_to_cv(pil_img)
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    faces = _face_cascade.detectMultiScale(gray, 1.2, 5, minSize=(40, 40))
    out = cv_img.copy()
    for (x, y, w, h) in faces:
        roi = out[y:y + h, x:x + w]
        if mode == "pixelate":
            small = cv2.resize(roi, (8, 8), interpolation=cv2.INTER_LINEAR)
            roi = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
        else:
            roi = cv2.GaussianBlur(roi, (51, 51), 0)
        out[y:y + h, x:x + w] = roi
    return _cv_to_pil(out), len(faces)


# ---------- Enhanced Denoise ----------
def denoise(pil_img, strength=50):
    """Enhanced denoising with multi-method approach."""
    cv_img = _pil_to_cv(pil_img)
    
    # Adaptive strength based on input
    h = max(3, int(strength / 8))  # luminance component
    hColor = max(3, int(strength / 10))  # color components
    
    # Step 1: Non-local means denoising (best quality, slower)
    denoised = cv2.fastNlMeansDenoisingColored(cv_img, None, h, hColor, 7, 21)
    
    # Step 2: Light bilateral filter to preserve edges after NLM
    if strength > 30:
        denoised = cv2.bilateralFilter(denoised, 5, 30, 30)
    
    # Step 3: Optional detail recovery for high strength
    if strength > 60:
        # Restore some high-frequency details
        detail = cv2.subtract(cv_img, cv2.GaussianBlur(cv_img, (5, 5), 0))
        denoised = cv2.add(denoised, (detail * 0.2).astype(np.uint8))
    
    return _cv_to_pil(denoised)


# ---------- Enhanced Sharpen ----------
def sharpen(pil_img, strength=50):
    """Enhanced sharpening with edge-aware processing."""
    cv_img = _pil_to_cv(pil_img)
    
    # Step 1: Create unsharp mask
    gaussian = cv2.GaussianBlur(cv_img, (0, 0), 2.0)
    
    # Step 2: Calculate sharpening amount based on strength
    amount = 0.5 + (strength / 100) * 1.5  # Range: 0.5 to 2.0
    
    sharpened = cv2.addWeighted(cv_img, 1 + amount, gaussian, -amount, 0)
    
    # Step 3: Edge preservation - blend less on flat areas
    if strength > 50:
        edges = cv2.Canny(cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY), 50, 150)
        edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)
        edges = cv2.GaussianBlur(edges, (5, 5), 0)
        edge_mask = edges / 255.0
        edge_mask = np.stack([edge_mask] * 3, axis=-1)
        
        # Sharpen more on edges, less on flat areas
        sharpened = (sharpened * edge_mask + cv_img * (1 - edge_mask) * 0.3 + sharpened * (1 - edge_mask) * 0.7).astype(np.uint8)
    
    return _cv_to_pil(sharpened)


def auto_white_balance(pil_img):
    """Enhanced auto white balance using gray world assumption."""
    cv_img = _pil_to_cv(pil_img)
    
    # Method 1: LAB-based correction
    result = cv2.cvtColor(cv_img, cv2.COLOR_BGR2LAB)
    avg_a = np.average(result[:, :, 1])
    avg_b = np.average(result[:, :, 2])
    result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
    result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] / 255.0) * 1.1)
    out = cv2.cvtColor(result, cv2.COLOR_LAB2BGR)
    
    # Method 2: Gray world complement
    b, g, r = cv2.split(out)
    avg_b, avg_g, avg_r = np.mean(b), np.mean(g), np.mean(r)
    avg_gray = (avg_b + avg_g + avg_r) / 3
    
    b = np.clip((b * (avg_gray / max(avg_b, 1))), 0, 255).astype(np.uint8)
    g = np.clip((g * (avg_gray / max(avg_g, 1))), 0, 255).astype(np.uint8)
    r = np.clip((r * (avg_gray / max(avg_r, 1))), 0, 255).astype(np.uint8)
    
    out = cv2.merge([b, g, r])
    
    return _cv_to_pil(out)


def color_correct(pil_img, brightness=1.0, contrast=1.0, saturation=1.0, vibrance=1.0):
    """Enhanced color correction with vibrance support."""
    img = pil_img.copy()
    
    if brightness != 1.0:
        img = ImageEnhance.Brightness(img).enhance(brightness)
    if contrast != 1.0:
        img = ImageEnhance.Contrast(img).enhance(contrast)
    if saturation != 1.0:
        img = ImageEnhance.Color(img).enhance(saturation)
    if vibrance != 1.0:
        # Vibrance: saturate less-saturated pixels more
        cv_img = _pil_to_cv(img)
        hsv = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV).astype(np.float32)
        
        # Calculate saturation increase factor (higher for low saturation pixels)
        sat = hsv[..., 1] / 255.0
        factor = vibrance * (1.0 - sat * 0.5)  # Less effect on already saturated pixels
        hsv[..., 1] = np.clip(hsv[..., 1] * factor, 0, 255)
        
        cv_img = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
        img = _cv_to_pil(cv_img)
    
    return img


def histogram_equalize(pil_img):
    """Enhanced HDR effect with tone mapping."""
    cv_img = _pil_to_cv(pil_img)
    
    # Step 1: Apply CLAHE to luminance
    ycc = cv2.cvtColor(cv_img, cv2.COLOR_BGR2YCrCb)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    ycc[:, :, 0] = clahe.apply(ycc[:, :, 0])
    enhanced = cv2.cvtColor(ycc, cv2.COLOR_YCrCb2BGR)
    
    # Step 2: Local contrast enhancement
    lab = cv2.cvtColor(enhanced, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    
    # Apply bilateral filter to create smooth version
    l_smooth = cv2.bilateralFilter(l, 9, 75, 75)
    
    # Enhance local contrast
    l_detail = cv2.subtract(l, l_smooth)
    l_enhanced = cv2.add(l, (l_detail * 0.5).astype(np.uint8))
    
    lab = cv2.merge([l_enhanced, a, b])
    enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    
    # Step 3: Saturation boost
    hsv = cv2.cvtColor(enhanced, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.15, 0, 255)
    enhanced = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    
    return _cv_to_pil(enhanced)


# ---------- Enhanced Old photo restoration ----------
def restore_old_photo(pil_img, scratch_removal=True, colorize=False, contrast_boost=True):
    """Enhanced old photo restoration with better scratch removal and inpainting."""
    cv_img = _pil_to_cv(pil_img)
    
    # Step 1: Adaptive denoising
    cv_img = cv2.fastNlMeansDenoisingColored(cv_img, None, 6, 6, 7, 21)
    
    if scratch_removal:
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        
        # Detect scratches using multiple methods
        # Method 1: Top-hat morphology
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, kernel)
        
        # Method 2: Black-hat for dark scratches
        blackhat = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, kernel)
        
        # Combine both
        scratches = cv2.add(tophat, blackhat)
        _, mask = cv2.threshold(scratches, 25, 255, cv2.THRESH_BINARY)
        
        # Dilate mask slightly for better inpainting
        mask = cv2.dilate(mask, np.ones((2, 2), np.uint8), iterations=1)
        
        # Use Navier-Stokes based inpainting (better quality)
        cv_img = cv2.inpaint(cv_img, mask, 5, cv2.INPAINT_NS)
        
        # Second pass with Telea for any remaining artifacts
        _, mask2 = cv2.threshold(cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY), 250, 255, cv2.THRESH_BINARY)
        if np.sum(mask2) > 0:
            cv_img = cv2.inpaint(cv_img, mask2, 3, cv2.INPAINT_TELEA)
    
    if contrast_boost:
        # Enhanced contrast restoration
        ycc = cv2.cvtColor(cv_img, cv2.COLOR_BGR2YCrCb)
        
        # Adaptive CLAHE
        clahe = cv2.createCLAHE(clipLimit=3.5, tileGridSize=(8, 8))
        ycc[:, :, 0] = clahe.apply(ycc[:, :, 0])
        
        cv_img = cv2.cvtColor(ycc, cv2.COLOR_YCrCb2BGR)
        
        # Color restoration for faded photos
        hsv = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[..., 1] = np.clip(hsv[..., 1] * 1.3, 0, 255)  # Boost saturation
        hsv[..., 2] = np.clip(hsv[..., 2] * 1.1, 0, 255)  # Slight brightness boost
        cv_img = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    
    if colorize:
        # Simple colorization using color mapping
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        
        # Apply a warm color map
        colored = cv2.applyColorMap(gray, cv2.COLORMAP_AUTUMN)
        
        # Blend with original for more natural look
        cv_img = cv2.addWeighted(colored, 0.35, cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), 0.65, 0)
    
    return _cv_to_pil(cv_img)


# ---------- Artistic ----------
def to_grayscale(pil_img):
    return ImageOps.grayscale(pil_img).convert("RGB")


def to_sepia(pil_img):
    cv_img = _pil_to_cv(pil_img)
    kernel = np.array([[0.272, 0.534, 0.131],
                       [0.349, 0.686, 0.168],
                       [0.393, 0.769, 0.189]])
    sep = cv2.transform(cv_img, kernel)
    sep = np.clip(sep, 0, 255).astype(np.uint8)
    return _cv_to_pil(sep)


def cartoonize(pil_img):
    cv_img = _pil_to_cv(pil_img)
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                  cv2.THRESH_BINARY, 9, 9)
    color = cv2.bilateralFilter(cv_img, 9, 250, 250)
    cartoon = cv2.bitwise_and(color, color, mask=edges)
    return _cv_to_pil(cartoon)


def pencil_sketch(pil_img):
    cv_img = _pil_to_cv(pil_img)
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    inv = 255 - gray
    blur = cv2.GaussianBlur(inv, (21, 21), 0)
    sketch = cv2.divide(gray, 255 - blur, scale=256)
    return _cv_to_pil(cv2.cvtColor(sketch, cv2.COLOR_GRAY2BGR))


# ---------- Quality scoring ----------
def quality_score(pil_img):
    """Enhanced composite quality 0-100 based on sharpness, contrast, noise."""
    cv_img = _pil_to_cv(pil_img)
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    
    # Sharpness via Laplacian variance
    lap = cv2.Laplacian(gray, cv2.CV_64F).var()
    sharpness = min(100, lap / 5)
    
    # Contrast via standard deviation
    contrast = min(100, gray.std() / 1.28)
    
    # Noise estimation (lower is better)
    noise = estimate_noise(gray)
    noise_score = max(0, 100 - noise * 2)
    
    # Weighted score
    score = (sharpness * 0.45 + contrast * 0.35 + noise_score * 0.20)
    
    return {
        "sharpness": round(sharpness, 2),
        "contrast": round(contrast, 2),
        "noise": round(noise_score, 2),
        "score": round(score, 2),
    }


def estimate_noise(gray_img):
    """Estimate noise level in an image using Laplacian."""
    H, W = gray_img.shape
    M = [[1, -2, 1], [-2, 4, -2], [1, -2, 1]]
    sigma = np.sum(np.sum(np.absolute(cv2.filter2D(gray_img, -1, np.array(M)))))
    sigma = sigma * np.sqrt(0.5 * np.pi) / (6 * (W-2) * (H-2))
    return sigma


# Public registry of enhancements
ENHANCEMENTS = {
    "upscale_2x": {"label": "Upscale 2x", "params": {"scale": 2}},
    "upscale_4x": {"label": "Upscale 4x", "params": {"scale": 4}},
    "upscale_8x": {"label": "Upscale 8x", "params": {"scale": 8}},
    "face_restore": {"label": "Face Restoration", "params": {"skin_smooth": 50}},
    "face_blur": {"label": "Face Blur (Privacy)", "params": {"mode": "gaussian"}},
    "denoise": {"label": "Smart Denoise", "params": {"strength": 50}},
    "sharpen": {"label": "Smart Sharpen", "params": {"strength": 50}},
    "auto_color": {"label": "Auto Color (AWB)", "params": {}},
    "color_correct": {"label": "Color Correction", "params": {"brightness": 1.1, "contrast": 1.1, "saturation": 1.1}},
    "old_photo": {"label": "Old Photo Restoration", "params": {"scratch_removal": True, "contrast_boost": True}},
    "hdr_effect": {"label": "HDR Effect", "params": {}},
    "grayscale": {"label": "Black & White", "params": {}},
    "sepia": {"label": "Sepia", "params": {}},
    "cartoon": {"label": "Cartoon", "params": {}},
    "sketch": {"label": "Pencil Sketch", "params": {}},
}


def apply_enhancement(input_path, enhancement_type, settings_dict):
    """Main dispatcher. Returns (PIL.Image, metadata)."""
    pil = _load_pil(input_path)
    s = settings_dict or {}
    meta = {"tier": gpu_manager.tier, "faces": 0}

    if enhancement_type.startswith("upscale_"):
        scale = int(s.get("scale") or enhancement_type.split("_")[1].rstrip("x"))
        out = upscale(pil, scale=scale)
    elif enhancement_type == "face_restore":
        out, n = restore_faces(pil, skin_smooth=s.get("skin_smooth", 50),
                               eye_enhance=s.get("eye_enhance", True))
        meta["faces"] = n
    elif enhancement_type == "face_blur":
        out, n = blur_faces(pil, mode=s.get("mode", "gaussian"))
        meta["faces"] = n
    elif enhancement_type == "denoise":
        out = denoise(pil, strength=s.get("strength", 50))
    elif enhancement_type == "sharpen":
        out = sharpen(pil, strength=s.get("strength", 50))
    elif enhancement_type == "auto_color":
        out = auto_white_balance(pil)
    elif enhancement_type == "color_correct":
        out = color_correct(pil,
                            brightness=s.get("brightness", 1.0),
                            contrast=s.get("contrast", 1.0),
                            saturation=s.get("saturation", 1.0),
                            vibrance=s.get("vibrance", 1.0))
    elif enhancement_type == "old_photo":
        out = restore_old_photo(pil,
                                scratch_removal=s.get("scratch_removal", True),
                                colorize=s.get("colorize", False),
                                contrast_boost=s.get("contrast_boost", True))
    elif enhancement_type == "hdr_effect":
        out = histogram_equalize(pil)
    elif enhancement_type == "grayscale":
        out = to_grayscale(pil)
    elif enhancement_type == "sepia":
        out = to_sepia(pil)
    elif enhancement_type == "cartoon":
        out = cartoonize(pil)
    elif enhancement_type == "sketch":
        out = pencil_sketch(pil)
    else:
        raise ValueError(f"Unknown enhancement: {enhancement_type}")

    meta["quality"] = quality_score(out)
    meta["input_size"] = list(pil.size)
    meta["output_size"] = list(out.size)
    return out, meta
