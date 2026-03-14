import os
from pathlib import Path
import pypandoc

def convert_word_to_markdown(input_folder, output_folder=None):
    """
    Převede všechny Word dokumenty (.docx) v daném adresáři na Markdown.
    
    Args:
        input_folder: Cesta ke složce s Word dokumenty
        output_folder: Cesta ke složce pro výstupní MD soubory (volitelné)
    """
    
    # Pokud není specifikována výstupní složka, použije se vstupní
    if output_folder is None:
        output_folder = input_folder
    
    # Vytvoření výstupní složky, pokud neexistuje
    Path(output_folder).mkdir(parents=True, exist_ok=True)
    
    # Najdi všechny .docx soubory
    input_path = Path(input_folder)
    docx_files = list(input_path.glob("*.docx"))
    
    if not docx_files:
        print(f"Ve složce '{input_folder}' nebyly nalezeny žádné .docx soubory.")
        return
    
    print(f"Nalezeno {len(docx_files)} souborů k převodu...\n")
    
    # Převod každého souboru
    converted = 0
    failed = 0
    
    for docx_file in docx_files:
        try:
            # Vytvoř název výstupního souboru
            output_file = Path(output_folder) / f"{docx_file.stem}.md"
            
            print(f"Převádím: {docx_file.name} -> {output_file.name}")
            
            # Převod pomocí pandoc
            pypandoc.convert_file(
                str(docx_file),
                'md',
                outputfile=str(output_file),
                extra_args=[
                    '--wrap=none',  # Vypne automatické zalamování řádků
                    '--markdown-headings=atx',  # Použije # pro nadpisy místo podtržení
                    '--extract-media=./media'  # Extrahuje obrázky do složky
                ]
            )
            
            converted += 1
            print(f"  ✓ Hotovo\n")
            
        except Exception as e:
            failed += 1
            print(f"  ✗ Chyba: {e}\n")
    
    # Shrnutí
    print("-" * 50)
    print(f"Převod dokončen!")
    print(f"Úspěšně převedeno: {converted}")
    print(f"Selhalo: {failed}")


if __name__ == "__main__":
    # NASTAVENÍ - změň tyto cesty podle potřeby
    vstupni_slozka = "C:\GitHub\python\FemCAD\wordToMarkdown\word"
    vystupni_slozka = "C:\GitHub\python\FemCAD\wordToMarkdown\markdown"  # nebo None pro stejnou složku jako vstup
    
    print("=" * 50)
    print("  Word -> Markdown převodník")
    print("=" * 50)
    print()
    
    convert_word_to_markdown(vstupni_slozka, vystupni_slozka)