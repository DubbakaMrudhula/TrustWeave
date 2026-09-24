#!/usr/bin/env python3
import os
import random
import json
import uuid
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import qrcode
from faker import Faker

# Initialize Faker with Indian locale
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

def create_aadhaar_template():
    """Generates a blank Aadhaar card template image."""
    width, height = 1000, 600
    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Border
    draw.rectangle([10, 10, width-10, height-10], outline=(150, 150, 150), width=3)
    
    # Top Orange band
    draw.rectangle([13, 13, width-13, 60], fill=(234, 114, 30))
    # Bottom Green band
    draw.rectangle([13, height-60, width-13, height-13], fill=(5, 137, 51))
    
    # Headers
    title_font = get_font(22, bold=True)
    subtitle_font = get_font(14)
    draw.text((30, 22), "भारत सरकार", font=title_font, fill=(255, 255, 255))
    draw.text((width - 320, 22), "GOVERNMENT OF INDIA", font=title_font, fill=(255, 255, 255))
    
    # Bottom text
    draw.text((30, height - 45), "आधार - आम आदमी का अधिकार", font=get_font(20, bold=True), fill=(255, 255, 255))
    draw.text((width - 290, height - 42), "Aadhaar - Common Man's Right", font=get_font(16), fill=(255, 255, 255))
    
    # Photo placeholder box
    draw.rectangle([50, 120, 250, 360], fill=(240, 240, 240), outline=(200, 200, 200), width=2)
    draw.text((100, 230), "PHOTO", font=get_font(20, bold=True), fill=(180, 180, 180))
    
    # Card decorative background logo / seal (subtle watermark)
    draw.ellipse([width//2 - 100, height//2 - 100, width//2 + 100, height//2 + 100], fill=None, outline=(245, 245, 245), width=5)
    
    return img

def create_pan_template():
    """Generates a blank PAN card template image."""
    width, height = 1000, 600
    img = Image.new("RGB", (width, height), (225, 245, 240)) # Subtle light teal background
    draw = ImageDraw.Draw(img)
    
    # Border
    draw.rectangle([10, 10, width-10, height-10], outline=(0, 100, 80), width=3)
    
    # Header Green Band
    draw.rectangle([13, 13, width-13, 80], fill=(0, 102, 68))
    
    # Header texts
    header_font_large = get_font(20, bold=True)
    header_font_small = get_font(13)
    draw.text((30, 20), "आयकर विभाग", font=header_font_large, fill=(255, 220, 100))
    draw.text((30, 48), "INCOME TAX DEPARTMENT", font=header_font_large, fill=(255, 255, 255))
    
    draw.text((width - 250, 20), "भारत सरकार", font=header_font_large, fill=(255, 220, 100))
    draw.text((width - 250, 48), "GOVT. OF INDIA", font=header_font_large, fill=(255, 255, 255))
    
    # Photo Frame
    draw.rectangle([50, 120, 230, 340], fill=(230, 230, 230), outline=(0, 102, 68), width=2)
    draw.text((95, 220), "PHOTO", font=get_font(18, bold=True), fill=(160, 160, 160))
    
    # Signature Box
    draw.rectangle([50, 370, 230, 450], fill=(255, 255, 255), outline=(0, 102, 68), width=1)
    draw.text((80, 400), "SIGNATURE", font=get_font(14), fill=(200, 200, 200))
    
    # Standard field labels
    lbl_font = get_font(14, bold=True)
    draw.text((270, 120), "नाम / Name", font=lbl_font, fill=(0, 80, 60))
    draw.text((270, 195), "पिता का नाम / Father's Name", font=lbl_font, fill=(0, 80, 60))
    draw.text((270, 270), "जन्म तिथि / Date of Birth", font=lbl_font, fill=(0, 80, 60))
    draw.text((270, 345), "स्थायी खाता संख्या / Permanent Account Number", font=lbl_font, fill=(0, 80, 60))
    
    return img

def create_land_template():
    """Generates a blank Land Record Certificate template image."""
    width, height = 1000, 1400 # Vertical layout
    img = Image.new("RGB", (width, height), (255, 253, 245)) # Creamy paper color
    draw = ImageDraw.Draw(img)
    
    # Formal double borders
    draw.rectangle([15, 15, width-15, height-15], outline=(90, 60, 30), width=3)
    draw.rectangle([25, 25, width-25, height-25], outline=(90, 60, 30), width=1)
    
    # Government Stamp Paper Header
    draw.rectangle([40, 40, width-40, 250], fill=(235, 220, 200), outline=(150, 100, 50), width=2)
    
    # Stamp Details
    draw.text((width//2, 80), "GOVERNMENT OF TELANGANA", font=get_font(26, bold=True), fill=(80, 40, 0), anchor="mm")
    draw.text((width//2, 125), "REGISTRATION & STAMPS DEPARTMENT", font=get_font(20, bold=True), fill=(100, 50, 10), anchor="mm")
    draw.text((width//2, 180), "LAND RECORD MUTATION CERTIFICATE", font=get_font(22, bold=True), fill=(128, 0, 0), anchor="mm")
    
    # RS 100 Stamp circles
    draw.ellipse([80, 70, 210, 200], fill=(200, 180, 150), outline=(100, 50, 0), width=2)
    draw.text((145, 135), "₹ 100", font=get_font(24, bold=True), fill=(80, 40, 0), anchor="mm")
    
    draw.ellipse([width-210, 70, width-80, 200], fill=(200, 180, 150), outline=(100, 50, 0), width=2)
    draw.text((width-145, 135), "₹ 100", font=get_font(24, bold=True), fill=(80, 40, 0), anchor="mm")
    
    # Title Section
    draw.text((width//2, 290), "MUTATION / PATTA PASSBOOK EXTRACT", font=get_font(22, bold=True), fill=(0, 0, 100), anchor="mm")
    
    # Outer boundaries / Table border
    draw.line([50, 320, width-50, 320], fill=(120, 80, 40), width=2)
    
    # Left Details Section
    lbl_font = get_font(18, bold=True)
    draw.text((80, 350), "Document Details", font=get_font(20, bold=True), fill=(120, 60, 0))
    draw.line([80, 380, 300, 380], fill=(120, 60, 0), width=1)
    
    draw.text((80, 400), "Transaction ID / Parcel ID:", font=lbl_font, fill=(50, 50, 50))
    draw.text((80, 470), "District / Tehsil Office:", font=lbl_font, fill=(50, 50, 50))
    draw.text((80, 540), "Registered Property Owner:", font=lbl_font, fill=(50, 50, 50))
    draw.text((80, 610), "Co-Owner / Declarant Name:", font=lbl_font, fill=(50, 50, 50))
    
    # Plot Details Section
    draw.text((80, 700), "Land Parcel Attributes", font=get_font(20, bold=True), fill=(120, 60, 0))
    draw.line([80, 730, 300, 730], fill=(120, 60, 0), width=1)
    
    draw.text((80, 750), "Survey / Plot Number:", font=lbl_font, fill=(50, 50, 50))
    draw.text((80, 820), "Parcel Area (Sq. Yards):", font=lbl_font, fill=(50, 50, 50))
    draw.text((80, 890), "Registered Valuation (INR):", font=lbl_font, fill=(50, 50, 50))
    draw.text((80, 960), "Notarization Date:", font=lbl_font, fill=(50, 50, 50))
    draw.text((80, 1030), "Registry Book & Page:", font=lbl_font, fill=(50, 50, 50))
    
    # Signature of Tehsildar Placeholder
    draw.line([width-350, 1250, width-80, 1250], fill=(100, 100, 100), width=1)
    draw.text((width-215, 1270), "Tehsildar Signature & Seal", font=get_font(16), fill=(100, 100, 100), anchor="mm")
    
    # Circular watermark stamp placeholder
    draw.ellipse([width-320, 1020, width-120, 1220], fill=None, outline=(240, 200, 200), width=4)
    draw.text((width-220, 1120), "APPROVED", font=get_font(18, bold=True), fill=(240, 200, 200), anchor="mm")
    
    return img

def add_noise_photo(img, box):
    """Draws a synthetic dummy photo (gradient and noise patterns) in the box coordinates."""
    draw = ImageDraw.Draw(img)
    x1, y1, x2, y2 = box
    w = x2 - x1
    h = y2 - y1
    
    # Background gradient
    photo = Image.new("RGB", (w, h), (180, 200, 220))
    pdraw = ImageDraw.Draw(photo)
    
    # Simple abstract shoulder & head silhouette
    pdraw.ellipse([w//2 - w//3, h - h//3, w//2 + w//3, h + h//4], fill=(80, 90, 100))
    pdraw.ellipse([w//2 - w//5, h//2 - h//4, w//2 + w//5, h//2 + h//4], fill=(110, 120, 130))
    
    # Add subtle pixel noise for realism
    noise = np.random.normal(0, 5, (h, w, 3)).astype(np.int16)
    arr = np.array(photo, dtype=np.int16)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    photo_with_noise = Image.fromarray(arr)
    
    img.paste(photo_with_noise, (x1, y1))

def draw_handwritten_signature(img, box):
    """Draws a handwritten-like blue signature block in the box coordinates."""
    draw = ImageDraw.Draw(img)
    x1, y1, x2, y2 = box
    w = x2 - x1
    h = y2 - y1
    
    # Signature canvas
    sig_canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(sig_canvas)
    
    # Generate random spline points to represent a signature
    points = []
    curr_x = 15
    curr_y = h // 2
    points.append((curr_x, curr_y))
    
    for i in range(5):
        curr_x += random.randint(15, 30)
        curr_y += random.randint(-15, 15)
        curr_y = max(10, min(h - 10, curr_y))
        points.append((curr_x, curr_y))
        
    # Draw curved lines connecting points
    for i in range(len(points)-1):
        sdraw.line([points[i], points[i+1]], fill=(10, 30, 180, 220), width=random.randint(2, 3))
    
    img.paste(sig_canvas, (x1, y1), sig_canvas)

def generate_aadhaar_card(idx, output_dir):
    """Generates an original Aadhaar card with random fictional details."""
    img = create_aadhaar_template()
    draw = ImageDraw.Draw(img)
    
    # Generate content
    name = fake.name()
    dob_raw = fake.date_of_birth(minimum_age=18, maximum_age=80)
    dob = dob_raw.strftime("%d/%m/%Y")
    gender = random.choice(["Male", "Female"])
    aadhaar_num = f"{random.randint(2000, 9999)} {random.randint(1000, 9999)} {random.randint(1000, 9999)}"
    
    address_parts = [fake.building_number(), fake.street_name(), fake.city(), fake.state()]
    address = ", ".join(address_parts[:3])
    
    # Draw Photo
    add_noise_photo(img, [50, 120, 250, 360])
    
    # Font setups
    text_font = get_font(18)
    num_font = get_font(30, bold=True)
    
    # Field rendering and coordinates tracking
    # Padding and text sizing for bounding boxes
    name_box = [300, 148, 700, 178]
    dob_box = [300, 198, 550, 228]
    gender_box = [300, 248, 450, 278]
    address_box = [300, 298, 700, 348]
    id_box = [300, 380, 700, 420]
    
    # Draw text values
    draw.text((300, 150), f"Name: {name}", font=text_font, fill=(40, 40, 40))
    draw.text((300, 200), f"DOB: {dob}", font=text_font, fill=(40, 40, 40))
    draw.text((300, 250), f"Gender: {gender}", font=text_font, fill=(40, 40, 40))
    draw.text((300, 300), f"Address: {address}", font=text_font, fill=(40, 40, 40))
    draw.text((300, 380), aadhaar_num, font=num_font, fill=(0, 0, 0))
    
    # Generate and draw QR Code
    qr = qrcode.QRCode(version=1, box_size=5, border=1)
    qr.add_data(f"Aadhaar:{aadhaar_num.replace(' ','')}|Name:{name}|DOB:{dob}")
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").resize((200, 200))
    img.paste(qr_img, (740, 150))
    
    # Save image
    filename = f"aadhaar_{idx:05d}.png"
    filepath = os.path.join(output_dir, filename)
    img.save(filepath)
    
    # Record metadata
    meta = {
        "filename": filename,
        "type": "aadhaar",
        "fields": {
            "name": {"value": name, "box": name_box, "type": "text"},
            "dob": {"value": dob, "box": dob_box, "type": "text"},
            "gender": {"value": gender, "box": gender_box, "type": "text"},
            "address": {"value": address, "box": address_box, "type": "text"},
            "id": {"value": aadhaar_num, "box": id_box, "type": "text"},
            "photo": {"box": [50, 120, 250, 360], "type": "photo"},
            "qrcode": {"box": [740, 150, 940, 350], "type": "qrcode"}
        }
    }
    
    return meta

def generate_pan_card(idx, output_dir):
    """Generates an original PAN card with random fictional details."""
    img = create_pan_template()
    draw = ImageDraw.Draw(img)
    
    # Generate content
    name = fake.name().upper()
    father_name = fake.name_male().upper()
    dob_raw = fake.date_of_birth(minimum_age=18, maximum_age=80)
    dob = dob_raw.strftime("%d/%m/%Y")
    
    # PAN Card pattern: 5 uppercase letters, 4 digits, 1 uppercase letter
    pan_num = "".join(random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(5)) + \
              "".join(random.choice("0123456789") for _ in range(4)) + \
              random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    
    # Draw photo and signature
    add_noise_photo(img, [50, 120, 230, 340])
    draw_handwritten_signature(img, [50, 370, 230, 450])
    
    # Fonts
    val_font = get_font(18, bold=True)
    num_font = get_font(28, bold=True)
    
    # Boxes
    name_box = [270, 143, 700, 175]
    father_box = [270, 218, 700, 250]
    dob_box = [270, 293, 500, 325]
    id_box = [270, 373, 700, 415]
    
    # Draw values
    draw.text((270, 145), name, font=val_font, fill=(0, 0, 0))
    draw.text((270, 220), father_name, font=val_font, fill=(0, 0, 0))
    draw.text((270, 295), dob, font=val_font, fill=(0, 0, 0))
    draw.text((270, 375), pan_num, font=num_font, fill=(0, 0, 0))
    
    # QR Code
    qr = qrcode.QRCode(version=1, box_size=5, border=1)
    qr.add_data(f"PAN:{pan_num}|Name:{name}|Father:{father_name}|DOB:{dob}")
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").resize((180, 180))
    img.paste(qr_img, (750, 120))
    
    # Save
    filename = f"pan_{idx:05d}.png"
    filepath = os.path.join(output_dir, filename)
    img.save(filepath)
    
    # Record metadata
    meta = {
        "filename": filename,
        "type": "pan",
        "fields": {
            "name": {"value": name, "box": name_box, "type": "text"},
            "father_name": {"value": father_name, "box": father_box, "type": "text"},
            "dob": {"value": dob, "box": dob_box, "type": "text"},
            "id": {"value": pan_num, "box": id_box, "type": "text"},
            "photo": {"box": [50, 120, 230, 340], "type": "photo"},
            "signature": {"box": [50, 370, 230, 450], "type": "signature"},
            "qrcode": {"box": [750, 120, 930, 300], "type": "qrcode"}
        }
    }
    
    return meta

def generate_land_record(idx, output_dir):
    """Generates an original Land Record with random fictional details."""
    img = create_land_template()
    draw = ImageDraw.Draw(img)
    
    # Generate content
    parcel_id = f"TS-{random.randint(10,99)}-{random.randint(100000, 999999)}"
    office = f"Tehsil Office, {fake.city()}"
    owner = fake.name()
    co_owner = fake.name()
    survey_no = f"{random.randint(1, 999)}/{random.choice(['A','B','C','D','/1','/2'])}"
    area = f"{random.randint(500, 10000)}"
    val_num = random.randint(10, 200) * 100000
    valuation = f"₹ {val_num:,}"
    notary_date = fake.date_of_birth(minimum_age=1, maximum_age=15).strftime("%d/%m/%Y")
    registry_book = f"Vol {random.randint(1,250)}, Page {random.randint(1,500)}"
    
    # Fonts
    val_font = get_font(18, bold=True)
    
    # Boxes
    id_box = [380, 398, 900, 428]
    office_box = [380, 468, 900, 498]
    owner_box = [380, 538, 900, 568]
    co_owner_box = [380, 608, 900, 638]
    
    survey_box = [380, 748, 900, 778]
    area_box = [380, 818, 900, 848]
    val_box = [380, 888, 900, 918]
    notary_box = [380, 958, 900, 988]
    registry_box_coord = [380, 1028, 900, 1058]
    
    # Draw values
    draw.text((380, 400), parcel_id, font=val_font, fill=(0, 0, 0))
    draw.text((380, 470), office, font=val_font, fill=(0, 0, 0))
    draw.text((380, 540), owner, font=val_font, fill=(0, 0, 0))
    draw.text((380, 610), co_owner, font=val_font, fill=(0, 0, 0))
    
    draw.text((380, 750), survey_no, font=val_font, fill=(0, 0, 0))
    draw.text((380, 820), area, font=val_font, fill=(0, 0, 0))
    draw.text((380, 890), valuation, font=val_font, fill=(0, 0, 0))
    draw.text((380, 960), notary_date, font=val_font, fill=(0, 0, 0))
    draw.text((380, 1030), registry_book, font=val_font, fill=(0, 0, 0))
    
    # Draw a signature block at bottom
    draw_handwritten_signature(img, [width-320 if (width:=img.size[0]) else 680, 1190, 900, 1245])
    
    # Save
    filename = f"land_{idx:05d}.png"
    filepath = os.path.join(output_dir, filename)
    img.save(filepath)
    
    # Record metadata
    meta = {
        "filename": filename,
        "type": "land",
        "fields": {
            "parcel_id": {"value": parcel_id, "box": id_box, "type": "text"},
            "office": {"value": office, "box": office_box, "type": "text"},
            "name": {"value": owner, "box": owner_box, "type": "text"},
            "co_owner": {"value": co_owner, "box": co_owner_box, "type": "text"},
            "survey_no": {"value": survey_no, "box": survey_box, "type": "text"},
            "area": {"value": area, "box": area_box, "type": "text"},
            "valuation": {"value": valuation, "box": val_box, "type": "text"},
            "dob": {"value": notary_date, "box": notary_box, "type": "text"}, # Treat notary_date as DOB-field variant for tamper logic
            "registry_book": {"value": registry_book, "box": registry_box_coord, "type": "text"},
            "signature": {"box": [img.size[0]-320, 1190, img.size[0]-100, 1245], "type": "signature"}
        }
    }
    
    return meta

def run(num_originals=500, output_root="output"):
    """Creates the original dataset files and metadata registry."""
    orig_dir = os.path.join(output_root, "originals")
    os.makedirs(orig_dir, exist_ok=True)
    
    metadata = {}
    print(f"[*] Starting generation of {num_originals * 3} original documents...")
    
    for i in range(num_originals):
        # 1. Aadhaar-style
        a_meta = generate_aadhaar_card(i+1, orig_dir)
        metadata[a_meta["filename"]] = a_meta
        
        # 2. PAN-style
        p_meta = generate_pan_card(i+1, orig_dir)
        metadata[p_meta["filename"]] = p_meta
        
        # 3. Land Record
        l_meta = generate_land_record(i+1, orig_dir)
        metadata[l_meta["filename"]] = l_meta
        
        if (i+1) % 50 == 0 or (i+1) == num_originals:
            print(f"    [+] Generated {i+1}/{num_originals} card sets")
            
    # Save the metadata registry to disk
    meta_path = os.path.join(output_root, "originals_metadata.json")
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)
        
    print(f"[OK] Originals generation complete. Metadata saved to {meta_path}.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--num-originals", type=int, default=5, help="Number of originals per document type")
    parser.add_argument("--output", type=str, default="output", help="Output root directory")
    args = parser.parse_args()
    
    run(num_originals=args.num_originals, output_root=args.output)
