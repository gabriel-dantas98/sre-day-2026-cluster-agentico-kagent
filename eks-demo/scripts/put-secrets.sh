#!/usr/bin/env bash
# Grava as chaves do modelo no SSM Parameter Store (SecureString, KMS padrão
# alias/aws/ssm). Não imprime os valores. Não roda terraform apply.
#
# Uso:
#   AWS_PROFILE=gabsdevops AWS_REGION=us-east-1 ./scripts/put-secrets.sh
#
# Parâmetros padrão: /sre-day/kagent/openai e, se você quiser, /sre-day/kagent/anthropic.
set -euo pipefail

REGION="${AWS_REGION:-${AWS_DEFAULT_REGION:-us-east-1}}"
PREFIX="${SSM_PREFIX:-/sre-day/kagent}"
OPENAI_NAME="${OPENAI_SSM_PARAMETER:-$PREFIX/openai}"
ANTHROPIC_NAME="${ANTHROPIC_SSM_PARAMETER:-$PREFIX/anthropic}"

need() { command -v "$1" >/dev/null || { echo "faltando: $1" >&2; exit 1; }; }
need aws

aws_ssm() {
  aws ssm "$@" --region "$REGION"
}

parameter_exists() {
  aws_ssm get-parameter --name "$1" --query Name --output text >/dev/null 2>&1
}

confirm_overwrite() {
  local name="$1"
  if ! parameter_exists "$name"; then
    return 0
  fi
  printf "o parâmetro %s já existe. sobrescrever? [y/N] " "$name"
  local ans=""
  IFS= read -r ans
  case "$ans" in
    y|Y|s|S|sim|yes) return 0 ;;
    *) echo "mantido $name (nada gravado)."; return 1 ;;
  esac
}

put_secure() {
  local name="$1" value="$2"
  confirm_overwrite "$name" || return 0
  aws_ssm put-parameter \
    --name "$name" \
    --type SecureString \
    --key-id alias/aws/ssm \
    --value "$value" \
    --overwrite \
    --output text \
    --query 'Version' >/dev/null
  echo "gravado $name (SecureString, versão atualizada, valor não exibido)"
}

echo "região: $REGION  perfil: ${AWS_PROFILE:-default}"
echo "os valores não aparecem no terminal. evite colar a chave em chat."
echo
echo "OPENAI_API_KEY / ANTHROPIC_API_KEY no ambiente, se definidos, são usados sem prompt."
echo

prompt_key=""
if [ -n "${OPENAI_API_KEY:-}" ]; then
  put_secure "$OPENAI_NAME" "$OPENAI_API_KEY"
else
  printf "OpenAI API key (entrada oculta): "
  IFS= read -r -s prompt_key
  printf '\n'
  if [ -z "$prompt_key" ]; then
    echo "chave OpenAI vazia; abortando (nada foi gravado)." >&2
    exit 1
  fi
  put_secure "$OPENAI_NAME" "$prompt_key"
  prompt_key=""
  unset prompt_key
fi

if [ -n "${ANTHROPIC_API_KEY:-}" ]; then
  put_secure "$ANTHROPIC_NAME" "$ANTHROPIC_API_KEY"
else
  printf "Também gravar a chave Anthropic em %s? [y/N] " "$ANTHROPIC_NAME"
  IFS= read -r ans
  case "$ans" in
    y|Y|s|S|sim|yes)
      printf "Anthropic API key (entrada oculta): "
      IFS= read -r -s prompt_key
      printf '\n'
      if [ -z "$prompt_key" ]; then
        echo "vazia; Anthropic não foi gravada." >&2
      else
        put_secure "$ANTHROPIC_NAME" "$prompt_key"
      fi
      prompt_key=""
      unset prompt_key
      ;;
    *)
      echo "Anthropic pulada."
      ;;
  esac
fi

echo
echo "conferência (só metadados):"
aws_ssm describe-parameters \
  --parameter-filters "Key=Name,Option=BeginsWith,Values=${PREFIX}" \
  --query 'Parameters[].{Name:Name,Type:Type,LastModified:LastModifiedDate}' \
  --output table
