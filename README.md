# 🚦 Monitoreo de Tráfico y Control Semafórico

### Análisis de datos, teoría de la información y evaluación de mecanismos de codificación para la transmisión de información.

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
![Status](https://img.shields.io/badge/Estado-Prototipo%20académico-orange)
![License](https://img.shields.io/badge/Licencia-Por%20definir-lightgrey)

## 📌 Descripción del proyecto

Este proyecto desarrolla un prototipo en Python orientado al análisis de información de tráfico vehicular y la evaluación de mecanismos de codificación y detección y corrección de errores durante la transmisión de datos.

Se utiliza un conjunto de 300 registros de tráfico para estudiar la relación entre los niveles de congestión y las decisiones semafóricas. Posteriormente, se implementan diferentes mecanismos de protección de información y se simula la transmisión a través de un canal con distintos niveles de ruido.

El propósito es comparar la eficiencia, la redundancia y la capacidad de recuperación de cada mecanismo, identificando sus ventajas y limitaciones.

> **Nota:** El proyecto corresponde a un prototipo académico de análisis y simulación. No constituye un sistema de control conectado a semáforos físicos ni realiza gestión de tráfico en tiempo real.

## 🎯 Objetivos

### Objetivo general

Desarrollar un prototipo computacional para analizar información de tráfico vehicular y evaluar mecanismos de codificación, detección y corrección de errores mediante simulaciones de transmisión de datos.

### Objetivos específicos

- Analizar la calidad y distribución de los datos de tráfico.
- Calcular entropía, entropía condicional e información mutua.
- Representar registros de tráfico mediante tramas binarias de 16 bits.
- Implementar mecanismos de paridad, CRC-8 y código Hamming (7,4).
- Simular canales de comunicación con diferentes probabilidades de error.
- Comparar la recuperación exacta y el costo en bits de cada mecanismo.

## 🛠️ Tecnologías y herramientas

| Tecnología | Utilización |
|---|---|
| Python 3 | Desarrollo de los algoritmos y simulaciones |
| CSV | Almacenamiento y lectura de los datos |
| Matplotlib | Generación de gráficas |
| Git | Control de versiones |
| GitHub | Almacenamiento y documentación del proyecto |

## 📂 Estructura del proyecto

```text
monitoreo-trafico-control-semaforico/
│
├── datos_trafico.csv
│
├── generar_datos.py
├── analizar_datos.py
├── control_calidad.py
│
├── entropia.py
├── entropia_lib.py
├── entropia_condicional.py
├── informacion_mutua.py
├── informacion_shannon.py
├── capitulo5.py
│
├── codificacion_16bits.py
├── codificacion_binaria.py
├── paridad_par.py
├── prueba_crc.py
├── prueba_hamming.py
├── prueba_m3_m4.py
├── ejemplos_62.py
│
├── simulador_canal.py
├── pruebas_controladas.py
│
├── resultados_simulacion.csv
├── resultados_escenarios_controlados.csv
│
├── comparacion_mecanismos.png
├── fig_costo_bits.png
├── fig_exactas_vs_ber.png
├── fig_residuales_vs_ber.png
├── grafica_entropia.png
│
└── README.md
```

## 📊 1. Análisis de datos de tráfico

El conjunto de datos contiene **300 registros**, distribuidos de la siguiente manera:

- 100 registros con congestión baja.
- 100 registros con congestión media.
- 100 registros con congestión alta.

La variable `estado_X` representa el nivel de congestión y `decision_Y` representa la decisión semafórica registrada.

### Control de calidad

| Indicador | Resultado |
|---|---:|
| Registros analizados | 300 |
| Valores faltantes | 0 |
| Registros duplicados | 0 |
| Identificadores duplicados | 0 |
| Valores de congestión | 3 categorías |

### Resultados de teoría de la información

| Indicador | Resultado |
|---|---:|
| Entropía H(X) | 1.5850 bits |
| Entropía H(Y) | 0.9183 bits |
| Entropía conjunta H(X,Y) | 1.5850 bits |
| Entropía condicional H(X\|Y) | 0.6667 bits |
| Entropía condicional H(Y\|X) | 0.0000 bits |
| Información mutua I(X;Y) | 0.9183 bits |

Los resultados muestran una asociación estadística entre el nivel de congestión y la decisión registrada. En el conjunto analizado, los estados bajo y medio se relacionan con la decisión estándar, mientras que el estado alto se relaciona con la decisión extendida.

Esta asociación corresponde a los datos utilizados y no demuestra por sí sola una relación causal.

## 💻 2. Codificación de información

Cada registro se representa mediante una trama original de **16 bits**, distribuida en cuatro campos:

| Campo | Longitud | Descripción |
|---|---:|---|
| Estado X | 2 bits | Nivel de congestión |
| Emisor | 4 bits | Identificador de intersección |
| Valor | 6 bits | Cantidad de vehículos en cola |
| Secuencia | 4 bits | Número de secuencia |
| **Total** | **16 bits** | **Trama original** |

### Representación del estado de congestión

| Estado | Código binario |
|---|---|
| Bajo | 00 |
| Medio | 01 |
| Alto | 10 |

## 🔐 3. Mecanismos de protección evaluados

Se implementaron cinco alternativas para estudiar el comportamiento de la información transmitida:

| Mecanismo | Técnica | Longitud total | Redundancia |
|---|---|---:|---:|
| M0 | Trama original sin protección | 16 bits | 0 bits |
| M1 | Paridad par por byte | 18 bits | 2 bits |
| M2 | CRC-8 | 24 bits | 8 bits |
| M3 | Código Hamming (7,4) | 28 bits | 12 bits |
| M4 | Hamming (7,4) + CRC-8 | 42 bits | 26 bits |

**Descripción de los mecanismos:**

- **M0:** transmite la información original sin agregar redundancia.
- **M1:** incorpora bits de paridad par para detectar determinadas alteraciones.
- **M2:** utiliza CRC-8 para verificar la integridad de la trama.
- **M3:** aplica Hamming (7,4) para detectar y corregir errores simples en cada bloque.
- **M4:** combina Hamming (7,4) y CRC-8 para incorporar corrección y verificación adicional.

## 📡 4. Simulación del canal de comunicación

Se desarrolló un simulador para evaluar los mecanismos ante diferentes probabilidades de error por bit (BER).

### Parámetros experimentales

| Parámetro | Configuración |
|---|---|
| Número de transmisiones por combinación | 1.000 |
| Mecanismos evaluados | 5 |
| Probabilidades BER | 0; 0.001; 0.01; 0.03; 0.05 |
| Semilla aleatoria | 42 |
| Total de escenarios | 25 |
| Total de transmisiones | 25.000 |

### Resultados de recuperación exacta

Porcentaje de tramas recuperadas exactamente respecto a la trama original:

| BER | M0 | M1 | M2 | M3 | M4 |
|---:|---:|---:|---:|---:|---:|
| 0 | 100 % | 100 % | 100 % | 100 % | 100 % |
| 0.001 | 98.4 % | 98.5 % | 98.8 % | 100 % | 99.9 % |
| 0.01 | 84.2 % | 82.9 % | 85.1 % | 98.9 % | 99.3 % |
| 0.03 | 61.7 % | 62.5 % | 63.4 % | 93.8 % | 93.9 % |
| 0.05 | 45.7 % | 45.0 % | 46.1 % | 81.6 % | 81.1 % |

### Interpretación experimental

Los resultados muestran que los mecanismos M3 y M4 alcanzan mayores porcentajes de recuperación exacta cuando aumenta la probabilidad de error del canal.

M4 obtiene el mejor resultado con BER de 0.01 y 0.03, mientras que M3 presenta una recuperación ligeramente superior con BER de 0.05.

Sin embargo, M3 utiliza 28 bits por trama frente a los 42 bits de M4. Por tanto, dentro de las condiciones evaluadas, M3 representa un equilibrio favorable entre redundancia y recuperación exacta.

Estos resultados no implican que un mecanismo sea superior para todos los patrones de error o condiciones de transmisión.

## 📈 5. Evidencias gráficas

Las siguientes gráficas permiten visualizar los resultados del análisis y las simulaciones:

- `grafica_entropia.png`: resultados del análisis de entropía.
- `comparacion_mecanismos.png`: comparación de los mecanismos de protección.
- `fig_exactas_vs_ber.png`: recuperación exacta frente a la probabilidad de error.
- `fig_residuales_vs_ber.png`: comportamiento de los errores residuales.
- `fig_costo_bits.png`: comparación del costo en bits de cada mecanismo.

## ⚙️ 6. Instalación y ejecución

### Requisitos

- Python 3 instalado.
- Git instalado (opcional, para clonar el repositorio).
- Matplotlib para generar las gráficas.

### Clonar el repositorio

```bash
git clone https://github.com/juanesteban25/monitoreo-trafico-control-semaforico.git
```

Ingresar a la carpeta:

```bash
cd monitoreo-trafico-control-semaforico
```

### Crear un entorno virtual

En Windows:

```powershell
python -m venv .venv
```

Activarlo:

```powershell
.venv\Scripts\Activate.ps1
```

### Instalar dependencia

```bash
python -m pip install matplotlib
```

### Ejecutar los módulos

Los siguientes comandos permiten ejecutar los principales módulos del proyecto:

```bash
python generar_datos.py
python control_calidad.py
python analizar_datos.py
python entropia.py
python informacion_mutua.py
python simulador_canal.py
```

**Importante:** los módulos son independientes y algunos utilizan archivos generados por otros. Se debe conservar el conjunto de datos y ejecutar los módulos según sus dependencias. Si ya se dispone del archivo `datos_trafico.csv`, no es necesario regenerarlo antes de analizarlo.

## 👨‍💻 Autor

**Juan Cortes**

Estudiante de Ingeniería de Sistemas.

Proyecto académico desarrollado en Python como ejercicio de análisis de datos, teoría de la información, codificación binaria y simulación de canales de comunicación.

## 🔗 Repositorio

[GitHub – Monitoreo de Tráfico y Control Semafórico](https://github.com/juanesteban25/monitoreo-trafico-control-semaforico)

---

*Proyecto académico. Los resultados corresponden a las pruebas experimentales realizadas con el conjunto de datos y los parámetros documentados.*
