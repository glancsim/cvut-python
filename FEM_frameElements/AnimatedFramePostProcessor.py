import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.offline as pyo
import math
import time

class AnimatedFramePostProcessor:
    def __init__(self, analysis):
        """
        Rozšířená verze postprocessoru s animacemi
        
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
        self.node_size = 0.05
        self.support_size = 0.5
        self.default_deformation_scale = 10
        
        # Animační parametry
        self.animation_speed = 100  # ms mezi framy
        self.animation_cycles = 2   # kolik cyklů animace
        self.animation_frames = 50  # počet framů na cyklus
        
    def _get_structure_bounds(self, include_deformation=False, scale_factor=10):
        """Vrátí hranice konstrukce pro správné škálování"""
        x_coords = [pos[0] for pos in self.nodes.values()]
        y_coords = [pos[1] for pos in self.nodes.values()]
        
        if include_deformation and self.displacements:
            # Přidáme deformované pozice
            for node_id, pos in self.nodes.items():
                def_x = pos[0] + self.displacements[node_id][0] * scale_factor
                def_y = pos[1] + self.displacements[node_id][1] * scale_factor
                x_coords.extend([def_x])
                y_coords.extend([def_y])
        
        x_min, x_max = min(x_coords), max(x_coords)
        y_min, y_max = min(y_coords), max(y_coords)
        
        # Přidáme okraj
        margin = max(x_max - x_min, y_max - y_min) * 0.15
        
        return x_min - margin, x_max + margin, y_min - margin, y_max + margin

    def _draw_support_symbol(self, node_id, ax, alpha=1.0):
        """Nakreslí symbol podpory s možností nastavit průhlednost"""
        if node_id not in self.supports:
            return
            
        x, y = self.nodes[node_id]
        support_types = self.supports[node_id]
        color = (0.5, 0.5, 0.5, alpha * 0.8)
        
        if set(support_types) == {'ux', 'uy', 'rz'}:
            # Pevná podpora
            size = self.support_size
            line_y = y
            ax.plot([x - size/2, x + size/2], [line_y, line_y], color=color, linewidth=3)
            
            # Šikmé šrafování
            num_lines = 5
            for i in range(num_lines):
                x_start = x - size/2 + i * size/(num_lines-1)
                ax.plot([x_start, x_start - size/4], [line_y, line_y - size/3], color=color, linewidth=1)
                
        elif set(support_types) == {'ux', 'uy'}:
            # Pevný kloub
            size = self.support_size
            triangle = np.array([
                [x, y],
                [x - size/2, y - size/2],
                [x + size/2, y - size/2],
                [x, y]
            ])
            
            ax.plot(triangle[:, 0], triangle[:, 1], color=color, linewidth=2)
            ax.fill(triangle[:-1, 0], triangle[:-1, 1], color='white', 
                   edgecolor=color, alpha=alpha*0.5)
                   
        elif len(support_types) == 1:
            # Posuvný kloub
            size = self.support_size
            constraint_dir = support_types[0]
            
            # Nejdřív trojúhelník
            triangle = np.array([
                [x, y],
                [x - size/2, y - size/2],
                [x + size/2, y - size/2],
                [x, y]
            ])
            
            ax.plot(triangle[:, 0], triangle[:, 1], color=color, linewidth=2)
            ax.fill(triangle[:-1, 0], triangle[:-1, 1], color='white', 
                   edgecolor=color, alpha=alpha*0.5)
            
            # Kolečka
            circle_radius = size/8
            if constraint_dir == 'uy':
                circle1 = plt.Circle((x - size/4, y - size/2 - circle_radius), circle_radius, 
                                   color='white', ec=color, linewidth=1, alpha=alpha)
                circle2 = plt.Circle((x + size/4, y - size/2 - circle_radius), circle_radius, 
                                   color='white', ec=color, linewidth=1, alpha=alpha)
                ax.add_patch(circle1)
                ax.add_patch(circle2)

    def animate_deformation_matplotlib(self, max_scale_factor=None, save_gif=None):
        """
        Vytvoří matplotlib animaci deformací s plynulým přechodem
        """
        if self.displacements is None:
            print("Chyba: Nejsou dostupné výsledky deformací!")
            return
            
        if max_scale_factor is None:
            max_scale_factor = self.default_deformation_scale
            
        # Nastavení figury
        fig, ax = plt.subplots(figsize=(12, 8))
        x_min, x_max, y_min, y_max = self._get_structure_bounds(True, max_scale_factor)
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        
        # Vypočítáme maximum deformací pro info
        max_def = max(abs(disp[0]) for disp in self.displacements.values())
        max_def = max(max_def, max(abs(disp[1]) for disp in self.displacements.values()))
        
        # Funkce pro jeden frame animace
        def animate_frame(frame):
            ax.clear()
            ax.set_xlim(x_min, x_max)
            ax.set_ylim(y_min, y_max)
            ax.set_aspect('equal')
            ax.grid(True, alpha=0.3)
            
            # Vypočítáme aktuální deformační faktor (sinová vlna pro plynulou animaci)
            # Vytvoříme 2 kompletní cykly
            total_frames = self.animation_frames * self.animation_cycles
            phase = 2 * np.pi * self.animation_cycles * frame / total_frames
            current_scale = max_scale_factor * np.sin(phase)**2  # 0 až max_scale_factor
            
            # Původní konstrukce (tenká šedá)
            for element in self.elements:
                start_pos = self.nodes[element['start']]
                end_pos = self.nodes[element['end']]
                
                ax.plot([start_pos[0], end_pos[0]], [start_pos[1], end_pos[1]], 
                       'gray', linewidth=2, alpha=0.4, linestyle='--')
            
            # Deformovaná konstrukce
            for element in self.elements:
                start_node = element['start']
                end_node = element['end']
                
                # Původní pozice
                start_orig = self.nodes[start_node]
                end_orig = self.nodes[end_node]
                
                # Deformované pozice s aktuálním škálováním
                start_def = [
                    start_orig[0] + self.displacements[start_node][0] * current_scale,
                    start_orig[1] + self.displacements[start_node][1] * current_scale
                ]
                end_def = [
                    end_orig[0] + self.displacements[end_node][0] * current_scale,
                    end_orig[1] + self.displacements[end_node][1] * current_scale
                ]
                
                # Barva závislá na deformaci (od modré k červené)
                intensity = current_scale / max_scale_factor
                color = (intensity, 0, 1-intensity)  # Přechod modrá → červená
                
                ax.plot([start_def[0], end_def[0]], [start_def[1], end_def[1]], 
                       color=color, linewidth=4, alpha=0.8)
            
            # Uzly
            for node_id, pos in self.nodes.items():
                # Původní uzel
                circle_orig = plt.Circle(pos, self.node_size*0.8, 
                                       color='gray', alpha=0.5, zorder=3)
                ax.add_patch(circle_orig)
                
                # Deformovaný uzel
                def_pos = [
                    pos[0] + self.displacements[node_id][0] * current_scale,
                    pos[1] + self.displacements[node_id][1] * current_scale
                ]
                
                intensity = current_scale / max_scale_factor
                node_color = (intensity, 0, 1-intensity)
                
                circle_def = plt.Circle(def_pos, self.node_size, 
                                      color=node_color, zorder=5, alpha=0.9)
                ax.add_patch(circle_def)
                
                # Číslo uzlu
                ax.text(def_pos[0], def_pos[1] + 0.15, f'{node_id}', 
                       ha='center', va='bottom', fontsize=9, fontweight='bold',
                       color='black')
                
                # Šipka posunutí (pouze pokud je viditelná)
                if current_scale > 0.1:
                    displacement_mag = np.sqrt(self.displacements[node_id][0]**2 + 
                                             self.displacements[node_id][1]**2)
                    if displacement_mag > 1e-8:
                        ax.arrow(pos[0], pos[1], 
                                self.displacements[node_id][0] * current_scale,
                                self.displacements[node_id][1] * current_scale,
                                head_width=0.03, head_length=0.02, 
                                fc='green', ec='green', alpha=0.6, linewidth=2)
            
            # Podpory
            for node_id in self.supports.keys():
                self._draw_support_symbol(node_id, ax, alpha=0.7)
            
            # Titul s aktuálním měřítkem
            current_percent = (current_scale / max_scale_factor) * 100
            ax.set_title(f'Animace deformací - Měřítko: {current_scale:.1f}× ({current_percent:.0f}%)', 
                        fontsize=14, fontweight='bold')
            
            # Info box
            info_text = f"Max. deformace: {max_def:.6f} m\nMěřítko: {current_scale:.1f}×\nFrame: {frame+1}/{total_frames}"
            ax.text(0.02, 0.98, info_text, transform=ax.transAxes, 
                   verticalalignment='top', fontsize=10,
                   bbox=dict(boxstyle="round,pad=0.5", facecolor="white", alpha=0.9))
            
            ax.set_xlabel('x [m]')
            ax.set_ylabel('y [m]')
        
        # Vytvoření animace
        total_frames = self.animation_frames * self.animation_cycles
        anim = FuncAnimation(fig, animate_frame, frames=total_frames, 
                           interval=self.animation_speed, repeat=True, blit=False)
        
        # Uložení jako GIF
        if save_gif:
            print(f"Ukládám animaci jako {save_gif}...")
            anim.save(save_gif, writer='pillow', fps=10, dpi=100)
            print("Animace uložena!")
        
        plt.tight_layout()
        plt.show()
        
        return anim

    def animate_deformation_plotly(self, max_scale_factor=None, save_html=None):
        """
        Vytvoří interaktivní Plotly animaci s ovládacími prvky
        """
        if self.displacements is None:
            print("Chyba: Nejsou dostupné výsledky deformací!")
            return
            
        if max_scale_factor is None:
            max_scale_factor = self.default_deformation_scale
            
        # Vytvoříme data pro různé fáze animace
        frames_data = []
        steps = 60  # Počet kroků v animaci
        
        # Vypočítáme maximum deformací
        max_def = max(abs(disp[0]) for disp in self.displacements.values())
        max_def = max(max_def, max(abs(disp[1]) for disp in self.displacements.values()))
        
        for i in range(steps):
            # Sinová vlna pro plynulou animaci tam a zpět
            phase = 2 * np.pi * i / steps
            current_scale = max_scale_factor * (1 + np.sin(phase)) / 2  # 0 až max_scale_factor
            
            frame_data = {
                'original_elements': [],
                'deformed_elements': [],
                'original_nodes': [],
                'deformed_nodes': [],
                'supports': [],
                'arrows': [],
                'scale': current_scale
            }
            
            # Původní konstrukce
            for element in self.elements:
                start_pos = self.nodes[element['start']]
                end_pos = self.nodes[element['end']]
                
                frame_data['original_elements'].append({
                    'x': [start_pos[0], end_pos[0]],
                    'y': [start_pos[1], end_pos[1]],
                    'element_id': element['id']
                })
            
            # Deformovaná konstrukce
            for element in self.elements:
                start_node = element['start']
                end_node = element['end']
                
                start_orig = self.nodes[start_node]
                end_orig = self.nodes[end_node]
                
                start_def = [
                    start_orig[0] + self.displacements[start_node][0] * current_scale,
                    start_orig[1] + self.displacements[start_node][1] * current_scale
                ]
                end_def = [
                    end_orig[0] + self.displacements[end_node][0] * current_scale,
                    end_orig[1] + self.displacements[end_node][1] * current_scale
                ]
                
                frame_data['deformed_elements'].append({
                    'x': [start_def[0], end_def[0]],
                    'y': [start_def[1], end_def[1]],
                    'element_id': element['id']
                })
            
            # Uzly
            for node_id, pos in self.nodes.items():
                frame_data['original_nodes'].append({
                    'x': pos[0], 'y': pos[1], 'id': node_id
                })
                
                def_pos = [
                    pos[0] + self.displacements[node_id][0] * current_scale,
                    pos[1] + self.displacements[node_id][1] * current_scale
                ]
                
                frame_data['deformed_nodes'].append({
                    'x': def_pos[0], 'y': def_pos[1], 'id': node_id,
                    'disp_x': self.displacements[node_id][0],
                    'disp_y': self.displacements[node_id][1],
                    'disp_r': self.displacements[node_id][2]
                })
            
            frames_data.append(frame_data)
        
        # Vytvoření Plotly figury
        fig = go.Figure()
        
        # Počáteční frame (bez deformace)
        initial_frame = frames_data[0]
        
        # Původní konstrukce
        for elem in initial_frame['original_elements']:
            fig.add_trace(go.Scatter(
                x=elem['x'], y=elem['y'],
                mode='lines',
                line=dict(color='lightgray', width=3, dash='dash'),
                name='Původní tvar',
                showlegend=True if elem['element_id'] == 1 else False,
                hovertemplate=f"Prvek {elem['element_id']}<br>Původní poloha<extra></extra>"
            ))
        
        # Deformovaná konstrukce
        for elem in initial_frame['deformed_elements']:
            fig.add_trace(go.Scatter(
                x=elem['x'], y=elem['y'],
                mode='lines',
                line=dict(color='red', width=4),
                name='Deformovaný tvar',
                showlegend=True if elem['element_id'] == 1 else False,
                hovertemplate=f"Prvek {elem['element_id']}<br>Deformovaná poloha<extra></extra>"
            ))
        
        # Původní uzly
        orig_nodes_x = [node['x'] for node in initial_frame['original_nodes']]
        orig_nodes_y = [node['y'] for node in initial_frame['original_nodes']]
        orig_nodes_text = [f"Uzel {node['id']}" for node in initial_frame['original_nodes']]
        
        fig.add_trace(go.Scatter(
            x=orig_nodes_x, y=orig_nodes_y,
            mode='markers+text',
            marker=dict(size=8, color='gray'),
            text=[str(node['id']) for node in initial_frame['original_nodes']],
            textposition="top center",
            name='Původní uzly',
            hovertemplate='%{text}<br>Původní poloha<extra></extra>'
        ))
        
        # Deformované uzly
        def_nodes_x = [node['x'] for node in initial_frame['deformed_nodes']]
        def_nodes_y = [node['y'] for node in initial_frame['deformed_nodes']]
        def_nodes_hover = [
            f"Uzel {node['id']}<br>" +
            f"ux: {node['disp_x']:.6f} m<br>" +
            f"uy: {node['disp_y']:.6f} m<br>" +
            f"rz: {node['disp_r']:.6f} rad<br>" +
            f"Měřítko: {initial_frame['scale']:.1f}×"
            for node in initial_frame['deformed_nodes']
        ]
        
        fig.add_trace(go.Scatter(
            x=def_nodes_x, y=def_nodes_y,
            mode='markers',
            marker=dict(size=10, color='red'),
            name='Deformované uzly',
            hovertemplate='%{hovertext}<extra></extra>',
            hovertext=def_nodes_hover
        ))
        
        # Vytvoření frames pro animaci
        animation_frames = []
        for i, frame_data in enumerate(frames_data):
            frame_traces = []
            
            # Aktualizace všech trace dat
            trace_idx = 0
            
            # Původní konstrukce
            for elem in frame_data['original_elements']:
                frame_traces.append(go.Scatter(x=elem['x'], y=elem['y']))
                trace_idx += 1
            
            # Deformovaná konstrukce
            for elem in frame_data['deformed_elements']:
                frame_traces.append(go.Scatter(x=elem['x'], y=elem['y']))
                trace_idx += 1
            
            # Původní uzly
            orig_nodes_x = [node['x'] for node in frame_data['original_nodes']]
            orig_nodes_y = [node['y'] for node in frame_data['original_nodes']]
            frame_traces.append(go.Scatter(x=orig_nodes_x, y=orig_nodes_y))
            
            # Deformované uzly
            def_nodes_x = [node['x'] for node in frame_data['deformed_nodes']]
            def_nodes_y = [node['y'] for node in frame_data['deformed_nodes']]
            def_nodes_hover = [
                f"Uzel {node['id']}<br>" +
                f"ux: {node['disp_x']:.6f} m<br>" +
                f"uy: {node['disp_y']:.6f} m<br>" +
                f"rz: {node['disp_r']:.6f} rad<br>" +
                f"Měřítko: {frame_data['scale']:.1f}×"
                for node in frame_data['deformed_nodes']
            ]
            frame_traces.append(go.Scatter(
                x=def_nodes_x, y=def_nodes_y,
                hovertext=def_nodes_hover
            ))
            
            animation_frames.append(go.Frame(
                data=frame_traces,
                name=f"frame_{i}",
                layout=go.Layout(
                    title=f"Animace deformací - Měřítko: {frame_data['scale']:.1f}× ({(frame_data['scale']/max_scale_factor)*100:.0f}%)"
                )
            ))
        
        fig.frames = animation_frames
        
        # Layout a ovládací prvky
        fig.update_layout(
            title=f"Interaktivní animace deformací<br>Max. deformace: {max_def:.6f} m",
            xaxis_title="x [m]",
            yaxis_title="y [m]",
            showlegend=True,
            hovermode='closest',
            
            # Animační ovládání
            updatemenus=[
                {
                    "buttons": [
                        {
                            "args": [None, {"frame": {"duration": 100, "redraw": True},
                                          "fromcurrent": True, "transition": {"duration": 50}}],
                            "label": "▶ Play",
                            "method": "animate"
                        },
                        {
                            "args": [[None], {"frame": {"duration": 0, "redraw": True},
                                            "mode": "immediate", "transition": {"duration": 0}}],
                            "label": "⏸ Pause",
                            "method": "animate"
                        }
                    ],
                    "direction": "left",
                    "pad": {"r": 10, "t": 87},
                    "showactive": False,
                    "type": "buttons",
                    "x": 0.1,
                    "xanchor": "right",
                    "y": 0,
                    "yanchor": "top"
                }
            ],
            
            # Slider pro manuální ovládání
            sliders=[{
                "active": 0,
                "yanchor": "top",
                "xanchor": "left",
                "currentvalue": {
                    "font": {"size": 20},
                    "prefix": "Frame:",
                    "visible": True,
                    "xanchor": "right"
                },
                "transition": {"duration": 50, "easing": "cubic-in-out"},
                "pad": {"b": 10, "t": 50},
                "len": 0.9,
                "x": 0.1,
                "y": 0,
                "steps": [
                    {
                        "args": [[f"frame_{i}"],
                                {"frame": {"duration": 100, "redraw": True},
                                 "mode": "immediate",
                                 "transition": {"duration": 50}}],
                        "label": f"{i}",
                        "method": "animate"
                    }
                    for i in range(len(frames_data))
                ]
            }]
        )
        
        # Nastavení os
        x_min, x_max, y_min, y_max = self._get_structure_bounds(True, max_scale_factor)
        fig.update_xaxes(range=[x_min, x_max])
        fig.update_yaxes(range=[y_min, y_max], scaleanchor="x", scaleratio=1)
        
        # Uložení jako HTML
        if save_html:
            fig.write_html(save_html)
            print(f"Interaktivní animace uložena jako {save_html}")
        
        fig.show()
        return fig

    def create_deformation_comparison(self, scale_factors=[1, 5, 10, 20]):
        """
        Vytvoří srovnání deformací při různých měřítkách
        """
        if self.displacements is None:
            print("Chyba: Nejsou dostupné výsledky deformací!")
            return
            
        num_scales = len(scale_factors)
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        axes = axes.flatten()
        
        for idx, scale in enumerate(scale_factors):
            ax = axes[idx]
            
            # Nastavení os
            x_min, x_max, y_min, y_max = self._get_structure_bounds(True, scale)
            ax.set_xlim(x_min, x_max)
            ax.set_ylim(y_min, y_max)
            ax.set_aspect('equal')
            ax.grid(True, alpha=0.3)
            
            # Původní konstrukce
            for element in self.elements:
                start_pos = self.nodes[element['start']]
                end_pos = self.nodes[element['end']]
                
                ax.plot([start_pos[0], end_pos[0]], [start_pos[1], end_pos[1]], 
                       'gray', linewidth=2, alpha=0.5, linestyle='--')
            
            # Deformovaná konstrukce
            for element in self.elements:
                start_node = element['start']
                end_node = element['end']
                
                start_orig = self.nodes[start_node]
                end_orig = self.nodes[end_node]
                
                start_def = [
                    start_orig[0] + self.displacements[start_node][0] * scale,
                    start_orig[1] + self.displacements[start_node][1] * scale
                ]
                end_def = [
                    end_orig[0] + self.displacements[end_node][0] * scale,
                    end_orig[1] + self.displacements[end_node][1] * scale
                ]
                
                ax.plot([start_def[0], end_def[0]], [start_def[1], end_def[1]], 
                       'red', linewidth=3)
            
            # Uzly
            for node_id, pos in self.nodes.items():
                # Původní uzel
                circle_orig = plt.Circle(pos, self.node_size*0.7, 
                                       color='gray', alpha=0.5, zorder=3)
                ax.add_patch(circle_orig)
                
                # Deformovaný uzel
                def_pos = [
                    pos[0] + self.displacements[node_id][0] * scale,
                    pos[1] + self.displacements[node_id][1] * scale
                ]
                
                circle_def = plt.Circle(def_pos, self.node_size, 
                                      color='red', zorder=5)
                ax.add_patch(circle_def)
                
                ax.text(def_pos[0], def_pos[1] + 0.1, f'{node_id}', 
                       ha='center', va='bottom', fontsize=8, fontweight='bold')
            
            # Podpory
            for node_id in self.supports.keys():
                self._draw_support_symbol(node_id, ax)
            
            ax.set_title(f'Měřítko {scale}×', fontsize=12, fontweight='bold')
            ax.set_xlabel('x [m]')
            ax.set_ylabel('y [m]')
        
        plt.suptitle('Srovnání deformací při různých měřítkách', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.show()
        
        return fig, axes