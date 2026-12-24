#!/bin/bash
# 新しい作業場で場面を描くのに足りない物を入れる（heikou.py junbi のあとに1回）。Natural Earth は公共のもの（クレジット不要）
mkdir -p /home/claude/out                                              # 通しの書き出し先（無いと todokeru が止まる）
pip install --break-system-packages --root-user-action=ignore -q soundfile
D=/home/claude/data_ne; mkdir -p $D; U=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
for f in ne_50m_land ne_50m_lakes ne_50m_rivers_lake_centerlines ne_50m_geography_regions_polys ne_50m_glaciated_areas ne_110m_admin_0_countries; do
  [ -s $D/$f.geojson ] || curl -sfL --retry 3 -o $D/$f.geojson $U/$f.geojson || echo "取れませんでした $f"
done
ls -la $D | awk '{print $5,$9}'
