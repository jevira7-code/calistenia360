import os
import time
import streamlit as st

# Configuración de la página (Título, icono, diseño ancho y barra lateral plegada)
st.set_page_config(
    page_title="CALISTENIA 360 | Entrenamiento & Nutrición",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Ruta del archivo .apk dentro del repositorio (si está en una subcarpeta, pon p.ej. "carpeta/calistenia360.apk")
APK_LOCAL_PATH = "calistenia360.apk"
SHA256_APK = "ada7c15d881284d9d32d3b07a834ff5d248b29bd34e51b464cc021a269eebbde"

# Estilos CSS personalizados para darle un aspecto deportivo, moderno y armonioso
st.markdown("""
    <style>
    /* Ocultar barra lateral si no se usa */
    [data-testid="stSidebar"] {
        display: none;
    }
    /* Fondo y tipografía general */
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    /* Portada Hero */
    .hero-box {
        background: linear-gradient(135deg, #1f2937 0%, #111827 50%, #064e3b 100%);
        padding: 2.6rem 2rem;
        border-radius: 20px;
        border: 1px solid #10b981;
        text-align: center;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 30px rgba(16, 185, 129, 0.15);
    }
    .hero-badge {
        display: inline-block;
        background-color: rgba(16, 185, 129, 0.16);
        border: 1px solid #10b981;
        color: #6ee7b7;
        padding: 4px 14px;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 700;
        letter-spacing: 1.2px;
        margin-bottom: 0.75rem;
    }
    .hero-title {
        font-size: 3.3rem;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #34d399, #3b82f6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        line-height: 1.12;
    }
    .hero-subtitle {
        font-size: 1.15rem;
        color: #d1d5db;
        max-width: 740px;
        margin: 0 auto;
        line-height: 1.5;
    }
    /* Cuadro superior integrado en inicio */
    .top-dialog-box {
        background-color: #161b22;
        border: 1px solid #1f2937;
        border-left: 4px solid #34d399;
        border-radius: 12px;
        padding: 1rem 1.3rem;
        margin-bottom: 1.4rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.28);
    }
    .top-dialog-title {
        font-size: 1.02rem;
        font-weight: 700;
        color: #6ee7b7;
        margin-bottom: 0.35rem;
    }
    .top-dialog-text {
        color: #e5e7eb;
        font-size: 0.96rem;
        margin: 0;
        line-height: 1.45;
    }
    /* Tarjetas de ejercicios y comidas */
    .card {
        background-color: #161b22;
        padding: 1.2rem;
        border-radius: 12px;
        border-left: 4px solid #10b981;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .card-nutri {
        background-color: #161b22;
        padding: 1.5rem;
        border-radius: 12px;
        border-top: 4px solid #3b82f6;
        height: 100%;
    }
    .meal-option {
        background-color: #11161d;
        border: 1px solid #232c3b;
        border-radius: 10px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.8rem;
    }
    .meal-tag {
        display: inline-block;
        font-size: 0.78rem;
        font-weight: 700;
        color: #93c5fd;
        margin-bottom: 0.3rem;
    }
    .badge {
        background-color: #065f46;
        color: #6ee7b7;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: bold;
    }
    .timer-box {
        background-color: #161b22;
        border: 1px solid #10b981;
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
        margin-bottom: 1rem;
    }
    .timer-num {
        font-size: 2rem;
        font-weight: 800;
        color: #34d399;
    }
    /* Botones integrados con la estética de la página */
    div.stButton > button, div.stDownloadButton > button {
        border-radius: 12px;
        border: 1px solid #263040;
        background-color: #161b22;
        color: #e5e7eb;
        font-weight: 600;
        padding: 0.65rem 1rem;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        border-color: #10b981;
        color: #6ee7b7;
        background-color: #1b2430;
    }
    </style>
""", unsafe_allow_html=True)

DIAS_SEMANA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
SECCIONES = [
    "🏠 Portada",
    "📅 Rutina Diaria (1 Hora)",
    "📚 Biblioteca (30 Ejercicios)",
    "🥗 Plan de Nutrición"
]

if "seccion_activa" not in st.session_state:
    st.session_state.seccion_activa = "🏠 Portada"

# Detectar si se abre desde la app Android (?app=android) y mantenerlo en sesión
param_app = str(st.query_params.get("app", "")).lower()
if param_app == "android":
    st.session_state.es_app_android = True
elif "es_app_android" not in st.session_state:
    st.session_state.es_app_android = False

es_app_android = st.session_state.es_app_android

# Estado del temporizador de descanso
if "timer_restante" not in st.session_state:
    st.session_state.timer_restante = 60
if "timer_corriendo" not in st.session_state:
    st.session_state.timer_corriendo = False
if "timer_ultimo_tick" not in st.session_state:
    st.session_state.timer_ultimo_tick = time.time()


def fijar_descanso(segundos: int):
    st.session_state.timer_restante = segundos
    st.session_state.timer_corriendo = True
    st.session_state.timer_ultimo_tick = time.time()


def actualizar_temporizador():
    if st.session_state.timer_corriendo:
        ahora = time.time()
        transcurrido = int(ahora - st.session_state.timer_ultimo_tick)
        if transcurrido >= 1:
            st.session_state.timer_restante = max(0, st.session_state.timer_restante - transcurrido)
            st.session_state.timer_ultimo_tick = ahora
            if st.session_state.timer_restante == 0:
                st.session_state.timer_corriendo = False


actualizar_temporizador()

# ==========================================
# BASE DE DATOS: 30 EJERCICIOS DE CALISTENIA
# ==========================================
EJERCICIOS_30 = [
    # Empuje (Pecho, Hombro, Tríceps)
    {"id": 1, "nombre": "Flexiones Clásicas (Push-ups)", "grupo": "Empuje", "nivel": "Principiante", "series": "4 x 12-15", "descanso": "60 seg"},
    {"id": 2, "nombre": "Flexiones Diamante", "grupo": "Empuje", "nivel": "Intermedio", "series": "4 x 10-12", "descanso": "75 seg"},
    {"id": 3, "nombre": "Flexiones Declinadas (Pies elevados)", "grupo": "Empuje", "nivel": "Intermedio", "series": "4 x 12", "descanso": "60 seg"},
    {"id": 4, "nombre": "Flexiones en Pica (Pike Push-ups)", "grupo": "Empuje", "nivel": "Intermedio", "series": "4 x 8-10", "descanso": "90 seg"},
    {"id": 5, "nombre": "Fondos en Paralelas (Dips)", "grupo": "Empuje", "nivel": "Intermedio", "series": "4 x 10-12", "descanso": "90 seg"},
    {"id": 6, "nombre": "Fondos en Banco / Silla", "grupo": "Empuje", "nivel": "Principiante", "series": "3 x 15", "descanso": "60 seg"},
    {"id": 7, "nombre": "Flexiones Arqueras", "grupo": "Empuje", "nivel": "Avanzado", "series": "4 x 6 por lado", "descanso": "90 seg"},
    {"id": 8, "nombre": "Flexiones Explosivas con Palmada", "grupo": "Empuje", "nivel": "Avanzado", "series": "4 x 8", "descanso": "90 seg"},
    {"id": 9, "nombre": "Pseudo Planche Push-ups", "grupo": "Empuje", "nivel": "Avanzado", "series": "4 x 6-8", "descanso": "120 seg"},
    {"id": 10, "nombre": "Flexiones haciendo el Pino (HSPU asistidas)", "grupo": "Empuje", "nivel": "Avanzado", "series": "4 x 5-8", "descanso": "120 seg"},

    # Tirón (Espalda, Bíceps, Antebrazo)
    {"id": 11, "nombre": "Dominadas Pronas (Pull-ups)", "grupo": "Tirón", "nivel": "Intermedio", "series": "4 x 8-10", "descanso": "90 seg"},
    {"id": 12, "nombre": "Dominadas Supinas (Chin-ups)", "grupo": "Tirón", "nivel": "Intermedio", "series": "4 x 8-12", "descanso": "90 seg"},
    {"id": 13, "nombre": "Remo Australiano (Inverted Rows)", "grupo": "Tirón", "nivel": "Principiante", "series": "4 x 12-15", "descanso": "60 seg"},
    {"id": 14, "nombre": "Dominadas Negativas (Excéntricas)", "grupo": "Tirón", "nivel": "Principiante", "series": "4 x 5 (5 seg bajada)", "descanso": "90 seg"},
    {"id": 15, "nombre": "Dominadas Arqueras", "grupo": "Tirón", "nivel": "Avanzado", "series": "4 x 5 por lado", "descanso": "120 seg"},
    {"id": 16, "nombre": "Dominadas Comando (Agarre neutro alterno)", "grupo": "Tirón", "nivel": "Intermedio", "series": "3 x 8", "descanso": "90 seg"},
    {"id": 17, "nombre": "Aguante Isométrico en Barra (Dead Hang)", "grupo": "Tirón", "nivel": "Principiante", "series": "3 x 45 seg", "descanso": "60 seg"},
    {"id": 18, "nombre": "Dominadas Explosivas al Pecho", "grupo": "Tirón", "nivel": "Avanzado", "series": "4 x 6", "descanso": "120 seg"},

    # Piernas y Glúteos
    {"id": 19, "nombre": "Sentadilla Libre Profunda (Air Squats)", "grupo": "Piernas", "nivel": "Principiante", "series": "4 x 20", "descanso": "60 seg"},
    {"id": 20, "nombre": "Zancadas Alternas (Lunges)", "grupo": "Piernas", "nivel": "Principiante", "series": "4 x 12 por pierna", "descanso": "60 seg"},
    {"id": 21, "nombre": "Sentadilla Búlgara", "grupo": "Piernas", "nivel": "Intermedio", "series": "4 x 10 por pierna", "descanso": "75 seg"},
    {"id": 22, "nombre": "Sentadilla con Salto (Jump Squats)", "grupo": "Piernas", "nivel": "Intermedio", "series": "4 x 15", "descanso": "60 seg"},
    {"id": 23, "nombre": "Puente de Glúteo a una Pierna", "grupo": "Piernas", "nivel": "Principiante", "series": "4 x 15 por lado", "descanso": "45 seg"},
    {"id": 24, "nombre": "Sentadilla Pistol Asistida", "grupo": "Piernas", "nivel": "Avanzado", "series": "4 x 6 por pierna", "descanso": "90 seg"},
    {"id": 25, "nombre": "Elevación de Gemelos a una Pierna", "grupo": "Piernas", "nivel": "Principiante", "series": "4 x 20 por lado", "descanso": "45 seg"},

    # Core y Abdomen
    {"id": 26, "nombre": "Plancha Abdominal (Plank)", "grupo": "Core", "nivel": "Principiante", "series": "4 x 60 seg", "descanso": "45 seg"},
    {"id": 27, "nombre": "Elevaciones de Piernas Colgado", "grupo": "Core", "nivel": "Intermedio", "series": "4 x 12", "descanso": "60 seg"},
    {"id": 28, "nombre": "Hollow Body Hold", "grupo": "Core", "nivel": "Intermedio", "series": "4 x 40 seg", "descanso": "60 seg"},
    {"id": 29, "nombre": "Escaladores (Mountain Climbers)", "grupo": "Core", "nivel": "Principiante", "series": "4 x 40 seg", "descanso": "45 seg"},
    {"id": 30, "nombre": "L-Sit en Suelo o Paralelas", "grupo": "Core", "nivel": "Avanzado", "series": "4 x 20 seg", "descanso": "75 seg"},
]

# Planificación semanal (Cada día dura ~60 min sumando bloques)
PLAN_SEMANAL = {
    "Lunes - Empuje (Pecho, Hombro, Tríceps)": [1, 2, 4, 5, 6, 26],
    "Martes - Tirón (Espalda y Bíceps)": [11, 12, 13, 14, 17, 27],
    "Miércoles - Piernas y Core Intenso": [19, 20, 21, 22, 25, 29],
    "Jueves - Full Body Dinámico": [1, 11, 19, 5, 23, 28],
    "Viernes - Fuerza Avanzada y Habilidades": [7, 8, 15, 18, 24, 30],
    "Sábado - Resistencia y Core": [3, 6, 13, 20, 26, 29],
    "Domingo - Descanso Activo y Movilidad": [17, 23, 26]
}

PROFESIONES = {
    "Oficina / Escritorio / Teletrabajo": {
        "factor_laboral": 1.20,
        "enfoque": "Trabajo sedentario o sentado: prioriza saciedad, fibra y pausas activas."
    },
    "Comercio / Docencia / Atención al Público": {
        "factor_laboral": 1.35,
        "enfoque": "Jornada de pie o desplazamientos ligeros: energía estable sin picos pesados."
    },
    "Hostelería / Panadería / Reparto / Almacén": {
        "factor_laboral": 1.48,
        "enfoque": "Jornada exigente y de pie: mayor demanda energética y reposición glucémica."
    },
    "Construcción / Industria / Trabajo Físico Intenso": {
        "factor_laboral": 1.60,
        "enfoque": "Esfuerzo físico continuo: aporte calórico alto y proteína suficiente para recuperación."
    }
}

TIPOS_EJERCICIO = {
    "Fuerza y Básicos (Empuje / Tirón)": {
        "kcal_sesion": 280,
        "plus_proteina_g_kg": 0.25,
        "extra_carbos_pct": 0.04,
        "nota": "Sesión de tensión muscular y técnica: favorece recuperación miofibrilar."
    },
    "Hipertrofia y Volumen Corporal": {
        "kcal_sesion": 320,
        "plus_proteina_g_kg": 0.35,
        "extra_carbos_pct": 0.06,
        "nota": "Alto volumen de series y repeticiones: requiere superávit o energía suficiente."
    },
    "HIIT, Piernas y Metabólico": {
        "kcal_sesion": 400,
        "plus_proteina_g_kg": 0.20,
        "extra_carbos_pct": 0.08,
        "nota": "Alto gasto calórico y pulsaciones elevadas: repone glucógeno muscular."
    },
    "Movilidad, Core y Descarga Activa": {
        "kcal_sesion": 180,
        "plus_proteina_g_kg": 0.10,
        "extra_carbos_pct": -0.03,
        "nota": "Sesión de recuperación y control: menor gasto energético extra."
    }
}

OBJETIVOS_NUTRI = {
    "🔥 Perder Peso (Déficit Clínico Moderado)": {
        "delta_kcal": -380,
        "proteina_g_kg_hombre": 2.0,
        "proteina_g_kg_mujer": 1.8,
        "grasa_pct_hombre": 0.26,
        "grasa_pct_mujer": 0.30,
        "descripcion": "Déficit moderado calculado sobre tu gasto personal para reducir grasa preservando masa muscular."
    },
    "⚖️ Mantenimiento / Recomposición": {
        "delta_kcal": 0,
        "proteina_g_kg_hombre": 1.9,
        "proteina_g_kg_mujer": 1.75,
        "grasa_pct_hombre": 0.28,
        "grasa_pct_mujer": 0.32,
        "descripcion": "Aporte alineado con tu gasto diario real (profesión + calistenia) para rendir y recomponer."
    },
    "💪 Ganar Masa Muscular (Superávit Controlado)": {
        "delta_kcal": +320,
        "proteina_g_kg_hombre": 2.1,
        "proteina_g_kg_mujer": 1.9,
        "grasa_pct_hombre": 0.27,
        "grasa_pct_mujer": 0.31,
        "descripcion": "Superávit medido para acompañar el estímulo de fuerza sin acumular exceso innecesario."
    }
}


def generar_dias_dieta(objetivo_clave: str, sexo: str, tipo_ejercicio: str) -> dict:
    """Genera menús diarios completos (Lunes a Domingo) adaptados a sexo, tipo de ejercicio y objetivo."""
    es_mujer = sexo == "Mujer"
    foco_hierro_calcio = " (incluye fuente de hierro y calcio)" if es_mujer else ""
    extra_hc = " + 1 pieza de fruta o ración extra de arroz/patata post-entreno" if "HIIT" in tipo_ejercicio or "Hipertrofia" in tipo_ejercicio else ""

    if "Perder Peso" in objetivo_clave:
        bases_desayuno = [
            [
                f"Opción A: Tortilla de 3 claras + 1 huevo con espinacas{foco_hierro_calcio}, 1 rebanada de pan integral y café o té verde sin azúcar.",
                "Opción B: 200g de queso fresco batido 0%, 80g de fresas o arándanos, 25g de avena y canela.",
                "Opción C: 1 tostada de pan de centeno con 150g de requesón o cottage, rodajas de tomate y 1 kiwi."
            ],
            [
                "Opción A: Batido con 250ml de bebida vegetal sin azúcar, 30g de proteína whey, 1/2 plátano y hielo.",
                "Opción B: 2 huevos revueltos con champiñones, 1 rebanada de pan integral y 1 infusión.",
                "Opción C: 200g de yogur griego natural 0%, 1 manzana troceada, 15g de almendras y semillas de chía."
            ],
            [
                "Opción A: 2 tortitas de avena y claras de huevo, 1 cdta de crema de cacahuete 100% y fresas.",
                "Opción B: 1 tostada de pan integral con 1/4 de aguacate, 2 lonchas de pavo natural y 1 naranja.",
                "Opción C: Tortilla de 1 huevo + 3 claras con calabacín rallado, 1 rebanada de pan integral y té verde."
            ]
        ]
        bases_almuerzo = [
            [
                f"Opción A: 180g de pechuga de pollo a la plancha, ensalada de brotes verdes, tomate y pepino (1 cdta AOVE) y 100g de patata cocida{extra_hc}.",
                "Opción B: 180g de merluza o bacalao al horno, pimientos asados, calabacín y 100g de arroz integral cocido.",
                f"Opción C: 150g de garbanzos o lentejas cocidas{foco_hierro_calcio} salteadas con espinacas, ajo, comino y 100g de atún al natural."
            ],
            [
                "Opción A: 170g de pavo guisado con zanahoria y judías verdes, 100g de boniato cocido y ensalada de canónigos.",
                "Opción B: 180g de lomo de cerdo magro a la plancha, ensalada mixta variada y 100g de quinoa cocida.",
                "Opción C: 190g de sepia o calamares a la plancha con perejil, ensalada de tomate y 100g de patata."
            ],
            [
                "Opción A: 180g de contramuslo de pollo sin piel al horno, brócoli al vapor y 100g de arroz basmati.",
                "Opción B: 190g de lubina o dorada al horno con espárragos trigueros y 100g de patata cocida.",
                "Opción C: 150g de lentejas cocidas con verduras (zanahoria, apio, tomate) y 1 huevo duro."
            ]
        ]
        bases_cena = [
            [
                f"Opción A: 190g de merluza o lenguado al horno, espárragos trigueros y 1 yogur natural{foco_hierro_calcio}.",
                "Opción B: Revuelto de 2 huevos con setas, ajetes tiernos y ensalada verde con limón.",
                "Opción C: Crema de calabacín casera, 150g de pechuga de pollo o pavo a la plancha y ensalada."
            ],
            [
                "Opción A: 180g de salmón o trucha a la plancha, brócoli al vapor y ensalada de hojas tiernas.",
                "Opción B: Tortilla de calabacín y cebolla (1 huevo + 3 claras), tomate natural y 1 yogur.",
                "Opción C: 190g de bacalao o atún fresco a la plancha, pimientos verdes asados y ensalada."
            ],
            [
                "Opción A: 170g de pavo o pollo a las finas hierbas, crema ligera de verduras y 1 infusión.",
                "Opción B: 190g de calamares o gambas salteadas con ajo y espárragos, más ensalada de pepino.",
                "Opción C: Revuelto de 2 huevos con espinacas y 1 loncha de queso fresco."
            ]
        ]
    elif "Ganar Masa Muscular" in objetivo_clave:
        bases_desayuno = [
            [
                f"Opción A: Porridge de avena con leche o bebida vegetal, 1 plátano, proteína whey y nueces{foco_hierro_calcio}.",
                "Opción B: 3 huevos revueltos, 2 rebanadas grandes de pan integral con AOVE, queso fresco y 1 naranja.",
                "Opción C: Batido con avena molida, leche o bebida vegetal, 1 plátano, 1 cda de crema de cacahuete y proteína."
            ],
            [
                "Opción A: 2 tostadas grandes de pan de masa madre con 1/2 aguacate, 2 huevos poché y 1 vaso de leche o yogur griego.",
                "Opción B: 3 tortitas de avena, huevo y plátano con miel o fruta fresca y frutos secos.",
                "Opción C: Copos de avena con yogur griego, frutos rojos y almendras."
            ],
            [
                "Opción A: Bocadillo integral de 2 huevos duros o tortilla con jamón magro, tomate y 1 pieza de fruta.",
                "Opción B: Avena cocida con leche o bebida vegetal, 1 cucharada de crema de cacahuete, canela y 1 plátano.",
                "Opción C: 2 tostadas integrales con requesón, 2 huevos y 1 batido de fruta."
            ]
        ]
        bases_almuerzo = [
            [
                f"Opción A: Pechuga de pollo, arroz basmati cocido, verduras salteadas y 1/2 aguacate{extra_hc}.",
                "Opción B: Ternera magra o pavo, pasta integral cocida con salsa de tomate casera y queso rallado.",
                f"Opción C: Lentejas o garbanzos guisados{foco_hierro_calcio} con verduras, arroz cocido y pollo o huevo."
            ],
            [
                "Opción A: Contramuslo de pollo o pavo, arroz integral, guisantes y 1 cda de aceite de oliva.",
                "Opción B: Salmón o atún, patata o boniato asado y ensalada completa con aceite de oliva.",
                "Opción C: Carne magra de vacuno o pavo con pimientos y cebolla, pasta o cuscús."
            ],
            [
                "Opción A: Pollo asado, patata asada al romero, verduras al vapor y 1/2 aguacate.",
                "Opción B: Merluza, bacalao o emperador, arroz o quinoa y ensalada variada.",
                "Opción C: Alubias o garbanzos con verduras, arroz y pechuga de pollo."
            ]
        ]
        bases_cena = [
            [
                f"Opción A: Salmón al horno, boniato asado, ensalada variada y 1 vaso de kéfir o yogur{foco_hierro_calcio}.",
                "Opción B: Pavo o pollo a la plancha, patata cocida con perejil y ensalada de tomate.",
                "Opción C: Revuelto de huevos con champiñones y gambas, pan integral y 1 yogur."
            ],
            [
                "Opción A: Dorada o lubina al horno, boniato o patata y espárragos con aceite de oliva.",
                "Opción B: Tortilla con pavo o jamón magro, pan integral y 1 pieza de fruta.",
                "Opción C: Merluza o bacalao, arroz o patata cocida y yogur griego con nueces."
            ],
            [
                "Opción A: Ternera magra o pollo a la plancha, patata asada y verduras salteadas.",
                "Opción B: Crema de verduras casera, pescado blanco o azul al horno y pan integral.",
                "Opción C: Revuelto de huevos con espinacas y queso, ensalada mixta y 1 vaso de leche o yogur."
            ]
        ]
    else:  # Mantenimiento / Recomposición
        bases_desayuno = [
            [
                f"Opción A: 2 tostadas integrales con 1/3 de aguacate, tomate natural y 2 huevos poché + 1 pieza de fruta{foco_hierro_calcio}.",
                "Opción B: Avena con leche o bebida vegetal, proteína o yogur griego y frutos rojos.",
                "Opción C: Queso fresco batido o yogur griego, avena, 1 manzana y nueces."
            ],
            [
                "Opción A: Tortilla de 2 huevos con espinacas, pan integral y 1 kiwi o naranja.",
                "Opción B: 2 tostadas de pan integral con requesón o pavo natural, tomate y 1 pieza de fruta.",
                "Opción C: 2 tortitas de avena y huevo, 1 cdta de crema de cacahuete y 1 plátano pequeño."
            ],
            [
                "Opción A: 2 tostadas integrales con aguacate y 2 huevos revueltos + café o infusión.",
                "Opción B: Copos de avena con yogur natural, 1 pera o manzana y almendras.",
                "Opción C: 1 tostada de pan de centeno con requesón o cottage, 1 huevo duro y 1 pieza de fruta."
            ]
        ]
        bases_almuerzo = [
            [
                f"Opción A: Pechuga de pollo, quinoa o arroz integral y verduras a la plancha{extra_hc}.",
                "Opción B: Salmón o atún, patata cocida y ensalada verde con aceite de oliva.",
                f"Opción C: Garbanzos o lentejas{foco_hierro_calcio} con verduras, arroz integral y pollo o huevo."
            ],
            [
                "Opción A: Ternera magra o lomo de cerdo, pasta integral y verduras salteadas.",
                "Opción B: Pollo al curry ligero con verduras y arroz basmati.",
                "Opción C: Calamares o pollo a la plancha, arroz o patata y ensalada mediterránea."
            ],
            [
                "Opción A: Pollo asado o pescado al horno, patata o arroz y verduras al vapor.",
                "Opción B: Pavo a la plancha, cuscús o arroz integral y ensalada variada.",
                "Opción C: Legumbres guisadas con verduras, patata o arroz y pescado o huevo."
            ]
        ]
        bases_cena = [
            [
                f"Opción A: Revuelto de huevos con gambas y champiñones, ensalada de canónigos y 1 yogur{foco_hierro_calcio}.",
                "Opción B: Pavo a la plancha, brócoli y calabacín al vapor y 1 yogur natural.",
                "Opción C: Merluza al horno, espárragos trigueros y ensalada mixta."
            ],
            [
                "Opción A: Tortilla de espinacas y queso fresco y ensalada de tomate y pepino.",
                "Opción B: Dorada o lubina a la plancha, boniato asado y ensalada verde.",
                "Opción C: Revuelto de huevos con espárragos y jamón magro y 1 yogur natural."
            ],
            [
                "Opción A: Crema de verduras casera, merluza o tortilla y 1 yogur o fruta.",
                "Opción B: Pollo o pavo a la plancha, calabacín y pimientos salteados y 1 yogur.",
                "Opción C: Salmón o bacalao al horno, judías verdes o brócoli y ensalada."
            ]
        ]

    resultado = {}
    for idx, dia in enumerate(DIAS_SEMANA):
        resultado[dia] = {
            "desayuno": bases_desayuno[idx % len(bases_desayuno)],
            "almuerzo": bases_almuerzo[idx % len(bases_almuerzo)],
            "cena": bases_cena[idx % len(bases_cena)],
        }
    return resultado


# ==========================================
# PORTADA Y NAVEGACIÓN INTEGRADA ARRIBA
# ==========================================
st.markdown("""
    <div class="hero-box">
        <div class="hero-badge">CALISTENIA 360 • ENTRENAMIENTO & NUTRICIÓN</div>
        <div class="hero-title">CALISTENIA 360</div>
        <div class="hero-subtitle">
            Entrenamientos estructurados de 60 minutos, 30 ejercicios progresivos de peso corporal
            y nutrición personalizada por sexo, profesión y tipo de ejercicio.
        </div>
    </div>
""", unsafe_allow_html=True)

# Barra de navegación integrada arriba en la página de inicio
nav_cols = st.columns(4)
for idx, sec in enumerate(SECCIONES):
    with nav_cols[idx]:
        etiqueta = f"• {sec}" if st.session_state.seccion_activa == sec else sec
        if st.button(etiqueta, key=f"nav_{idx}", use_container_width=True):
            st.session_state.seccion_activa = sec
            st.rerun()

# Cuadro superior integrado arriba en la página de inicio
st.markdown("""
    <div class="top-dialog-box">
        <div class="top-dialog-title">💡 Estructura recomendada de sesión (60 min)</div>
        <p class="top-dialog-text">
            <b>00:00 - 10:00:</b> Calentamiento articular &nbsp;|&nbsp;
            <b>10:00 - 50:00:</b> Bloque principal de fuerza &nbsp;|&nbsp;
            <b>50:00 - 60:00:</b> Core y estiramientos.
        </p>
    </div>
""", unsafe_allow_html=True)

menu = st.session_state.seccion_activa

# ==========================================
# SECCIÓN 1: PORTADA
# ==========================================
if menu == "🏠 Portada":
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Ejercicios Totales", "30 Movimientos", "Todos los niveles")
    col2.metric("Duración por Sesión", "~60 Minutos", "Alta eficiencia")
    col3.metric("Nutrición Personal", "Por Perfil", "Sexo, oficio y entreno")
    col4.metric("Equipamiento", "Mínimo", "Barra, paralelas y suelo")

    if not es_app_android:
        st.markdown("### 📲 Instalar en Android (APK)")
        if os.path.exists(APK_LOCAL_PATH):
            with open(APK_LOCAL_PATH, "rb") as apk_file:
                st.download_button(
                    label="⬇️ Descargar APK de CALISTENIA 360 (calistenia360.apk)",
                    data=apk_file,
                    file_name="calistenia360.apk",
                    mime="application/vnd.android.package-archive",
                    use_container_width=True,
                )
        else:
            st.error(f"No se encontró el archivo '{APK_LOCAL_PATH}' en el repositorio.")
        st.caption(f"Verificación SHA-256 del paquete: {SHA256_APK}")

    st.markdown("### 🚀 ¿Cómo empezar hoy?")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""
        <div class="card">
            <h4>1. Elige tu Día de Entrenamiento</h4>
            <p>Entra en <b>Rutina Diaria (1 Hora)</b>. Cada sesión está cronometrada para durar unos 60 minutos incluyendo calentamiento, bloques de fuerza, abdomen y temporizador de descansos.</p>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="card">
            <h4>2. Configura tu Plan Nutricional Personal</h4>
            <p>Entra en <b>Plan de Nutrición</b>, indica tu sexo, edad, peso, altura, profesión y tipo de ejercicio para calcular tus calorías según un criterio clínico adaptado a ti.</p>
        </div>
        """, unsafe_allow_html=True)

# ==========================================
# SECCIÓN 2: RUTINA DIARIA (1 HORA)
# ==========================================
elif menu == "📅 Rutina Diaria (1 Hora)":
    st.title("📅 Entrenamiento Diario (~60 Minutos)")

    # Temporizador de descanso integrado en la rutina
    st.markdown(f"""
        <div class="timer-box">
            <div style="color:#9ca3af; font-size:0.9rem;">Temporizador de Descanso</div>
            <div class="timer-num">{st.session_state.timer_restante} seg</div>
            <div style="color:#9ca3af; font-size:0.85rem;">
                {"Corriendo..." if st.session_state.timer_corriendo else "En pausa / Listo"}
            </div>
        </div>
    """, unsafe_allow_html=True)

    t_b1, t_b2, t_b3, t_b4, t_start, t_pause, t_reset = st.columns(7)
    if t_b1.button("45 seg", use_container_width=True):
        fijar_descanso(45)
        st.rerun()
    if t_b2.button("60 seg", use_container_width=True):
        fijar_descanso(60)
        st.rerun()
    if t_b3.button("90 seg", use_container_width=True):
        fijar_descanso(90)
        st.rerun()
    if t_b4.button("120 seg", use_container_width=True):
        fijar_descanso(120)
        st.rerun()
    if t_start.button("▶ Iniciar", use_container_width=True):
        st.session_state.timer_corriendo = True
        st.session_state.timer_ultimo_tick = time.time()
        st.rerun()
    if t_pause.button("⏸ Pausa", use_container_width=True):
        st.session_state.timer_corriendo = False
        st.rerun()
    if t_reset.button("↺ Reiniciar", use_container_width=True):
        st.session_state.timer_corriendo = False
        st.session_state.timer_restante = 60
        st.rerun()

    st.divider()
    dia_seleccionado = st.selectbox("Selecciona el día de la semana:", list(PLAN_SEMANAL.keys()))

    st.markdown("#### ⏱️ Cronograma de la sesión de hoy")
    t1, t2, t3 = st.columns(3)
    t1.success("**00:00 - 10:00 | Calentamiento**\n\nMovilidad de muñecas, hombros, cadera y 2 series ligeras de activación.")
    t2.warning("**10:00 - 50:00 | Bloque Principal**\n\nEjecuta los ejercicios asignados respetando los tiempos de descanso.")
    t3.info("**50:00 - 60:00 | Vuelta a la calma**\n\nEstiramientos estáticos y respiración profunda.")

    st.divider()
    st.subheader(f"Ejercicios asignados para: {dia_seleccionado}")

    ids_dia = PLAN_SEMANAL[dia_seleccionado]
    ejercicios_hoy = [e for e in EJERCICIOS_30 if e["id"] in ids_dia]

    for ej in ejercicios_hoy:
        col_check, col_info, col_btn = st.columns([0.08, 0.74, 0.18])
        with col_check:
            st.checkbox("", key=f"chk_{dia_seleccionado}_{ej['id']}")
        with col_info:
            st.markdown(f"""
            <div class="card">
                <span class="badge">{ej['grupo']} • {ej['nivel']}</span>
                <h4 style="margin-top:8px; margin-bottom:4px;">#{ej['id']} {ej['nombre']}</h4>
                <p style="margin:0; color:#9ca3af;">
                    <b>Series y Reps:</b> {ej['series']} &nbsp;|&nbsp; <b>Descanso:</b> {ej['descanso']}
                </p>
            </div>
            """, unsafe_allow_html=True)
        with col_btn:
            segundos_ej = int("".join(ch for ch in ej["descanso"] if ch.isdigit()))
            st.write("")
            st.write("")
            if st.button(f"⏱️ {segundos_ej} seg", key=f"btn_{dia_seleccionado}_{ej['id']}", use_container_width=True):
                fijar_descanso(segundos_ej)
                st.rerun()

# ==========================================
# SECCIÓN 3: BIBLIOTECA DE 30 EJERCICIOS
# ==========================================
elif menu == "📚 Biblioteca (30 Ejercicios)":
    st.title("📚 Catálogo Completo: 30 Ejercicios de Calistenia")

    col_f1, col_f2 = st.columns(2)
    with col_f1:
        filtro_grupo = st.multiselect(
            "Filtrar por Grupo Muscular:",
            ["Empuje", "Tirón", "Piernas", "Core"],
            default=["Empuje", "Tirón", "Piernas", "Core"]
        )
    with col_f2:
        filtro_nivel = st.multiselect(
            "Filtrar por Nivel:",
            ["Principiante", "Intermedio", "Avanzado"],
            default=["Principiante", "Intermedio", "Avanzado"]
        )

    filtrados = [e for e in EJERCICIOS_30 if e["grupo"] in filtro_grupo and e["nivel"] in filtro_nivel]
    st.write(f"Mostrando **{len(filtrados)}** de **{len(EJERCICIOS_30)}** ejercicios.")

    for ej in filtrados:
        st.markdown(f"""
        <div class="card">
            <span class="badge">{ej['grupo']} • {ej['nivel']}</span>
            <h4 style="margin-top:8px; margin-bottom:4px;">#{ej['id']} {ej['nombre']}</h4>
            <p style="margin:0; color:#9ca3af;">
                <b>Series y Reps:</b> {ej['series']} &nbsp;|&nbsp; <b>Descanso:</b> {ej['descanso']}
            </p>
        </div>
        """, unsafe_allow_html=True)

# ==========================================
# SECCIÓN 4: PLAN DE NUTRICIÓN
# ==========================================
elif menu == "🥗 Plan de Nutrición":
    st.title("🥗 Plan de Nutrición Personalizado")

    col_p1, col_p2, col_p3 = st.columns(3)
    with col_p1:
        sexo = st.selectbox("Sexo:", ["Hombre", "Mujer"])
        edad = st.number_input("Edad (años):", min_value=14, max_value=95, value=30, step=1)
    with col_p2:
        peso = st.number_input("Peso (kg):", min_value=35.0, max_value=220.0, value=75.0, step=0.5)
        altura = st.number_input("Altura (cm):", min_value=130.0, max_value=230.0, value=175.0, step=0.5)
    with col_p3:
        profesion = st.selectbox("Profesión / Actividad diaria:", list(PROFESIONES.keys()))
        tipo_ejercicio = st.selectbox("Tipo de sesión hoy:", list(TIPOS_EJERCICIO.keys()))

    objetivo = st.selectbox("Objetivo nutricional:", list(OBJETIVOS_NUTRI.keys()))

    # Cálculo TMB (Mifflin-St Jeor) + gasto laboral + gasto de sesión + ajuste de objetivo
    tmb = (10 * peso) + (6.25 * altura) - (5 * edad) + (5 if sexo == "Hombre" else -161)
    factor_lab = PROFESIONES[profesion]["factor_laboral"]
    kcal_sesion = TIPOS_EJERCICIO[tipo_ejercicio]["kcal_sesion"]
    delta_obj = OBJETIVOS_NUTRI[objetivo]["delta_kcal"]

    gasto_mantenimiento = (tmb * factor_lab) + kcal_sesion
    kcal_objetivo = max(1200, int(round(gasto_mantenimiento + delta_obj)))

    prot_base = OBJETIVOS_NUTRI[objetivo]["proteina_g_kg_hombre"] if sexo == "Hombre" else OBJETIVOS_NUTRI[objetivo]["proteina_g_kg_mujer"]
    proteina_g = int(round(peso * (prot_base + TIPOS_EJERCICIO[tipo_ejercicio]["plus_proteina_g_kg"])))
    grasa_pct = OBJETIVOS_NUTRI[objetivo]["grasa_pct_hombre"] if sexo == "Hombre" else OBJETIVOS_NUTRI[objetivo]["grasa_pct_mujer"]
    grasas_g = int(round((kcal_objetivo * grasa_pct) / 9))
    carbos_g = max(40, int(round((kcal_objetivo - (proteina_g * 4) - (grasas_g * 9)) / 4)))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Calorías Diarias", f"{kcal_objetivo} kcal", f"{delta_obj:+d} kcal vs gasto")
    m2.metric("Proteína", f"{proteina_g} g", "Fuerza y recuperación")
    m3.metric("Carbohidratos", f"{carbos_g} g", "Energía de entreno")
    m4.metric("Grasas Saludables", f"{grasas_g} g", "Hormonal y saciedad")

    st.info(f"{OBJETIVOS_NUTRI[objetivo]['descripcion']} — {PROFESIONES[profesion]['enfoque']}")

    st.divider()
    dias_dieta = generar_dias_dieta(objetivo, sexo, tipo_ejercicio)
    dia_dieta = st.selectbox("Elige el día para ver tus comidas:", DIAS_SEMANA, key="dia_dieta_sel")

    c_des, c_alm, c_cen = st.columns(3)
    with c_des:
        st.markdown('<div class="card-nutri"><h4>🌅 Desayuno</h4>', unsafe_allow_html=True)
        for op in dias_dieta[dia_dieta]["desayuno"]:
            st.markdown(f'<div class="meal-option"><span class="meal-tag">SUGERENCIA</span><br>{op}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c_alm:
        st.markdown('<div class="card-nutri"><h4>☀️ Almuerzo</h4>', unsafe_allow_html=True)
        for op in dias_dieta[dia_dieta]["almuerzo"]:
            st.markdown(f'<div class="meal-option"><span class="meal-tag">SUGERENCIA</span><br>{op}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c_cen:
        st.markdown('<div class="card-nutri"><h4>🌙 Cena</h4>', unsafe_allow_html=True)
        for op in dias_dieta[dia_dieta]["cena"]:
            st.markdown(f'<div class="meal-option"><span class="meal-tag">SUGERENCIA</span><br>{op}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)