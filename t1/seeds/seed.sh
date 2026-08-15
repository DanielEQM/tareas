#!/bin/bash
# Puebla ambos servicios: primero crea los studios en nano2 (puerto 8001)
# usando sus datos originales, mapea el id viejo -> id nuevo (Postgres los
# reasigna), y luego crea los animes en nano1 (puerto 8000) con el
# studio_id correcto.

set -euo pipefail

ANIMES_URL="http://localhost:5000"
STUDIOS_URL="http://localhost:5001"

list_ids() {
  curl --fail-with-body -sS "$1" \
    | python3 -c "import sys, json; print('\n'.join(str(studio['id']) for studio in json.load(sys.stdin)))"
}

echo "🧹 Limpiando datos existentes..."

for studioID in $(list_ids "$STUDIOS_URL/studios"); do
  curl --fail-with-body -sS -o /dev/null -X DELETE "$STUDIOS_URL/studios/$studioID"
done

for animeID in $(list_ids "$ANIMES_URL/animes"); do
  curl --fail-with-body -sS -o /dev/null -X DELETE "$ANIMES_URL/animes/$animeID"
done

echo "✅ Limpieza completada"



# Codifica un string para que sea seguro en una URL (query param)
urlencode() {
  python3 -c "import urllib.parse, sys; print(urllib.parse.quote(sys.argv[1]))" "$1"
}

echo "🎬 Creando studios..."

# Diccionario en bash: id_original -> id_nuevo (generado por Postgres)
declare -A studio_id_map

while IFS=$'\t' read -r old_id name established; do
  name_enc=$(urlencode "$name")
  established_enc=$(urlencode "$established")

  new_id=$(curl --fail-with-body -sS -X POST \
    "$STUDIOS_URL/studios?name=$name_enc&established=$established_enc" \
    | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")

  studio_id_map["$old_id"]="$new_id"
  echo "  🏢 $name -> old id: $old_id -> id nuevo: ${studio_id_map["$old_id"]}"
done < <(jq -r '.[] | [.id, .name, .established] | @tsv' studios.json)

echo
echo "📺 Creando animes..."

while IFS=$'\t' read -r title episodes averageScore description old_studio_id; do
  title_enc=$(urlencode "$title")
  desc_enc=$(urlencode "$description")
  new_studio_id="${studio_id_map[$old_studio_id]}"

  params="title=$title_enc&averageScore=$averageScore&description=$desc_enc&studioID=$new_studio_id"
  if [ "$episodes" != "NULL" ]; then
    params="$params&episodes=$episodes"
  fi

  curl --fail-with-body -sS -o /dev/null -X POST "$ANIMES_URL/animes?$params"
  echo "  ✅ $title"
done < <(jq -r '.[] | [.title, (.episodes // "NULL"), .averageScore, .description, .studio_id] | @tsv' animes.json)

echo
echo "🎉 Listo. Resumen:"
curl --fail-with-body -sS "$STUDIOS_URL/studios" | python3 -c "import sys, json; print(f'  🏢 {len(json.load(sys.stdin))} studios creados')"
curl --fail-with-body -sS "$ANIMES_URL/animes" | python3 -c "import sys, json; print(f'  📺 {len(json.load(sys.stdin))} animes creados')"