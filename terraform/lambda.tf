resource "aws_lambda_function" "fn" {
  function_name = var.function_name
  role          = aws_iam_role.lambda_role.arn
  filename      = "${path.module}/lambda.zip"
  source_code_hash = filebase64sha256("${path.module}/lambda.zip")
  handler       = var.lambda_handler
  runtime       = var.lambda_runtime

  environment {
    variables = {
      TABLE_NAME = var.table_name
      CODE_LEN   = tostring(var.code_len)
    }
  }
}
