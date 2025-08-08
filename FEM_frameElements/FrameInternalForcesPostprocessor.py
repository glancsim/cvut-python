import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.widgets import CheckButtons
import plotly.graph_objects as go
import math

class FrameInternalForcesPostprocessor:
    def __init__(self, analysis):
        """
        Jednoduchý postprocessor pouze pro toggle vnitřních sil
        
        analysis: FrameAnalysis objekt s dokončenou analýzou
        """
        self.analysis = analysis
        self.nodes = analysis.nodes
        self.elements = analysis.elements
        self.supports = analysis.supports
        self.internal_forces = analysis.internal_forces
        
        # Parametry pro vykreslování
        self.node_size = 0.01
        self.support_size = 0.5
        
        # Pouze toggle pro vnitřní síly
        self.force_toggles = {
            'show_N': False,
            'show_V': False,
            'show_M': False
        }
        
    def _get_structure_bounds(self):
        """Vrátí hranice konstrukce"""
        x_coords = [pos[0] for pos in self.nodes.values()]
        y_coords = [pos[1] for pos in self.nodes.values()]
        
        x_min, x_max = min(x_coords), max(x_coords)
        y_min, y_max = min(y_coords), max(y_coords)
        
        margin = max(x_max - x_min, y_max - y_min) * 0.2
        return x_min - margin, x_max + margin, y_min - margin, y_max + margin

    def _draw_support_symbol(self, node_id, ax):
        """Nakreslí symbol podpory"""
        if node_id not in self.supports:
            return
            
        x, y = self.nodes[node_id]
        support_types = self.supports[node_id]
        color = (0.5, 0.5, 0.5, 0.8)
        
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
                [x, y], [x - size/2, y - size/2], [x + size/2, y - size/2], [x, y]
            ])
            ax.plot(triangle[:, 0], triangle[:, 1], color=color, linewidth=2)
            ax.fill(triangle[:-1, 0], triangle[:-1, 1], color='white', 
                   edgecolor=color, alpha=0.5)
                   
        elif len(support_types) == 1:
            # Posuvný kloub
            size = self.support_size
            constraint_dir = support_types[0]
            
            triangle = np.array([
                [x, y], [x - size/2, y - size/2], [x + size/2, y - size/2], [x, y]
            ])
            ax.plot(triangle[:, 0], triangle[:, 1], color=color, linewidth=2)
            ax.fill(triangle[:-1, 0], triangle[:-1, 1], color='white', 
                   edgecolor=color, alpha=0.5)
            
            circle_radius = size/8
            if constraint_dir == 'uy':
                circle1 = plt.Circle((x - size/4, y - size/2 - circle_radius), circle_radius, 
                                   color='white', ec=color, linewidth=1)
                circle2 = plt.Circle((x + size/4, y - size/2 - circle_radius), circle_radius, 
                                   color='white', ec=color, linewidth=1)
                ax.add_patch(circle1)
                ax.add_patch(circle2)

    def _draw_force_diagram(self, ax, force_type):
        """Nakreslí diagram vnitřních sil"""
        if not self.internal_forces:
            return
            
        # Najdeme maximální sílu pro škálování
        max_force = 0
        for forces in self.internal_forces.values():
            if force_type == 'N':
                max_force = max(max_force, abs(forces['N_start']), abs(forces['N_end']))
            elif force_type == 'V':
                max_force = max(max_force, abs(forces['V_start']), abs(forces['V_end']))
            else:  # M
                max_force = max(max_force, abs(forces['M_start']), abs(forces['M_end']))
        
        if max_force == 0:
            return
            
        # Škála pro pořadnice
        structure_size = max(max(pos[0] for pos in self.nodes.values()) - min(pos[0] for pos in self.nodes.values()),
                           max(pos[1] for pos in self.nodes.values()) - min(pos[1] for pos in self.nodes.values()))
        ordinate_scale = structure_size * 0.04 / max_force
        
        # Barvy pro různé typy sil
        colors = {'N': 'red', 'V': 'green', 'M': 'blue'}
        color = colors[force_type]
        
        for element in self.elements:
            elem_id = element['id']
            forces = self.internal_forces[elem_id]
            
            start_pos = self.nodes[element['start']]
            end_pos = self.nodes[element['end']]
            
            # Získáme síly
            if force_type == 'N':
                force_start = forces['N_start']
                force_end = forces['N_end']
                unit = 'N'
            elif force_type == 'V':
                force_start = forces['V_start']
                force_end = forces['V_end']
                unit = 'N'
            else:  # M
                force_start = forces['M_start']
                force_end = forces['M_end']
                unit = 'Nm'
            
            # Směr kolmice k prvku
            dx = end_pos[0] - start_pos[0]
            dy = end_pos[1] - start_pos[1]
            length = math.sqrt(dx**2 + dy**2)
            
            perp_x = -dy / length
            perp_y = dx / length
            
            # Pořadnice na začátku
            if abs(force_start) > 1e-6:
                if force_type == 'M':
                    ordinate_length = -force_start * ordinate_scale
                    end_x = start_pos[0] + perp_x * ordinate_length
                    end_y = start_pos[1] + perp_y * ordinate_length
                    
                    ax.plot([start_pos[0], end_x], [start_pos[1], end_y], 
                        color=color, linewidth=3, alpha=0.8)
                    
                    # Hodnota síly
                    # ax.text(end_x + perp_x * 0.2 + dx/4, end_y + perp_y * 0.2 + dy/4, f'{force_start:.0f}', 
                    #     ha='center', va='center', fontsize=7, color=color, 
                    #     fontweight='bold',
                    #     bbox=dict(boxstyle="round,pad=0.2", facecolor="white", 
                    #             edgecolor=color, alpha=0.9))
                else:
                    ordinate_length = force_start * ordinate_scale
                    end_x = start_pos[0] + perp_x * ordinate_length
                    end_y = start_pos[1] + perp_y * ordinate_length
                    
                    ax.plot([start_pos[0], end_x], [start_pos[1], end_y], 
                        color=color, linewidth=3, alpha=0.8)
                    
                    # Hodnota síly
                    # ax.text(end_x + perp_x * 0.2 + dx/4, end_y + perp_y * 0.2  + dy/4, f'{force_start:.0f}', 
                    #     ha='center', va='center', fontsize=7, color=color, 
                    #     fontweight='bold',
                    #     bbox=dict(boxstyle="round,pad=0.2", facecolor="white", 
                    #             edgecolor=color, alpha=0.9))
            
            # Pořadnice na konci
            if abs(force_end) > 1e-6:
                if force_type == 'M':
                    ordinate_length = -force_end * ordinate_scale
                    end_x = end_pos[0] + perp_x * ordinate_length
                    end_y = end_pos[1] + perp_y * ordinate_length
                    
                    ax.plot([end_pos[0], end_x], [end_pos[1], end_y], 
                        color=color, linewidth=3, alpha=0.8)
                    
                    # Hodnota síly
                    # ax.text(end_x + perp_x * 0.2 - dx/4, end_y + perp_y * 0.2 - dy/4, f'{force_end:.0f}', 
                    #     ha='center', va='center', fontsize=7, color=color, 
                    #     fontweight='bold',
                    #     bbox=dict(boxstyle="round,pad=0.2", facecolor="white", 
                    #             edgecolor=color, alpha=0.9))
                else:
                    ordinate_length = force_end * ordinate_scale
                    end_x = end_pos[0] + perp_x * ordinate_length
                    end_y = end_pos[1] + perp_y * ordinate_length
                    
                    ax.plot([end_pos[0], end_x], [end_pos[1], end_y], 
                        color=color, linewidth=3, alpha=0.8)
                    
                    # Hodnota síly
                    # ax.text(end_x + perp_x * 0.2 - dx/4, end_y + perp_y * 0.2 - dy/4, f'{force_end:.0f}', 
                    #     ha='center', va='center', fontsize=7, color=color, 
                    #     fontweight='bold',
                    #     bbox=dict(boxstyle="round,pad=0.2", facecolor="white", 
                    #             edgecolor=color, alpha=0.9))

    def _draw_basic_structure(self, ax):
        """Nakreslí základní konstrukci (vždy zobrazeno)"""
        # Nastavení os
        x_min, x_max, y_min, y_max = self._get_structure_bounds()
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        
        # Konstrukce
        for element in self.elements:
            start_pos = self.nodes[element['start']]
            end_pos = self.nodes[element['end']]
            
            ax.plot([start_pos[0], end_pos[0]], [start_pos[1], end_pos[1]], 
                   color=(0.5, 0.5, 0.5, 0.8), linewidth=3, alpha=0.8)
            
            # # Číslo prvku
            # mid_x = (start_pos[0] + end_pos[0]) / 2
            # mid_y = (start_pos[1] + end_pos[1]) / 2
            # ax.text(mid_x, mid_y, f'E{element["id"]}', 
            #        ha='center', va='center', fontsize=9, 
            #        bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow", alpha=0.8))
        
        # Podpory
        for node_id in self.supports.keys():
            self._draw_support_symbol(node_id, ax)
        
        ax.set_xlabel('x [m]')
        ax.set_ylabel('y [m]')

    def _update_plot(self, ax):
        """Aktualizuje graf podle toggle stavů"""
        ax.clear()
        
        # Vždy nakreslíme základní konstrukci
        self._draw_basic_structure(ax)
        
        # Přidáme diagramy podle toggle stavů
        if self.force_toggles['show_N']:
            self._draw_force_diagram(ax, 'N')
        
        if self.force_toggles['show_V']:
            self._draw_force_diagram(ax, 'V')
        
        if self.force_toggles['show_M']:
            self._draw_force_diagram(ax, 'M')
        
        # Dynamický titul
        active_forces = []
        if self.force_toggles['show_N']:
            active_forces.append('N')
        if self.force_toggles['show_V']:
            active_forces.append('V')
        if self.force_toggles['show_M']:
            active_forces.append('M')
        
        if active_forces:
            title = f'Konstrukce + diagramy: {", ".join(active_forces)}'
        else:
            title = 'Konstrukce (bez diagramů)'
            
        ax.set_title(title, fontsize=14, fontweight='bold')

    def create_matplotlib_toggle(self):
        """
        Vytvoří matplotlib plot s jednoduchými toggle checkboxy pro N, V, M
        """
        fig = plt.figure(figsize=(14, 8))
        
        # Hlavní graf
        ax_main = plt.subplot2grid((8, 10), (0, 1), colspan=9, rowspan=8)
        
        # Panel pro checkboxy
        ax_panel = plt.subplot2grid((8, 10), (0, 0), colspan=1, rowspan=8)
        ax_panel.set_xlim(0, 1)
        ax_panel.set_ylim(0, 1)
        ax_panel.axis('off')
        
        # Vytvoření checkboxů pro N, V, M
        checkbox_labels = ['N', 'V', 'M']
        checkbox_keys = ['show_N', 'show_V', 'show_M']
        checkbox_colors = ['red', 'green', 'blue']
        
        self.checkboxes = {}
        
        for i, (label, key, color) in enumerate(zip(checkbox_labels, checkbox_keys, checkbox_colors)):
            y_pos = 0.8 - i * 0.15
            
            # Checkbox
            checkbox_ax = plt.axes([0.02, y_pos - 0.03, 0.08, 0.06])
            checkbox = CheckButtons(checkbox_ax, [label], [self.force_toggles[key]])
            
            # Nastavení barvy
            checkbox.labels[0].set_color(color)
            checkbox.labels[0].set_fontsize(14)
            checkbox.labels[0].set_fontweight('bold')
            
            # Callback funkce
            def make_callback(key):
                def callback(val):
                    self.force_toggles[key] = not self.force_toggles[key]
                    self._update_plot(ax_main)
                    plt.draw()
                return callback
            
            checkbox.on_clicked(make_callback(key))
            self.checkboxes[key] = checkbox
        
        # Popis
        ax_panel.text(0.5, 0.4, 'Vnitřní síly:', ha='center', va='center', 
                     fontsize=12, fontweight='bold', transform=ax_panel.transAxes)
        
        ax_panel.text(0.5, 0.3, 'N = Normálové\nV = Posouvající\nM = Momenty', 
                     ha='center', va='center', fontsize=10, 
                     transform=ax_panel.transAxes)
        
        ax_panel.text(0.5, 0.1, 'Klikněte na\ncheckboxy pro\nzapnutí/vypnutí', 
                     ha='center', va='center', fontsize=9, style='italic',
                     transform=ax_panel.transAxes)
        
        # Počáteční vykreslení
        self._update_plot(ax_main)
        
        plt.tight_layout()
        plt.show()
        
        return fig, ax_main

    def create_plotly_toggle(self, save_html=None):
        """
        Vytvoří Plotly graf s dropdown menu pro N, V, M
        """
        fig = go.Figure()
        
        # Základní konstrukce
        for element in self.elements:
            start_pos = self.nodes[element['start']]
            end_pos = self.nodes[element['end']]
            
            fig.add_trace(go.Scatter(
                x=[start_pos[0], end_pos[0]],
                y=[start_pos[1], end_pos[1]],
                mode='lines',
                line=dict(color='black', width=4),
                name='Konstrukce',
                showlegend=True if element['id'] == 1 else False,
                hovertemplate=f"Prvek {element['id']}<extra></extra>",
                visible=True
            ))
        
        # Uzly
        nodes_x = [pos[0] for pos in self.nodes.values()]
        nodes_y = [pos[1] for pos in self.nodes.values()]
        nodes_text = [str(node_id) for node_id in self.nodes.keys()]
        
        fig.add_trace(go.Scatter(
            x=nodes_x,
            y=nodes_y,
            mode='markers+text',
            marker=dict(size=12, color='black'),
            text=nodes_text,
            textposition="top center",
            name='Uzly',
            hovertemplate='Uzel %{text}<extra></extra>',
            visible=True
        ))
        
        # Diagramy sil (zpočátku skryté)
        if self.internal_forces:
            fig.add_trace(self._create_plotly_force_trace('N', visible=False))
            fig.add_trace(self._create_plotly_force_trace('V', visible=False))
            fig.add_trace(self._create_plotly_force_trace('M', visible=False))
        
        # Dropdown menu
        dropdown_buttons = [
            {
                'label': 'Pouze konstrukce',
                'method': 'update',
                'args': [{'visible': self._get_visibility_pattern('none')}]
            },
            {
                'label': 'N - Normálové síly',
                'method': 'update',
                'args': [{'visible': self._get_visibility_pattern('N')}]
            },
            {
                'label': 'V - Posouvající síly',
                'method': 'update',
                'args': [{'visible': self._get_visibility_pattern('V')}]
            },
            {
                'label': 'M - Momenty',
                'method': 'update',
                'args': [{'visible': self._get_visibility_pattern('M')}]
            },
            {
                'label': 'N + V',
                'method': 'update',
                'args': [{'visible': self._get_visibility_pattern('NV')}]
            },
            {
                'label': 'N + M',
                'method': 'update',
                'args': [{'visible': self._get_visibility_pattern('NM')}]
            },
            {
                'label': 'V + M',
                'method': 'update',
                'args': [{'visible': self._get_visibility_pattern('VM')}]
            },
            {
                'label': 'Všechny síly (N + V + M)',
                'method': 'update',
                'args': [{'visible': self._get_visibility_pattern('all')}]
            }
        ]
        
        # Layout
        fig.update_layout(
            title="Konstrukce s diagramy vnitřních sil",
            xaxis_title="x [m]",
            yaxis_title="y [m]",
            showlegend=True,
            hovermode='closest',
            
            # Dropdown menu
            updatemenus=[
                {
                    'buttons': dropdown_buttons,
                    'direction': 'down',
                    'showactive': True,
                    'x': 0.01,
                    'xanchor': 'left',
                    'y': 1.15,
                    'yanchor': 'top',
                    'bgcolor': 'lightblue',
                    'bordercolor': 'blue',
                    'borderwidth': 1
                }
            ],
            
            annotations=[
                {
                    'text': 'Vyberte diagramy:',
                    'x': 0.01,
                    'y': 1.18,
                    'xref': 'paper',
                    'yref': 'paper',
                    'showarrow': False,
                    'font': {'size': 12, 'color': 'black'}
                }
            ]
        )
        
        # Nastavení os
        x_min, x_max, y_min, y_max = self._get_structure_bounds()
        fig.update_xaxes(range=[x_min, x_max])
        fig.update_yaxes(range=[y_min, y_max], scaleanchor="x", scaleratio=1)
        
        if save_html:
            fig.write_html(save_html)
            print(f"Plotly graf uložen jako {save_html}")
        
        fig.show()
        return fig

    def _create_plotly_force_trace(self, force_type, visible=False):
        """Vytvoří Plotly trace pro diagram sil"""
        if not self.internal_forces:
            return go.Scatter(x=[], y=[], visible=visible)
        
        all_x, all_y = [], []
        hover_texts = []
        
        # Najdeme maximální sílu pro škálování
        max_force = 0
        for forces in self.internal_forces.values():
            if force_type == 'N':
                max_force = max(max_force, abs(forces['N_start']), abs(forces['N_end']))
            elif force_type == 'V':
                max_force = max(max_force, abs(forces['V_start']), abs(forces['V_end']))
            else:  # M
                max_force = max(max_force, abs(forces['M_start']), abs(forces['M_end']))
        
        if max_force == 0:
            return go.Scatter(x=[], y=[], visible=visible)
        
        # Škála pro pořadnice
        structure_size = max(max(pos[0] for pos in self.nodes.values()) - min(pos[0] for pos in self.nodes.values()),
                           max(pos[1] for pos in self.nodes.values()) - min(pos[1] for pos in self.nodes.values()))
        ordinate_scale = structure_size * 0.04 / max_force
        
        for element in self.elements:
            elem_id = element['id']
            forces = self.internal_forces[elem_id]
            
            start_pos = self.nodes[element['start']]
            end_pos = self.nodes[element['end']]
            
            # Získáme síly
            if force_type == 'N':
                force_start = forces['N_start']*(-1)
                force_end = forces['N_end']
                unit = 'N'
            elif force_type == 'V':
                force_start = forces['V_start']
                force_end = -forces['V_end']
                unit = 'N'
            else:  # M
                force_start = forces['M_start']
                force_end = forces['M_end']
                unit = 'Nm'
            
            # Směr kolmice k prvku
            dx = end_pos[0] - start_pos[0]
            dy = end_pos[1] - start_pos[1]
            length = math.sqrt(dx**2 + dy**2)
            
            perp_x = -dy / length
            perp_y = dx / length
            
            # Pořadnice na začátku
            if abs(force_start) > 1e-6:
                ordinate_length = force_start * ordinate_scale
                end_x = start_pos[0] + perp_x * ordinate_length
                end_y = start_pos[1] + perp_y * ordinate_length
                
                all_x.extend([start_pos[0], end_x, None])
                all_y.extend([start_pos[1], end_y, None])
                hover_texts.extend([
                    f"Prvek {elem_id} - začátek<br>{force_type}: {force_start:.1f} {unit}",
                    f"Prvek {elem_id} - začátek<br>{force_type}: {force_start:.1f} {unit}",
                    ""
                ])
            
            # Pořadnice na konci
            if abs(force_end) > 1e-6:
                ordinate_length = force_end * ordinate_scale
                end_x = end_pos[0] + perp_x * ordinate_length
                end_y = end_pos[1] + perp_y * ordinate_length
                
                all_x.extend([end_pos[0], end_x, None])
                all_y.extend([end_pos[1], end_y, None])
                hover_texts.extend([
                    f"Prvek {elem_id} - konec<br>{force_type}: {force_end:.1f} {unit}",
                    f"Prvek {elem_id} - konec<br>{force_type}: {force_end:.1f} {unit}",
                    ""
                ])
        
        # Barva podle typu síly
        colors = {'N': 'red', 'V': 'green', 'M': 'blue'}
        
        return go.Scatter(
            x=all_x,
            y=all_y,
            mode='lines',
            line=dict(color=colors[force_type], width=3),
            name=f'{force_type} diagram',
            hovertemplate='%{hovertext}<extra></extra>',
            hovertext=hover_texts,
            visible=visible
        )

    def _get_visibility_pattern(self, mode):
        """Vrátí pattern viditelnosti pro různé kombinace sil"""
        num_elements = len(self.elements)
        
        # Základní pattern: konstrukce (elementy) + uzly (vždy viditelné)
        pattern = [True] * num_elements + [True]
        
        # Přidáme N, V, M podle módu
        if mode == 'none':
            pattern.extend([False, False, False])  # N, V, M
        elif mode == 'N':
            pattern.extend([True, False, False])
        elif mode == 'V':
            pattern.extend([False, True, False])
        elif mode == 'M':
            pattern.extend([False, False, True])
        elif mode == 'NV':
            pattern.extend([True, True, False])
        elif mode == 'NM':
            pattern.extend([True, False, True])
        elif mode == 'VM':
            pattern.extend([False, True, True])
        elif mode == 'all':
            pattern.extend([True, True, True])
        
        return pattern
