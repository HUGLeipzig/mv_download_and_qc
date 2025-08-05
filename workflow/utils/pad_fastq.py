import HTSeq
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--fq", type=str)
parser.add_argument("--target_read_len", type=int)
parser.add_argument("--base_to_pad_with", type=str)
parser.add_argument("--quality_to_pad_with", type=str)
args = parser.parse_args()

fastq_file = args.fq
target_read_len = args.target_read_len

codec = "ascii"
base_to_pad_with = args.base_to_pad_with
quality_to_pad_with = args.quality_to_pad_with

with HTSeq.FastqReader(fastq_file) as f:
    for read in f:
        
        read_len = len(read.seq)
        
        if read_len < target_read_len:
            len_dif = target_read_len - read_len
            
            new_seq = len_dif * base_to_pad_with + read.seq.decode(codec)
            new_qualstr = len_dif * quality_to_pad_with + read.qualstr.decode(codec)
        else:
            new_seq = read.seq.decode(codec)
            new_qualstr = read.qualstr.decode(codec)

        print("@" + read.name)
        print(new_seq)
        print("+")
        print(new_qualstr)