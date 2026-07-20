/**
 * app.js — Lógica del cuestionario de perfil laboral
 * Maneja: renderizado dinámico, estado de respuestas,
 * validación, envío al API y pantallas de UI.
 */

'use strict';

// ── Datos del cuestionario ─────────────────────────────────────────

const QUESTIONS = [
  'Disfruto analizar datos numéricos o estadísticos para encontrar patrones y tendencias.',
  'Me siento cómodo o cómoda programando, configurando sistemas o resolviendo problemas técnicos.',
  'Prefiero trabajar con información estructurada y procesos lógicos paso a paso.',
  'Me atraen las ciencias exactas (matemáticas, física, ingeniería) más que otras disciplinas.',
  'Prefiero ambientes de trabajo activos donde la rutina cambia constantemente.',
  'Me siento bien tomando decisiones rápidas bajo presión o en situaciones de alta exigencia.',
  'Disfruto actividades que implican movimiento, destreza física o trabajo directo en campo.',
  'Prefiero un trabajo donde los resultados de mis acciones se vean de forma inmediata y concreta.',
  'Me resulta natural escuchar a los demás y comprender sus emociones o motivaciones.',
  'Disfruto enseñar, guiar o capacitar a otras personas en temas que domino.',
  'Me siento cómodo o cómoda gestionando equipos de trabajo y mediando conflictos.',
  'Las relaciones humanas y el bienestar colectivo son factores centrales en mi vida profesional.',
  'Disfruto crear contenido visual, narrativo o multimedia que comunique ideas de forma impactante.',
  'Me siento motivado o motivada cuando puedo innovar, proponer ideas originales o rediseñar procesos.',
  'Me atrae el mundo del diseño, la publicidad, el marketing digital o la producción creativa.',
  'Prefiero entornos laborales que valoren la expresión personal y la experimentación sobre la rigidez.',
];

const SECTIONS = [
  {
    icon:     '⚙️',
    title:    'Perfil Analítico & Técnico',
    subtitle: 'Preguntas 1 – 4',
    indices:  [0, 1, 2, 3],
  },
  {
    icon:     '⚡',
    title:    'Perfil Operativo & Dinámico',
    subtitle: 'Preguntas 5 – 8',
    indices:  [4, 5, 6, 7],
  },
  {
    icon:     '🤝',
    title:    'Perfil Social & Humanista',
    subtitle: 'Preguntas 9 – 12',
    indices:  [8, 9, 10, 11],
  },
  {
    icon:     '✨',
    title:    'Perfil Creativo & Innovador',
    subtitle: 'Preguntas 13 – 16',
    indices:  [12, 13, 14, 15],
  },
];

// ── Estado ─────────────────────────────────────────────────────────

/** @type {Record<number, number>} índice de pregunta → valor 1-5 */
const answers = {};

// ── Refs DOM ───────────────────────────────────────────────────────

const progressFill  = document.getElementById('progress-fill');
const progressCount = document.getElementById('progress-count');
const progressPct   = document.getElementById('progress-pct');
const questionsWrap = document.getElementById('questions-container');
const submitBtn     = document.getElementById('submit-btn');
const surveySection = document.getElementById('survey-section');
const successScreen = document.getElementById('success-screen');
const successIdEl   = document.getElementById('success-id');
const toast         = document.getElementById('toast');
const toastIcon     = document.getElementById('toast-icon');
const toastMsg      = document.getElementById('toast-message');

let _toastTimer = null;

// ── Renderizado ────────────────────────────────────────────────────

function render() {
  questionsWrap.innerHTML = '';

  SECTIONS.forEach(section => {
    // Encabezado de sección
    const hdr = document.createElement('div');
    hdr.className = 'section-header';
    hdr.innerHTML = `
      <div class="section-icon-wrap" aria-hidden="true">${section.icon}</div>
      <div class="section-info">
        <div class="section-title">${section.title}</div>
        <div class="section-subtitle">${section.subtitle}</div>
      </div>
      <div class="section-divider" aria-hidden="true"></div>
    `;
    questionsWrap.appendChild(hdr);

    // Tarjetas de preguntas
    section.indices.forEach(qi => {
      questionsWrap.appendChild(buildCard(qi));
    });
  });
}

/**
 * Construye la tarjeta de una pregunta con su escala Likert.
 * @param {number} index Índice 0-based de la pregunta
 * @returns {HTMLElement}
 */
function buildCard(index) {
  const card = document.createElement('article');
  card.className = 'question-card';
  card.id = `question-${index}`;
  card.setAttribute('aria-label', `Pregunta ${index + 1}`);

  card.innerHTML = `
    <div class="question-header">
      <span class="question-number">Pregunta ${index + 1} / ${QUESTIONS.length}</span>
      <span class="question-check" aria-hidden="true">✓</span>
    </div>
    <p class="question-text">${QUESTIONS[index]}</p>
    <div class="likert-wrapper">
      <div class="likert-labels" aria-hidden="true">
        <span class="likert-label">Totalmente en desacuerdo</span>
        <span class="likert-label-mid">Neutral</span>
        <span class="likert-label">Totalmente de acuerdo</span>
      </div>
      <div
        class="likert-scale"
        role="radiogroup"
        aria-label="Escala del 1 al 5"
      >
        ${[1, 2, 3, 4, 5].map(v => `
          <button
            class="likert-btn"
            type="button"
            data-q="${index}"
            data-value="${v}"
            aria-label="${v} — ${likertLabel(v)}"
            aria-pressed="false"
          >${v}</button>
        `).join('')}
      </div>
    </div>
  `;

  // Delegación de eventos sobre la tarjeta
  card.querySelectorAll('.likert-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      pickAnswer(
        parseInt(btn.dataset.q, 10),
        parseInt(btn.dataset.value, 10),
      );
    });
  });

  return card;
}

/** Etiqueta accesible por valor */
function likertLabel(v) {
  return ['', 'Totalmente en desacuerdo', 'En desacuerdo', 'Neutral', 'De acuerdo', 'Totalmente de acuerdo'][v];
}

// ── Manejo de respuestas ───────────────────────────────────────────

/**
 * Registra la selección del usuario y actualiza la UI.
 * @param {number} qi Índice 0-based de la pregunta
 * @param {number} value Valor Likert (1-5)
 */
function pickAnswer(qi, value) {
  answers[qi] = value;

  const card = document.getElementById(`question-${qi}`);

  // Actualizar estado visual de botones
  card.querySelectorAll('.likert-btn').forEach(btn => {
    const isSelected = parseInt(btn.dataset.value, 10) === value;
    btn.classList.toggle('selected', isSelected);
    btn.setAttribute('aria-pressed', isSelected ? 'true' : 'false');
  });

  // Marcar tarjeta como respondida
  card.classList.add('answered');
  card.classList.remove('unanswered-error');

  updateProgress();
}

// ── Progreso ───────────────────────────────────────────────────────

function updateProgress() {
  const answered = Object.keys(answers).length;
  const pct = Math.round((answered / QUESTIONS.length) * 100);

  progressFill.style.width = `${pct}%`;
  progressCount.textContent = `${answered} de ${QUESTIONS.length} respondidas`;
  progressPct.textContent   = `${pct}%`;
}

// ── Validación y envío ────────────────────────────────────────────

function handleSubmit() {
  const missing = [];
  for (let i = 0; i < QUESTIONS.length; i++) {
    if (answers[i] === undefined) missing.push(i);
  }

  if (missing.length > 0) {
    // Animar tarjetas sin responder
    missing.forEach(qi => {
      const card = document.getElementById(`question-${qi}`);
      // Re-trigger animación forzando reflow
      card.classList.remove('unanswered-error');
      void card.offsetWidth;
      card.classList.add('unanswered-error');
    });

    const nums = missing.map(i => i + 1).join(', ');
    const label = missing.length === 1 ? 'la pregunta' : 'las preguntas';
    showToast(`Por favor responde ${label}: ${nums}`, 'error');

    // Scroll hasta la primera pregunta sin responder
    document.getElementById(`question-${missing[0]}`).scrollIntoView({
      behavior: 'smooth',
      block: 'center',
    });
    return;
  }

  postAnswers();
}

async function postAnswers() {
  // UI: estado de carga
  submitBtn.disabled = true;
  submitBtn.innerHTML = `<span class="spinner" aria-hidden="true"></span> Enviando…`;

  // Construir payload { q1: val, q2: val, … }
  const payload = {};
  for (let i = 0; i < QUESTIONS.length; i++) {
    payload[`q${i + 1}`] = answers[i];
  }

  try {
    const res = await fetch('/api/responses', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify(payload),
    });

    if (res.ok) {
      const data = await res.json().catch(() => ({}));
      showSuccess(data.id ?? null);
    } else {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Error HTTP ${res.status}`);
    }
  } catch (err) {
    showToast(err.message || 'Error de red. Por favor intenta de nuevo.', 'error');
    // Restaurar botón
    submitBtn.disabled = false;
    submitBtn.innerHTML = `<span aria-hidden="true">📤</span> Enviar respuestas`;
  }
}

// ── UI helpers ────────────────────────────────────────────────────

/**
 * Muestra un toast temporalmente.
 * @param {string} message
 * @param {'error'|'info'} type
 */
function showToast(message, type = 'error') {
  clearTimeout(_toastTimer);
  toast.className = `toast ${type}`;
  toastIcon.textContent  = type === 'error' ? '⚠️' : 'ℹ️';
  toastMsg.textContent   = message;
  // Forzar reflow antes de añadir clase para re-disparar transición
  void toast.offsetWidth;
  toast.classList.add('visible');
  _toastTimer = setTimeout(() => toast.classList.remove('visible'), 5500);
}

// ── Evaluación Psicométrica ───────────────────────────────────────

function calculateProfile() {
  // Pesos definidos
  const a = (answers[0]*0.90) + (answers[1]*0.88) + (answers[2]*0.78) + (answers[3]*0.82); // Analítico max 16.9
  const f = (answers[4]*0.80) + (answers[5]*0.88) + (answers[6]*0.92) + (answers[7]*0.78); // Físico max 16.9
  const s = (answers[8]*0.92) + (answers[9]*0.88) + (answers[10]*0.82) + (answers[11]*0.78); // Social max 17.0
  const c = (answers[12]*0.92) + (answers[13]*0.88) + (answers[14]*0.85) + (answers[15]*0.75); // Creativo max 17.0

  const pA = (a / 16.9) * 100;
  const pF = (f / 16.9) * 100;
  const pS = (s / 17.0) * 100;
  const pC = (c / 17.0) * 100;

  const results = [
    { name: 'Analítico', val: pA, key: 'A' },
    { name: 'Operativo', val: pF, key: 'F' },
    { name: 'Social', val: pS, key: 'S' },
    { name: 'Creativo', val: pC, key: 'C' }
  ].sort((x, y) => y.val - x.val);

  const top1 = results[0];
  const top2 = results[1];
  
  let profileName = "";
  let description = "";
  let plus = "";

  const diff = top1.val - top2.val;
  
  if (diff <= 12) {
    profileName = `Híbrido: ${top1.name} & ${top2.name}`;
    description = `Tu perfil muestra un fuerte equilibrio entre habilidades de tipo ${top1.name.toLowerCase()} y ${top2.name.toLowerCase()}. Esta versatilidad te permite adaptarte a roles multidisciplinarios con gran agilidad.`;
    plus = `Los perfiles híbridos son altamente valorados en roles de liderazgo transversal y gestión de proyectos complejos, ya que actúan como puente entre diferentes áreas de una organización.`;
  } else {
    profileName = `Dominante: ${top1.name}`;
    if (top1.key === 'A') {
      description = "Destacas en el análisis de datos, la estructuración de procesos lógicos y la resolución de problemas técnicos complejos.";
      plus = "Tu capacidad para encontrar patrones te hace ideal para roles en ingeniería, ciencia de datos, arquitectura de software o finanzas estratégicas.";
    } else if (top1.key === 'F') {
      description = "Tienes una fuerte inclinación hacia la acción, la agilidad y el trabajo en entornos dinámicos que requieren respuestas inmediatas.";
      plus = "Los perfiles operativos son el motor de las organizaciones. Excelente para logística, gestión de crisis, operaciones ágiles y trabajo de campo.";
    } else if (top1.key === 'S') {
      description = "Tu fortaleza radica en la empatía, la mediación de conflictos y el desarrollo de otras personas. Eres un facilitador natural.";
      plus = "Las habilidades blandas avanzadas son el recurso más escaso hoy en día. Tienes gran talento para recursos humanos, coaching, liderazgo de equipos y ventas consultivas.";
    } else if (top1.key === 'C') {
      description = "Tu perfil sugiere una fuerte inclinación hacia la innovación, el diseño visual y la creación de soluciones completamente originales.";
      plus = "Aportas el valor diferencial que las empresas necesitan para destacar en el mercado. Ideal para marketing, diseño de producto, UX/UI y dirección creativa.";
    }
  }

  return {
    chartData: [pA, pF, pS, pC],
    profileName,
    description,
    plus
  };
}

function renderChart(dataArr) {
  const ctx = document.getElementById('radarChart').getContext('2d');
  new Chart(ctx, {
    type: 'radar',
    data: {
      labels: ['Analítico', 'Operativo', 'Social', 'Creativo'],
      datasets: [{
        label: 'Afinidad %',
        data: dataArr,
        backgroundColor: 'rgba(16, 185, 129, 0.2)',
        borderColor: 'rgba(16, 185, 129, 1)',
        pointBackgroundColor: 'rgba(16, 185, 129, 1)',
        pointBorderColor: '#fff',
        pointHoverBackgroundColor: '#fff',
        pointHoverBorderColor: 'rgba(16, 185, 129, 1)',
        borderWidth: 2,
      }]
    },
    options: {
      scales: {
        r: {
          angleLines: { color: 'rgba(0,0,0,0.1)' },
          grid: { color: 'rgba(0,0,0,0.1)' },
          pointLabels: {
            font: { family: 'Inter', size: 12, weight: '600' },
            color: '#52525b'
          },
          ticks: { display: false, min: 0, max: 100 }
        }
      },
      plugins: {
        legend: { display: false }
      },
      maintainAspectRatio: false
    }
  });
}

/**
 * Oculta el survey y muestra la pantalla de éxito con los resultados.
 * @param {number|null} responseId
 */
function showSuccess(responseId) {
  surveySection.style.display = 'none';
  
  // Calcular e inyectar resultados
  const result = calculateProfile();
  
  document.getElementById('profile-title').textContent = result.profileName;
  document.getElementById('profile-description').textContent = result.description;
  document.getElementById('profile-plus-text').textContent = result.plus;
  
  renderChart(result.chartData);

  successScreen.classList.add('visible');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ── Init ──────────────────────────────────────────────────────────

render();
updateProgress();
submitBtn.addEventListener('click', handleSubmit);

const restartBtn = document.getElementById('restart-btn');
if (restartBtn) {
  restartBtn.addEventListener('click', () => {
    window.location.reload();
  });
}

