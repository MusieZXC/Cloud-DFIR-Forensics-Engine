import os
import sys
import json
import logging
import subprocess
import boto3
from datetime import datetime, timezone

logger = logging.getLogger("DFIR-Volatility-Worker")
logger.setLevel(logging.INFO)

s3_client = boto3.client('s3')

VOLATILITY_PLUGINS = [
    "linux.pslist.PsList",
    "linux.pstree.PsTree",
    "linux.malfind.Malfind",
    "linux.netstat.NetStat",
    "linux.check_modules.Check_modules"
]


def download_memory_dump(bucket: str, key: str, local_path: str):
    """Downloads compressed RAM dump from S3."""
    logger.info(f"Downloading s3://{bucket}/{key} to {local_path}...")
    s3_client.download_file(bucket, key, local_path)
    logger.info("Download completed.")


def run_volatility_plugin(dump_path: str, plugin_name: str) -> dict:
    """Executes a Volatility 3 plugin against the RAM dump and parses JSON output."""
    cmd = ["vol", "-f", dump_path, "-r", "json", plugin_name]
    logger.info(f"Executing: {' '.join(cmd)}")
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return json.loads(res.stdout)
    except subprocess.CalledProcessError as e:
        logger.error(f"Plugin {plugin_name} failed: {e.stderr}")
        return {"error": e.stderr}
    except json.JSONDecodeError:
        return {"raw_output": res.stdout}


def process_forensic_investigation(bucket: str, key: str):
    """Main execution flow for memory analysis."""
    local_dump = "/tmp/memory.lime"
    report_output = {}
    try:
        download_memory_dump(bucket, key, local_dump)
        for plugin in VOLATILITY_PLUGINS:
            logger.info(f"Processing plugin {plugin}...")
            plugin_data = run_volatility_plugin(local_dump, plugin)
            report_output[plugin] = plugin_data

        # Package report JSON
        report_key = key.replace("memory.lime", "volatility3_report.json")
        report_json_str = json.dumps({
            "target_evidence": f"s3://{bucket}/{key}",
            "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
            "results": report_output
        }, indent=2)

        s3_client.put_object(
            Bucket=bucket,
            Key=report_key,
            Body=report_json_str.encode('utf-8'),
            ContentType='application/json'
        )
        logger.info(f"[+] Forensic analysis complete. Report uploaded to s3://{bucket}/{report_key}")
    finally:
        if os.path.exists(local_dump):
            os.remove(local_dump)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python volatility_parser.py <bucket> <key>")
	sys.exit(1)

    process_forensic_investigation(sys.argv[1], sys.argv[2])
