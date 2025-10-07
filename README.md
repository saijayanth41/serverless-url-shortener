# Week 3 – Serverless URL Shortener (AWS Lambda + API Gateway + DynamoDB)

## Quickstart

### 0) Prereqs

- AWS account + IAM user with admin or equivalent
- AWS CLI configured (`aws configure`)
- Terraform v1.5+
- Python 3.11 (for Lambda runtime)

### 1) Download or clone this folder

This archive includes:

```
url-shortener/
├─ lambda/
│  └─ lambda_handler.py           # from the starter kit you downloaded earlier
└─ terraform/                     # unzip the modular Terraform here
   ├─ provider.tf
   ├─ variables.tf
   ├─ dynamodb.tf
   ├─ iam.tf
   ├─ lambda.tf
   ├─ apigateway.tf
   ├─ outputs.tf
   └─ main.tf
```

### 2) Build Lambda package

```
cd terraform
zip -j lambda.zip ../lambda/lambda_handler.py
```

### 3) Deploy with Terraform

```
terraform init
terraform apply -auto-approve
```

- Note the output `invoke_url`.

### 4) Test

Create:

```
curl -s -X POST "$(terraform output -raw invoke_url)/v1/shorten"   -H "Content-Type: application/json"   -d '{"long_url":"https://aws.amazon.com/serverless/"}'
```

Redirect:

```
curl -I "$(terraform output -raw invoke_url)/Ab3xYz1"
```

### 5) Cleanup

```
terraform destroy -auto-approve
```

## API

- `POST /v1/shorten` -> `{ "long_url": "https://..." , "custom_code": "optional", "ttl_days": 7 }`
- `GET /{code}` -> 301 redirect to original URL

## Notes

- DynamoDB table name: **URLShortener**, PK **code**
- Lambda env vars: `TABLE_NAME=URLShortener`, optional `CODE_LEN`
- Stage: `$default` with auto deploy
- Costs: pay-per-request; within free tier for light testing.
