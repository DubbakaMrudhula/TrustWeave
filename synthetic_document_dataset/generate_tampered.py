#!/usr/bin/env python3
import os
import random
import json
import uuid
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import qrcode
from faker import Faker

# Initialize Faker
fake = Faker("en_IN")

# Standard Windows Font helper
def get_font(size=18, bold=False):
    font_name = "arialbd.ttf" if bold else "arial.ttf"
    try:
        return ImageFont.truetype(os.path.join("C:\\Windows\\Fonts", font_name), size)
    except IOError:
        try:
            return ImageFont.truetype(font_name, size)
        except IOError:
            return ImageFont.load_default()

def get_background_color(img, box):
    """Samples the background color near the bounding box to create an invisible patch."""
    w, h = img.size
    x1, y1, x2, y2 = box
    
    # Sample a 10px strip just above the box
    sample_y1 = max(0, y1 - 10)
    sample_y2 = y1
    if sample_y2 - sample_y1 > 0:
        crop_area = img.crop((x1, sample_y1, x2, sample_y2))
        avg_color = np.array(crop_area).mean(axis=(0, 1))
        return tuple(map(int, avg_color))
    return (255, 255, 255) # Default to white if at the very top

def add_noise_photo(img, box):
    """Pastes a different noisy photo over the photo frame."""
    x1, y1, x2, y2 = box
    w = x2 - x1
    h = y2 - y1
    
    photo = Image.new("RGB", (w, h), (random.randint(150, 220), random.randint(150, 220), random.randint(150, 220)))
    pdraw = ImageDraw.Draw(photo)
    pdraw.ellipse([w//2 - w//3, h - h//3, w//2 + w//3, h + h//4], fill=(random.randint(30, 70), random.randint(30, 70), random.randint(30, 70)))
    pdraw.ellipse([w//2 - w//5, h//2 - h//4, w//2 + w//5, h//2 + h//4], fill=(random.randint(80, 120), random.randint(80, 120), random.randint(80, 120)))
    
    # Add noise
    noise = np.random.normal(0, 10, (h, w, 3)).astype(np.int16)
    arr = np.array(photo, dtype=np.int16)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    photo_with_noise = Image.fromarray(arr)
    
    img.paste(photo_with_noise, (x1, y1))

def draw_handwritten_signature(img, box):
    """Draws a new signature curve in the box coordinates."""
    x1, y1, x2, y2 = box
    w = x2 - x1
    h = y2 - y1
    
    sig_canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(sig_canvas)
    
    points = []
    curr_x = 10
    curr_y = h // 2
    points.append((curr_x, curr_y))
    
    for i in range(7):
        curr_x += random.randint(10, 25)
        curr_y += random.randint(-20, 20)
        curr_y = max(5, min(h - 5, curr_y))
        points.append((curr_x, curr_y))
        
    for i in range(len(points)-1):
        sdraw.line([points[i], points[i+1]], fill=(20, 20, 220, 255), width=random.randint(2, 3))
    
    img.paste(sig_canvas, (x1, y1), sig_canvas)

def apply_image_variations(img_np, variation_type="none"):
    """Applies realistic image degradation and scan variations using OpenCV."""
    if variation_type == "none":
        return img_np
        
    h, w, c = img_np.shape
    out = img_np.copy()
    
    if variation_type in ["blur", "print_scan"]:
        # Gaussian blur (defocus / lens blur)
        kernel_size = random.choice([3, 5])
        out = cv2.GaussianBlur(out, (kernel_size, kernel_size), 0)
        
    if variation_type in ["noise", "print_scan"]:
        # Gaussian sensor noise
        noise = np.random.normal(0, random.randint(5, 15), out.shape).astype(np.float32)
        out = np.clip(out.astype(np.float32) + noise, 0, 255).astype(np.uint8)
        
    if variation_type in ["rotation", "print_scan"]:
        # Slight rotation/translation (skewed scan)
        angle = random.uniform(-1.5, 1.5)
        tx = random.randint(-4, 4)
        ty = random.randint(-4, 4)
        
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
        M[0, 2] += tx
        M[1, 2] += ty
        
        # Determine background fill color from top-left corner
        bg_color = [int(x) for x in img_np[5, 5]]
        out = cv2.warpAffine(out, M, (w, h), borderValue=bg_color)
        
    if variation_type in ["brightness", "print_scan"]:
        # Brightness and contrast adjustments
        alpha = random.uniform(0.9, 1.1)  # contrast
        beta = random.randint(-15, 15)   # brightness
        out = cv2.convertScaleAbs(out, alpha=alpha, beta=beta)
        
    return out

def run_jpeg_compression(filepath, quality=60):
    """Re-saves an image with high JPEG compression to introduce artifacts."""
    img = cv2.imread(filepath)
    # Save as temporary jpg
    temp_jpg = filepath.replace(".png", "_temp.jpg")
    cv2.imwrite(temp_jpg, img, [cv2.IMWRITE_JPEG_QUALITY, quality])
    
    # Read back and save over original png
    compressed = cv2.imread(temp_jpg)
    cv2.imwrite(filepath, compressed)
    
    # Clean up temp
    if os.path.exists(temp_jpg):
        os.remove(temp_jpg)

def tamper_document(original_path, metadata, tamper_class, output_path, mask_path):
    """
    Loads original document image, modifies it according to tamper_class,
    creates the binary mask, applies variations, and saves the results.
    """
    img = Image.open(original_path)
    draw = ImageDraw.Draw(img)
    
    mask = Image.new("L", img.size, 0)
    mask_draw = ImageDraw.Draw(mask)
    
    doc_type = metadata["type"]
    fields = metadata["fields"]
    
    # Handle stamp coordinate helper for Land Documents
    # (Approved circular stamp is centered at width-220, 1120 with radius 100)
    stamp_box = [img.size[0]-320, 1020, img.size[0]-120, 1220]
    
    applied_tamper_name = "None"
    
    # Determine what to tamper based on classes
    if tamper_class == "Name Changed" and "name" in fields:
        applied_tamper_name = "Name Changed"
        box = fields["name"]["box"]
        bg_color = get_background_color(img, box)
        
        # Patch text
        draw.rectangle(box, fill=bg_color)
        mask_draw.rectangle(box, fill=255)
        
        # Render new name
        new_name = fake.name()
        if doc_type == "pan":
            new_name = new_name.upper()
        draw.text((box[0], box[1]), f"Name: {new_name}" if doc_type == "aadhaar" else new_name, font=get_font(18, bold=(doc_type=="pan" or doc_type=="land")), fill=(0,0,0))
        
    elif tamper_class == "Date of Birth Changed" and "dob" in fields:
        applied_tamper_name = "Date of Birth Changed"
        box = fields["dob"]["box"]
        bg_color = get_background_color(img, box)
        
        # Patch text
        draw.rectangle(box, fill=bg_color)
        mask_draw.rectangle(box, fill=255)
        
        # Render new DOB
        new_dob = fake.date_of_birth(minimum_age=18, maximum_age=80).strftime("%d/%m/%Y")
        draw.text((box[0], box[1]), f"DOB: {new_dob}" if doc_type == "aadhaar" else new_dob, font=get_font(18, bold=(doc_type=="pan" or doc_type=="land")), fill=(0,0,0))
        
    elif tamper_class == "Address Modified" and "address" in fields:
        applied_tamper_name = "Address Modified"
        box = fields["address"]["box"]
        bg_color = get_background_color(img, box)
        
        draw.rectangle(box, fill=bg_color)
        mask_draw.rectangle(box, fill=255)
        
        new_address = ", ".join([fake.building_number(), fake.street_name(), fake.city()])
        draw.text((box[0], box[1]), f"Address: {new_address}", font=get_font(18), fill=(40,40,40))
        
    elif tamper_class == "Photograph Replaced" and "photo" in fields:
        applied_tamper_name = "Photo Replaced"
        box = fields["photo"]["box"]
        mask_draw.rectangle(box, fill=255)
        add_noise_photo(img, box)
        
    elif tamper_class == "Signature Changed" and "signature" in fields:
        applied_tamper_name = "Signature Changed"
        box = fields["signature"]["box"]
        bg_color = get_background_color(img, box)
        
        draw.rectangle(box, fill=bg_color)
        mask_draw.rectangle(box, fill=255)
        draw_handwritten_signature(img, box)
        
    elif tamper_class == "QR Code Replaced" and "qrcode" in fields:
        applied_tamper_name = "QR Code Replaced"
        box = fields["qrcode"]["box"]
        mask_draw.rectangle(box, fill=255)
        
        # Generate new random QR code
        qr = qrcode.QRCode(version=1, box_size=5, border=1)
        qr.add_data(f"MismatchedData:{uuid.uuid4()}")
        qr.make(fit=True)
        w_box = box[2] - box[0]
        h_box = box[3] - box[1]
        qr_img = qr.make_image(fill_color="black", back_color="white").resize((w_box, h_box))
        img.paste(qr_img, (box[0], box[1]))
        
    elif tamper_class == "Stamp Removed" and doc_type == "land":
        applied_tamper_name = "Stamp Removed"
        # Fill the seal/stamp watermark with cream paper background
        bg_color = (255, 253, 245)
        draw.rectangle(stamp_box, fill=bg_color)
        mask_draw.rectangle(stamp_box, fill=255)
        
    elif tamper_class == "Stamp Moved" and doc_type == "land":
        applied_tamper_name = "Stamp Moved"
        bg_color = (255, 253, 245)
        
        # Erase old stamp
        draw.rectangle(stamp_box, fill=bg_color)
        mask_draw.rectangle(stamp_box, fill=255)
        
        # Draw new stamp shifted left by 200px
        new_stamp_box = [stamp_box[0] - 200, stamp_box[1] - 100, stamp_box[2] - 200, stamp_box[3] - 100]
        draw.ellipse(new_stamp_box, fill=None, outline=(240, 200, 200), width=4)
        draw.text((new_stamp_box[0] + 100, new_stamp_box[1] + 100), "APPROVED", font=get_font(18, bold=True), fill=(240, 200, 200), anchor="mm")
        mask_draw.rectangle(new_stamp_box, fill=255)
        
    elif tamper_class == "Mixed Tampering":
        applied_tamper_name = "Mixed Tampering"
        # Replaces Photo and Name (or Signature)
        if "photo" in fields:
            box_photo = fields["photo"]["box"]
            add_noise_photo(img, box_photo)
            mask_draw.rectangle(box_photo, fill=255)
            
        if "name" in fields:
            box_name = fields["name"]["box"]
            bg_color = get_background_color(img, box_name)
            draw.rectangle(box_name, fill=bg_color)
            mask_draw.rectangle(box_name, fill=255)
            
            new_name = fake.name()
            if doc_type == "pan":
                new_name = new_name.upper()
            draw.text((box_name[0], box_name[1]), f"Name: {new_name}" if doc_type == "aadhaar" else new_name, font=get_font(18, bold=(doc_type=="pan" or doc_type=="land")), fill=(0,0,0))
            
    elif tamper_class in ["Compression Artifacts", "Print-scan simulation"]:
        applied_tamper_name = tamper_class
        # Create a minor tampering (e.g. modify ID or Name) so it is a valid forgery with a mask
        choice_field = "id" if "id" in fields else "name"
        box = fields[choice_field]["box"]
        bg_color = get_background_color(img, box)
        
        draw.rectangle(box, fill=bg_color)
        mask_draw.rectangle(box, fill=255)
        
        new_val = "".join(str(random.randint(0,9)) for _ in range(12)) if doc_type == "aadhaar" else fake.name()
        if doc_type == "pan" and choice_field == "name":
            new_val = new_val.upper()
        draw.text((box[0], box[1]), new_val, font=get_font(18, bold=True), fill=(0,0,0))

    # Convert to OpenCV numpy array to apply variations
    img_np = np.array(img)
    
    # Choose variance/degradation type
    var_type = "none"
    if tamper_class == "Print-scan simulation":
        var_type = "print_scan"
    elif tamper_class == "Compression Artifacts":
        var_type = "blur" # and then we save with low JPEG quality
    else:
        # Standard random variations for realism
        var_type = random.choice(["blur", "noise", "rotation", "brightness", "none"])
        
    modified_np = apply_image_variations(img_np, var_type)
    
    # Save image & mask
    final_img = Image.fromarray(modified_np)
    final_img.save(output_path)
    mask.save(mask_path)
    
    # Apply JPEG compression quality loss specifically if requested
    if tamper_class == "Compression Artifacts":
        run_jpeg_compression(output_path, quality=random.randint(15, 30))
    elif tamper_class == "Print-scan simulation":
        run_jpeg_compression(output_path, quality=random.randint(40, 60))
    elif random.random() < 0.3: # Randomly compress other images for variation
        run_jpeg_compression(output_path, quality=random.randint(70, 90))
        
    return applied_tamper_name

def run(num_tampered_per_original=5, output_root="output"):
    """Reads originals and creates the tampered dataset, masks, and metadata rows."""
    orig_dir = os.path.join(output_root, "originals")
    tamp_dir = os.path.join(output_root, "tampered")
    mask_dir = os.path.join(output_root, "masks")
    
    os.makedirs(tamp_dir, exist_ok=True)
    os.makedirs(mask_dir, exist_ok=True)
    
    meta_path = os.path.join(output_root, "originals_metadata.json")
    if not os.path.exists(meta_path):
        print(f"[!] Original metadata file not found at {meta_path}. Run generate_originals.py first.")
        return
        
    with open(meta_path, "r") as f:
        metadata = json.load(f)
        
    labels = []
    
    # Define possible tampering classes for each document type
    tamper_classes_base = [
        "Name Changed",
        "Date of Birth Changed",
        "Photograph Replaced",
        "QR Code Replaced",
        "Mixed Tampering",
        "Compression Artifacts",
        "Print-scan simulation"
    ]
    
    print(f"[*] Starting tampering generation from originals...")
    
    count = 0
    total_originals = len(metadata)
    
    # Keep track of generated images index
    img_idx = 1
    
    # First: record original files in labels list as forged = 0
    for filename, item in metadata.items():
        labels.append({
            "image": filename,
            "document": item["type"],
            "forged": 0,
            "tampering": "None",
            "source_original": filename
        })
        
        # For each original, generate several tampered versions
        for t in range(num_tampered_per_original):
            # Select classes based on document type support
            classes_available = list(tamper_classes_base)
            if item["type"] == "aadhaar":
                classes_available.append("Address Modified")
            elif item["type"] == "pan":
                classes_available.append("Signature Changed")
            elif item["type"] == "land":
                classes_available.append("Signature Changed")
                classes_available.append("Stamp Removed")
                classes_available.append("Stamp Moved")
                # Aadhaar/PAN specific classes to remove for Land
                if "QR Code Replaced" in classes_available:
                    classes_available.remove("QR Code Replaced")
                if "Photograph Replaced" in classes_available:
                    classes_available.remove("Photograph Replaced")
                    
            chosen_class = random.choice(classes_available)
            
            orig_filepath = os.path.join(orig_dir, filename)
            
            # Format output filename
            tamp_filename = f"forged_{img_idx:05d}.png"
            tamp_filepath = os.path.join(tamp_dir, tamp_filename)
            mask_filepath = os.path.join(mask_dir, tamp_filename)
            
            # Perform tampering
            applied_class = tamper_document(orig_filepath, item, chosen_class, tamp_filepath, mask_filepath)
            
            labels.append({
                "image": tamp_filename,
                "document": item["type"],
                "forged": 1,
                "tampering": applied_class,
                "source_original": filename
            })
            
            img_idx += 1
            
        count += 1
        if count % 20 == 0 or count == total_originals:
            print(f"    [+] Processed {count}/{total_originals} original source files")
            
    # Save the labels.csv file
    import pandas as pd
    df = pd.DataFrame(labels)
    csv_path = os.path.join(output_root, "labels.csv")
    df.to_csv(csv_path, index=False)
    
    print(f"[OK] Tampering generation complete. Dataset labels saved to {csv_path}.")
    print(f"     Total original images: {total_originals}")
    print(f"     Total tampered images: {img_idx - 1}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--ratio", type=int, default=5, help="Number of tampered copies per original")
    parser.add_argument("--output", type=str, default="output", help="Output root directory")
    args = parser.parse_args()
    
    run(num_tampered_per_original=args.ratio, output_root=args.output)
