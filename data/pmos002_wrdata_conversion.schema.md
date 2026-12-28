# PMOS-002 ngspice wrdata conversion

The reference deck writes whitespace-delimited ngspice `wrdata` columns in this order: time, V(DMON), I(VDSENSE), V(G), I(VDRV). Use:
```sh
python scripts/convert_pmos002_wrdata.py pmos002_ngspice_reference.dat ngspice.csv
```

The converter writes `data_source,time_s,vds_v,id_a,vgs_v`. It negates I(VDSENSE), because the zero-volt sense source is oriented from the device drain node D toward DMON and ngspice defines voltage-source current into its positive terminal. For an INCFAB export already using positive drain-to-source current, pass `--source incfab` to retain the current sign.

Append the two source CSVs (same header) into one combined file, then run:
```sh
python scripts/correlate_pmos002_ngspice.py combined.csv --vgs-threshold-v 4.0
```

The converter checks column names, finite numeric values, sample count and strictly increasing time. It does not infer arbitrary vector mappings, resample, filter, deskew or prove the current sign for a different sense-source orientation. Validate exported data against the actual deck before interpreting results.
