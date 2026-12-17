FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends curl unzip zip ca-certificates jq \
 && rm -rf /var/lib/apt/lists/*

# AWS CLI v2
RUN curl -fsSL -o /tmp/awscliv2.zip "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" \
 && unzip -q /tmp/awscliv2.zip -d /tmp \
 && /tmp/aws/install \
 && rm -rf /tmp/aws /tmp/awscliv2.zip

# Libraries the application imports (so the tests run like on the servers)
RUN pip install --no-cache-dir flask boto3

WORKDIR /work
