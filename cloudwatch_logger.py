#!/usr/bin/env .venv3/bin/python
import boto3
import time
import sys

class CloudWatchLogger:
    group_name = None
    stream_name = None
    debug = False
    def __init__(self, group_name, stream_name, debug=False):
        self.client = client = boto3.client('logs')
        self.group_name = group_name
        self.stream_name = stream_name
        self.debug = debug
        try:
            if debug:
                print("describing")
            res = self.client.describe_log_streams(
                logGroupName=group_name,
                logStreamNamePrefix=stream_name
            )
            if debug:
                print(f"describe ok: {repr(res)}")
            streamNames = tuple( logStream['logStreamName'] for logStream in res['logStreams'] )
            if stream_name not in streamNames:
                res = client.create_log_stream(logGroupName=group_name,logStreamName=stream_name)
        except client.exceptions.ResourceNotFoundException:
            if debug:
                print("creating")
            res = client.create_log_stream(logGroupName=group_name,logStreamName=stream_name)
            if debug:
                print("create ok")

    def log_message(self, message):
        timestamp = int(time.time() * 1000)
        self.client.put_log_events(
            logGroupName=self.group_name,
            logStreamName=self.stream_name,
            logEvents=[{'timestamp': timestamp, 'message': message}]
        )

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--group","-g",help="LogGroup",default="test_log_group")
    parser.add_argument("--stream","-s",help="LogStream",default="test_log_stream")
    parser.add_argument("--message","-m",help="Message")
    parser.add_argument("--debug","-d",help="Debug",default=False,action='store_true')
    args = parser.parse_args()
    logger = CloudWatchLogger(group_name=args.group,stream_name=args.stream,debug=args.debug)
    if args.message:
        logger.log_message(args.message)
        sys.exit(0)
    for i in range(5):
        message = f"Test message {i+1}"
        print(message)
        logger.log_message(message)
        time.sleep(1.01)
