# full.sh SCENE POSE : wide view (everything behind the panels) + the part around her in detail
cd "$(dirname "$0")"; s=$1; p=$2; TH=${TH:-2} v/bin/python stage.py $s $p r/$s-$p-d.exr -450 1250 -900 1700 .70 ${SPP:-64} > r/$s-$p-d.log 2>&1
[ -f r/$s-w.exr ] || TH=${TH:-2} v/bin/python stage.py $s $p r/$s-w.exr -450 4100 -1000 1750 .24 40 > r/$s-w.log 2>&1
TH=${TH:-2} v/bin/python stage.py $s $p r/$s-$p-f.exr -450 1250 820 1700 .70 32 > r/$s-f.log 2>&1      # the floor with her shadow
echo done $s $p
