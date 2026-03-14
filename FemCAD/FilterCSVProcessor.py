import json
import pandas as pd
from collections import defaultdict
import csv

class FilterCSVProcessor:
    def __init__(self, file_path):
        self.file_path = file_path
        self.data = []
        self.empty_line_positions = []  # Pozice prázdných řádků
        self.original_structure = []  # Celá původní struktura
        self.load_data()
    
    def load_data(self):
        """Načte a parsuje JSON data z CSV souboru a zachová pozice prázdných řádků"""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()
            
            # Zpracujeme každý řádek a zapamatujeme si strukturu
            for i, line in enumerate(lines):
                stripped_line = line.strip()
                
                if i == 0:  # Header
                    self.original_structure.append({'type': 'header', 'content': stripped_line, 'index': i})
                elif not stripped_line or stripped_line == '"':  # Prázdný řádek
                    self.original_structure.append({'type': 'empty', 'content': '', 'index': i})
                    self.empty_line_positions.append(i)
                else:  # Datový řádek
                    try:
                        # Vyčistíme řádek od CSV escapování
                        clean_line = self._clean_json_line(stripped_line)
                        json_obj = json.loads(clean_line)
                        
                        # Převedeme string pole na array
                        json_obj = self._convert_strings_to_arrays(json_obj)
                        
                        self.data.append(json_obj)
                        self.original_structure.append({
                            'type': 'data', 
                            'content': json_obj, 
                            'index': i,
                            'data_index': len(self.data) - 1
                        })
                    except json.JSONDecodeError as e:
                        print(f"Chyba při parsování řádku {i+1}: {e}")
                        # I chybné řádky si zapamatujeme
                        self.original_structure.append({
                            'type': 'error', 
                            'content': stripped_line, 
                            'index': i
                        })
                    except Exception as e:
                        print(f"Obecná chyba na řádku {i+1}: {e}")
            
            print(f"Načteno {len(lines)} řádků celkem")
            print(f"Úspěšně parsováno {len(self.data)} JSON objektů")
            print(f"Nalezeno {len(self.empty_line_positions)} prázdných řádků na pozicích: {self.empty_line_positions[:10]}{'...' if len(self.empty_line_positions) > 10 else ''}")
        
        except FileNotFoundError:
            print(f"Soubor {self.file_path} nebyl nalezen")
        except Exception as e:
            print(f"Chyba při načítání souboru: {e}")
    
    def _convert_strings_to_arrays(self, json_obj):
        """Převede string hodnoty v určitých polích na pole s jedním stringem"""
        fields_to_convert = ['coatingName', 'materialName']  # Můžeš přidat další pole
        
        for field in fields_to_convert:
            if field in json_obj and isinstance(json_obj[field], str):
                json_obj[field] = [json_obj[field]]
        
        return json_obj
    
    def _clean_json_line(self, line):
        """Vyčistí řádek pro JSON parsing"""
        # Odstraníme vnější uvozovky
        if line.startswith('"') and line.endsWith('"'):
            line = line[1:-1]
        
        # Nahradíme escapované uvozovky
        line = line.replace('""', '"')
        
        # Nahradíme single quotes za double quotes pro validní JSON
        line = line.replace("'", '"')
        
        return line
    
    def get_materials_summary(self):
        """Vrátí souhrn všech materiálů (podporuje pole)"""
        materials = {}
        for item in self.data:
            material_field = item.get('materialName', ['Unknown'])
            
            # Pokud je materialName pole
            if isinstance(material_field, list):
                for material in material_field:
                    if material not in materials:
                        materials[material] = 0
                    materials[material] += 1
            # Pokud je materialName string (pro kompatibilitu)
            elif isinstance(material_field, str):
                if material_field not in materials:
                    materials[material_field] = 0
                materials[material_field] += 1
        
        return dict(sorted(materials.items()))
    
    def get_coatings_summary(self):
        """Vrátí souhrn všech povrchových úprav"""
        coatings = {}
        for item in self.data:
            coating_field = item.get('coatingName', [])
            
            # Pokud je coatingName pole
            if isinstance(coating_field, list):
                for coating in coating_field:
                    if coating not in coatings:
                        coatings[coating] = 0
                    coatings[coating] += 1
            # Pokud je coatingName string (pro kompatibilitu)
            elif isinstance(coating_field, str):
                if coating_field not in coatings:
                    coatings[coating_field] = 0
                coatings[coating_field] += 1
        
        return dict(sorted(coatings.items()))
    
    def filter_by_material(self, material_name):
        """Filtruje data podle názvu materiálu (podporuje jak string tak array)"""
        filtered = []
        for item in self.data:
            material = item.get('materialName')
            
            # Pokud je materialName pole, hledáme v něm
            if isinstance(material, list):
                if material_name in material:
                    filtered.append(item)
            # Pokud je materialName string (pro kompatibilitu)
            elif isinstance(material, str):
                if material == material_name:
                    filtered.append(item)
        
        return filtered
    
    def filter_by_coating(self, coating_name):
        """Filtruje data podle názvu povrchové úpravy"""
        filtered = []
        for item in self.data:
            coating = item.get('coatingName')
            
            # Pokud je coatingName pole, hledáme v něm
            if isinstance(coating, list):
                if coating_name in coating:
                    filtered.append(item)
            # Pokud je coatingName string (pro kompatibilitu)
            elif isinstance(coating, str):
                if coating == coating_name:
                    filtered.append(item)
        
        return filtered
    
    def filter_by_thickness(self, min_thickness=None, max_thickness=None):
        """Filtruje podle tloušťky materiálu"""
        filtered = []
        for item in self.data:
            thickness_info = item.get('nominalThickness_mm', {})
            
            if isinstance(thickness_info, dict):
                item_min = thickness_info.get('Min', 0)
                item_max = thickness_info.get('Max', 0)
                
                if min_thickness is not None and item_max < min_thickness:
                    continue
                if max_thickness is not None and item_min > max_thickness:
                    continue
                    
                filtered.append(item)
        
        return filtered
    
    def filter_by_width(self, min_width=None, max_width=None):
        """Filtruje podle šířky materiálu"""
        filtered = []
        for item in self.data:
            width_info = item.get('coverWidth_mm', {})
            
            if isinstance(width_info, dict):
                item_min = width_info.get('Min', 0)
                item_max = width_info.get('Max', 0)
                
                if min_width is not None and item_max < min_width:
                    continue
                if max_width is not None and item_min > max_width:
                    continue
                    
                filtered.append(item)
        
        return filtered
    
    def get_thickness_range(self):
        """Vrátí rozsah všech tlouštěk"""
        thicknesses = []
        for item in self.data:
            thickness_info = item.get('nominalThickness_mm', {})
            if isinstance(thickness_info, dict):
                thicknesses.extend([thickness_info.get('Min', 0), thickness_info.get('Max', 0)])
        
        return min(thicknesses) if thicknesses else 0, max(thicknesses) if thicknesses else 0
    
    def get_width_range(self):
        """Vrátí rozsah všech šířek"""
        widths = []
        for item in self.data:
            width_info = item.get('coverWidth_mm', {})
            if isinstance(width_info, dict):
                widths.extend([width_info.get('Min', 0), width_info.get('Max', 0)])
        
        return min(widths) if widths else 0, max(widths) if widths else 0
    
    def export_to_excel(self, output_file='filter_data.xlsx'):
        """Exportuje data do Excel souboru"""
        # Převedeme data na plochý formát pro Excel
        flat_data = []
        for item in self.data:
            # Zpracujeme materialName (může být string nebo array)
            material_name = item.get('materialName', '')
            if isinstance(material_name, list):
                material_name = ', '.join(material_name)
            
            # Zpracujeme coatingName (může být string nebo array)
            coating_name = item.get('coatingName', '')
            if isinstance(coating_name, list):
                coating_name = ', '.join(coating_name)
            
            flat_item = {
                'materialName': material_name,
                'coatingName': coating_name,
                'coverWidth_Min': item.get('coverWidth_mm', {}).get('Min', 0),
                'coverWidth_Max': item.get('coverWidth_mm', {}).get('Max', 0),
                'thickness_Min': item.get('nominalThickness_mm', {}).get('Min', 0),
                'thickness_Max': item.get('nominalThickness_mm', {}).get('Max', 0)
            }
            flat_data.append(flat_item)
        
        df = pd.DataFrame(flat_data)
        df.to_excel(output_file, index=False)
        print(f"Data exportována do {output_file}")
    
    def save_to_csv(self, output_file='filter_output.csv'):
        """Uloží zpracovaná data zpět do CSV formátu se zachováním prázdných řádků"""
        try:
            with open(output_file, 'w', encoding='utf-8', newline='') as file:
                for item in self.original_structure:
                    if item['type'] == 'header':
                        file.write(f"{item['content']}\n")
                    elif item['type'] == 'empty':
                        file.write('\n')  # Prázdný řádek
                    elif item['type'] == 'data':
                        # Najdeme aktuální data podle data_index
                        json_obj = self.data[item['data_index']]
                        
                        # Převedeme JSON objekt zpět na string
                        json_string = json.dumps(json_obj, ensure_ascii=False, separators=(',', ':'))
                        
                        # Escapujeme uvozovky pro CSV formát
                        escaped_json = json_string.replace('"', '""')
                        
                        # Zapíšeme s vnějšími uvozovkami
                        file.write(f'"{escaped_json}"\n')
                    elif item['type'] == 'error':
                        # Zachováme i chybné řádky
                        file.write(f'"{item["content"]}"\n')
            
            print(f"Data uložena do CSV: {output_file}")
            print(f"Zachována původní struktura s prázdnými řádky")
            
        except Exception as e:
            print(f"Chyba při ukládání CSV: {e}")
    
    def save_filtered_to_csv_with_empty_lines(self, filtered_data, output_file='filtered_data.csv', preserve_spacing=True):
        """Uloží filtrovaná data do CSV s možností zachování rozestupů"""
        try:
            with open(output_file, 'w', encoding='utf-8', newline='') as file:
                # Zapíšeme header
                file.write('Filter\n')
                
                if preserve_spacing:
                    # Zachováme původní rozestupy tam, kde jsou data
                    data_written = 0
                    for item in self.original_structure:
                        if item['type'] == 'header':
                            continue  # Header už máme
                        elif item['type'] == 'empty':
                            file.write('\n')  # Prázdný řádek
                        elif item['type'] == 'data':
                            original_data = self.data[item['data_index']]
                            # Zkontrolujeme, jestli tato data jsou ve filtrovaných datech
                            if any(self._compare_objects(original_data, filtered_item) for filtered_item in filtered_data):
                                # Zapíšeme data
                                json_string = json.dumps(original_data, ensure_ascii=False, separators=(',', ':'))
                                escaped_json = json_string.replace('"', '""')
                                file.write(f'"{escaped_json}"\n')
                                data_written += 1
                            else:
                                file.write('\n')  # Prázdný řádek místo filtrovaných dat
                else:
                    # Jen zapíšeme filtrovaná data bez zachování rozestupů
                    for item in filtered_data:
                        json_string = json.dumps(item, ensure_ascii=False, separators=(',', ':'))
                        escaped_json = json_string.replace('"', '""')
                        file.write(f'"{escaped_json}"\n')
                    data_written = len(filtered_data)
            
            print(f"Filtrovaná data uložena do CSV: {output_file}")
            print(f"Uloženo {data_written} záznamů")
            if preserve_spacing:
                print("Zachovány původní rozestupy")
            
        except Exception as e:
            print(f"Chyba při ukládání filtrovaných dat: {e}")
    
    def save_filtered_to_csv(self, filtered_data, output_file='filtered_data.csv'):
        """Uloží filtrovaná data do CSV (jednoduchá verze bez rozestupů)"""
        try:
            with open(output_file, 'w', encoding='utf-8', newline='') as file:
                # Zapíšeme header
                file.write('Filter\n')
                
                for item in filtered_data:
                    # Převedeme JSON objekt zpět na string
                    json_string = json.dumps(item, ensure_ascii=False, separators=(',', ':'))
                    
                    # Escapujeme uvozovky pro CSV formát
                    escaped_json = json_string.replace('"', '""')
                    
                    # Zapíšeme s vnějšími uvozovkami
                    file.write(f'"{escaped_json}"\n')
            
            print(f"Filtrovaná data uložena do CSV: {output_file}")
            print(f"Uloženo {len(filtered_data)} záznamů")
            
        except Exception as e:
            print(f"Chyba při ukládání filtrovaných dat: {e}")
    
    def print_statistics(self):
        """Vypíše základní statistiky"""
        print("=== STATISTIKY FILTER.CSV ===")
        print(f"Celkový počet záznamů: {len(self.data)}")
        
        print("\nMateriály:")
        materials = self.get_materials_summary()
        for material, count in materials.items():
            print(f"  {material}: {count}x")
        
        print("\nPovrchové úpravy:")
        coatings = self.get_coatings_summary()
        if coatings:
            for coating, count in coatings.items():
                print(f"  {coating}: {count}x")
        else:
            print("  Žádné povrchové úpravy nenalezeny")
        
        min_thickness, max_thickness = self.get_thickness_range()
        print(f"\nRozsah tlouštěk: {min_thickness} - {max_thickness} mm")
        
        min_width, max_width = self.get_width_range()
        print(f"Rozsah šířek: {min_width} - {max_width} mm")

def main():
    # Inicializace processoru
    processor = FilterCSVProcessor('Filter.csv')
    
    if not processor.data:
        print("Žádná data nebyla načtena!")
        return
    
    # Základní statistiky
    processor.print_statistics()
    
    print("\n" + "="*50)
    
    # Příklady použití
    print("PŘÍKLADY FILTROVÁNÍ:")
    
    # Filtr podle materiálu
    steel_items = processor.filter_by_material('Steel')
    print(f"\nOcel: {len(steel_items)} záznamů")
    if steel_items:
        print("První 3 záznamy oceli:")
        for i, item in enumerate(steel_items[:3]):
            material = item.get('materialName', [])
            coating = item.get('coatingName', [])
            print(f"  {i+1}: Materiál {material}, Coating {coating}")
            print(f"      Šířka {item.get('coverWidth_mm', {})}, Tloušťka {item.get('nominalThickness_mm', {})}")
    
    # Filtr podle povrchové úpravy (pokud existuje)
    coatings = processor.get_coatings_summary()
    if coatings:
        first_coating = list(coatings.keys())[0]
        coating_items = processor.filter_by_coating(first_coating)
        print(f"\nPovrchová úprava '{first_coating}': {len(coating_items)} záznamů")
    
    # Filtr podle tloušťky
    thick_items = processor.filter_by_thickness(min_thickness=0.7)
    print(f"\nMateriály s tloušťkou >= 0.7mm: {len(thick_items)} záznamů")
    
    # Filtr podle šířky
    wide_items = processor.filter_by_width(min_width=1000)
    print(f"Materiály se šířkou >= 1000mm: {len(wide_items)} záznamů")
    
    # Kombinovaný filtr
    steel_thick = [item for item in steel_items if 
                   item.get('nominalThickness_mm', {}).get('Min', 0) >= 0.5]
    print(f"Ocel s tloušťkou >= 0.5mm: {len(steel_thick)} záznamů")
    
    # Export do Excel
    try:
        processor.export_to_excel()
    except ImportError:
        print("\nPro export do Excel nainstaluj: pip install openpyxl")
    
    # Uložení zpracovaných dat zpět do CSV (zachová prázdné řádky)
    processor.save_to_csv('filter_processed.csv')
    
    # Příklad uložení filtrovaných dat
    steel_items = processor.filter_by_material('Steel')
    if steel_items:
        # Jednoduchá verze bez rozestupů
        processor.save_filtered_to_csv(steel_items, 'steel_only.csv')
        
        # Verze se zachováním původních rozestupů
        processor.save_filtered_to_csv_with_empty_lines(steel_items, 'steel_with_spacing.csv', preserve_spacing=True)
    
    print(f"\n=== UKÁZKA ULOŽENÍ ===")
    print("1. Všechna zpracovaná data (se zachováním prázdných řádků): filter_processed.csv")
    print("2. Pouze ocel (kompaktní): steel_only.csv") 
    print("3. Pouze ocel (s původními rozestupy): steel_with_spacing.csv")
    print("4. Excel export: filter_data.xlsx")

if __name__ == "__main__":
    main()