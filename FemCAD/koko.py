from FilterCSVProcessor import FilterCSVProcessor
# Načti data
processor = FilterCSVProcessor('C:\GitHub\python\FemCAD\Filter.csv')

# Můžeš si data prohlédnout/upravit
processor.print_statistics()

# Ulož všechna data zpět se zachováním struktury
processor.save_to_csv('complete_updated.csv')   