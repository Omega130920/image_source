import os
import glob
from io import BytesIO
from PIL import Image, ImageChops

# --- SETUP DIRECTORY TARGET PATH ---
# Set this to the location where your images are currently saved.
# Using a raw string (r"path") handles Windows backslashes seamlessly.
TARGET_IMAGE_DIRECTORY = r"C:\Users\Admin\Desktop\Image_source\media\planogram_products"


def apply_strict_product_snip(file_path, padding=0):
    """
    Performs an ultra-tight bounding box crop directly on a localized file.
    Leaves absolute zero white margins on the edges.
    """
    try:
        # Load image asset and safely force RGBA layout configuration
        image = Image.open(file_path).convert("RGBA")
        
        # Build white canvas mask matching image dimensions
        bg = Image.new(image.mode, image.size, (255, 255, 255, 255))
        
        # Generate absolute channel pixel difference map
        diff = ImageChops.difference(image, bg)
        
        # Explicit bitmask: isolate any non-pure white pixels completely
        threshold = 1
        diff_mask = diff.point(lambda p: 255 if p >= threshold else 0).convert("L")
        
        # Pull boundary boxes
        bbox = diff_mask.getbbox()
        
        if bbox:
            # Cut boundaries tightly
            left = max(0, bbox[0] - padding)
            top = max(0, bbox[1] - padding)
            right = min(image.size[0], bbox[2] + padding)
            bottom = min(image.size[1], bbox[3] + padding)
            
            cropped_image = image.crop((left, top, right, bottom))
            return cropped_image
    except Exception as e:
        print(f"❌ Read/Process failed on asset: {os.path.basename(file_path)} | Error: {e}")
    return None


def run_bulk_cropping_pipeline():
    """
    Scans the target directory, processes all target loose PNG images,
    saves the newly snipped layout variants, and clears old iterations safely.
    """
    if not os.path.exists(TARGET_IMAGE_DIRECTORY):
        print(f"❌ Execution Halted: Target directory path does not exist:\n'{TARGET_IMAGE_DIRECTORY}'")
        return

    # Gather matching image paths
    image_paths = glob.glob(os.path.join(TARGET_IMAGE_DIRECTORY, "*.png"))
    total_files = len(image_paths)
    
    if total_files == 0:
        print(f"ℹ️ No PNG images found inside target container directory:\n{TARGET_IMAGE_DIRECTORY}")
        return

    print(f"🚀 Found {total_files} assets to process inside: {TARGET_IMAGE_DIRECTORY}\n" + "-"*65)
    processed_count = 0

    for current_file_path in image_paths:
        processed_count += 1
        file_name = os.path.basename(current_file_path)
        
        # Skips safety loop variations if the script was run partially before
        if "_tight_temp" in file_name:
            continue

        print(f"[{processed_count}/{total_files}] Processing: {file_name}...")
        
        # Run tight clipping algorithm
        snipped_bitmap = apply_strict_product_snip(current_file_path, padding=0)
        
        if snipped_bitmap:
            # Generate safe temporary out-path file string
            temp_path = current_file_path.replace(".png", "_tight_temp.png")
            
            # Save the tight crop as an alpha-preserving PNG layout
            snipped_bitmap.save(temp_path, "PNG")
            
            # Atomic file replacement verification guard
            if os.path.exists(temp_path):
                os.remove(current_file_path)
                os.rename(temp_path, current_file_path)
            else:
                print(f"⚠️ Warning: Could not complete swap routine verification on {file_name}")

    print("-" * 65 + f"\n🎉 Completed bulk processing! {total_files} product images are now tightly cropped.")

if __name__ == "__main__":
    run_bulk_cropping_pipeline()