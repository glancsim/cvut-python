from FrameAnalysis import FrameAnalysis
from FramePostProcessor import FramePostProcessor
from AnimatedFramePostProcessor import AnimatedFramePostProcessor
from FrameInternalForcesPostprocessor import FrameInternalForcesPostprocessor
from ElementMeshGenerator import ElementMeshGenerator
    
# Testovací data
nodes = {
    1: [0, 0],
    2: [5, 0],
    3: [10, 0],
}

elements = [
    {'id': 1, 'start': 1, 'end': 2, 'E': 210e9, 'A': 0.01, 'I': 1e-6},
    {'id': 2, 'start': 2, 'end': 3, 'E': 210e9, 'A': 0.01, 'I': 1e-6},
]

supports = {
    1: ['ux', 'uy'],  # kloubová podpora
    3: ['uy'],              # posuvná podpora
}

loads = [
    {'node': 2, 'Fx':1000, 'Fy': 1000, 'Mz': 0},
    {'element': 1, 'Fx': 0, 'Fy': 500, 'Mz': 0},  # Zatížení na elementu
]

# Vytvoření mesh generátoru
mesh_gen = ElementMeshGenerator(
    max_element_length=1.0,  # Max 1m na element
    min_elements_per_member=30,  # Min 3 elementy na prut
    preserve_intermediate_nodes=True
)

# Vygenerování jemnější sítě
mesh_result = mesh_gen.generate_mesh(nodes, elements, supports, loads)
# Analýza
analysis = FrameAnalysis(mesh_result['nodes'], mesh_result['elements'], mesh_result['supports'], mesh_result['loads'])
analysis.analyze()

# Postprocessing
postprocessingCnd = True
if postprocessingCnd == True:
    # postprocessor = FramePostProcessor(analysis)
    # postprocessor.plot_original_structure()
    # postprocessor.plot_reactions()

    internalForces = FrameInternalForcesPostprocessor(analysis)
    fig_mpl, ax_mpl = internalForces.create_matplotlib_toggle()
    
    # Vytvoření animovaného postprocessoru
    animator = AnimatedFramePostProcessor(analysis)

    # # Spustíme matplotlib animaci
    # anim1 = animator.animate_deformation_matplotlib(
    #     max_scale_factor=10,  # větší měřítko pro lepší viditelnost
    #     # save_gif="deformation_animation.gif"  # uložení jako GIF
    # )
