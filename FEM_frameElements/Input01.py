from FrameAnalysis import FrameAnalysis
from FramePostProcessor import FramePostProcessor
    
# Testovací data
nodes = {
    1: [0, 0],
    2: [5, 0],
    3: [5, 3],
}

elements = [
    {'id': 1, 'start': 1, 'end': 2, 'E': 210e9, 'A': 0.01, 'I': 1e-6},
    {'id': 2, 'start': 2, 'end': 3, 'E': 210e9, 'A': 0.01, 'I': 1e-6},
]

supports = {
    1: ['ux', 'uy', 'rz'],  # pevná podpora
    2: ['uy'],              # posuvná podpora
}

loads = [
    {'node': 3, 'Fx':1000, 'Fy': 1000, 'Mz': -1000},
]

# Analýza
analysis = FrameAnalysis(nodes, elements, supports, loads)
analysis.analyze()

# Postprocessing
postprocessor = FramePostProcessor(analysis)
postprocessor.plot_original_structure()
postprocessor.plot_deformed_structure()