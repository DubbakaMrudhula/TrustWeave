#!/usr/bin/env python3
import os
import sys
import subprocess
import argparse
import random

def check_dependencies():
    """Checks and installs requirements if missing."""
    print("[*] Checking package dependencies...")
    try:
        import PIL
        import cv2
        import faker
        import pandas
        import numpy
        import qrcode
        print("[OK] All required libraries are available.")
    except ImportError:
        print("[!] Missing dependencies. Installing via pip...")
        try:
            # Locate requirements.txt relative to this script
            script_dir = os.path.dirname(os.path.abspath(__file__))
            req_path = os.path.join(script_dir, "requirements.txt")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_path])
            print("[OK] Dependencies installed successfully.")
        except Exception as e:
            print(f"[!] Failed to install dependencies automatically: {e}")
            print("[!] Please run: pip install pillow opencv-python faker pandas numpy qrcode")
            sys.exit(1)

def assign_splits(output_root):
    """
    Performs a data leakage-free train/val/test split by grouping on source_original.
    Appends the 'split' column to labels.csv.
    """
    csv_path = os.path.join(output_root, "labels.csv")
    if not os.path.exists(csv_path):
        print(f"[!] Labels file not found at {csv_path}. Cannot split.")
        return
        
    import pandas as pd
    df = pd.read_csv(csv_path)
    
    # Identify all unique source_original files
    unique_sources = list(df["source_original"].unique())
    random.shuffle(unique_sources)
    
    # Calculate cutoff counts
    total_sources = len(unique_sources)
    train_cutoff = int(0.70 * total_sources)
    val_cutoff = train_cutoff + int(0.15 * total_sources)
    
    train_sources = set(unique_sources[:train_cutoff])
    val_sources = set(unique_sources[train_cutoff:val_cutoff])
    test_sources = set(unique_sources[val_cutoff:])
    
    # Map each source to its split
    split_map = {}
    for src in train_sources:
        split_map[src] = "train"
    for src in val_sources:
        split_map[src] = "val"
    for src in test_sources:
        split_map[src] = "test"
        
    # Populate the split column
    df["split"] = df["source_original"].map(split_map)
    
    # Re-save the updated CSV
    df.to_csv(csv_path, index=False)
    print(f"[OK] Stratified/Group split completed. Updated {csv_path}.")
    
    # Print statistics
    print("\nDataset Distribution Statistics:")
    print("=================================")
    stats = df.groupby(["split", "forged"]).size().unstack(fill_value=0)
    print(stats)
    print("\nTampering Categories Representation:")
    print(df["tampering"].value_counts())

def main():
    parser = argparse.ArgumentParser(description="Synthetic Document Dataset Generator")
    parser.add_argument("--num-originals", type=int, default=5, 
                        help="Number of original files to generate per document type (Aadhaar, PAN, Land Record)")
    parser.add_argument("--ratio", type=int, default=5, 
                        help="Number of tampered copies to generate per original file")
    parser.add_argument("--full", action="store_true", 
                        help="Generate the full dataset (500 originals per type, ratio of 5, total 9,000 images)")
    parser.add_argument("--output", type=str, default="output", 
                        help="Directory to save the generated dataset")
    args = parser.parse_args()
    
    # Ensure dependencies are available
    check_dependencies()
    
    # Set scale
    num_originals = args.num_originals
    ratio = args.ratio
    if args.full:
        num_originals = 500
        ratio = 5
        print(f"[!] Full scale requested: generating 3 types x 500 = 1500 originals, and 7500 tampered copies (Total 9000 images).")
    else:
        print(f"[*] Standard scale requested: generating 3 types x {num_originals} = {num_originals*3} originals, and {num_originals*3*ratio} tampered copies (Total {num_originals*3 * (ratio + 1)} images).")
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_root = os.path.join(script_dir, args.output)
    
    # Setup subdirectories
    os.makedirs(os.path.join(output_root, "originals"), exist_ok=True)
    os.makedirs(os.path.join(output_root, "tampered"), exist_ok=True)
    os.makedirs(os.path.join(output_root, "masks"), exist_ok=True)
    
    # Add script dir to sys.path so we can import helper modules directly
    sys.path.append(script_dir)
    import generate_originals
    import generate_tampered
    
    # Step 1: Generate original documents
    print("\n--- Phase 1: Generating Original Documents ---")
    generate_originals.run(num_originals=num_originals, output_root=output_root)
    
    # Step 2: Generate tampered documents and masks
    print("\n--- Phase 2: Generating Tampered Copies & Forgery Masks ---")
    generate_tampered.run(num_tampered_per_original=ratio, output_root=output_root)
    
    # Step 3: Apply train/val/test splits
    print("\n--- Phase 3: Applying Dataset Splits (Train/Val/Test) ---")
    assign_splits(output_root)
    
    print("\n[SUCCESS] Synthetic document dataset has been generated successfully!")
    print(f"Dataset files are saved at: {output_root}")
    print(f"Originals: {os.path.join(output_root, 'originals')}")
    print(f"Tampered:  {os.path.join(output_root, 'tampered')}")
    print(f"Masks:     {os.path.join(output_root, 'masks')}")
    print(f"Registry:  {os.path.join(output_root, 'labels.csv')}")

if __name__ == "__main__":
    main()
