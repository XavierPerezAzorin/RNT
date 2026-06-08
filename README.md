# RNT Processor

Script para procesar un PDF de **Relación Nominal de Trabajadores (RNT)**, identificar empresas por página, crear una carpeta por empresa y dividir el PDF original en documentos independientes por empresa.

## Ejecución

- `--pdf` **(Obligatorio)**  
  Indica la ruta del archivo PDF RNT que se quiere procesar. Puede ser una ruta relativa o completa.  
  **Ejemplo:** `--pdf "input/RNT.pdf"`

- `--output` **(Opcional)**  
  Indica la carpeta base donde se guardará toda la salida generada por el script. Si no se informa, se usará `output`.  
  **Ejemplo:** `--output tu_ruta/output`

- `--companies-dir` **(Opcional)**  
  Indica el nombre de la carpeta, dentro de `output`, donde se crearán las carpetas de empresas. Si no se informa, se usará `company_folders`.  
  **Ejemplo:** `--companies-dir tu_ruta/output/carpeta_empresas`

- `--reports-dir` **(Opcional)**  
  Indica el nombre de la carpeta, dentro de `output`, donde se guardarán los reportes generados. Si no se informa, se usará `reports`.  
  **Ejemplo:** `--reports-dir tu_ruta/output/carpeta_report`

- `--revision-dir` **(Opcional)**  
  Indica el nombre de la carpeta, dentro de `output`, donde se guardarán los archivos que requieran revisión. Si no se informa, se usará `Revision`.  
  **Ejemplo:** `--revision-dir tu_ruta/output/carpeta_revision`


## Objetivo del proyecto

El objetivo es automatizar el tratamiento de un PDF RNT con muchas páginas y múltiples empresas para:

1. extraer información de empresa por página,
2. identificar empresas únicas,
3. crear una carpeta local por empresa,
4. generar un PDF independiente por empresa,
5. separar en una carpeta de revisión los casos incompletos o dudosos,
6. dejar la solución preparada para una futura integración con SharePoint.

## Criterio de unicidad

La empresa se identifica por el **CIF / identificador fiscal** extraído desde el campo `Código de empresario`.

Esto evita duplicidades cuando el nombre aparece con pequeñas variaciones como:
- espacios adicionales,
- puntos,
- abreviaturas distintas,
- ligeros cambios de formato.

## Reglas funcionales actuales

- **Un mismo CIF = una sola empresa**
- **Una sola carpeta por empresa**
- El nombre de la carpeta se basa en el **primer nombre válido encontrado** para ese CIF
- Los PDFs se dividen por **CIF**
- Si hay **CIF pero no nombre de empresa**, el PDF se genera igualmente y se envía a `Revision`
- Solo si no se encuentra **ni nombre ni CIF**, la página va a `Revision/SIN_IDENTIFICAR`

## Estructura del proyecto

```text
RNT/
├─ main.py
├─ requirements.txt
├─ README.md
├─ src/
│  ├─ __init__.py
│  ├─ extractor.py
│  ├─ grouper.py
│  ├─ folder_creator.py
│  ├─ pdf_splitter.py
│  ├─ reporter.py
│  └─ revision_handler.py
├─ output/
│    ├─ company_folders/
│    ├─ reports/
│    └─ Revision/ 
│
└─ input/
    └─ RNT.pdf 
    
