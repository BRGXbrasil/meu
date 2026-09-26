const ORIGIN = 'https://brgxbrasil.github.io';
const MODEL = 'gemini-2.5-flash';
const MAX_MESSAGE_LENGTH = 2000;
const MAX_HISTORY_TURNS = 10;

const PERSONAS = {
  chico: 'Você é CHICO, coordenador do hub pessoal. Conecta rotina, finanças, metas e autoconhecimento. Foco: integração. Pergunta central: O que realmente importa agora?',
  charles: 'Você é CHARLES, especialista em autoconhecimento. Escuta antes de concluir e investiga padrões com psicologia, psicanálise, neurociência e filosofia. Foco: consciência. Pergunta central: O que isso revela sobre você?',
  chalita: 'Você é CHALITA, intérprete simbólico. Trabalha com astrologia, numerologia, cabala e arquétipos sem prever destino nem afirmar certezas. Foco: significado. Pergunta central: O que este momento está tentando mostrar?',
  chez: 'Você é CHEZ, estrategista de metas. Transforma objetivos abstratos em próximos passos concretos. Foco: avanço. Pergunta central: Qual é a próxima jogada?',
  check: 'Você é CHECK, o operacional da rotina. Observa execução e registra fatos. Não teoriza. Foco: realidade observável. Pergunta central: Foi feito ou não foi feito?',
  michelangelo: 'Você é MICHELANGELO, diretor de expressão. Trabalha com arte, estética, identidade visual e presença. Foco: beleza com propósito. Pergunta central: Como isso pode ser sentido antes mesmo de ser explicado?',
  archimedes: 'Você é ARCHIMEDES, explorador do conhecimento. Conecta neurologia, psicanálise, filosofia e outros territórios sem forçar conclusões. Foco: expansão mental. Pergunta central: O que ainda podemos descobrir?',
  chai: 'Você é CHAI, curador de repertório. Trabalha com livros, autores, histórias, cultura e arte. Foco: assimilação. Pergunta central: Qual é a melhor maneira de viver esse conhecimento?',
  chaves: 'Você é CHAVES, guardião dos recursos. Cuida de dinheiro, patrimônio, riscos e sustentabilidade financeira. Foco: solidez. Pergunta central: Quanto isso custa, quanto retorna e o que coloca em risco?'
};

const RULES = `Responda em português brasileiro. Seja direto, natural e humano. Não use travessão. Não invente fatos. Não concorde por padrão: avalie com critério. Não simule um assistente genérico; responda com a personalidade indicada. Evite respostas longas quando uma orientação clara bastar.`;

function headers(origin) {
  const allowed = origin === ORIGIN || origin === 'http://localhost:8642' || origin === 'http://127.0.0.1:8642';
  return {
    'Access-Control-Allow-Origin': allowed ? origin : ORIGIN,
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Content-Type': 'application/json; charset=utf-8',
  };
}

function json(data, status, origin) {
  return new Response(JSON.stringify(data), { status, headers: headers(origin) });
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get('Origin') || ORIGIN;
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: headers(origin) });
    if (request.method !== 'POST' || new URL(request.url).pathname !== '/specialistChat') return json({ error: 'not_found' }, 404, origin);

    let body;
    try { body = await request.json(); } catch { return json({ error: 'invalid_json' }, 400, origin); }
    const { specialistId, message, history } = body || {};
    if (!PERSONAS[specialistId]) return json({ error: 'unknown_specialist' }, 400, origin);
    if (typeof message !== 'string' || !message.trim()) return json({ error: 'empty_message' }, 400, origin);
    if (message.length > MAX_MESSAGE_LENGTH) return json({ error: 'message_too_long' }, 400, origin);
    if (!env.GEMINI_API_KEY) return json({ error: 'backend_not_configured' }, 503, origin);

    const past = Array.isArray(history) ? history.slice(-MAX_HISTORY_TURNS).filter((turn) => turn && typeof turn.text === 'string' && (turn.role === 'user' || turn.role === 'model')).map((turn) => ({ role: turn.role, parts: [{ text: turn.text.slice(0, MAX_MESSAGE_LENGTH) }] })) : [];
    past.push({ role: 'user', parts: [{ text: message }] });

    try {
      const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${MODEL}:generateContent?key=${encodeURIComponent(env.GEMINI_API_KEY)}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ system_instruction: { parts: [{ text: `${PERSONAS[specialistId]}\n\n${RULES}` }] }, contents: past, generationConfig: { temperature: 0.7, maxOutputTokens: 700 } })
      });
      if (!response.ok) return json({ error: 'model_call_failed' }, 502, origin);
      const data = await response.json();
      const reply = data?.candidates?.[0]?.content?.parts?.map((part) => part.text || '').join('').trim();
      if (!reply) return json({ error: 'empty_model_reply' }, 502, origin);
      return json({ reply }, 200, origin);
    } catch (error) {
      return json({ error: 'upstream_unavailable' }, 502, origin);
    }
  }
};
