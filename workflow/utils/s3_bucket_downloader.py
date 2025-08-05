import boto3
import botocore
from botocore.client import Config
import argparse
import fnmatch
import logging
import sys

import credentials

logger = logging.getLogger(__name__)
logging.basicConfig(stream=sys.stdout, level=logging.INFO)

# parse args
parser = argparse.ArgumentParser("s3_downloader")
parser.add_argument("-t", "--target", help="which emedgene bucket to search: 'results' or 'upload'")
parser.add_argument("-i", "--id", help="ID or string to search for in bucket")
parser.add_argument("-f", "--file_type", help="file type to search for, e.g. '.cram'")
parser.add_argument("-o", "--output", help="file name for the downloaded file")
args = parser.parse_args()

if not args.target in credentials.target_bucket.keys():
	raise Exception(f"{args.target} is not a valid target, needs to be 'results' or 'upload")


# select credentials
bucket = credentials.target_bucket[args.target]

# setup s3 client
session = boto3.Session(profile_name=credentials.emedgene_profile)
s3_client = session.client('s3')
paginator = s3_client.get_paginator('list_objects_v2')
response_iterator = paginator.paginate(Bucket=bucket["bucket"], Prefix=bucket["prefix"])

# read bucket content
keys = []
for response in response_iterator:
	for object_data in response['Contents']:
		keys.append(object_data['Key'])

# search for wanted ids
keys_i_want = fnmatch.filter(keys, f"*{args.id}*{args.file_type}")



# download files
if len(keys_i_want) > 1:
	# if multiple files are found, pick the biggest on (e.g. skip merged fastqs)	
	sizes = []
 
	for key in keys_i_want:
		response = s3_client.head_object(Bucket=bucket["bucket"], Key=key)
		sizes.append(response['ContentLength'])
	
	largest_key = keys_i_want[sizes.index(max(sizes))]
	keys_i_want = [largest_key]
    
elif not keys_i_want:
    raise Exception("No elements found matching given ID and file type.")


key = keys_i_want[0]
logger.info(f"Downloading {key}")

file_out = key.split("/")[-1]
s3_client.download_file(bucket["bucket"], key, args.output)
