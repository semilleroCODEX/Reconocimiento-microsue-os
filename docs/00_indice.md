# SOMNUS AI — Documentación de la Fase 1 (Análisis y diseño)

> **Estado:** **aprobada** el 23/10/2026 (decisiones tomadas por el mentor por delegación de la dueña del producto). Alcance congelado. Ningún requisito ha sido validado con conductores, empresas ni expertos.
> **Versión:** 1.7 — 30/10/2026 (D-19: umbral de parpadeo 0.64).
> **Plazo del proyecto:** 1 semana (7 días) · **Equipo:** Liseth Roa (monitor, dueña del producto), Lorena Castro (alertas y datos, calidad) y Sebastián Gil (panel, integrador)

## Cómo leer esta carpeta

| Orden | Archivo | Qué contiene | Lectura |
|---|---|---|---|
| 1 | `01_vision_y_alcance.md` | Problema, objetivos, alcance, limitaciones, actores, contradicciones y decisiones | 10 min |
| 2 | `02_requisitos.md` | Requisitos funcionales, no funcionales y reglas de negocio | 10 min |
| 3 | `03_casos_de_uso.md` | Casos de uso y diagramas | 10 min |
| 4 | `04_arquitectura_y_datos.md` | Arquitectura monitor + panel, contrato entre módulos, base de datos y estructura de carpetas | 10 min |
| 5 | `05_reglas_de_alertas.md` | EAR, niveles de alerta y ejemplo calculado | 5 min |
| 6 | `06_plan_de_pruebas.md` | Pruebas, criterios de aceptación y trazabilidad | 5 min |
| 7 | `07_plan_de_trabajo_y_riesgos.md` | Plan día a día, división por persona, riesgos y decisiones del proyecto | 10 min |
| 8 | `08_gestion_del_equipo.md` | Roles, flujo de Git en equipo, reglas y plantillas | 10 min |
| 9 | `09_hoja_de_ruta.md` | Etapas 2 y 3 por fases, con su criterio de "lista": analítica, panel de flota, marco legal y geolocalización | 5 min |
| 10 | `10_guion_de_la_demo.md` | Guion de la demo de 5 a 7 minutos, con plan B si el monitor no funciona | 3 min |
| 11 | `11_preguntas_y_respuestas.md` | Respuestas cortas a las preguntas probables de la sustentación, con su fuente | 5 min |
| 12 | `rutina_de_trabajo.md` | Paso a paso de cada sesión: empezar, probar, cerrar y problemas comunes | 5 min |

**Revisión sugerida:** cada integrante lee todo el día 1 (≈ 1 hora). En la reunión de arranque de 30 minutos el equipo conoce las decisiones aprobadas (`07`, sección 5) y asigna los frentes A y B.

## Ver los diagramas
Los diagramas están en **Mermaid**: se ven en GitHub, en VS Code con la extensión *Markdown Preview Mermaid Support*, o en https://mermaid.live.

## Convenciones
**RF** requisito funcional · **RNF** no funcional · **RN** regla de negocio · **CU** caso de uso · **PT** prueba automatizada · **PA** prueba de aceptación manual · **D** decisión · **N1/N2/N3** niveles de alerta.
Prioridad MoSCoW: **M** debe tener · **S** debería tener · **C** podría tener · **W** no se hará en esta versión.
Cada afirmación relevante se marca como **Decisión propuesta**, **Supuesto** o **Pendiente de validar**.

## Documentos de origen
Esta documentación consolida tres materiales previos del equipo: `PROYECTO_SOMNUS.pdf` (módulos y flujo de alertas), `AMS-AI_Alcance_y_Requerimientos.docx` (alcance v1.0) y dos versiones del código en Streamlit con dlib. Las diferencias entre ellos se resuelven en `01`, sección 9.
