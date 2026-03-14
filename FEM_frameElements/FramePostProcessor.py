import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Polygon
import math

class FramePostProcessor:
    def __init__(self, analysis):
        """
        Inicializace postprocessoru s výsledky analýzy
        
        analysis: FrameAnalysis objekt s dokončenou analýzou
        """
        self.analysis = analysis
        self.nodes = analysis.nodes
        self.elements = analysis.elements
        self.supports = analysis.supports
        self.displacements = analysis.displacements
        self.reactions = analysis.reactions
        self.internal_forces = analysis.internal_forces
        self.loads = analysis.loads
        
        # Parametry pro vykreslování
        self.node_size = 0.05  # velikost uzlů
        self.support_size = 0.5
        self.deformation_scale = 10  # zveličovací faktor deformací
        self.arrow_scale = 0.001  # škálování šipek
        
    def _get_structure_bounds(self):
        """Vrátí hranice konstrukce pro správné škálování"""
        x_coords = [pos[0] for pos in self.nodes.values()]
        y_coords = [pos[1] for pos in self.nodes.values()]
        
        x_min, x_max = min(x_coords), max(x_coords)
        y_min, y_max = min(y_coords), max(y_coords)
        
        # Přidáme nějaký okraj
        margin = max(x_max - x_min, y_max - y_min) * 1
        
        return x_min - margin, x_max + margin, y_min - margin, y_max + margin
    
    def _draw_fixed_support(self, x, y, ax, size=None):
        """Nakreslí pevnou podporu - čára se šikmým šrafováním"""
        if size is None:
            size = self.support_size
            
        # Základní čára
        line_y = y
        ax.plot([x - size/2, x + size/2], [line_y, line_y], color=(0.5, 0.5, 0.5, 0.8), linewidth=3)
        
        # Šikmé šrafování
        num_lines = 5
        for i in range(num_lines):
            x_start = x - size/2 + i * size/(num_lines-1)
            ax.plot([x_start, x_start - size/4], [line_y, line_y - size/3], color=(0.5, 0.5, 0.5, 0.8), linewidth=1)
    
    def _draw_pinned_support(self, x, y, ax, size=None):
        """Nakreslí pevný kloub - trojúhelník"""
        if size is None:
            size = self.support_size
            
        # Trojúhelník
        triangle = np.array([
            [x, y],
            [x - size/2, y - size/2],
            [x + size/2, y - size/2],
            [x, y]
        ])
        
        ax.plot(triangle[:, 0], triangle[:, 1], color=(0.5, 0.5, 0.5, 0.8), linewidth=2)
        ax.fill(triangle[:-1, 0], triangle[:-1, 1], color='white', edgecolor=(0.5, 0.5, 0.5, 0.5))
    
    def _draw_roller_support(self, x, y, ax, constraint_dir, size=None):
        """Nakreslí posuvný kloub - trojúhelník s kolečky"""
        if size is None:
            size = self.support_size
            
        # Nejdřív trojúhelník
        self._draw_pinned_support(x, y, ax, size)
        
        # Přidáme kolečka podle směru
        circle_radius = size/8
        if constraint_dir == 'uy':  # svislý posun blokován
            # Kolečka pod trojúhelníkem
            circle1 = plt.Circle((x - size/4, y - size/2 - circle_radius), circle_radius, 
                               color='white', ec=(0.5, 0.5, 0.5, 0.5), linewidth=1)
            circle2 = plt.Circle((x + size/4, y - size/2 - circle_radius), circle_radius, 
                               color='white', ec=(0.5, 0.5, 0.5, 0.5), linewidth=1)
            ax.add_patch(circle1)
            ax.add_patch(circle2)
        elif constraint_dir == 'ux':  # vodorovný posun blokován
            # Kolečka vedle trojúhelníku
            circle1 = plt.Circle((x - size/2 - circle_radius, y - size/4), circle_radius, 
                               color='white', ec=(0.5, 0.5, 0.5, 0.5), linewidth=1)
            circle2 = plt.Circle((x + size/2 + circle_radius, y - size/4), circle_radius, 
                               color='white', ec=(0.5, 0.5, 0.5, 0.5), linewidth=1)
            ax.add_patch(circle1)
            ax.add_patch(circle2)
    
    def _draw_support_symbol(self, node_id, ax):
        """Nakreslí symbol podpory podle typu"""
        if node_id not in self.supports:
            return
            
        x, y = self.nodes[node_id]
        support_types = self.supports[node_id]
        
        if set(support_types) == {'ux', 'uy', 'rz'}:
            # Pevná podpora
            self._draw_fixed_support(x, y, ax)
        elif set(support_types) == {'ux', 'uy'}:
            # Pevný kloub
            self._draw_pinned_support(x, y, ax)
        elif len(support_types) == 1:
            # Posuvný kloub
            constraint_dir = support_types[0]
            self._draw_roller_support(x, y, ax, constraint_dir)
    
    def _draw_load_arrow(self, node_id, load_data, ax):
        """Nakreslí šipku zatížení"""
        x, y = self.nodes[node_id]
        
        # Síly
        Fx = load_data.get('Fx', 0)
        Fy = load_data.get('Fy', 0)
        Mz = load_data.get('Mz', 0)
        
        arrow_scale = self.arrow_scale
        
        # Šipka pro Fx
        if abs(Fx) > 1e-6:
            arrow_length = abs(Fx) * arrow_scale
            if Fx > 0:
                ax.arrow(x - arrow_length*1.2, y, arrow_length, 0, 
                        head_width=arrow_length/10, head_length=arrow_length/5, fc='red', ec='red')
                ax.text(x - arrow_length/2, y + 0.15, f'Fx={Fx:.0f}N', 
                       ha='center', va='bottom', fontsize=8, color='red')
            else:
                ax.arrow(x + arrow_length*1.2, y, -arrow_length, 0, 
                        head_width=arrow_length/10, head_length=arrow_length/5, fc='red', ec='red')
                ax.text(x + arrow_length/2, y + 0.15, f'Fx={Fx:.0f}N', 
                       ha='center', va='bottom', fontsize=8, color='red')
        
        # Šipka pro Fy
        if abs(Fy) > 1e-6:
            arrow_length = abs(Fy) * arrow_scale
            if Fy > 0:
                ax.arrow(x, y - arrow_length*1.2, 0, arrow_length, 
                        head_width=arrow_length/10, head_length=arrow_length/5, fc='red', ec='red')
                ax.text(x + 0.15, y - arrow_length/2, f'Fy={Fy:.0f}N', 
                       ha='left', va='center', fontsize=8, color='red')
            else:
                ax.arrow(x, y + arrow_length*1.2, 0, -arrow_length, 
                        head_width=arrow_length/10, head_length=arrow_length/5, fc='red', ec='red')
                ax.text(x + 0.15, y + arrow_length/2, f'Fy={Fy:.0f}N', 
                       ha='left', va='center', fontsize=8, color='red')
        
        # Moment (zakřivená šipka)
        if abs(Mz) > 1e-6:
            radius = 0.2
            # Směr momentu: kladný = proti směru hodinových ručiček
            if Mz > 0:
                # Kladný moment - proti směru hodin
                theta1, theta2 = 2, 2*np.pi - 1
                arrow_start_angle = theta2
            else:
                # Záporný moment - po směru hodin  
                theta1, theta2 = 1, 2*np.pi - 2
                arrow_start_angle = theta1
                
            # Kruhový oblouk
            theta = np.linspace(theta1, theta2, 50)
            arc_x = x + radius * np.cos(theta)
            arc_y = y + radius * np.sin(theta)
            ax.plot(arc_x, arc_y, 'r-', linewidth=2)
            
            # Šipka na konci oblouku
            arrow_x = x + radius * np.cos(arrow_start_angle)
            arrow_y = y + radius * np.sin(arrow_start_angle)
            
            if Mz > 0:
                # Směr šipky pro kladný moment
                dx = -radius * np.sin(arrow_start_angle) * 0.3
                dy = radius * np.cos(arrow_start_angle) * 0.3
            else:
                # Směr šipky pro záporný moment
                dx = radius * np.sin(arrow_start_angle) * 0.3
                dy = -radius * np.cos(arrow_start_angle) * 0.3
                
            ax.arrow(arrow_x - dx, arrow_y - dy, dx, dy,
                    head_width=radius/4, head_length=radius/2, fc='red', ec='red')
            
            # Popisek
            ax.text(x + 0.35, y, f'Mz={Mz:.0f}Nm', 
                   ha='left', va='center', fontsize=8, color='red')
    
    def plot_original_structure(self, show_loads=True, save_path=None):
        """Vykreslí původní konstrukci s podporami a zatížením"""
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Nastavení os
        x_min, x_max, y_min, y_max = self._get_structure_bounds()
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        
        # Vykreslení prvků
        for element in self.elements:
            start_pos = self.nodes[element['start']]
            end_pos = self.nodes[element['end']]
            
            ax.plot([start_pos[0], end_pos[0]], [start_pos[1], end_pos[1]], 
                   'b-', linewidth=3, label='Prvky' if element['id'] == 1 else '')
            
            # Popisek prvku
            mid_x = (start_pos[0] + end_pos[0]) / 2
            mid_y = (start_pos[1] + end_pos[1]) / 2
            ax.text(mid_x, mid_y + 0.1, f'E{element["id"]}', 
                   ha='center', va='bottom', fontsize=8, 
                   bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
        
        # Vykreslení uzlů
        for node_id, pos in self.nodes.items():
            circle = plt.Circle(pos, self.node_size, color='blue', zorder=5)
            ax.add_patch(circle)
            ax.text(pos[0], pos[1] + 0.2, f'{node_id}', 
                   ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        # Vykreslení podpor
        for node_id in self.supports.keys():
            self._draw_support_symbol(node_id, ax)
        
        # Vykreslení zatížení
        if show_loads:
            for load in self.loads:
                self._draw_load_arrow(load['node'], load, ax)
        
        # Popisky a titul
        ax.set_xlabel('x [m]')
        ax.set_ylabel('y [m]')
        ax.set_title('Původní konstrukce', fontsize=14, fontweight='bold')
        
        # Legenda
        handles = []
        labels = []
        
        # Prvky
        handles.append(plt.Line2D([0], [0], color='blue', linewidth=3))
        labels.append('Prvky')
        
        # Uzly
        handles.append(plt.Line2D([0], [0], marker='o', color='blue', 
                                 linestyle='', markersize=8))
        labels.append('Uzly')
        
        # Podpory
        if self.supports:
            handles.append(plt.Line2D([0], [0], color=(0.5, 0.5, 0.5, 0.5), linewidth=2))
            labels.append('Podpory')
        
        # Zatížení
        if show_loads and self.loads:
            handles.append(plt.Line2D([0], [0], color='red', linewidth=2))
            labels.append('Zatížení')
        
        ax.legend(handles, labels, loc='upper right')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Původní konstrukce uložena: {save_path}")
        
        plt.show()
        return fig, ax
    
    def plot_deformed_structure(self, scale_factor=None, save_path=None):
        """Vykreslí deformovanou konstrukci"""
        if self.displacements is None:
            print("Chyba: Nejsou dostupné výsledky deformací!")
            return
            
        if scale_factor is None:
            scale_factor = self.deformation_scale
            
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Nastavení os - potřebujeme zahrnout i deformace
        x_min, x_max, y_min, y_max = self._get_structure_bounds()
        
        # Rozšíříme hranice o maximální deformace
        max_def = 0
        for node_id, disp in self.displacements.items():
            max_def = max(max_def, abs(disp[0]) * scale_factor, abs(disp[1]) * scale_factor)
        
        margin = max_def * 1.2
        ax.set_xlim(x_min - margin, x_max + margin)
        ax.set_ylim(y_min - margin, y_max + margin)
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        
        # Vykreslení původní konstrukce (tenké šedé čáry)
        for element in self.elements:
            start_pos = self.nodes[element['start']]
            end_pos = self.nodes[element['end']]
            
            ax.plot([start_pos[0], end_pos[0]], [start_pos[1], end_pos[1]], 
                   'gray', linewidth=1, alpha=0.5, linestyle='--',
                   label='Původní tvar' if element['id'] == 1 else '')
        
        # Vykreslení deformované konstrukce
        for element in self.elements:
            start_node = element['start']
            end_node = element['end']
            
            # Původní pozice
            start_orig = self.nodes[start_node]
            end_orig = self.nodes[end_node]
            
            # Deformované pozice
            start_def = [
                start_orig[0] + self.displacements[start_node][0] * scale_factor,
                start_orig[1] + self.displacements[start_node][1] * scale_factor
            ]
            end_def = [
                end_orig[0] + self.displacements[end_node][0] * scale_factor,
                end_orig[1] + self.displacements[end_node][1] * scale_factor
            ]
            
            ax.plot([start_def[0], end_def[0]], [start_def[1], end_def[1]], 
                   'r-', linewidth=3, label='Deformovaný tvar' if element['id'] == 1 else '')
        
        # Vykreslení původních uzlů
        for node_id, pos in self.nodes.items():
            circle = plt.Circle(pos, self.node_size, color='gray', alpha=0.5, zorder=3)
            ax.add_patch(circle)
        
        # Vykreslení deformovaných uzlů
        for node_id, pos in self.nodes.items():
            def_pos = [
                pos[0] + self.displacements[node_id][0] * scale_factor,
                pos[1] + self.displacements[node_id][1] * scale_factor
            ]
            circle = plt.Circle(def_pos, self.node_size, color='red', zorder=5)
            ax.add_patch(circle)
            ax.text(def_pos[0], def_pos[1] + 0.2, f'{node_id}', 
                   ha='center', va='bottom', fontsize=10, fontweight='bold', color='red')
            
            # Šipka posunutí
            ax.arrow(pos[0], pos[1], 
                    self.displacements[node_id][0] * scale_factor,
                    self.displacements[node_id][1] * scale_factor,
                    head_width=0.05, head_length=0.03, fc='green', ec='green', alpha=0.7)
        
        # Vykreslení podpor (na původních pozicích)
        for node_id in self.supports.keys():
            self._draw_support_symbol(node_id, ax)
        
        # Popisky a titul
        ax.set_xlabel('x [m]')
        ax.set_ylabel('y [m]')
        ax.set_title(f'Deformovaná konstrukce (zvětšení {scale_factor}×)', 
                    fontsize=14, fontweight='bold')
        
        # Legenda
        handles = []
        labels = []
        
        handles.append(plt.Line2D([0], [0], color='gray', linewidth=1, 
                                 linestyle='--', alpha=0.5))
        labels.append('Původní tvar')
        
        handles.append(plt.Line2D([0], [0], color='red', linewidth=3))
        labels.append('Deformovaný tvar')
        
        handles.append(plt.Line2D([0], [0], color='green', linewidth=2))
        labels.append('Posunutí uzlů')
        
        ax.legend(handles, labels, loc='upper right')
        
        # Textové info o maximálních deformacích
        max_ux = max(abs(disp[0]) for disp in self.displacements.values())
        max_uy = max(abs(disp[1]) for disp in self.displacements.values())
        max_rz = max(abs(disp[2]) for disp in self.displacements.values())
        
        info_text = f"Max. deformace:\nux = {max_ux:.6f} m\nuy = {max_uy:.6f} m\nrz = {max_rz:.6f} rad"
        ax.text(0.02, 0.98, info_text, transform=ax.transAxes, 
               verticalalignment='top', fontsize=9,
               bbox=dict(boxstyle="round,pad=0.5", facecolor="white", alpha=0.8))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Deformovaná konstrukce uložena: {save_path}")
        
        plt.show()
        return fig, ax

    def plot_reactions(self, save_path=None):
        """Vykreslí reakce v podporách"""
        if self.reactions is None:
            print("Chyba: Nejsou dostupné výsledky reakcí!")
            return
            
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Nastavení os
        x_min, x_max, y_min, y_max = self._get_structure_bounds()
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        
        # Vykreslení konstrukce (tenké šedé čáry)
        for element in self.elements:
            start_pos = self.nodes[element['start']]
            end_pos = self.nodes[element['end']]
            
            ax.plot([start_pos[0], end_pos[0]], [start_pos[1], end_pos[1]], 
                   'gray', linewidth=2, alpha=0.5)
        
        # Vykreslení uzlů
        for node_id, pos in self.nodes.items():
            circle = plt.Circle(pos, self.node_size, color='gray', alpha=0.5, zorder=3)
            ax.add_patch(circle)
            ax.text(pos[0], pos[1] + 0.2, f'{node_id}', 
                   ha='center', va='bottom', fontsize=10, fontweight='bold', color='gray')
        
        # Vykreslení podpor
        for node_id in self.supports.keys():
            self._draw_support_symbol(node_id, ax)
        
        # Najdeme maximální reakci pro škálování šipek
        max_reaction = 0
        for node_id, reactions in self.reactions.items():
            max_reaction = max(max_reaction, abs(reactions[0]), abs(reactions[1]), abs(reactions[2]))
        
        if max_reaction == 0:
            print("Žádné nenulové reakce k zobrazení!")
            return
        
        # Škála pro reakce
        reaction_scale = 0.001  # můžeme přizpůsobit
        
        # Vykreslení reakcí
        for node_id, reactions in self.reactions.items():
            if node_id not in self.supports:
                continue
                
            x, y = self.nodes[node_id]
            Rx, Ry, Mrz = reactions
            
            # Reakce Rx (vodorovná síla)
            if abs(Rx) > 1e-6:
                arrow_length = abs(Rx) * reaction_scale
                if Rx > 0:
                    # Kladná reakce směrem doprava
                    ax.arrow(x, y, arrow_length, 0, 
                            head_width=arrow_length/8, head_length=arrow_length/6, 
                            fc='blue', ec='blue', linewidth=2)
                    ax.text(x + arrow_length/2, y - 0.2, f'Rx={Rx:.0f}N', 
                           ha='center', va='top', fontsize=9, color='blue', fontweight='bold')
                else:
                    # Záporná reakce směrem doleva
                    ax.arrow(x, y, -arrow_length, 0, 
                            head_width=arrow_length/8, head_length=arrow_length/6, 
                            fc='blue', ec='blue', linewidth=2)
                    ax.text(x - arrow_length/2, y - 0.2, f'Rx={Rx:.0f}N', 
                           ha='center', va='top', fontsize=9, color='blue', fontweight='bold')
            
            # Reakce Ry (svislá síla)
            if abs(Ry) > 1e-6:
                arrow_length = abs(Ry) * reaction_scale
                if Ry > 0:
                    # Kladná reakce směrem nahoru
                    ax.arrow(x, y, 0, arrow_length, 
                            head_width=arrow_length/8, head_length=arrow_length/6, 
                            fc='blue', ec='blue', linewidth=2)
                    ax.text(x + 0.2, y + arrow_length/2, f'Ry={Ry:.0f}N', 
                           ha='left', va='center', fontsize=9, color='blue', fontweight='bold')
                else:
                    # Záporná reakce směrem dolů
                    ax.arrow(x, y, 0, -arrow_length, 
                            head_width=arrow_length/8, head_length=arrow_length/6, 
                            fc='blue', ec='blue', linewidth=2)
                    ax.text(x + 0.2, y - arrow_length/2, f'Ry={Ry:.0f}N', 
                           ha='left', va='center', fontsize=9, color='blue', fontweight='bold')
            
            # Reakce momentu Mrz
            if abs(Mrz) > 1e-6:
                radius = 0.25
                # Směr momentu: kladný = proti směru hodinových ručiček
                if Mrz > 0:
                    # Kladný moment - proti směru hodin
                    theta1, theta2 = 2, 2*np.pi - 1
                    arrow_start_angle = theta2
                else:
                    # Záporný moment - po směru hodin  
                    theta1, theta2 = 1, 2*np.pi - 2
                    arrow_start_angle = theta1
                    
                # Kruhový oblouk
                theta = np.linspace(theta1, theta2, 50)
                arc_x = x + radius * np.cos(theta)
                arc_y = y + radius * np.sin(theta)
                ax.plot(arc_x, arc_y, 'blue', linewidth=3)
                
                # Šipka na konci oblouku
                arrow_x = x + radius * np.cos(arrow_start_angle)
                arrow_y = y + radius * np.sin(arrow_start_angle)
                
                if Mrz > 0:
                    # Směr šipky pro kladný moment
                    dx = -radius * np.sin(arrow_start_angle) * 0.4
                    dy = radius * np.cos(arrow_start_angle) * 0.4
                else:
                    # Směr šipky pro záporný moment
                    dx = radius * np.sin(arrow_start_angle) * 0.4
                    dy = -radius * np.cos(arrow_start_angle) * 0.4
                    
                ax.arrow(arrow_x - dx, arrow_y - dy, dx, dy,
                        head_width=radius/3, head_length=radius/4, fc='blue', ec='blue')
                
                # Popisek
                ax.text(x + 0.4, y + 0.3, f'Mrz={Mrz:.0f}Nm', 
                       ha='left', va='center', fontsize=9, color='blue', fontweight='bold')
        
        # Popisky a titul
        ax.set_xlabel('x [m]')
        ax.set_ylabel('y [m]')
        ax.set_title('Reakce v podporách', fontsize=14, fontweight='bold')
        
        # Legenda
        handles = []
        labels = []
        
        # Konstrukce
        handles.append(plt.Line2D([0], [0], color='gray', linewidth=2, alpha=0.5))
        labels.append('Konstrukce')
        
        # Podpory
        handles.append(plt.Line2D([0], [0], color=(0.5, 0.5, 0.5, 0.5), linewidth=2))
        labels.append('Podpory')
        
        # Reakce
        handles.append(plt.Line2D([0], [0], color='blue', linewidth=3))
        labels.append('Reakce')
        
        ax.legend(handles, labels, loc='upper right')
        
        # Informace o maximálních reakcích
        max_Rx = max(abs(r[0]) for r in self.reactions.values() if abs(r[0]) > 1e-6) if any(abs(r[0]) > 1e-6 for r in self.reactions.values()) else 0
        max_Ry = max(abs(r[1]) for r in self.reactions.values() if abs(r[1]) > 1e-6) if any(abs(r[1]) > 1e-6 for r in self.reactions.values()) else 0
        max_Mrz = max(abs(r[2]) for r in self.reactions.values() if abs(r[2]) > 1e-6) if any(abs(r[2]) > 1e-6 for r in self.reactions.values()) else 0
        
        info_parts = []
        if max_Rx > 0:
            info_parts.append(f"Max |Rx| = {max_Rx:.0f} N")
        if max_Ry > 0:
            info_parts.append(f"Max |Ry| = {max_Ry:.0f} N")
        if max_Mrz > 0:
            info_parts.append(f"Max |Mrz| = {max_Mrz:.0f} Nm")
        
        if info_parts:
            info_text = "Maximální reakce:\n" + "\n".join(info_parts)
            ax.text(0.02, 0.98, info_text, transform=ax.transAxes, 
                   verticalalignment='top', fontsize=9,
                   bbox=dict(boxstyle="round,pad=0.5", facecolor="lightblue", alpha=0.8))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Reakce uloženy: {save_path}")
        
        plt.show()
        return fig, ax
    