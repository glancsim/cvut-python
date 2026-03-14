#!/usr/bin/env python3
"""
Skript pro změnu velikosti všech obrázků ve složce na stejnou výšku.
Zachovává poměr stran.
"""

import os
import sys
from PIL import Image

def resize_images(folder_path, target_height, output_folder=None):
    """
    Změní velikost všech obrázků ve složce na zadanou výšku.
    
    Args:
        folder_path: Cesta ke složce s obrázky
        target_height: Cílová výška v pixelech
        output_folder: Volitelná výstupní složka (pokud None, přepíše původní)
    """
    
    # Podporované formáty
    supported_formats = ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp')
    
    # Kontrola existence složky
    if not os.path.exists(folder_path):
        print(f"Chyba: Složka '{folder_path}' neexistuje!")
        return
    
    # Vytvoření výstupní složky, pokud je zadána
    if output_folder:
        os.makedirs(output_folder, exist_ok=True)
    
    # Zpracování všech obrázků
    processed = 0
    skipped = 0
    
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(supported_formats):
            filepath = os.path.join(folder_path, filename)
            
            try:
                # Načtení obrázku
                img = Image.open(filepath)
                original_size = img.size
                
                # Výpočet nové šířky pro zachování poměru stran
                ratio = target_height / img.height
                new_width = int(img.width * ratio)
                
                # Změna velikosti
                resized = img.resize((new_width, target_height), Image.Resampling.LANCZOS)
                
                # Uložení
                if output_folder:
                    output_path = os.path.join(output_folder, filename)
                else:
                    output_path = filepath
                
                resized.save(output_path, quality=95)
                
                print(f"✓ {filename}: {original_size[0]}x{original_size[1]} → {new_width}x{target_height}")
                processed += 1
                
            except Exception as e:
                print(f"✗ Chyba při zpracování {filename}: {e}")
                skipped += 1
    
    print(f"\nHotovo! Zpracováno: {processed}, Přeskočeno: {skipped}")


if __name__ == "__main__":
    # Příklad použití
    if len(sys.argv) < 3:
        print("Použití: python3 resize_images.py <cesta_ke_slozce> <vyska_v_pixelech> [vystupni_slozka]")
        print("\nPříklad:")
        print("  python3 resize_images.py ./moje_obrazky 800")
        print("  python3 resize_images.py ./moje_obrazky 800 ./zmensene")
        sys.exit(1)
    
    folder = sys.argv[1]
    height = int(sys.argv[2])
    output = sys.argv[3] if len(sys.argv) > 3 else None
    
    resize_images(folder, height, output)