#!/bin/sh

#!/bin/sh

INPUT="tasks_star_long_map.csv"

TMPFILE=$(mktemp)

while IFS=, read -r serverId posX posY datetime; do
    # Clé unique basée sur serverId + position
    key="$serverId,$posX,$posY"

    # Vérifier si cette combinaison a déjà été vue
    if ! grep -qxF "$key" "$TMPFILE"; then
        echo "$key" >> "$TMPFILE"

        # Extraire HH:mm:ss de YYYYmmdd_HHiiss
        time=$(echo "$datetime" | cut -c10-11):$(echo "$datetime" | cut -c12-13):$(echo "$datetime" | cut -c14-15)

        # Afficher le format final
	echo "#${serverId}($posX;$posY) $time"
    fi
done < "$INPUT"

rm -f "$TMPFILE"
