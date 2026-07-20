# Cuestionario de Perfil Laboral — Sistema de Recolección de Datos

Aplicación web full-stack para recolectar respuestas de un cuestionario Likert de 16 preguntas, optimizada para despliegue en **Railway** con PostgreSQL.

---

## 🛠️ Stack Tecnológico

| Capa | Tecnología |
|---|---|
| Frontend | HTML5 + CSS3 + Vanilla JS |
| Backend | Python 3.11 + FastAPI |
| Base de datos | PostgreSQL |
| Servidor | Uvicorn (ASGI) |
| Plataforma | Railway |

---

## 📁 Estructura del Proyecto

```
.
├── main.py           # FastAPI: endpoints + archivos estáticos
├── database.py       # Pool de conexiones PostgreSQL
├── models.py         # Pydantic schemas (validación)
├── requirements.txt  # Dependencias Python
├── Procfile          # Comando de inicio para Railway
├── runtime.txt       # Versión de Python
├── frontend/
│   ├── index.html    # SPA principal
│   ├── style.css     # Diseño completo
│   └── app.js        # Lógica del cuestionario
└── .env.example      # Plantilla de variables de entorno
```

---

## 🚀 Despliegue en Railway (Paso a Paso)

### 1. Preparar el repositorio

```bash
git init
git add .
git commit -m "feat: cuestionario perfil laboral v1.0"
# Sube a GitHub (o GitLab)
```

### 2. Crear el servicio en Railway

1. Ir a [railway.app](https://railway.app) → **New Project**
2. Seleccionar **Deploy from GitHub repo** → elegir tu repositorio
3. Railway detectará automáticamente Python por el `requirements.txt`

### 3. Agregar PostgreSQL

1. En tu proyecto Railway → **+ New** → **Database** → **Add PostgreSQL**
2. En el plugin de PostgreSQL → pestaña **Variables** → copiar el valor de `DATABASE_URL`

### 4. Configurar variables de entorno

En tu **servicio web** (no en el plugin de DB):

| Variable | Valor |
|---|---|
| `DATABASE_URL` | Pegar el valor copiado del plugin PostgreSQL |
| `CORS_ORIGINS` | `https://TU-APP.up.railway.app` |

> **Nota:** Railway inyecta `PORT` automáticamente. No necesitas definirla.

### 5. Verificar el deploy

- Abrir la URL pública de tu app → debe cargar el cuestionario
- Probar el health check: `https://TU-APP.up.railway.app/api/health`
- Ver la documentación interactiva: `https://TU-APP.up.railway.app/api/docs`

---

## 💻 Desarrollo Local

### Prerrequisitos

- Python 3.11+
- PostgreSQL local (o una instancia remota)

### Pasos

```bash
# 1. Clonar e instalar dependencias
pip install -r requirements.txt

# 2. Configurar variables de entorno
cp .env.example .env
# Editar .env con tu DATABASE_URL local

# 3. Iniciar el servidor (la tabla se crea automáticamente)
uvicorn main:app --reload

# 4. Abrir en el navegador
# http://localhost:8000
```

---

## 🗄️ Esquema de Base de Datos

La tabla se crea automáticamente al iniciar la aplicación:

```sql
CREATE TABLE IF NOT EXISTS responses (
    id         SERIAL PRIMARY KEY,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    q1  INTEGER NOT NULL CHECK (q1  BETWEEN 1 AND 5),
    q2  INTEGER NOT NULL CHECK (q2  BETWEEN 1 AND 5),
    -- ... q3 a q15 igual ...
    q16 INTEGER NOT NULL CHECK (q16 BETWEEN 1 AND 5)
);
```

---

## 📡 Endpoints del API

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/` | Sirve el frontend |
| `GET` | `/api/health` | Health check |
| `POST` | `/api/responses` | Guardar respuesta |
| `GET` | `/api/responses` | Obtener todos los datos |
| `GET` | `/api/docs` | Swagger UI |

### Ejemplo de payload (POST /api/responses)

```json
{
  "q1": 5, "q2": 4, "q3": 5, "q4": 3,
  "q5": 2, "q6": 3, "q7": 1, "q8": 2,
  "q9": 4, "q10": 3, "q11": 4, "q12": 5,
  "q13": 2, "q14": 3, "q15": 2, "q16": 1
}
```

---

## 📊 Exportar Datos para ML

Para descargar los datos recolectados como CSV desde Python:

```python
import pandas as pd
import requests

url = "https://TU-APP.up.railway.app/api/responses"
df = pd.DataFrame(requests.get(url).json())
df.to_csv("survey_data.csv", index=False)
print(f"Registros recolectados: {len(df)}")
```
