import json
import os
import spacy
from datetime import datetime

# Cargar modelo spaCy para inglés (comandos y palabras clave)
nlp = spacy.load("en_core_web_sm")


def normalizar(texto: str) -> str:
    """Normaliza texto para comparaciones básicas."""
    return " ".join(texto.strip().lower().split())


class BaseConocimiento:
    def __init__(self, ruta_archivo: str):
        self.ruta_archivo = ruta_archivo
        self.reglas = []
        self.cargar()

    def cargar(self):
        if not os.path.exists(self.ruta_archivo):
            self.reglas = []
            self.guardar()
            return

        with open(self.ruta_archivo, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                self.reglas = data.get("reglas", [])
            except json.JSONDecodeError:
                self.reglas = []

    def guardar(self):
        data = {"reglas": self.reglas}
        with open(self.ruta_archivo, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def listar_cisco(self):
        return [r.get("cisco", "") for r in self.reglas]

    def listar_mikrotik(self):
        return [r.get("mikrotik", "") for r in self.reglas]

    # 🔹 Nuevo método con spaCy
    def buscar_similar_spacy(self, comando, origen="cisco"):
        """Busca traducciones con similitud semántica usando spaCy."""
        if not self.reglas:
            return None

        doc_in = nlp(comando.lower())
        mejor_regla = None
        mejor_similitud = 0.0

        for r in self.reglas:
            base = r.get(origen, "")
            if not base:
                continue
            doc_base = nlp(base.lower())
            similitud = doc_in.similarity(doc_base)
            if similitud > mejor_similitud:
                mejor_similitud = similitud
                mejor_regla = r

        if mejor_similitud > 0.75:  # Umbral de confianza semántica
            mejor_regla["confianza_semantica"] = round(float(mejor_similitud), 3)
            return mejor_regla
        return None


class AgenteCLITranslator:
    def __init__(self, ruta_base, ruta_historial):
        self.base = BaseConocimiento(ruta_base)
        self.ruta_historial = ruta_historial
        if not os.path.exists(self.ruta_historial):
            with open(self.ruta_historial, "w", encoding="utf-8") as f:
                f.write("=== HISTORIAL AgenteCLI ===\n")

    def registrar_evento(self, tipo, origen, destino, detalle=""):
        with open(self.ruta_historial, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {tipo}: {origen} -> {destino} {detalle}\n")

    # ----------- Cisco → MikroTik -----------
    def traducir_desde_cisco(self, comando):
        # 1. Intentar coincidencia exacta
        regla = self._buscar_por_texto(comando, origen="cisco")
        if not regla:
            # 2. Intentar similitud semántica con spaCy
            regla = self.base.buscar_similar_spacy(comando, origen="cisco")

        if not regla:
            return None

        regla["usos"] = int(regla.get("usos", 0)) + 1
        regla["confianza"] = min(1.0, float(regla.get("confianza", 0.8)) + 0.01)
        self.base.guardar()

        detalle = ""
        if "confianza_semantica" in regla:
            detalle = f"(spaCy similitud={regla['confianza_semantica']})"

        self.registrar_evento("CISCO_MIKROTIK", comando, regla["mikrotik"], detalle)
        return regla

    # ----------- MikroTik → Cisco -----------
    def traducir_desde_mikrotik(self, comando):
        regla = self._buscar_por_texto(comando, origen="mikrotik")
        if not regla:
            regla = self.base.buscar_similar_spacy(comando, origen="mikrotik")

        if not regla:
            return None

        regla["usos"] = int(regla.get("usos", 0)) + 1
        regla["confianza"] = min(1.0, float(regla.get("confianza", 0.8)) + 0.01)
        self.base.guardar()

        detalle = ""
        if "confianza_semantica" in regla:
            detalle = f"(spaCy similitud={regla['confianza_semantica']})"

        self.registrar_evento("MIKROTIK_CISCO", comando, regla["cisco"], detalle)
        return regla

    def _buscar_por_texto(self, comando, origen="cisco"):
        cmd_norm = normalizar(comando)
        for r in self.base.reglas:
            if cmd_norm.startswith(normalizar(r.get(origen, ""))):
                return r
        return None

    def aprender(self, cisco, mikrotik, contexto="desconocido"):
        nueva = self.base.agregar_regla(cisco, mikrotik, contexto)
        self.registrar_evento("APRENDIZAJE", cisco, mikrotik)
        return nueva
