"""Genera los datos sintéticos de bronze (ADR-0019, S-11, S-23).

Determinista: semilla y fecha de referencia fijas, solo biblioteca estándar. Escribe un CSV por
tabla bronze en `seeds/bronze/`. Ningún dato es real: nombres combinados al azar, documentos
aleatorios. Se inyectan a propósito los problemas del pliego para que la calidad tenga qué medir:
mayúsculas y tildes mezcladas, espacios, fechas en dos formatos, documentos con guiones o sin
ceros a la izquierda, duplicados dentro de una fuente y entre fuentes, nulos y valores fuera de
rango. Los datos llegan en lotes de ingesta con calidad variable (tendencia de RF-10, S-24).

Uso:
    uv run python scripts/generar_sinteticos.py           # escribe los CSV
    uv run python scripts/generar_sinteticos.py --check   # falla si los CSV difieren (CI)
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import random
import sys
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

SEED = 20261206
HOY = date(2026, 12, 1)
SEEDS = Path(__file__).resolve().parents[1] / "seeds"
TECH = ["_ingest_id", "_ingest_ts", "_source_system", "_source_file", "_row_hash"]

# Lotes semanales de ingesta y proporción de filas "sucias" en cada uno (mejora con el tiempo,
# con una recaída en el lote 4 para que la tendencia no sea trivial).
LOTES = [date(2026, 10, 27) + timedelta(days=7 * i) for i in range(6)]
SUCIEDAD = [0.16, 0.13, 0.10, 0.14, 0.07, 0.05]

# Distritos de muestra (referenciales; validar contra el ubigeo del INEI, S-23).
DISTRITOS = {
    "050101": ("AYACUCHO", "HUAMANGA", "AYACUCHO"),
    "050102": ("AYACUCHO", "HUAMANGA", "ACOCRO"),
    "050104": ("AYACUCHO", "HUAMANGA", "CARMEN ALTO"),
    "030101": ("APURIMAC", "ABANCAY", "ABANCAY"),
    "030102": ("APURIMAC", "ABANCAY", "CHACOCHE"),
    "030103": ("APURIMAC", "ABANCAY", "CIRCA"),
    "090101": ("HUANCAVELICA", "HUANCAVELICA", "HUANCAVELICA"),
    "090102": ("HUANCAVELICA", "HUANCAVELICA", "ACOBAMBILLA"),
    "090103": ("HUANCAVELICA", "HUANCAVELICA", "ACORIA"),
    "060101": ("CAJAMARCA", "CAJAMARCA", "CAJAMARCA"),
    "060102": ("CAJAMARCA", "CAJAMARCA", "ASUNCION"),
    "060103": ("CAJAMARCA", "CAJAMARCA", "CHETILLA"),
    "210101": ("PUNO", "PUNO", "PUNO"),
    "210102": ("PUNO", "PUNO", "ACORA"),
    "210103": ("PUNO", "PUNO", "AMANTANI"),
    "080101": ("CUSCO", "CUSCO", "CUSCO"),
    "080102": ("CUSCO", "CUSCO", "CCORCA"),
    "080103": ("CUSCO", "CUSCO", "POROY"),
}
UBIGEOS = list(DISTRITOS)

NOMBRES_F = [
    "María",
    "Rosa",
    "Juana",
    "Lucía",
    "Carmen",
    "Elena",
    "Sonia",
    "Flor",
    "Nélida",
    "Teodora",
    "Gladys",
    "Marisol",
    "Yeni",
    "Ruth",
    "Hilda",
    "Sabina",
    "Inés",
    "Julia",
]
NOMBRES_M = [
    "Juan",
    "José",
    "Luis",
    "Pedro",
    "Víctor",
    "Carlos",
    "Mario",
    "Hugo",
    "Félix",
    "Teófilo",
    "Edwin",
    "Rubén",
    "Wilber",
    "Abel",
    "Néstor",
    "Grimaldo",
    "Darío",
    "Raúl",
]
APELLIDOS = [
    "Quispe",
    "Mamani",
    "Huamán",
    "Condori",
    "Flores",
    "Rojas",
    "Chávez",
    "Ccahuana",
    "Huanca",
    "Gutiérrez",
    "Yupanqui",
    "Pari",
    "Choque",
    "Torres",
    "Ramos",
    "Vargas",
    "Apaza",
    "Ccori",
    "Taipe",
    "Huaytalla",
    "Ñaupa",
    "Cárdenas",
    "Palomino",
    "Sulca",
]
LINEAS = ["Agropecuaria", "Transformación", "Servicios", "Comercio"]
TIPOS = ["Individual", "Asociativo"]
NIVELES = ["Inicial", "En desarrollo", "Consolidado"]
PORTAFOLIOS = [2022, 2023, 2024, 2025]
# Etiquetas de variables tal como aparecen en los Excel de cada portafolio (S-26).
VARIABLES = {
    "ventas_mensuales": ["Ventas mensuales (S/)", "VENTAS MES S/.", "ventas_mensuales"],
    "ingreso_hogar": ["Ingreso mensual del hogar", "INGRESO HOGAR", "ingreso_hogar_mensual"],
    "numero_clientes": ["N° de clientes", "NRO CLIENTES", "clientes_mes"],
    "activos_productivos": ["Valor activos productivos", "ACTIVOS (S/)", "activos_productivos"],
    "acceso_credito": ["¿Accedió a crédito? (1=Sí)", "CREDITO (1/0)", "acceso_credito"],
}
RANGOS_BASE = {
    "ventas_mensuales": (150, 1800),
    "ingreso_hogar": (300, 1500),
    "numero_clientes": (3, 60),
    "activos_productivos": (500, 9000),
    "acceso_credito": (0, 1),
}
# Nombre, unidad y rango válido de cada variable armonizada (S-26).
VARIABLES_REF = {
    "ventas_mensuales": ("Ventas mensuales", "S/", 0, 20000),
    "ingreso_hogar": ("Ingreso mensual del hogar", "S/", 0, 10000),
    "numero_clientes": ("Número de clientes al mes", "clientes", 0, 500),
    "activos_productivos": ("Valor de activos productivos", "S/", 0, 100000),
    "acceso_credito": ("Acceso a crédito", "1 = sí", 0, 1),
}
MEJORA = {  # factor medio de cambio entre línea base y salida
    "ventas_mensuales": 1.35,
    "ingreso_hogar": 1.18,
    "numero_clientes": 1.4,
    "activos_productivos": 1.25,
}


@dataclass
class Persona:
    usuario_id: str
    dni: str
    nombres: str
    paterno: str
    materno: str
    nacimiento: date
    sexo: str
    ubigeo: str


class Gen:
    def __init__(self) -> None:
        self.r = random.Random(SEED)
        self.tables: dict[str, tuple[list[str], list[list[str]]]] = {}

    # ---------------------------------------------------------------- utilidades
    def fecha(self, desde: date, hasta: date) -> date:
        return desde + timedelta(days=self.r.randint(0, (hasta - desde).days))

    def lote(self) -> int:
        return self.r.randrange(len(LOTES))

    def sucio(self, lote: int) -> bool:
        return self.r.random() < SUCIEDAD[lote]

    def fecha_txt(self, d: date | None, lote: int) -> str:
        if d is None:
            return ""
        return d.strftime("%d/%m/%Y") if self.sucio(lote) else d.isoformat()

    def texto_sucio(self, s: str, lote: int) -> str:
        if not self.sucio(lote):
            return s
        op = self.r.choice(["upper", "lower", "espacios", "sin_tildes"])
        if op == "upper":
            return s.upper()
        if op == "lower":
            return s.lower()
        if op == "espacios":
            return f"  {s.replace(' ', '  ')} "
        return s.translate(str.maketrans("áéíóúÁÉÍÓÚ", "aeiouAEIOU"))

    def dni_sucio(self, dni: str, lote: int) -> str:
        if not self.sucio(lote):
            return dni
        op = self.r.choice(["sin_cero", "guion", "espacio"])
        if op == "sin_cero" and dni.startswith("0"):
            return dni.lstrip("0")
        if op == "guion":
            return f"{dni[:4]}-{dni[4:]}"
        return f" {dni} "

    def errata(self, s: str) -> str:
        """Una letra cambiada: simula un error de tipeo en un nombre."""
        if len(s) < 4:
            return s
        i = self.r.randrange(1, len(s) - 1)
        return s[:i] + self.r.choice("aeiou") + s[i + 1 :]

    def add(self, table: str, columns: list[str], source: str, file: str, rows: list[dict]):
        out = []
        for row in rows:
            lote = row.pop("_lote")
            values = [str(row.get(c, "")) for c in columns]
            digest = hashlib.sha256("|".join(values).encode()).hexdigest()[:32]
            ingest = LOTES[lote]
            out.append(values + [
                f"ing_{source}_{ingest:%Y%m%d}",
                f"{ingest.isoformat()} 06:{lote * 7 % 60:02d}:00",
                source,
                file.format(fecha=ingest),
                digest,
            ])  # fmt: skip
        self.tables[table] = (columns + TECH, out)

    # ---------------------------------------------------------------- SGP
    def personas(self) -> list[Persona]:
        personas, dnis = [], set()
        for i in range(1, 1201):
            sexo = self.r.choice("FM")
            dni = f"{self.r.randint(1_000_000, 79_999_999):08d}"
            while dni in dnis:
                dni = f"{self.r.randint(1_000_000, 79_999_999):08d}"
            dnis.add(dni)
            nombre = self.r.choice(NOMBRES_F if sexo == "F" else NOMBRES_M)
            if self.r.random() < 0.3:
                nombre += " " + self.r.choice(NOMBRES_F if sexo == "F" else NOMBRES_M)
            personas.append(Persona(
                usuario_id=f"USR-{i:05d}",
                dni=dni,
                nombres=nombre,
                paterno=self.r.choice(APELLIDOS),
                materno=self.r.choice(APELLIDOS),
                nacimiento=self.fecha(date(1958, 1, 1), date(2004, 12, 31)),
                sexo=sexo,
                ubigeo=self.r.choice(UBIGEOS),
            ))  # fmt: skip
        return personas

    def sgp_usuarios(self, personas: list[Persona]) -> None:
        rows = []
        for p in personas:
            lote = self.lote()
            rows.append(self._usuario_row(p, p.usuario_id, lote))
        # Duplicados dentro del SGP: misma persona registrada dos veces con otro formato (≈3 %).
        for n, p in enumerate(self.r.sample(personas, 36), start=1):
            lote = self.lote()
            row = self._usuario_row(p, f"USR-9{n:04d}", lote)
            row["numero_documento"] = self.dni_sucio(p.dni, 0) if p.dni[0] != "0" else p.dni[1:]
            rows.append(row)
        self.add(
            "sgp_usuarios",
            ["usuario_id", "tipo_documento", "numero_documento", "nombres", "apellido_paterno",
             "apellido_materno", "fecha_nacimiento", "sexo", "ubigeo", "rol_hogar",
             "fecha_registro"],
            "sgp", "SGP.USUARIOS", rows,
        )  # fmt: skip

    def _usuario_row(self, p: Persona, usuario_id: str, lote: int) -> dict:
        return {
            "_lote": lote,
            "usuario_id": usuario_id,
            "tipo_documento": "DNI",
            "numero_documento": self.dni_sucio(p.dni, lote),
            "nombres": self.texto_sucio(p.nombres, lote),
            "apellido_paterno": self.texto_sucio(p.paterno, lote),
            "apellido_materno": self.texto_sucio(p.materno, lote),
            "fecha_nacimiento": ""
            if self.sucio(lote) and self.r.random() < 0.3
            else self.fecha_txt(p.nacimiento, lote),
            "sexo": p.sexo if not self.sucio(lote) else p.sexo.lower(),
            "ubigeo": "" if self.sucio(lote) and self.r.random() < 0.2 else p.ubigeo,
            "rol_hogar": self.r.choice(["Jefe de hogar", "Jefe de hogar", "Cónyuge"]),
            "fecha_registro": self.fecha_txt(
                self.fecha(date(2022, 1, 10), date(2025, 9, 30)), lote
            ),
        }

    def sgp_agentes(self) -> list[str]:
        rows, ids = [], []
        for i in range(1, 26):
            lote = self.lote()
            ids.append(f"AGT-{i:03d}")
            sexo = self.r.choice("FM")
            nombre = (
                f"{self.r.choice(NOMBRES_F if sexo == 'F' else NOMBRES_M)} "
                f"{self.r.choice(APELLIDOS)} {self.r.choice(APELLIDOS)}"
            )
            rows.append({
                "_lote": lote,
                "agente_id": ids[-1],
                "nombres_apellidos": self.texto_sucio(nombre, lote),
                "tipo_agente": self.r.choice(["Promotor", "Promotor", "Supervisor", "Yachachiq"]),
                "ubigeo": self.r.choice(UBIGEOS),
                "estado": "ACTIVO" if self.r.random() < 0.85 else "INACTIVO",
            })  # fmt: skip
        self.add(
            "sgp_agentes",
            ["agente_id", "nombres_apellidos", "tipo_agente", "ubigeo", "estado"],
            "sgp",
            "SGP.AGENTES",
            rows,
        )
        return ids

    def sgp_nucleos_y_proyectos(self, agentes: list[str]) -> list[dict]:
        nucleos, proyectos = [], []
        for i in range(1, 41):
            lote = self.lote()
            ubigeo = self.r.choice(UBIGEOS)
            portafolio = PORTAFOLIOS[(i - 1) % 4]
            constitucion = self.fecha(date(portafolio - 1, 6, 1), date(portafolio, 2, 28))
            nucleos.append({
                "_lote": lote,
                "nucleo_id": f"NE-{i:03d}",
                "nombre_nucleo": self.texto_sucio(
                    f"Núcleo Ejecutor {self.r.choice(APELLIDOS)} {i:02d}", lote),
                "ubigeo": ubigeo,
                "fecha_constitucion": self.fecha_txt(constitucion, lote),
            })  # fmt: skip
            inicio = constitucion + timedelta(days=self.r.randint(30, 120))
            fin = inicio + timedelta(days=self.r.choice([540, 720, 900]))
            if fin < HOY:
                estado = "CONCLUIDO"
            elif self.r.random() < 0.1:
                estado = "PARALIZADO"
            else:
                estado = "EN EJECUCION"
            proyectos.append({
                "_lote": self.lote(),
                "proyecto_id": f"PRY-{i:03d}",
                "codigo_proyecto": f"{portafolio}-{i:03d}",
                "nombre_proyecto": f"Mejora de capacidades productivas {self.r.choice(APELLIDOS)}",
                "nucleo_id": f"NE-{i:03d}",
                "portafolio": str(portafolio),
                "monto_aprobado": f"{self.r.randrange(180_000, 620_000, 500)}.00",
                "fecha_inicio": inicio.isoformat(),
                "fecha_fin_programada": fin.isoformat(),
                "estado": estado,
                "agente_id": self.r.choice(agentes),
                "ubigeo": ubigeo,
            })  # fmt: skip
        self.add(
            "sgp_nucleos_ejecutores",
            ["nucleo_id", "nombre_nucleo", "ubigeo", "fecha_constitucion"],
            "sgp",
            "SGP.NUCLEOS_EJECUTORES",
            nucleos,
        )
        cols = [
            "proyecto_id",
            "codigo_proyecto",
            "nombre_proyecto",
            "nucleo_id",
            "portafolio",
            "monto_aprobado",
            "fecha_inicio",
            "fecha_fin_programada",
            "estado",
            "agente_id",
        ]
        self.add("sgp_proyectos", cols, "sgp", "SGP.PROYECTOS", [dict(p) for p in proyectos])
        return proyectos

    def sgp_desembolsos(self, proyectos: list[dict]) -> None:
        rows, n = [], 0
        for p in proyectos:
            monto = float(p["monto_aprobado"])
            inicio = date.fromisoformat(p["fecha_inicio"])
            fin = date.fromisoformat(p["fecha_fin_programada"])
            cuotas = self.r.randint(3, 5)
            for k in range(cuotas):
                fecha = inicio + timedelta(days=k * (fin - inicio).days // cuotas)
                if fecha > HOY:
                    break
                n += 1
                lote = self.lote()
                importe = round(monto / cuotas * self.r.uniform(0.9, 1.0), 2)
                rendido = round(importe * self.r.uniform(0.55, 1.0), 2)
                rendicion = fecha + timedelta(days=self.r.randint(20, 110))
                if self.sucio(lote) and self.r.random() < 0.15:
                    rendicion = fecha - timedelta(days=self.r.randint(3, 30))  # incoherente
                rows.append({
                    "_lote": lote,
                    "desembolso_id": f"DES-{n:05d}",
                    "proyecto_id": p["proyecto_id"],
                    "fecha_desembolso": self.fecha_txt(fecha, lote),
                    "monto_desembolsado": f"{importe:.2f}",
                    "monto_rendido": f"{rendido:.2f}" if rendicion <= HOY else "",
                    "fecha_rendicion": self.fecha_txt(rendicion, lote) if rendicion <= HOY else "",
                })  # fmt: skip
        self.add(
            "sgp_desembolsos",
            [
                "desembolso_id",
                "proyecto_id",
                "fecha_desembolso",
                "monto_desembolsado",
                "monto_rendido",
                "fecha_rendicion",
            ],
            "sgp",
            "SGP.DESEMBOLSOS",
            rows,
        )

    def sgp_emprendimientos(self, proyectos: list[dict], personas: list[Persona]) -> list[dict]:
        emprendimientos, n = [], 0
        responsables = iter(self.r.sample(personas, 420))
        for p in proyectos:
            for _ in range(self.r.randint(8, 12)):
                n += 1
                if n > 420:
                    break
                lote = self.lote()
                inicio = date.fromisoformat(p["fecha_inicio"]) + timedelta(
                    days=self.r.randint(15, 90)
                )
                portafolio = int(p["portafolio"])
                pesos = {2022: [1, 3, 6], 2023: [2, 5, 3], 2024: [5, 4, 1], 2025: [8, 2, 0]}
                nivel = self.r.choices(NIVELES, weights=pesos[portafolio])[0]
                responsable = next(responsables)
                emprendimientos.append({
                    "_lote": lote,
                    "emprendimiento_id": f"EMP-{n:04d}",
                    "codigo_emprendimiento": f"E{portafolio}{n:04d}",
                    "proyecto_id": p["proyecto_id"],
                    "nombre_emprendimiento": f"{self.r.choice(LINEAS)} {responsable.paterno}",
                    "linea": self.texto_sucio(self.r.choice(LINEAS), lote),
                    "tipo": self.r.choices(TIPOS, weights=[7, 3])[0],
                    "nivel_avance": self.texto_sucio(nivel, lote),
                    "fecha_inicio": self.fecha_txt(inicio, lote),
                    "usuario_id_responsable": responsable.usuario_id,
                    "_portafolio": portafolio,
                    "_nivel": nivel,
                    "_inicio": inicio,
                    "_responsable": responsable,
                    "_concluido": p["estado"] == "CONCLUIDO",
                })  # fmt: skip
        cols = [
            "emprendimiento_id",
            "codigo_emprendimiento",
            "proyecto_id",
            "nombre_emprendimiento",
            "linea",
            "tipo",
            "nivel_avance",
            "fecha_inicio",
            "usuario_id_responsable",
        ]
        self.add(
            "sgp_emprendimientos",
            cols,
            "sgp",
            "SGP.EMPRENDIMIENTOS",
            [
                {k: v for k, v in e.items() if not k.startswith("_") or k == "_lote"}
                for e in emprendimientos
            ],
        )
        return emprendimientos

    # ---------------------------------------------------------------- Excel y Drive
    def excel_padron(self, emprendimientos: list[dict], personas: list[Persona]) -> None:
        """Padrón de participantes: otra fuente de personas, con duplicados entre fuentes."""
        rows, fila = [], 0
        responsables = {e["_responsable"].usuario_id for e in emprendimientos}
        otros = [p for p in personas if p.usuario_id not in responsables]
        extra = iter(self.r.sample(otros, 300))
        nuevos = 0
        for e in emprendimientos:
            miembros = [e["_responsable"]]
            if e["tipo"] == "Asociativo":
                miembros += [next(extra) for _ in range(self.r.randint(1, 3))]
            for p in miembros:
                fila += 1
                lote = self.lote()
                nombres, paterno = p.nombres, p.paterno
                dni = self.dni_sucio(p.dni, lote)
                r = self.r.random()
                if r < 0.08:  # sin documento y con errata: candidato a duplicado
                    dni, paterno = "", self.errata(paterno)
                elif r < 0.14:  # sin documento, nombre exacto: se resuelve por coincidencia
                    dni = ""
                nombre = f"{paterno} {p.materno}, {nombres}"
                rows.append({
                    "_lote": lote,
                    "fila": str(fila),
                    "codigo_emprendimiento": e["codigo_emprendimiento"],
                    "dni": dni,
                    "nombre_completo": self.texto_sucio(nombre, lote),
                    "fecha_nac": self.fecha_txt(p.nacimiento, lote) if dni or r >= 0.08
                    else p.nacimiento.strftime("%d/%m/%Y"),
                    "ubigeo": p.ubigeo,
                })  # fmt: skip
            # Participantes que solo existen en el padrón (no registrados en el SGP).
            if self.r.random() < 0.08:
                fila += 1
                nuevos += 1
                sexo = self.r.choice("FM")
                rows.append({
                    "_lote": self.lote(),
                    "fila": str(fila),
                    "codigo_emprendimiento": e["codigo_emprendimiento"],
                    "dni": f"{self.r.randint(80_000_000, 89_999_999)}",
                    "nombre_completo": f"{self.r.choice(APELLIDOS)} {self.r.choice(APELLIDOS)}, "
                    f"{self.r.choice(NOMBRES_F if sexo == 'F' else NOMBRES_M)}",
                    "fecha_nac": self.fecha(date(1960, 1, 1), date(2003, 1, 1)).isoformat(),
                    "ubigeo": e["_responsable"].ubigeo,
                })  # fmt: skip
        self.add(
            "excel_padron_participantes",
            ["fila", "codigo_emprendimiento", "dni", "nombre_completo", "fecha_nac", "ubigeo"],
            "excel",
            "padron_participantes_{fecha:%Y%m%d}.xlsx",
            rows,
        )

    def _valor(self, variable: str, base: float | None, lote: int) -> tuple[float, str]:
        lo, hi = RANGOS_BASE[variable]
        if base is None:
            v = (
                float(self.r.randint(lo, hi))
                if variable != "acceso_credito"
                else float(self.r.random() < 0.25)
            )
        elif variable == "acceso_credito":
            v = 1.0 if base == 1.0 or self.r.random() < 0.3 else 0.0
        else:
            v = round(base * self.r.gauss(MEJORA[variable], 0.35), 0)
            v = max(v, 0.0)
        txt = f"{v:.2f}"
        if variable != "acceso_credito" and self.sucio(lote):
            r = self.r.random()
            if r < 0.15:
                txt = f"{-v:.2f}"  # fuera de rango: negativo
            elif r < 0.25:
                txt = f"{v * 1000:.2f}"  # fuera de rango: error de digitación
            elif r < 0.6:
                txt = txt.replace(".", ",")  # decimal con coma
        return v, txt

    def excel_lineas(self, emprendimientos: list[dict]) -> None:
        base_rows, salida_rows = [], []
        for e in emprendimientos:
            pf = e["_portafolio"]
            etiqueta = PORTAFOLIOS.index(pf) % 3
            medicion = e["_inicio"] + timedelta(days=self.r.randint(5, 40))
            for var, etiquetas in VARIABLES.items():
                lote = self.lote()
                base, txt = self._valor(var, None, lote)
                base_rows.append({
                    "_lote": lote, "codigo_emprendimiento": e["codigo_emprendimiento"],
                    "portafolio": str(pf), "variable": etiquetas[etiqueta], "valor": txt,
                    "fecha_medicion": self.fecha_txt(medicion, lote),
                })  # fmt: skip
                if e["_concluido"]:
                    lote = self.lote()
                    _, txt = self._valor(var, base, lote)
                    salida_rows.append({
                        "_lote": lote, "codigo_emprendimiento": e["codigo_emprendimiento"],
                        "portafolio": str(pf), "variable": etiquetas[etiqueta], "valor": txt,
                        "fecha_medicion": self.fecha_txt(
                            medicion + timedelta(days=self.r.randint(560, 760)), lote),
                    })  # fmt: skip
        cols = ["codigo_emprendimiento", "portafolio", "variable", "valor", "fecha_medicion"]
        self.add("excel_linea_base", cols, "excel", "linea_base_{fecha:%Y%m%d}.xlsx", base_rows)
        self.add(
            "excel_linea_salida", cols, "excel", "linea_salida_{fecha:%Y%m%d}.xlsx", salida_rows
        )

    def drive_seguimiento(self, emprendimientos: list[dict], agentes: list[str]) -> None:
        rows = []
        for e in emprendimientos:
            final = NIVELES.index(e["_nivel"])
            visitas = self.r.randint(2, 6)
            fecha = e["_inicio"]
            nivel = 0
            for k in range(visitas):
                fecha = fecha + timedelta(days=self.r.randint(45, 120))
                if fecha > HOY:
                    break
                if k == visitas - 1:
                    nivel = final
                elif nivel < final and self.r.random() < 0.5:
                    nivel += 1
                lote = self.lote()
                rows.append({
                    "_lote": lote,
                    "codigo_emprendimiento": e["codigo_emprendimiento"],
                    "fecha_visita": self.fecha_txt(fecha, lote),
                    "nivel_avance": self.texto_sucio(NIVELES[nivel], lote),
                    "agente_id": self.r.choice(agentes),
                    "observaciones": self.r.choice(["", "", "Visita de seguimiento",
                                                    "Requiere asistencia técnica",
                                                    "Nuevo canal de venta"]),
                })  # fmt: skip
        self.add(
            "drive_seguimiento_emprendimientos",
            ["codigo_emprendimiento", "fecha_visita", "nivel_avance", "agente_id", "observaciones"],
            "drive",
            "Seguimiento/{fecha:%Y-%m}/seguimiento.xlsx",
            rows,
        )

    # ---------------------------------------------------------------- referencia
    def referencia(self) -> dict[str, tuple[list[str], list[list[str]]]]:
        ubigeo = [[u, *DISTRITOS[u]] for u in UBIGEOS]
        variables = []
        for pf in PORTAFOLIOS:
            for codigo, etiquetas in VARIABLES.items():
                nombre, unidad, lo, hi = VARIABLES_REF[codigo]
                etiqueta = etiquetas[PORTAFOLIOS.index(pf) % 3]
                variables.append([str(pf), etiqueta, codigo, nombre, unidad, str(lo), str(hi)])
        return {
            "referencia/ref_ubigeo.csv": (
                ["ubigeo", "departamento", "provincia", "distrito"],
                ubigeo,
            ),
            "referencia/ref_variable_armonizada.csv": (
                [
                    "portafolio",
                    "variable_origen",
                    "variable_codigo",
                    "variable_nombre",
                    "unidad",
                    "rango_min",
                    "rango_max",
                ],
                variables,
            ),
        }

    # ---------------------------------------------------------------- orquestación
    def run(self) -> dict[str, str]:
        personas = self.personas()
        self.sgp_usuarios(personas)
        agentes = self.sgp_agentes()
        proyectos = self.sgp_nucleos_y_proyectos(agentes)
        self.sgp_desembolsos(proyectos)
        emprendimientos = self.sgp_emprendimientos(proyectos, personas)
        self.excel_padron(emprendimientos, personas)
        self.excel_lineas(emprendimientos)
        self.drive_seguimiento(emprendimientos, agentes)
        tables = {f"bronze/{n}.csv": t for n, t in self.tables.items()} | self.referencia()
        rendered = {}
        for path, (columns, rows) in tables.items():
            buffer = io.StringIO()
            writer = csv.writer(buffer, lineterminator="\n")
            writer.writerow(columns)
            writer.writerows(rows)
            rendered[path] = buffer.getvalue()
        return rendered


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="verificar sin escribir")
    args = parser.parse_args()
    files = Gen().run()
    if args.check:
        stale = [
            n
            for n, c in files.items()
            if not (SEEDS / n).exists() or (SEEDS / n).read_text(encoding="utf-8") != c
        ]
        extra = sorted({f"bronze/{p.name}" for p in (SEEDS / "bronze").glob("*.csv")} - set(files))
        if stale or extra:
            print(f"Seeds desactualizados: {stale + extra}. Ejecute el generador.", file=sys.stderr)
            return 1
        print(f"{len(files)} seeds al día.")
        return 0
    for name, content in files.items():
        (SEEDS / name).parent.mkdir(parents=True, exist_ok=True)
        (SEEDS / name).write_text(content, encoding="utf-8")
    total = sum(c.count("\n") - 1 for c in files.values())
    print(f"{len(files)} seeds, {total} filas → {SEEDS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
