# mvh-qc-easymode

This workflow replicates the function of the official [MV-QC-Workflow](https://github.com/BfArM-MVH/GRZ_QC_Workflow), adds some additional functionality, is faster, and actually works.
BUT it's use-case is very specific for our setup in Leipzig, so you likely need to make a few adjustments to use it.

Here is what it does:

1. download fastqs from S3 bucket, id specified in config file needs to be in file name
	a. pad fastqs to have uniform read length
	b. calculate sha256 sums
	c. run fastp with slightly modified parameters which makes it much faster than [MV-QC-Workflow](https://github.com/BfArM-MVH/GRZ_QC_Workflow) and does not generate fastp.fastq files (which are not needed). QC-values are the same.
3. download cram/.crai files from S3 bucket, id specified in config file needs to be in file name
	a. run mosdepth as specified by original [MV-QC-Workflow](https://github.com/BfArM-MVH/GRZ_QC_Workflow)
	b. calculate sha256 sums
4. run compare_thresholds.py as specified in [MV-QC-Workflow](https://github.com/BfArM-MVH/GRZ_QC_Workflow) to compare fastp and mosdepths results
	a. write qc in a format as required by grz-cli
5. download vcf-files from S3 bucket, id specified in config file needs to be in file name
	a. calculate sha256 sums
6. summarize all sha256 sums in a format as required by grz-cli

All temporary files are stored in temp/


Each sample is defined by a config file, which defines:
- output directories, final output dir and working dir
- family id: a folder with this id will be created in output dir and contain all data
- material_id_index and parents: an id that needs to be present in fastq and cram files
- pad_fastq_target: fastqs qill be padded with "N" to reach the specified read length
- labDataName, libraryType, sequenceSubtype, genomicStudySubtype: required for compare_threshold.py by Bfarm
- target_bed_file: used to calculate coverage, included in the reference_files-folder
- thresholds: supplied by BfArM, included in the reference_files-folder
- fasta_file: your fasta file used for mapping
- REF_PATH+REF_CACHE: paths to dragen reference for cram-reading

## Developement

2. run pipeline
```bash
snakemake \
	--use-conda \
	--cores 12 \
	--conda-prefix /home/${USER}/conda_tmp \
	--rerun-incomplete \
	--rerun-triggers mtime \
	--resource download=1 \
	--configfile config/my_config.yaml
```

## Docker

### create docker container
`sudo podman build --build-arg VERSION=mv_qc_easymode:0.1.0 --tag mv_qc_easymode:0.1.0 .`

### run container
`sudo podman run -it --rm -v /path/to/ngs_data/:/mnt/ngs_data/ -v /path/to/references:/mnt/references mv_qc_easymode:0.1.0 bash`

# TODO
- setup cron job and configure supervisor to run workflow automatically when a new config file is present