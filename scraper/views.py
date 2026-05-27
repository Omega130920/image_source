import os
import re
import json
import time  # Added for rate-limit throttling

from django.shortcuts import render
from django.http import JsonResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .image_scraper import source_and_save_product_image

@csrf_exempt
def automated_planogram_upload(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            
            product_id = data.get("product_id")
            barcode = data.get("barcode")
            product_name = data.get("product_name") 
            
            # 1. Grab raw string input from the user box (fallback to default)
            raw_folder = data.get("target_folder", "planogram_products").strip()
            
            # 2. SANITIZATION LAYER: Replace spaces with underscores and remove characters 
            # that aren't letters, numbers, underscores, or dashes.
            clean_folder = raw_folder.replace(" ", "_")
            clean_folder = re.sub(r'[^a-zA-Z0-9_-]', '', clean_folder)
            
            # If the input becomes totally empty after cleaning, use the default path
            if not clean_folder:
                clean_folder = "planogram_products"
            
            if not barcode or not product_name:
                return JsonResponse({"error": "Missing 'barcode' or 'product_name' in payload."}, status=400)
            
            time.sleep(2)
            
            # 3. Pass clean folder down to scraper pipeline
            relative_path = source_and_save_product_image(
                product_id=product_id, 
                barcode=barcode, 
                product_name=product_name,
                sub_folder=clean_folder
            )
            
            if relative_path:
                return JsonResponse({
                    "status": "success",
                    "barcode": barcode,
                    "saved_location": relative_path
                })
            else:
                return JsonResponse({
                    "status": "failed",
                    "barcode": barcode,
                    "error": f"Could not source image into /{clean_folder}."
                }, status=200)
                
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON data provided."}, status=400)
            
    return JsonResponse({"error": "Only POST requests are permitted on this endpoint."}, status=405)


# Render the Home Page dashboard
def home_view(request):
    return render(request, 'home.html')


# Render the Bulk Image Source entry field
def source_view(request):
    return render(request, 'source.html')


# Custom Media Asset Browser Explorer View
def media_directory_explorer(request, subfolder=""):
    """
    Safely navigates, audits, and surfaces directory elements inside MEDIA_ROOT.
    Prevents directory lookup index errors by compiling assets into a clean UI dashboard grid.
    """
    # Sanitize inputs to eliminate directory traversal vulnerability hacks
    safe_path = os.path.normpath(subfolder).replace('..', '')
    if safe_path == '.' or safe_path == '':
        safe_path = ""
        
    target_abs_path = os.path.join(settings.MEDIA_ROOT, safe_path)
    
    # Gracefully raise a standard 404 message if the targeted system directory doesn't exist yet
    if not os.path.exists(target_abs_path):
        raise Http404("The requested directory storage folder path could not be found.")
        
    all_entries = os.listdir(target_abs_path)
    directories = []
    files = []
    
    for entry in all_entries:
        # Avoid indexing system metadata files
        if entry.startswith('.'):
            continue
            
        is_dir = os.path.isdir(os.path.join(target_abs_path, entry))
        entry_relative_route = os.path.join(safe_path, entry).replace('\\', '/')
        
        entry_data = {
            'name': entry,
            'relative_path': entry_relative_route,
        }
        
        if is_dir:
            directories.append(entry_data)
        else:
            # Map valid accessible web asset URLs for asset links
            entry_data['url'] = os.path.join(settings.MEDIA_URL, entry_relative_route).replace('\\', '/')
            try:
                size_bytes = os.path.getsize(os.path.join(target_abs_path, entry))
                entry_data['size'] = f"{round(size_bytes / 1024, 1)} KB"
            except (OSError, OverflowError):
                entry_data['size'] = "—"
            files.append(entry_data)

    # Resolve parent navigation structure routes
    parent_path = ""
    if safe_path:
        parts = safe_path.split(os.sep)
        if len(parts) > 1:
            parent_path = "/".join(parts[:-1])

    context = {
        'current_folder_name': os.path.basename(target_abs_path) or "Core Media Root",
        'current_relative_path': safe_path,
        'parent_path': parent_path,
        'directories': sorted(directories, key=lambda x: x['name']),
        'files': sorted(files, key=lambda x: x['name']),
    }
    
    return render(request, 'media_explorer.html', context)

def games_view(request):
    return render(request, 'games.html')  # or 'source/games.html' depending on your templates folder structure

def mario_view(request):
    return render(request, 'supermario.html')