# ADR-0011: Monolito modular organizado por dominio

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RNF-19, RNF-21, RNF-23

## Contexto
El portal tiene áreas funcionales bien delimitadas (autenticación, pipelines, calidad, catálogo, tableros, reportes, auditoría, administración) y debe poder sumar los módulos de los Retos 1 (normativa) y 3 (expedientes técnicos) sin reescribir el núcleo (RNF-23). Un equipo pequeño y el plazo de H1 desaconsejan microservicios.

## Decisión
El backend y el frontend se construyen como **monolitos modulares**:

**Backend** (`backend/app/`):
- `core/`: configuración, seguridad (autenticación, `require_role`), errores, logging, base de datos y el registro de módulos. No contiene lógica de negocio.
- `integrations/`: puertos y adaptadores Mock/Real por plataforma (ADR-0003).
- `modules/<modulo>/`: un paquete por dominio con estructura fija: `router.py` (HTTP), `service.py` (casos de uso), `schemas.py` (Pydantic), `repository.py` (persistencia propia, si aplica), `module.py` (registro) y `tests/`.
- Cada módulo expone su API pública solo en `modules/<modulo>/__init__.py`. Un módulo **no importa** archivos internos de otro módulo; usa su API pública. `auditoria` publica `registrar_evento()` para el resto.
- `main.py` compone la aplicación recorriendo el registro de módulos. `ENABLED_MODULES` permite activar o desactivar módulos por entorno.
- Las reglas de dependencia (módulos → core e integrations; nunca core → módulos; nunca módulo → internos de otro módulo) se verifican en CI con `import-linter`.

**Frontend** (`frontend/src/`):
- `modules/<modulo>/`: componentes, cliente de API tipado, hooks y la definición de navegación del módulo (ruta, etiqueta, roles requeridos).
- `app/`: rutas del App Router delgadas que solo montan componentes del módulo.
- `shared/`: diseño, layout, cliente HTTP y autenticación.
- La navegación se arma desde el registro de módulos, filtrada por rol.
- Reglas de importación entre módulos verificadas con ESLint (`no-restricted-imports` o `eslint-plugin-boundaries`).

**dbt** (`dbt/models/`): carpetas por capa y, dentro de cada capa, por dominio (`personas`, `proyectos`, `emprendimientos`, `portafolios`, `calidad`).

Módulos iniciales: `auth`, `pipelines`, `calidad`, `catalogo`, `tableros`, `reportes`, `auditoria`, `admin`, `ingesta`. Un módulo nuevo (por ejemplo `normativa` del Reto 1) se agrega sin tocar los existentes.

## Consecuencias
- (+) Fronteras claras, se puede trabajar por fase y por módulo en paralelo.
- (+) Se pueden extraer módulos a servicios más adelante si hiciera falta.
- (+) Cumple RNF-23 de forma verificable en CI.
- (−) Disciplina de dependencias que hay que mantener; `import-linter` y ESLint la hacen cumplir.

## Alternativas consideradas
- Organización por capa técnica (`api/`, `services/`, `models/` globales): mezcla dominios y dificulta sumar módulos.
- Microservicios: sobrecarga operativa desproporcionada para el equipo y el plazo.
