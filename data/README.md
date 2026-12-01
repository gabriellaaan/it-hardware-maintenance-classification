# Data

Data asli (inventarisasi perangkat TI proyek X-System, PT XYZ, Zona 3) bersifat internal dan **tidak disertakan**.

## Input notebook 01
- `Master Zona 3.xlsx` — master inventaris perangkat
- `PM ZONA 3 (1).xlsx` — periode kuartal PM (`year`, `kuartal`, `periode_mulai`, `periode_akhir`)

## Output notebook 01 / input notebook 02
`Zona_3_Final_Akhir.csv`, 15.204 baris × 22 kolom:

`no, kanwil, kanca, unit_kerja, kode_unit_kerja, nama_perangkat, asset_id, kode_aset, serial_no, brand, tahun_pengadaan, umur_perangkat, keterangan, kategori_perangkat, tanggal_permintaan, kuartal_permintaan, tanggal_pemenuhan, kuartal_pemenuhan, waktu_tunggu, status_evaluasi, gap_kuartal, klasifikasi_manual`

Fitur model: `brand`, `kategori_perangkat`, `umur_perangkat`, `waktu_tunggu`, `keterangan`. Target: `klasifikasi_manual` (PM/CM).
