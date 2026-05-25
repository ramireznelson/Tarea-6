import csv
import os
import random



class BTreeNode:
    def __init__(self, leaf=False):
        self.leaf = leaf
        self.keys = []
        self.children = []

class BTree:
    def __init__(self, t):
        if t < 2:
            raise ValueError("El grado mínimo (t) debe ser al menos 2.")
        self.root = BTreeNode(True)
        self.t = t  # Grado mínimo

    # --- BUSCAR ---
    def search(self, k, node=None):
        if node is None:
            node = self.root
        
        i = 0
        while i < len(node.keys) and k > node.keys[i]:
            i += 1
        
        if i < len(node.keys) and k == node.keys[i]:
            return (node, i)
        elif node.leaf:
            return None
        else:
            return self.search(k, node.children[i])

    # --- INSERTAR ---
    def insert(self, k):
        root = self.root
        if len(root.keys) == (2 * self.t) - 1:
            temp = BTreeNode()
            self.root = temp
            temp.children.insert(0, root)
            self._split_child(temp, 0, root)
            self._insert_non_full(temp, k)
        else:
            self._insert_non_full(root, k)

    def _insert_non_full(self, node, k):
        i = len(node.keys) - 1
        if node.leaf:
            node.keys.append(None)
            while i >= 0 and k < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                i -= 1
            node.keys[i + 1] = k
        else:
            while i >= 0 and k < node.keys[i]:
                i -= 1
            i += 1
            if len(node.children[i].keys) == (2 * self.t) - 1:
                self._split_child(node, i, node.children[i])
                if k > node.keys[i]:
                    i += 1
            self._insert_non_full(node.children[i], k)

    def _split_child(self, parent, i, child):
        t = self.t
        new_node = BTreeNode(child.leaf)
        parent.children.insert(i + 1, new_node)
        parent.keys.insert(i, child.keys[t - 1])
        
        new_node.keys = child.keys[t: (2 * t) - 1]
        child.keys = child.keys[0: t - 1]

        if not child.leaf:
            new_node.children = child.children[t: 2 * t]
            child.children = child.children[0: t]

    # --- ELIMINAR ---
    def delete(self, k):
        self._delete(self.root, k)
        if len(self.root.keys) == 0:
            if not self.root.leaf:
                self.root = self.root.children[0]

    def _delete(self, node, k):
        t = self.t
        i = 0
        while i < len(node.keys) and k > node.keys[i]:
            i += 1

        if i < len(node.keys) and k == node.keys[i]:
            if node.leaf:
                node.keys.pop(i)
            else:
                self._delete_from_non_leaf(node, i)
        else:
            if node.leaf:
                return
            
            flag = (i == len(node.keys))
            if len(node.children[i].keys) < t:
                self._fill(node, i)
            
            if flag and i > len(node.keys):
                self._delete(node.children[i - 1], k)
            else:
                self._delete(node.children[i], k)

    def _delete_from_non_leaf(self, node, i):
        t = self.t
        k = node.keys[i]

        if len(node.children[i].keys) >= t:
            pred = self._get_pred(node.children[i])
            node.keys[i] = pred
            self._delete(node.children[i], pred)
        elif len(node.children[i + 1].keys) >= t:
            succ = self._get_succ(node.children[i + 1])
            node.keys[i] = succ
            self._delete(node.children[i + 1], succ)
        else:
            self._merge(node, i)
            self._delete(node.children[i], k)

    def _get_pred(self, node):
        while not node.leaf:
            node = node.children[-1]
        return node.keys[-1]

    def _get_succ(self, node):
        while not node.leaf:
            node = node.children[0]
        return node.keys[0]

    def _fill(self, parent, i):
        t = self.t
        if i != 0 and len(parent.children[i - 1].keys) >= t:
            self._borrow_from_prev(parent, i)
        elif i != len(parent.keys) and len(parent.children[i + 1].keys) >= t:
            self._borrow_from_next(parent, i)
        else:
            if i != len(parent.keys):
                self._merge(parent, i)
            else:
                self._merge(parent, i - 1)

    def _borrow_from_prev(self, parent, i):
        child = parent.children[i]
        sibling = parent.children[i - 1]

        child.keys.insert(0, parent.keys[i - 1])
        if not child.leaf:
            child.children.insert(0, sibling.children.pop())
        
        parent.keys[i - 1] = sibling.keys.pop()

    def _borrow_from_next(self, parent, i):
        child = parent.children[i]
        sibling = parent.children[i + 1]

        child.keys.append(parent.keys[i])
        if not child.leaf:
            child.children.append(sibling.children.pop(0))
        
        parent.keys[i] = sibling.keys.pop(0)

    def _merge(self, parent, i):
        t = self.t
        child = parent.children[i]
        sibling = parent.children[i + 1]

        child.keys.append(parent.keys.pop(i))
        child.keys.extend(sibling.keys)

        if not child.leaf:
            child.children.extend(sibling.children)

        parent.children.pop(i + 1)

    # --- RECORRIDO/VISUALIZACIÓN ---
    def traverse(self, node=None, depth=0):
        if node is None:
            node = self.root
        
        if len(node.keys) == 0:
            print("Árbol vacío.")
            return

        print("  " * depth + f"Nodo: {node.keys} {'(Hoja)' if node.leaf else ''}")
        if not node.leaf:
            for child in node.children:
                self.traverse(child, depth + 1)




def generar_archivos_csv():
    # Generar datos aleatorios únicos
    datos_1 = random.sample(range(1, 1000), 120)  # 120 registros
    datos_2 = random.sample(range(1000, 3000), 150) # 150 registros

    with open('datos_1.csv', mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['ID'])
        for item in datos_1:
            writer.writerow([item])

    with open('datos_2.csv', mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['ID'])
        for item in datos_2:
            writer.writerow([item])

    print("[INFO] Archivos 'datos_1.csv' y 'datos_2.csv' creados con éxito en la raíz del script.")




def cargar_desde_csv(b_tree, ruta_archivo):
    if not os.path.exists(ruta_archivo):
        print(f"Error: El archivo '{ruta_archivo}' no existe.")
        return
    
    contador = 0
    with open(ruta_archivo, mode='r') as file:
        reader = csv.reader(file)
        next(reader, None)  # Saltar la cabecera 'ID'
        for row in reader:
            if row:
                try:
                    clave = int(row[0])
                    b_tree.insert(clave)
                    contador += 1
                except ValueError:
                    continue
    print(f"-> Carga masiva exitosa: Se insertaron {contador} claves desde '{ruta_archivo}'.")

def main():
    print("\n--- CONFIGURACIÓN INICIAL DEL ÁRBOL B ---")
    while True:
        try:
            t = int(input("Ingrese el grado mínimo (t) del Árbol B (mínimo 2): "))
            if t >= 2:
                break
            print("El grado debe ser igual o mayor a 2.")
        except ValueError:
            print("Por favor, ingrese un número entero válido.")

    arbol = BTree(t)
    print(f"Árbol B inicializado con éxito (t = {t}).")

    # Verificación automática de la existencia de los CSV
    if not os.path.exists('datos_1.csv') or not os.path.exists('datos_2.csv'):
        print("\n[INFO] No se detectaron los archivos de prueba. Generándolos automáticamente...")
        generar_archivos_csv()

    while True:
        print("\n================ MENÚ DE OPERACIONES ================")
        print("1. Insertar una clave")
        print("2. Buscar una clave")
        print("3. Eliminar una clave")
        print("4. Cargar datos desde un archivo CSV")
        print("5. Mostrar estructura actual del Árbol B")
        print("6. Salir")
        
        opcion = input("Seleccione una opción (1-6): ")

        if opcion == "1":
            try:
                clave = int(input("Ingrese el número entero a insertar: "))
                arbol.insert(clave)
                print(f"Clave {clave} insertada correctamente.")
            except ValueError:
                print("Error: Ingrese solo números enteros.")

        elif opcion == "2":
            try:
                clave = int(input("Ingrese la clave a buscar: "))
                resultado = arbol.search(clave)
                if resultado:
                    print(f"¡Clave {clave} ENCONTRADA en el árbol!")
                else:
                    print(f"La clave {clave} NO existe en el árbol.")
            except ValueError:
                print("Error: Ingrese solo números enteros.")

        elif opcion == "3":
            try:
                clave = int(input("Ingrese la clave a eliminar: "))
                resultado = arbol.search(clave)
                if resultado:
                    arbol.delete(clave)
                    print(f"Clave {clave} eliminada con éxito.")
                else:
                    print(f"La clave {clave} no se puede eliminar porque no existe.")
            except ValueError:
                print("Error: Ingrese solo números enteros.")

        elif opcion == "4":
            print("\nArchivos CSV disponibles en la raíz:")
            print("- datos_1.csv")
            print("- datos_2.csv")
            archivo = input("Escriba el nombre del archivo exacto: ")
            cargar_desde_csv(arbol, archivo)

        elif opcion == "5":
            print("\n--- Visualización de la Estructura (In-Order con sangrías) ---")
            arbol.traverse()

        elif opcion == "6":
            print("Saliendo del sistema. ¡Hasta luego!")
            break
        else:
            print("Opción no válida. Intente de nuevo.")

if __name__ == "__main__":
    main()