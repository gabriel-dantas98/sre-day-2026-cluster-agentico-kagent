// máscara de segredos em stdout/stderr do runbook (stream SSE + A2A).

const SECRET_KEY_RE = /(KEY|TOKEN|PASSWORD|PASSWD|SECRET|CREDENTIAL)/i;

function secretValues() {
  const out = new Set();
  for (const [k, v] of Object.entries(process.env)) {
    if (SECRET_KEY_RE.test(k) && v && v.length >= 6) out.add(v);
  }
  return [...out].sort((a, b) => b.length - a.length);
}

const PATTERNS = [
  [/sk-ant-[A-Za-z0-9_-]{16,}/g, 'sk-ant-***'],
  [/sk-(?:proj-)?[A-Za-z0-9_-]{20,}/g, 'sk-***'],
  [/\b(AKIA|ASIA)[0-9A-Z]{16}\b/g, '$1****************'],
  [/\bgh[pousr]_[A-Za-z0-9]{30,}\b/g, 'gh*_***'],
  [/\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b/g, 'jwt.***'],
  [/(aws_secret_access_key|aws_session_token|secretaccesskey|sessiontoken)(["'\s:=]+)([A-Za-z0-9/+=_-]{12,})/gi, '$1$2***'],
  [/^([A-Za-z0-9_.-]*(?:KEY|TOKEN|PASSWORD|PASSWD|SECRET)[A-Za-z0-9_.-]*)=(.+)$/gim, '$1=***'],
];

export function mask(text) {
  let t = text;
  for (const v of secretValues()) if (t.includes(v)) t = t.split(v).join('***');
  for (const [re, rep] of PATTERNS) t = t.replace(re, rep);
  return t;
}

export const stripAnsi = (s) =>
  s.replace(/\x1b\[[0-9;?]*[ -/]*[@-~]/g, '').replace(/\x1b\][^\x07]*\x07/g, '');