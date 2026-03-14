import math
import copy

class ElementMeshGenerator:
    def __init__(self, max_element_length=None, min_elements_per_member=1, preserve_intermediate_nodes=True):
        """
        Generátor sítě elementů pro jemnější dělení prvků
        
        Parameters:
        -----------
        max_element_length : float, optional
            Maximální délka jednoho elementu [m]
        min_elements_per_member : int, default=1
            Minimální počet elementů na jeden původní prut
        preserve_intermediate_nodes : bool, default=True
            Zda zachovat původní uzly, které leží uvnitř nově rozdělených prvků
        """
        self.max_element_length = max_element_length
        self.min_elements_per_member = min_elements_per_member
        self.preserve_intermediate_nodes = preserve_intermediate_nodes
        
    def _calculate_member_length(self, start_pos, end_pos):
        """Vypočítá délku prutu"""
        dx = end_pos[0] - start_pos[0]
        dy = end_pos[1] - start_pos[1]
        return math.sqrt(dx**2 + dy**2)
    
    def _determine_divisions(self, member_length):
        """
        Určí počet dílů pro rozdělení prutu
        
        Returns:
        --------
        int : počet dílů (počet nových elementů)
        """
        divisions_from_length = 1
        if self.max_element_length is not None:
            divisions_from_length = math.ceil(member_length / self.max_element_length)
        
        # Vezmi maximum z obou kritérií
        divisions = max(divisions_from_length, self.min_elements_per_member)
        
        return divisions
    
    def _interpolate_position(self, start_pos, end_pos, ratio):
        """Interpoluje pozici mezi dvěma body"""
        x = start_pos[0] + ratio * (end_pos[0] - start_pos[0])
        y = start_pos[1] + ratio * (end_pos[1] - start_pos[1])
        return [x, y]
    
    def _find_existing_node_at_position(self, position, existing_nodes, tolerance=1e-6):
        """
        Najde existující uzel na dané pozici (s tolerancí)
        
        Returns:
        --------
        int or None : ID existujícího uzlu nebo None
        """
        for node_id, node_pos in existing_nodes.items():
            distance = math.sqrt((position[0] - node_pos[0])**2 + (position[1] - node_pos[1])**2)
            if distance < tolerance:
                return node_id
        return None
    
    def _get_next_node_id(self, existing_nodes):
        """Najde další volné ID uzlu"""
        if not existing_nodes:
            return 1
        return max(existing_nodes.keys()) + 1
    
    def _get_next_element_id(self, existing_elements):
        """Najde další volné ID elementu"""
        if not existing_elements:
            return 1
        return max(elem['id'] for elem in existing_elements) + 1
    
    def generate_mesh(self, nodes, elements, supports=None, loads=None):
        """
        Generuje jemnější síť elementů
        
        Parameters:
        -----------
        nodes : dict
            Původní uzly {id: [x, y], ...}
        elements : list
            Původní elementy [{'id': id, 'start': node_id, 'end': node_id, 'E': E, 'A': A, 'I': I}, ...]
        supports : dict, optional
            Původní podpory {node_id: ['ux', 'uy', 'rz'], ...}
        loads : list, optional
            Původní zatížení:
            - Uzlové: [{'node': node_id, 'Fx': Fx, 'Fy': Fy, 'Mz': Mz}, ...]
            - Spojité: [{'element': elem_id, 'Fx': Fx_per_m, 'Fy': Fy_per_m, 'Mz': Mz_per_m}, ...]
        
        Returns:
        --------
        dict : {'nodes': new_nodes, 'elements': new_elements, 'supports': new_supports, 'loads': new_loads, 'mapping': mapping_info}
        """
        
        # Vytvoř kopie vstupních dat
        new_nodes = copy.deepcopy(nodes)
        new_elements = []
        new_supports = copy.deepcopy(supports) if supports else {}
        new_loads = []
        
        # Rozdělení zatížení na uzlové a spojité
        nodal_loads = []
        element_loads = []
        
        if loads:
            for load in loads:
                if 'node' in load:
                    nodal_loads.append(copy.deepcopy(load))
                elif 'element' in load:
                    element_loads.append(copy.deepcopy(load))
                else:
                    print(f"Upozornění: Nerozpoznané zatížení {load}")
        
        # Info o mapování pro případné debugování
        mapping_info = {
            'original_elements': len(elements),
            'new_elements': 0,
            'element_divisions': {},
            'created_nodes': [],
            'distributed_loads': []
        }
        
        # Projdi všechny původní elementy
        for original_element in elements:
            start_node_id = original_element['start']
            end_node_id = original_element['end']
            start_pos = nodes[start_node_id]
            end_pos = nodes[end_node_id]
            
            # Vypočítej délku a počet dělení
            member_length = self._calculate_member_length(start_pos, end_pos)
            divisions = self._determine_divisions(member_length)
            
            mapping_info['element_divisions'][original_element['id']] = {
                'length': member_length,
                'divisions': divisions,
                'original_start': start_node_id,
                'original_end': end_node_id
            }
            
            # Pokud není potřeba dělit
            if divisions == 1:
                new_elements.append(copy.deepcopy(original_element))
                mapping_info['new_elements'] += 1
                continue
            
            # Vytvoř nové uzly podél prvku
            intermediate_nodes = []
            
            for i in range(1, divisions):  # Od 1 do divisions-1 (bez koncových uzlů)
                ratio = i / divisions
                new_position = self._interpolate_position(start_pos, end_pos, ratio)
                
                # Zkontroluj, jestli na této pozici už neexistuje uzel
                existing_node_id = self._find_existing_node_at_position(new_position, new_nodes)
                
                if existing_node_id is not None:
                    intermediate_nodes.append(existing_node_id)
                else:
                    # Vytvoř nový uzel
                    new_node_id = self._get_next_node_id(new_nodes)
                    new_nodes[new_node_id] = new_position
                    intermediate_nodes.append(new_node_id)
                    mapping_info['created_nodes'].append({
                        'id': new_node_id,
                        'position': new_position,
                        'original_element': original_element['id'],
                        'ratio': ratio
                    })
            
            # Vytvoř sekvenci uzlů pro nové elementy
            node_sequence = [start_node_id] + intermediate_nodes + [end_node_id]
            
            # Vytvoř nové elementy
            element_id_counter = self._get_next_element_id(new_elements)
            
            for i in range(len(node_sequence) - 1):
                new_element = {
                    'id': element_id_counter,
                    'start': node_sequence[i],
                    'end': node_sequence[i + 1],
                    'E': original_element['E'],
                    'A': original_element['A'],
                    'I': original_element['I'],
                    'original_element_id': original_element['id']  # Reference na původní element
                }
                
                new_elements.append(new_element)
                element_id_counter += 1
                mapping_info['new_elements'] += 1
        
        # Distribuce spojitého zatížení na uzlové síly
        distributed_loads = self._distribute_element_loads(element_loads, elements, new_elements, nodes, new_nodes)
        
        # Kombinace původních uzlových zatížení s distribuovanými
        new_loads = nodal_loads + distributed_loads
        mapping_info['distributed_loads'] = distributed_loads
        
        # Mapování zatížení a podpor na nové uzly
        # (Zatím jednoduché - pouze přímé přenesení, pokud uzel existuje)
        # V budoucnu by se dalo vylepšit pro interpolaci zatížení
        
        result = {
            'nodes': new_nodes,
            'elements': new_elements,
            'supports': new_supports,
            'loads': new_loads,
            'mapping': mapping_info
        }
        
        return result
    
    def _distribute_element_loads(self, element_loads, original_elements, new_elements, original_nodes, new_nodes):
        """
        Distribuuje spojité zatížení na prvcích na uzlové síly
        
        Parameters:
        -----------
        element_loads : list
            Spojité zatížení [{'element': elem_id, 'Fx': Fx_per_m, 'Fy': Fy_per_m, 'Mz': Mz_per_m}, ...]
        original_elements : list
            Původní elementy
        new_elements : list
            Nové (rozdělené) elementy
        original_nodes : dict
            Původní uzly
        new_nodes : dict
            Nové uzly
            
        Returns:
        --------
        list : Seznam uzlových zatížení [{'node': node_id, 'Fx': Fx, 'Fy': Fy, 'Mz': Mz}, ...]
        """
        distributed_loads = []
        
        for elem_load in element_loads:
            original_elem_id = elem_load['element']
            load_per_m_x = elem_load.get('Fx', 0)  # N/m
            load_per_m_y = elem_load.get('Fy', 0)  # N/m
            load_per_m_mz = elem_load.get('Mz', 0)  # Nm/m
            
            # Najdi původní element
            original_element = None
            for elem in original_elements:
                if elem['id'] == original_elem_id:
                    original_element = elem
                    break
                    
            if original_element is None:
                print(f"Chyba: Element {original_elem_id} nenalezen pro distribuci zatížení!")
                continue
            
            # Najdi všechny nové elementy, které vznikly z tohoto původního
            related_new_elements = []
            for new_elem in new_elements:
                if new_elem.get('original_element_id') == original_elem_id:
                    related_new_elements.append(new_elem)
            
            # Pokud element nebyl rozdělen, použij původní
            if not related_new_elements:
                # Element nebyl rozdělen, najdi ho v new_elements
                for new_elem in new_elements:
                    if (new_elem['start'] == original_element['start'] and 
                        new_elem['end'] == original_element['end'] and
                        new_elem.get('original_element_id', new_elem['id']) == original_elem_id):
                        related_new_elements.append(new_elem)
                        break
            
            if not related_new_elements:
                print(f"Chyba: Nelze najít nové elementy pro původní element {original_elem_id}!")
                continue
            
            # Distribuuj zatížení na uzly
            node_loads = {}  # {node_id: {'Fx': sum_Fx, 'Fy': sum_Fy, 'Mz': sum_Mz}}
            
            for new_elem in related_new_elements:
                start_node = new_elem['start']
                end_node = new_elem['end']
                
                # Vypočítej délku tohoto segmentu
                start_pos = new_nodes[start_node]
                end_pos = new_nodes[end_node]
                segment_length = self._calculate_member_length(start_pos, end_pos)
                
                # Zatížení na tento segment (celkové)
                segment_load_x = load_per_m_x * segment_length
                segment_load_y = load_per_m_y * segment_length
                segment_load_mz = load_per_m_mz * segment_length
                
                # Rozdělení zatížení rovnoměrně na oba uzly segmentu
                # Pro rovnoměrné zatížení: každý uzel dostane polovinu
                half_load_x = segment_load_x / 2
                half_load_y = segment_load_y / 2
                half_load_mz = segment_load_mz / 2
                
                # Přidej zatížení do uzlů
                for node_id in [start_node, end_node]:
                    if node_id not in node_loads:
                        node_loads[node_id] = {'Fx': 0, 'Fy': 0, 'Mz': 0}
                    
                    node_loads[node_id]['Fx'] += half_load_x
                    node_loads[node_id]['Fy'] += half_load_y
                    node_loads[node_id]['Mz'] += half_load_mz
            
            # Převeď na seznam zatížení
            for node_id, loads_sum in node_loads.items():
                if abs(loads_sum['Fx']) > 1e-12 or abs(loads_sum['Fy']) > 1e-12 or abs(loads_sum['Mz']) > 1e-12:
                    distributed_loads.append({
                        'node': node_id,
                        'Fx': loads_sum['Fx'],
                        'Fy': loads_sum['Fy'],
                        'Mz': loads_sum['Mz'],
                        'source': f'distributed_from_element_{original_elem_id}'
                    })
        
        return distributed_loads
    
    def print_mesh_info(self, mesh_result):
        """Vypíše informace o vygenerované síti"""
        mapping = mesh_result['mapping']
        
        print("=" * 60)
        print("INFORMACE O VYGENEROVANÉ SÍTI")
        print("=" * 60)
        
        print(f"Původní elementy: {mapping['original_elements']}")
        print(f"Nové elementy: {mapping['new_elements']}")
        print(f"Vytvořené uzly: {len(mapping['created_nodes'])}")
        print(f"Distribuovaná zatížení: {len(mapping['distributed_loads'])}")
        print(f"Celkem uzlů: {len(mesh_result['nodes'])}")
        print(f"Celkem zatížení: {len(mesh_result['loads'])}")
        
        print("\nDětaily dělení prvků:")
        print("-" * 40)
        for elem_id, info in mapping['element_divisions'].items():
            print(f"Prvek {elem_id}: délka {info['length']:.3f}m → {info['divisions']} dílů")
        
        if mapping['created_nodes']:
            print(f"\nVytvořené uzly:")
            print("-" * 40)
            for node_info in mapping['created_nodes'][:10]:  # Zobraz prvních 10
                print(f"Uzel {node_info['id']}: [{node_info['position'][0]:.3f}, {node_info['position'][1]:.3f}] "
                      f"(na prvku {node_info['original_element_id']}, pozice {node_info['ratio']:.2f})")
            
            if len(mapping['created_nodes']) > 10:
                print(f"... a dalších {len(mapping['created_nodes']) - 10} uzlů")
        
        if mapping['distributed_loads']:
            print(f"\nDistribuovaná zatížení:")
            print("-" * 40)
            for load_info in mapping['distributed_loads'][:8]:  # Zobraz prvních 8
                source = load_info.get('source', 'unknown')
                print(f"Uzel {load_info['node']}: Fx={load_info['Fx']:.1f}N, Fy={load_info['Fy']:.1f}N, Mz={load_info['Mz']:.1f}Nm ({source})")
            
            if len(mapping['distributed_loads']) > 8:
                print(f"... a dalších {len(mapping['distributed_loads']) - 8} zatížení")