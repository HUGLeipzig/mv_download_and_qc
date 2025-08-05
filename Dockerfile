FROM docker.io/continuumio/miniconda3:25.1.1-2

RUN apt-get update; apt-get install -y \
	nano \
	curl \
	cron \
	gcc \
	g++;

RUN conda install -c conda-forge -c bioconda snakemake==8.14.0

COPY workflow /usr/local/bin/mv_qc/workflow
COPY reference_files /usr/local/bin/mv_qc/reference_files

RUN cd /usr/local/bin/mv_qc/workflow && \
	snakemake \
		--sdm conda \
		--conda-create-envs-only \
		--conda-frontend conda \
		--conda-prefix /home/${USER}/conda_tmp \
		--configfile config/template_config.yaml

RUN mkdir /root/.aws
COPY docker/aws_credentials /root/.aws/credentials