// Máscara valores sensíveis em logs/SSE/respostas HTTP (stdout de shell, erros A2A, etc.).

const SECRET_KEY_RE = /(KEY|TOKEN|PASSWORD|PASSWD|SECRET|CREDENTIAL)/i;

function secretValuesFromEnv() {
  const out = new Set();
  for (const [k, v] of Object.entries(process.env)) {
    if (SECRET_KEY_RE.test(k) && v && v.length >= 6) out.add(v);
  }
  return [...out].sort((a, b) => b.length - a.length);
}

const SENSITIVE_JSON_KEY =
  /"(?:password|passwd|token|secret|api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret|credential)"\s*:\s*"(?:[^"\\]|\\.)*"/gi;

const PATTERNS = [
  [/\bAuthorization:\s*Bearer\s+\S+/gi, 'Authorization: ***'],
  [
    SENSITIVE_JSON_KEY,
    (m) => m.replace(/:\s*"(?:[^"\\]|\\.)*"/, ':"***"'),
  ],
  [/sk-ant-[A-Za-z0-9_-]{16,}/g, 'sk-ant-***'],
  [/sk-(?:proj-)?[A-Za-z0-9_-]{20,}/g, 'sk-***'],
  [/\b(AKIA|ASIA)[0-9A-Z]{16}\b/g, '$1****************'],
  [/\bgh[pousr]_[A-Za-z0-9]{30,}\b/g, 'gh*_***'],
  [/\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b/g, 'jwt.***'],
  [/(aws_secret_access_key|aws_session_token|secretaccesskey|sessiontoken)(["'\s:=]+)([A-Za-z0-9/+=_-]{12,})/gi, '$1$2***'],
  [/^([A-Za-z0-9_.-]*(?:KEY|TOKEN|PASSWORD|PASSWD|SECRET)[A-Za-z0-9_.-]*)=(.+)$/gim, '$1=***'],
];

/** @param {string} text */
export function mask(text) {
  let t = text;
  for (const v of secretValuesFromEnv()) {
    if (t.includes(v)) t = t.split(v).join('***');
  }
  for (const [re, rep] of PATTERNS) t = t.replace(re, rep);
  return t;
}
