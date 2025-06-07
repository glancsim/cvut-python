import numpy as np
import math

class FrameAnalysis:
    def __init__(self, nodes, elements, supports, loads):
        """
        Inicializace 2D rámové analýzy
        
        nodes: {id: [x, y], ...}
        elements: [{'id': id, 'start': node_id, 'end': node_id, 'E': E, 'A': A, 'I': I}, ...]
        supports: {node_id: ['ux', 'uy', 'rz'], ...}
        loads: [{'node': node_id, 'Fx': Fx, 'Fy': Fy, 'Mz': Mz}, ...]
        """
        self.nodes = nodes
        self.elements = elements
        self.supports = supports
        self.loads = loads
        
        self.num_nodes = len(nodes)
        self.num_dofs = 3 * self.num_nodes  # 3 DOF per node (ux, uy, rz)
        
        # Výsledky budou uloženy zde
        self.displacements = None
        self.reactions = None
        self.internal_forces = None
        
    def get_dof_indices(self, node_id):
        """Vrátí indexy stupňů volnosti pro daný uzel"""
        base_idx = (node_id - 1) * 3  # předpokládáme číslování uzlů od 1
        return [base_idx, base_idx + 1, base_idx + 2]  # [ux, uy, rz]
    
    def compute_element_length_and_angle(self, element):
        """Vypočítá délku a úhel prvku"""
        start_node = self.nodes[element['start']]
        end_node = self.nodes[element['end']]
        
        dx = end_node[0] - start_node[0]
        dy = end_node[1] - start_node[1]
        
        length = math.sqrt(dx**2 + dy**2)
        angle = math.atan2(dy, dx)  # úhel v radiánech
        
        return length, angle
    
    def compute_local_stiffness_matrix(self, element):
        """
        Vypočítá lokální tuhostní matici 6x6 pro 2D rámový prvek
        DOF pořadí: [u1, v1, φ1, u2, v2, φ2]
        """
        E = element['E']
        A = element['A']
        I = element['I']
        L, _ = self.compute_element_length_and_angle(element)
        
        # Koeficienty
        EA_L = E * A / L
        EI_L = E * I / L
        EI_L2 = E * I / L**2
        EI_L3 = E * I / L**3
        
        # Lokální tuhostní matice
        k_local = np.zeros((6, 6))
        
        # Axiální tuhost (u směr)
        k_local[0, 0] = EA_L
        k_local[0, 3] = -EA_L
        k_local[3, 0] = -EA_L
        k_local[3, 3] = EA_L
        
        # Ohybová tuhost (v směr a rotace)
        k_local[1, 1] = 12 * EI_L3
        k_local[1, 2] = 6 * EI_L2
        k_local[1, 4] = -12 * EI_L3
        k_local[1, 5] = 6 * EI_L2
        
        k_local[2, 1] = 6 * EI_L2
        k_local[2, 2] = 4 * EI_L
        k_local[2, 4] = -6 * EI_L2
        k_local[2, 5] = 2 * EI_L
        
        k_local[4, 1] = -12 * EI_L3
        k_local[4, 2] = -6 * EI_L2
        k_local[4, 4] = 12 * EI_L3
        k_local[4, 5] = -6 * EI_L2
        
        k_local[5, 1] = 6 * EI_L2
        k_local[5, 2] = 2 * EI_L
        k_local[5, 4] = -6 * EI_L2
        k_local[5, 5] = 4 * EI_L
        
        return k_local
    
    def compute_transformation_matrix(self, element):
        """Vypočítá transformační matici z lokálního do globálního systému"""
        _, angle = self.compute_element_length_and_angle(element)
        
        c = math.cos(angle)
        s = math.sin(angle)
        
        # Transformační matice 6x6
        T = np.zeros((6, 6))
        
        # Pro uzel 1
        T[0, 0] = c
        T[0, 1] = s
        T[1, 0] = -s
        T[1, 1] = c
        T[2, 2] = 1
        
        # Pro uzel 2
        T[3, 3] = c
        T[3, 4] = s
        T[4, 3] = -s
        T[4, 4] = c
        T[5, 5] = 1
        
        return T
    
    def assemble_global_stiffness_matrix(self):
        """Sestaví globální tuhostní matici"""
        K_global = np.zeros((self.num_dofs, self.num_dofs))
        
        for element in self.elements:
            # Lokální tuhostní matice
            k_local = self.compute_local_stiffness_matrix(element)
            
            # Transformační matice
            T = self.compute_transformation_matrix(element)
            
            # Globální tuhostní matice prvku
            k_global = T.T @ k_local @ T
            
            # Indexy DOF pro start a end uzly
            start_dofs = self.get_dof_indices(element['start'])
            end_dofs = self.get_dof_indices(element['end'])
            all_dofs = start_dofs + end_dofs
            
            # Přidání do globální matice
            for i in range(6):
                for j in range(6):
                    K_global[all_dofs[i], all_dofs[j]] += k_global[i, j]
        
        return K_global
    
    def assemble_load_vector(self):
        """Sestaví vektor zatížení"""
        F = np.zeros(self.num_dofs)
        
        for load in self.loads:
            node_id = load['node']
            dof_indices = self.get_dof_indices(node_id)
            
            F[dof_indices[0]] += load.get('Fx', 0)  # Fx
            F[dof_indices[1]] += load.get('Fy', 0)  # Fy
            F[dof_indices[2]] += load.get('Mz', 0)  # Mz
        
        return F
    
    def apply_boundary_conditions(self, K, F):
        """Aplikuje okrajové podmínky eliminací DOF"""
        # Najdeme podporované DOF
        constrained_dofs = []
        
        for node_id, support_types in self.supports.items():
            dof_indices = self.get_dof_indices(node_id)
            
            if 'ux' in support_types:
                constrained_dofs.append(dof_indices[0])
            if 'uy' in support_types:
                constrained_dofs.append(dof_indices[1])
            if 'rz' in support_types:
                constrained_dofs.append(dof_indices[2])
        
        # Volné DOF
        free_dofs = [i for i in range(self.num_dofs) if i not in constrained_dofs]
        
        # Redukovaná matice a vektor
        K_reduced = K[np.ix_(free_dofs, free_dofs)]
        F_reduced = F[free_dofs]
        
        return K_reduced, F_reduced, free_dofs, constrained_dofs
    
    def solve_system(self):
        """Řeší soustavu rovnic a vypočítá posuny"""
        # Sestavení globální tuhostní matice a vektoru zatížení
        K = self.assemble_global_stiffness_matrix()
        F = self.assemble_load_vector()
        
        # Aplikace okrajových podmínek
        K_reduced, F_reduced, free_dofs, constrained_dofs = self.apply_boundary_conditions(K, F)
        
        # Řešení redukované soustavy
        u_reduced = np.linalg.solve(K_reduced, F_reduced)
        
        # Sestavení úplného vektoru posunů
        u_full = np.zeros(self.num_dofs)
        u_full[free_dofs] = u_reduced
        # Podpory mají posuny = 0 (už jsou nastaveny)
        
        # Uložení výsledků
        self.displacements = {}
        for node_id in self.nodes.keys():
            dof_indices = self.get_dof_indices(node_id)
            self.displacements[node_id] = [
                u_full[dof_indices[0]],  # ux
                u_full[dof_indices[1]],  # uy
                u_full[dof_indices[2]]   # rz
            ]
        
        return K, F, u_full, constrained_dofs
    
    def compute_reactions(self, K, F, u_full, constrained_dofs):
        """Vypočítá reakce v podporách"""
        # Reakce = K * u - F (pro podporované DOF)
        reactions_vector = K @ u_full - F
        
        self.reactions = {}
        for node_id, support_types in self.supports.items():
            dof_indices = self.get_dof_indices(node_id)
            reactions = [0.0, 0.0, 0.0]
            
            if 'ux' in support_types:
                reactions[0] = reactions_vector[dof_indices[0]]
            if 'uy' in support_types:
                reactions[1] = reactions_vector[dof_indices[1]]
            if 'rz' in support_types:
                reactions[2] = reactions_vector[dof_indices[2]]
            
            self.reactions[node_id] = reactions
    
    def compute_internal_forces(self):
        """Vypočítá vnitřní síly v prutech"""
        self.internal_forces = {}
        
        for element in self.elements:
            # Posuny uzlů prvku v globálním systému
            start_node = element['start']
            end_node = element['end']
            
            u_global = np.array([
                self.displacements[start_node][0],  # ux1
                self.displacements[start_node][1],  # uy1
                self.displacements[start_node][2],  # rz1
                self.displacements[end_node][0],    # ux2
                self.displacements[end_node][1],    # uy2
                self.displacements[end_node][2]     # rz2
            ])
            
            # Transformace do lokálního systému
            T = self.compute_transformation_matrix(element)
            u_local = T @ u_global
            
            # Lokální tuhostní matice
            k_local = self.compute_local_stiffness_matrix(element)
            
            # Vnitřní síly v lokálním systému
            forces_local = k_local @ u_local
            
            # Výsledné vnitřní síly [N1, V1, M1, N2, V2, M2]
            self.internal_forces[element['id']] = {
                'N_start': -forces_local[0],   # Normálová síla na začátku
                'V_start': -forces_local[1],   # Posouvající síla na začátku  
                'M_start': -forces_local[2],   # Moment na začátku
                'N_end': forces_local[3],     # Normálová síla na konci
                'V_end': forces_local[4],     # Posouvající síla na konci
                'M_end': forces_local[5]      # Moment na konci
            }
    
    def analyze(self):
        """Provede kompletní analýzu"""
        print("Spouštím analýzu 2D rámové konstrukce...")
        
        # Řešení soustavy
        K, F, u_full, constrained_dofs = self.solve_system()
        print("✓ Posuny vypočítány")
        
        # Výpočet reakcí
        self.compute_reactions(K, F, u_full, constrained_dofs)
        print("✓ Reakce vypočítány")
        
        # Výpočet vnitřních sil
        self.compute_internal_forces()
        print("✓ Vnitřní síly vypočítány")
        
        print("Analýza dokončena!")
    
    def print_results(self):
        """Vypíše výsledky"""
        print("\n" + "="*50)
        print("VÝSLEDKY ANALÝZY")
        print("="*50)
        
        # Posuny uzlů
        print("\nPOSUNY UZLŮ:")
        print("-" * 30)
        for node_id, displ in self.displacements.items():
            print(f"Uzel {node_id}: ux={displ[0]:.6f} m, uy={displ[1]:.6f} m, rz={displ[2]:.6f} rad")
        
        # Reakce
        if self.reactions:
            print("\nREAKCE V PODPORÁCH:")
            print("-" * 30)
            for node_id, react in self.reactions.items():
                if any(abs(r) > 1e-10 for r in react):  # Jen nenulové reakce
                    print(f"Uzel {node_id}: Rx={react[0]:.2f} N, Ry={react[1]:.2f} N, Mrz={react[2]:.2f} Nm")
        
        # Vnitřní síly
        print("\nVNITŘNÍ SÍLY V PRUTECH:")
        print("-" * 30)
        for elem_id, forces in self.internal_forces.items():
            print(f"Prvek {elem_id}:")
            print(f"  Začátek: N={forces['N_start']:.2f} N, V={forces['V_start']:.2f} N, M={forces['M_start']:.2f} Nm")
            print(f"  Konec:   N={forces['N_end']:.2f} N, V={forces['V_end']:.2f} N, M={forces['M_end']:.2f} Nm")


# Příklad použití s vašimi daty
if __name__ == "__main__":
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
        {'node': 3, 'Fx': 0, 'Fy': -1000, 'Mz': 0},
    ]
    
    # Vytvoření a spuštění analýzy
    analysis = FrameAnalysis(nodes, elements, supports, loads)
    analysis.analyze()
    analysis.print_results()