#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://localhost:8000}"
BASE_URL="${BASE_URL%/}"
CODIGO="EST-TEST-001"
CODIGO_INEXISTENTE="NO-EXISTE-999"

assert_status() {
  local expected="$1"
  local actual="$2"
  local description="$3"
  local body="$4"

  if [ "$actual" != "$expected" ]; then
    echo "[FAIL] $description -> esperado HTTP $expected, obtenido HTTP $actual"
    echo "       Respuesta: $body"
    exit 1
  fi
  echo "[OK]   $description -> HTTP $actual"
}

run_request() {
  local method="$1"
  local url="$2"
  local data="${3:-}"
  local tmp
  tmp=$(mktemp)

  if [ -n "$data" ]; then
    STATUS=$(printf '%s' "$data" | curl -sS -o "$tmp" -w "%{http_code}" -X "$method" "$url" \
      -H "Content-Type: application/json" \
      --data-binary @-)
  else
    STATUS=$(curl -sS -o "$tmp" -w "%{http_code}" -X "$method" "$url")
  fi

  BODY=$(cat "$tmp")
  rm -f "$tmp"
}

assert_contains() {
  local needle="$1"
  local description="$2"
  local body="$3"

  if ! printf '%s' "$body" | grep -q "$needle"; then
    echo "[FAIL] $description -> la respuesta no contiene '$needle'"
    echo "       Respuesta: $body"
    exit 1
  fi
}

# Limpieza previa en caso de reejecución
curl -sS -o /dev/null -X DELETE "$BASE_URL/estudiantes/$CODIGO" || true

echo "=== Probando API en $BASE_URL ==="

# 1. POST /estudiantes (crear) -> 201
run_request POST "$BASE_URL/estudiantes" \
  "{\"codigo\":\"$CODIGO\",\"nombre\":\"Ana P\u00e9rez\",\"correo\":\"ana.perez@uide.edu.ec\",\"carrera\":\"Ingenier\u00eda en Sistemas\"}"
assert_status "201" "$STATUS" "POST /estudiantes (registro válido)" "$BODY"
assert_contains "\"codigo\":\"$CODIGO\"" "POST /estudiantes devuelve el código creado" "$BODY"

# 2. POST /estudiantes (código repetido) -> 409
run_request POST "$BASE_URL/estudiantes" \
  "{\"codigo\":\"$CODIGO\",\"nombre\":\"Ana Duplicada\",\"correo\":\"ana.dup@uide.edu.ec\",\"carrera\":\"Software\"}"
assert_status "409" "$STATUS" "POST /estudiantes (código repetido)" "$BODY"

# 3. POST /estudiantes (correo inválido) -> 422
run_request POST "$BASE_URL/estudiantes" \
  "{\"codigo\":\"EST-BAD-EMAIL\",\"nombre\":\"Correo Malo\",\"correo\":\"correo-invalido\",\"carrera\":\"Sistemas\"}"
assert_status "422" "$STATUS" "POST /estudiantes (correo inválido)" "$BODY"

# 4. GET /estudiantes (listar todos) -> 200
run_request GET "$BASE_URL/estudiantes"
assert_status "200" "$STATUS" "GET /estudiantes (listar todos)" "$BODY"
assert_contains "\"codigo\":\"$CODIGO\"" "GET /estudiantes incluye al estudiante creado" "$BODY"

# 5. GET /estudiantes/{codigo} (existente) -> 200
run_request GET "$BASE_URL/estudiantes/$CODIGO"
assert_status "200" "$STATUS" "GET /estudiantes/$CODIGO (existente)" "$BODY"
assert_contains "\"correo\":\"ana.perez@uide.edu.ec\"" "GET /estudiantes/$CODIGO devuelve los datos del estudiante" "$BODY"

# 6. GET /estudiantes/{codigo} (inexistente) -> 404
run_request GET "$BASE_URL/estudiantes/$CODIGO_INEXISTENTE"
assert_status "404" "$STATUS" "GET /estudiantes/$CODIGO_INEXISTENTE (inexistente)" "$BODY"

# 7. PUT /estudiantes/{codigo} (actualizar) -> 200
run_request PUT "$BASE_URL/estudiantes/$CODIGO" \
  "{\"nombre\":\"Ana P\u00e9rez Actualizada\",\"correo\":\"ana.actualizada@uide.edu.ec\",\"carrera\":\"Ingenier\u00eda de Software\"}"
assert_status "200" "$STATUS" "PUT /estudiantes/$CODIGO (actualizar)" "$BODY"
assert_contains "\"correo\":\"ana.actualizada@uide.edu.ec\"" "PUT /estudiantes/$CODIGO refleja los datos actualizados" "$BODY"

# 8. DELETE /estudiantes/{codigo} (eliminar) -> 204
run_request DELETE "$BASE_URL/estudiantes/$CODIGO"
assert_status "204" "$STATUS" "DELETE /estudiantes/$CODIGO (eliminar)" "$BODY"

# 9. GET /estudiantes/{codigo} tras eliminar -> 404
run_request GET "$BASE_URL/estudiantes/$CODIGO"
assert_status "404" "$STATUS" "GET /estudiantes/$CODIGO (posterior a eliminar)" "$BODY"

echo "=== Todas las pruebas CRUD pasaron correctamente ==="
