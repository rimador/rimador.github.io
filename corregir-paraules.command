cd "$(dirname "$0")" || exit 1

# L'eina demana un git pull abans: si corregeixes sobre una col_10 vella, el sincronitzar.py hi veurà un conflicte.
echo "Fent git pull..."
if ! git pull --ff-only; then
    echo
    echo "El git pull ha fallat. Prem Intro per engegar igualment, o tanca la finestra."
    read -r
fi
echo

python3 diccionaris/python/corregir_transcripcions.py
codi=$?

echo
echo "El servidor s'ha aturat (codi $codi). Prem Intro per tancar."
read -r
