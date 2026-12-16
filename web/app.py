import os
import socket

import boto3
from botocore.config import Config
from flask import Flask, abort, redirect, render_template

from helpers import classify, format_size

REGION = os.environ["AWS_REGION"]
TABLE = os.environ["TABLE_NAME"]
BUCKET = os.environ["FILES_BUCKET"]
VERSION = os.environ.get("APP_VERSION", "dev")

app = Flask(__name__)
s3 = boto3.client("s3", region_name=REGION, endpoint_url=f"https://s3.{REGION}.amazonaws.com", config=Config(signature_version="s3v4", s3={"addressing_style": "virtual"}))
table = boto3.resource("dynamodb", region_name=REGION).Table(TABLE)


def load_files():
    response = table.scan()
    items = list(response["Items"])
    while "LastEvaluatedKey" in response:
        response = table.scan(ExclusiveStartKey=response["LastEvaluatedKey"])
        items.extend(response["Items"])
    items.sort(key=lambda item: item.get("uploaded_at", ""), reverse=True)
    return items


def presigned(key, filename=None, expires=300):
    params = {"Bucket": BUCKET, "Key": key}
    if filename:
        safe_name = filename.replace('"', "")
        params["ResponseContentDisposition"] = f'attachment; filename="{safe_name}"'
    return s3.generate_presigned_url("get_object", Params=params, ExpiresIn=expires)


@app.route("/")
def index():
    files = []
    for item in load_files():
        kind = classify(item["filename"])
        files.append(
            {
                "id": item["id"],
                "filename": item["filename"],
                "description": item.get("description", ""),
                "size": format_size(int(item.get("size", 0))),
                "uploaded_at": item.get("uploaded_at", "")[:16].replace("T", " "),
                "kind": kind,
                "preview_url": presigned(item["s3_key"]) if kind != "file" else None,
            }
        )
    return render_template("index.html", files=files, version=VERSION, server=socket.gethostname())


@app.route("/download/<file_id>")
def download(file_id):
    item = table.get_item(Key={"id": file_id}).get("Item")
    if not item:
        abort(404)
    return redirect(presigned(item["s3_key"], filename=item["filename"]))


@app.route("/health")
def health():
    return "ok", 200
