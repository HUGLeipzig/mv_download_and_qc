import pandas as pd
import json
import argparse

# parse args
parser = argparse.ArgumentParser("s3_downloader")
parser.add_argument("-i", "--input", nargs='+', help="input files to convert, should be the output csv of compare_thresholds.py")
parser.add_argument("-o", "--outfile", help="full path to output file")
args = parser.parse_args()



json_out = {}

for file in args.input:
	df = pd.read_csv(file, sep=",")
	
	for idx, row in df.iterrows():
		json_out[str(row["sampleId"])] = {
			"minimumBaseQuality" 				: row["qualityThreshold"],
			"percentAboveMinimumQuality"		: row["fractionBasesAboveQualityThreshold"]*100,
			"meanDepthOfCoverage"				: row["meanDepthOfCoverage"],
			"minCoverage"						: row["minCoverage"],
			"targetedRegionsAboveMinCoverage" 	: row["targetedRegionsAboveMinCoverage"]
		}

with open(args.outfile, "w") as f:
	json.dump(json_out, f, indent=4)