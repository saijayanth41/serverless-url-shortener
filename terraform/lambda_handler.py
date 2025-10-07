import json, os, re, time, random, string
import urllib.parse
import boto3
from botocore.exceptions import ClientError

DDB = boto3.resource("dynamodb")
TABLE = DDB.Table(os.getenv("TABLE_NAME", "URLShortener"))

CODE_LEN = int(os.getenv("CODE_LEN", "7"))
CODE_CHARS = string.ascii_letters + string.digits

URL_REGEX = re.compile(r"^(https?://)[^\s/$.?#].[^\s]*$", re.IGNORECASE)

def _is_valid_url(url: str) -> bool:
    if not isinstance(url, str): return False
    if not URL_REGEX.match(url): return False
    try:
        host = urllib.parse.urlparse(url).hostname or ""
        if host.lower() in {"localhost", "127.0.0.1"}: return False
        return True
    except Exception:
        return False

def _gen_code(n=CODE_LEN):
    return "".join(random.choice(CODE_CHARS) for _ in range(n))

def _cors_headers():
    return {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type"
    }

def _json(status, body, cors=False):
    headers = {"Content-Type": "application/json"}
    if cors: headers.update(_cors_headers())
    return {"statusCode": status, "headers": headers, "body": json.dumps(body)}

def create_short_url(body: dict):
    long_url = body.get("long_url")
    custom = body.get("custom_code")
    ttl_days = body.get("ttl_days")

    if not _is_valid_url(long_url):
        return _json(400, {"error": "Invalid long_url. Must start with http(s)://"}, cors=True)

    code = custom or _gen_code()
    try:
        if custom:
            resp = TABLE.get_item(Key={"code": code})
            if "Item" in resp:
                return _json(409, {"error": "custom_code already in use"}, cors=True)
        else:
            for _ in range(5):
                resp = TABLE.get_item(Key={"code": code})
                if "Item" not in resp: break
                code = _gen_code()
            else:
                return _json(500, {"error": "Unable to allocate unique code"}, cors=True)

        item = {
            "code": code,
            "longUrl": long_url,
            "createdAt": int(time.time()),
            "clicks": 0
        }
        if isinstance(ttl_days, int) and ttl_days > 0:
            item["ttl"] = int(time.time()) + ttl_days * 86400

        TABLE.put_item(Item=item, ConditionExpression="attribute_not_exists(code)")
        return _json(201, {"code": code}, cors=True)

    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return _json(409, {"error": "Code collision. Try again."}, cors=True)
        return _json(500, {"error": "DynamoDB error", "detail": str(e)}, cors=True)

def redirect(code: str):
    try:
        resp = TABLE.get_item(Key={"code": code})
        if "Item" not in resp:
            return {"statusCode": 404, "headers": {"Content-Type": "application/json"}, "body": json.dumps({"error": "Not found"})}

        item = resp["Item"]
        try:
            TABLE.update_item(
                Key={"code": code},
                UpdateExpression="ADD clicks :one",
                ExpressionAttributeValues={":one": 1}
            )
        except ClientError:
            pass

        return {
            "statusCode": 301,
            "headers": {"Location": item["longUrl"]}
        }
    except ClientError as e:
        return {"statusCode": 500, "headers": {"Content-Type": "application/json"}, "body": json.dumps({"error": "DynamoDB error", "detail": str(e)})}

def lambda_handler(event, context):
    method = event.get("requestContext", {}).get("http", {}).get("method") or event.get("httpMethod")
    raw_path = event.get("rawPath") or event.get("path") or "/"

    if method == "OPTIONS":
        return {"statusCode": 204, "headers": _cors_headers()}

    if method == "POST" and raw_path.endswith("/v1/shorten"):
        try:
            body = json.loads(event.get("body") or "{}")
        except json.JSONDecodeError:
            return _json(400, {"error": "Invalid JSON body"}, cors=True)
        return create_short_url(body)

    if method == "GET":
        parts = [p for p in raw_path.split("/") if p]
        if len(parts) == 1:
            code = parts[0]
            return redirect(code)

    return _json(404, {"error": "Route not found"})
