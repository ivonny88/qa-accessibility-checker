# ♿ QA Accessibility Checker

Herramienta de automatización que analiza cualquier URL en busca de violaciones de accesibilidad web según los estándares **WCAG 2.0 / 2.1 AA**, usando **Playwright** y **axe-core**.

Genera un informe HTML detallado con cada violación clasificada por impacto, los elementos afectados y el criterio WCAG incumplido.

---

## 🎯 ¿Por qué existe esta herramienta?

En junio de 2025 entró en vigor la **European Accessibility Act (EAA)**, obligando a miles de empresas a garantizar la accesibilidad de sus productos digitales. Sin embargo, la mayoría de webs y apps siguen sin probarse en este aspecto.

Esta herramienta permite a cualquier equipo QA detectar problemas de accesibilidad de forma automática, en segundos, sin configuración compleja.

---

## 🚀 Demo — resultado real

Análisis ejecutado sobre **fatimaqa.com**:

| Métrica | Resultado |
|---------|-----------|
| Violaciones encontradas | 5 |
| Criterios superados | 3 |
| Estándar | WCAG 2.0 / 2.1 AA |

---

## 🏗️ Tecnologías

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Playwright](https://img.shields.io/badge/Playwright-latest-green)
![axe--core](https://img.shields.io/badge/axe--core-4.9.1-orange)

- **Playwright** — automatización del navegador y carga de la página
- **axe-core** — motor de análisis de accesibilidad (estándar del sector)
- **Python** — orquestación y generación del informe HTML

---

## ⚙️ Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/ivonny88/qa-accessibility-checker.git
cd qa-accessibility-checker
```

### 2. Instalar dependencias Python

```bash
pip install -r requirements.txt
playwright install chromium
```

### 3. Instalar axe-core (via npm)

```bash
npm install axe-core
```

---

## ▶️ Uso

```bash
python analyzer.py https://tu-web.com
```

Se generará un archivo `accessibility-report.html` en el directorio actual con el informe completo.

---

## 📄 ¿Qué incluye el informe?

- **Puntuación de accesibilidad** (0–100)
- **Resumen por nivel de impacto**: Critical / Serious / Moderate / Minor
- **Detalle de cada violación**:
  - Descripción del problema
  - Criterio WCAG incumplido con enlace a documentación oficial
  - Elementos HTML afectados con su selector y snippet de código
  - Sugerencia de corrección

---

## 📁 Estructura del proyecto

```
qa-accessibility-checker/
│
├── analyzer.py          # Script principal
├── requirements.txt     # Dependencias Python
├── package.json         # Dependencia axe-core (npm)
└── node_modules/
    └── axe-core/        # Motor de análisis
```

---

## 📋 requirements.txt

```
playwright>=1.40.0
```

---

## 💡 Casos de uso

- Auditoría de accesibilidad antes de un lanzamiento
- Integración en pipelines CI/CD para detectar regresiones
- Validación de cumplimiento con la EAA (European Accessibility Act)
- Documentación de evidencias para clientes

---

## 👩‍💻 Autora

**Fátima Ocaña** — QA Engineer | Manual & Automation Testing
[fatimaqa.com](https://fatimaqa.com) · [LinkedIn](https://www.linkedin.com/in/fátima-ocaña-cabañas-1141005b/) · [GitHub](https://github.com/ivonny88)
